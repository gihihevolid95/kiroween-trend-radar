"""Processor: title-similarity dedup + greedy clustering + heat ranking.

Similarity: Jaccard over token sets where tokens are Latin words (len>=3),
digit groups, and CJK character bigrams (a segmenter-free way to compare
Chinese titles). See design.md for the heat formula and known limitations.
"""

from __future__ import annotations

import math
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

WORD_RE = re.compile(r"[a-z0-9]+")
CJK_RE = re.compile(r"[一-鿿]+")
PUNCT_RE = re.compile(r"[^\w\s一-鿿]")
SIM_THRESHOLD = 0.34


def tokenize(title: str) -> set[str]:
    text = PUNCT_RE.sub(" ", title.lower())
    tokens: set[str] = set()
    for w in WORD_RE.findall(text):
        if len(w) >= 3 or w.isdigit():
            tokens.add(w)
    for run in CJK_RE.findall(text):
        for i in range(len(run) - 1):
            tokens.add(run[i:i + 2])
        if len(run) == 1:
            tokens.add(run)
    return tokens


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def heat_score(source_count: int, item_count: int, newest_iso: str,
               now: datetime) -> float:
    newest = datetime.fromisoformat(newest_iso)
    age_h = max(0.0, (now - newest).total_seconds() / 3600.0)
    return round(100 * (0.50 * min(source_count, 5) / 5
                        + 0.20 * min(item_count, 6) / 6
                        + 0.30 * math.exp(-age_h / 18.0)), 1)


def load_items(db_path: Path, hours: int = 72) -> list[dict]:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT title, source, source_lang, url, published_at, description"
        " FROM items ORDER BY published_at DESC"
    ).fetchall()
    conn.close()
    now = datetime.now(timezone.utc)
    items = []
    for r in rows:
        pub = datetime.fromisoformat(r["published_at"])
        if (now - pub).total_seconds() <= hours * 3600:
            items.append(dict(r))
    return items


def cluster_items(items: list[dict]) -> list[dict]:
    """Greedy single-pass clustering, newest first. Exact-title duplicates
    collapse naturally (similarity 1.0)."""
    clusters: list[dict] = []
    for item in items:
        toks = tokenize(item["title"])
        placed = False
        for cl in clusters:
            if jaccard(toks, cl["_rep_tokens"]) >= SIM_THRESHOLD:
                cl["items"].append(item)
                placed = True
                break
        if not placed:
            clusters.append({"_rep_tokens": toks, "items": [item]})
    return clusters


def build_clusters(db_path: Path, hours: int = 72) -> list[dict]:
    now = datetime.now(timezone.utc)
    raw = cluster_items(load_items(db_path, hours=hours))
    clusters = []
    for cl in raw:
        members = cl["items"]
        sources = sorted({m["source"] for m in members})
        newest = max(m["published_at"] for m in members)
        rep = max(members, key=lambda m: m["published_at"])
        clusters.append({
            "title": rep["title"],
            "heat": heat_score(len(sources), len(members), newest, now),
            "source_count": len(sources),
            "item_count": len(members),
            "sources": sources,
            "latest_at": newest,
            "items": [{
                "title": m["title"], "source": m["source"],
                "url": m["url"], "published_at": m["published_at"],
                "description": m.get("description", ""),
                "source_lang": m.get("source_lang", ""),
            } for m in sorted(members, key=lambda m: m["published_at"],
                              reverse=True)],
        })
    clusters.sort(key=lambda c: c["heat"], reverse=True)
    return clusters
