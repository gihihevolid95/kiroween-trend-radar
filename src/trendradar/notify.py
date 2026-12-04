"""Notify: compose the daily digest from the latest export and push it via
the existing Telegram bot helper. The bot token lives inside that connector;
this module never handles it.

Fails loudly if the export is missing (requirements 5.3) - no fake digests.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

TELEGRAM_CLI = Path.home() / "workspace/custom-connectors/custom.telegram/bin/telegram.py"
TOP_N = 8


def compose_digest(export, header_note=""):
    lines = ["全球热点雷达 · 每日摘要"]
    if header_note:
        lines.append(header_note)
    stats = export["stats"]
    lines.append(
        "数据更新：" + export["generated_at_label"]
        + "｜共 " + str(stats["clusters"]) + " 个热点簇，其中 "
        + str(stats["cross_source_clusters"]) + " 个跨源传播"
    )
    lines.append("")
    for i, cl in enumerate(export["clusters"][:TOP_N], 1):
        lines.append(str(i) + ". 【热度 " + str(cl["heat"]) + "】" + cl["title"])
        lines.append("   " + str(cl["source_count"]) + " 个来源 · "
                     + "、".join(cl["sources"][:4]))
        if cl.get("summary"):
            lines.append("   " + cl["summary"])
        if cl["items"]:
            lines.append("   " + cl["items"][0]["url"])
        lines.append("")
    lines.append("热度为多源覆盖+时效的综合指数，非平台播放量；财经热度不等于投资建议。")
    return "\n".join(lines)


def send_digest(web_dir, chat_id, header_note=""):
    data_file = web_dir / "data.json"
    if not data_file.exists():
        raise FileNotFoundError(
            str(data_file) + " 不存在——请先运行 pipeline 生成数据，拒绝发送空摘要。")
    export = json.loads(data_file.read_text(encoding="utf-8"))
    text = compose_digest(export, header_note=header_note)
    proc = subprocess.run(
        [sys.executable, str(TELEGRAM_CLI), "send-message", chat_id, text],
        capture_output=True, text=True, timeout=60,
    )
    return {"returncode": proc.returncode, "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(), "text": text}
