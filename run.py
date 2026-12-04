#!/usr/bin/env python3
"""Personal Global Trend Radar — entry point.

Usage:
    python3 run.py                 # collect + process + export dashboard data
    python3 run.py --no-collect    # re-process existing SQLite data only
    python3 run.py --notify CHAT_ID [--note "演示测试"]
                                   # push the daily digest to Telegram
    python3 run.py --serve [PORT]  # serve web/ at http://127.0.0.1:PORT
"""

from __future__ import annotations

import argparse
import functools
import http.server
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from trendradar import notify, pipeline  # noqa: E402

DB = ROOT / "data" / "trends.db"
WEB = ROOT / "web"


def main() -> int:
    ap = argparse.ArgumentParser(description="Personal Global Trend Radar")
    ap.add_argument("--no-collect", action="store_true",
                    help="skip fetching; reuse data/trends.db")
    ap.add_argument("--notify", metavar="CHAT_ID",
                    help="after exporting, push the digest to this Telegram chat")
    ap.add_argument("--note", default="",
                    help="extra header line for the digest (e.g. demo label)")
    ap.add_argument("--serve", nargs="?", const=8765, type=int, metavar="PORT",
                    help="serve the dashboard over HTTP and exit pipeline")
    args = ap.parse_args()

    if args.serve:
        handler = functools.partial(http.server.SimpleHTTPRequestHandler,
                                    directory=str(WEB))
        print(f"Dashboard → http://127.0.0.1:{args.serve}/  (Ctrl+C to stop)")
        http.server.ThreadingHTTPServer(
            ("127.0.0.1", args.serve), handler).serve_forever()
        return 0

    export = pipeline.run(DB, WEB, do_collect=not args.no_collect)
    stats = export["stats"]
    print(f"✓ export written: {stats['clusters']} clusters "
          f"({stats['cross_source_clusters']} cross-source), "
          f"{stats['items_24h']} items in last 24h")
    if export.get("collect_report"):
        for name, r in export["collect_report"]["sources"].items():
            mark = f"ERROR {r['error']}" if r["error"] else \
                f"fetched {r['fetched']}, new {r['inserted']}"
            print(f"  - {name}: {mark}")

    if args.notify:
        result = notify.send_digest(WEB, args.notify, header_note=args.note)
        print(f"Telegram send rc={result['returncode']}: {result['stdout']}")
        if result["returncode"] != 0:
            print(result["stderr"], file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
