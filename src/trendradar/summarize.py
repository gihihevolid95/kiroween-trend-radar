"""Summariser interface with two backends (requirements, User Story 3):

1. LLM backend — used only when the operator configures an OpenAI-compatible
   endpoint via environment variables. No key is ever hard-coded, and no
   credential from any other system is read.
2. Extractive backend — default, zero secrets: first sentences of the
   richest item description in the cluster.

Any LLM failure falls back to extractive, so the pipeline always completes.
"""

from __future__ import annotations

import json
import os
import re
import urllib.request

SENT_SPLIT = re.compile(r"(?<=[。！？.!?])\s*")


def extractive_summary(cluster: dict, limit: int = 140) -> str:
    candidates = [it for it in cluster["items"] if it.get("description")]
    if not candidates:
        return ""
    # Prefer a Chinese-language item so the summary reads natively.
    zh = [c for c in candidates if c.get("source_lang") == "zh"]
    pool = zh if zh else candidates
    best = max(pool, key=lambda c: len(c["description"]))
    sentences = [s.strip() for s in SENT_SPLIT.split(best["description"])
                 if s.strip()]
    summary = "".join(sentences[:2]) if sentences else best["description"]
    return summary[:limit]


def llm_summary(cluster: dict) -> str | None:
    api_key = os.environ.get("TREND_RADAR_LLM_API_KEY")
    if not api_key:
        return None
    base = os.environ.get("TREND_RADAR_LLM_BASE_URL",
                          "https://api.openai.com/v1").rstrip("/")
    model = os.environ.get("TREND_RADAR_LLM_MODEL", "gpt-4o-mini")
    headlines = "\n".join(f"- {it['title']} ({it['source']})"
                          for it in cluster["items"][:6])
    payload = {
        "model": model,
        "messages": [
            {"role": "system",
             "content": "你是新闻编辑。用一句不超过60字的简体中文概括这组报道的核心事实，不加评论。"},
            {"role": "user", "content": headlines},
        ],
        "temperature": 0.3,
    }
    req = urllib.request.Request(
        f"{base}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {api_key}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip()
        return text[:140] if text else None
    except Exception:  # noqa: BLE001 — fallback by design
        return None


def summarize(cluster: dict) -> tuple[str, str]:
    """Returns (summary, mode) where mode is 'llm' or 'extractive'."""
    text = llm_summary(cluster)
    if text:
        return text, "llm"
    return extractive_summary(cluster), "extractive"
