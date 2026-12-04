"""Pipeline orchestration: collect → cluster/rank → summarise → export.

Exports `web/data.json` (for tooling/notify) and `web/data.js`
(`window.TREND_DATA = ...`, so the static dashboard also works from file://).
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .collector import collect
from .processor import build_clusters, load_items
from .summarize import summarize

BJ = timezone(timedelta(hours=8))
TOP_CLUSTERS = 60
SUMMARISE_TOP = 40


def build_export(db_path: Path, collect_report: dict | None) -> dict:
    now_bj = datetime.now(BJ)
    clusters = build_clusters(db_path)
    for cl in clusters[:SUMMARISE_TOP]:
        cl["summary"], cl["summary_mode"] = summarize(cl)
    for cl in clusters:
        cl.setdefault("summary", "")
        cl.setdefault("summary_mode", "extractive")
        for it in cl["items"]:
            it.pop("description", None)
            it.pop("source_lang", None)

    items = load_items(db_path, hours=24)
    hourly = []
    for h in range(23, -1, -1):
        slot = now_bj - timedelta(hours=h)
        count = sum(
            1 for it in items
            if datetime.fromisoformat(it["published_at"]).astimezone(BJ).hour
            == slot.hour
            and datetime.fromisoformat(it["published_at"]).astimezone(BJ).date()
            == slot.date()
        )
        hourly.append({"label": slot.strftime("%H:00"), "count": count})

    source_latest: dict[str, list] = {}
    for it in load_items(db_path, hours=72):
        bucket = source_latest.setdefault(it["source"], [])
        if len(bucket) < 5:
            bucket.append({"title": it["title"], "url": it["url"],
                           "published_at": it["published_at"]})

    return {
        "generated_at": now_bj.isoformat(timespec="seconds"),
        "generated_at_label": now_bj.strftime("%Y-%m-%d %H:%M (北京时间)"),
        "collect_report": collect_report,
        "stats": {
            "clusters": len(clusters),
            "cross_source_clusters":
                sum(1 for c in clusters if c["source_count"] >= 2),
            "items_24h": len(items),
        },
        "clusters": clusters[:TOP_CLUSTERS],
        "hourly": hourly,
        "source_latest": source_latest,
    }


def run(db_path: Path, web_dir: Path, do_collect: bool = True) -> dict:
    report = collect(db_path) if do_collect else None
    export = build_export(db_path, report)
    web_dir.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(export, ensure_ascii=False)
    (web_dir / "data.json").write_text(payload, encoding="utf-8")
    (web_dir / "data.js").write_text(
        f"window.TREND_DATA = {payload};\n", encoding="utf-8")
    return export
