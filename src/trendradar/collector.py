"""Collector: fetch RSS/Atom feeds, normalise entries into TrendItem rows,
store them in SQLite. Standard library only.

Failure policy (requirements 1.2): a broken feed is logged and skipped,
never fatal.
"""

from __future__ import annotations

import html
import re
import sqlite3
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

from .feeds import FEEDS

ATOM = "{http://www.w3.org/2005/Atom}"
UA = {"User-Agent": "TrendRadar/0.1 (+https://devpost.com; Kiroween 2026)"}
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


@dataclass
class TrendItem:
    title: str
    source: str
    source_lang: str
    url: str
    published_at: str  # ISO 8601 UTC
    description: str = ""


def clean_text(raw: str | None, limit: int = 600) -> str:
    if not raw:
        return ""
    text = TAG_RE.sub(" ", raw)
    text = html.unescape(text)
    return WS_RE.sub(" ", text).strip()[:limit]


def parse_date(raw: str | None) -> str:
    """Best-effort date normalisation to ISO 8601 UTC; falls back to now."""
    now = datetime.now(timezone.utc)
    if not raw:
        return now.isoformat(timespec="seconds")
    raw = raw.strip()
    try:  # RFC 822 (RSS pubDate)
        dt = parsedate_to_datetime(raw)
        if dt is not None:
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc).isoformat(timespec="seconds")
    except (TypeError, ValueError):
        pass
    try:  # ISO 8601 (Atom)
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat(timespec="seconds")
    except ValueError:
        return now.isoformat(timespec="seconds")


def _text(node, *tags: str) -> str:
    for tag in tags:
        el = node.find(tag)
        if el is not None and el.text:
            return el.text.strip()
    return ""


def parse_feed(xml_bytes: bytes, source: str, lang: str) -> list[TrendItem]:
    root = ET.fromstring(xml_bytes)
    items: list[TrendItem] = []

    rss_items = root.findall(".//item")
    if rss_items:
        for it in rss_items:
            title = clean_text(_text(it, "title"), 300)
            link = _text(it, "link")
            if not title or not link:
                continue
            items.append(TrendItem(
                title=title, source=source, source_lang=lang, url=link,
                published_at=parse_date(_text(it, "pubDate", "date",
                                              "{http://purl.org/dc/elements/1.1/}date")),
                description=clean_text(_text(it, "description")),
            ))
        return items

    for entry in root.findall(f".//{ATOM}entry"):  # Atom
        title = clean_text(_text(entry, f"{ATOM}title"), 300)
        link = ""
        for ln in entry.findall(f"{ATOM}link"):
            if ln.get("rel") in (None, "alternate"):
                link = ln.get("href", "")
                break
        if not title or not link:
            continue
        items.append(TrendItem(
            title=title, source=source, source_lang=lang, url=link,
            published_at=parse_date(_text(entry, f"{ATOM}published",
                                          f"{ATOM}updated")),
            description=clean_text(_text(entry, f"{ATOM}summary",
                                         f"{ATOM}content")),
        ))
    return items


def fetch_feed(feed: dict, timeout: int = 15) -> list[TrendItem]:
    req = urllib.request.Request(feed["url"], headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return parse_feed(resp.read(), feed["name"], feed["lang"])


SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    source TEXT NOT NULL,
    source_lang TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    published_at TEXT NOT NULL,
    description TEXT DEFAULT '',
    fetched_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ran_at TEXT NOT NULL,
    report TEXT NOT NULL
);
"""


def collect(db_path: Path, feeds=FEEDS) -> dict:
    """Fetch all feeds into SQLite. Returns a per-source report dict."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    report: dict[str, dict] = {}
    cur = conn.cursor()
    for feed in feeds:
        try:
            items = fetch_feed(feed)
        except Exception as exc:  # noqa: BLE001 — skip-and-log policy
            report[feed["name"]] = {"fetched": 0, "inserted": 0,
                                    "error": f"{type(exc).__name__}: {exc}"}
            continue
        inserted = 0
        for item in items:
            cur.execute(
                "INSERT OR IGNORE INTO items"
                " (title, source, source_lang, url, published_at, description, fetched_at)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (item.title, item.source, item.source_lang, item.url,
                 item.published_at, item.description, now),
            )
            inserted += cur.rowcount
        report[feed["name"]] = {"fetched": len(items), "inserted": inserted,
                                "error": None}
    import json
    cur.execute("INSERT INTO runs (ran_at, report) VALUES (?, ?)",
                (now, json.dumps(report, ensure_ascii=False)))
    conn.commit()
    total = cur.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    conn.close()
    return {"ran_at": now, "sources": report, "total_items_in_db": total}
