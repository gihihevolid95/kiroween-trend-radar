# Personal Global Trend Radar

**A Frankenstein of public news feeds, a text-processing pipeline, a static
dashboard and a Telegram bot — stitched into one working trend radar for a
solo content creator.**

It ingests 9 public RSS/Atom sources (BBC World, BBC中文, The New York Times,
NPR, The Guardian, Al Jazeera, Google News, Lianhe Zaobao 联合早报, Hacker
News), deduplicates and clusters reports of the same story, ranks them with a
transparent composite heat index, summarises them in Chinese, renders a dark
terminal-style dashboard, and pushes a daily digest to Telegram.

> 中文简介：个人全球热点雷达。聚合 9 个公开新闻 RSS 源，去重聚类后按公开公式
> 计算热度，生成中文摘要，输出深色终端风看板，并通过 Telegram 机器人推送
> 每日热点摘要。全部真实采集，无模拟数据，无第三方依赖。

## Why "Frankenstein"

Four unrelated parts, one creature:

| Part | What it is | Origin |
|------|-----------|--------|
| Ingestion | RSS/Atom collector → SQLite | new, stdlib-only |
| Brain | dedup + clustering + heat ranking + summariser | new |
| Face | static dashboard (dark terminal UI, zh-CN) | evolved from an earlier static "GLOBAL TREND RADAR" board that only had mock data — now fed 100% real data |
| Voice | Telegram daily digest | reuses an existing self-hosted Telegram bot connector |

## Honesty rules (baked into the code and UI)

- **Real data only.** The dashboard renders the pipeline's generated export;
  there is no mock dataset in the repo. If a feed dies, the board shows less.
- **Heat is an editorial composite index**, not views/likes (RSS carries no
  engagement metrics). Formula: `100 × (0.50·coverage + 0.20·size +
  0.30·recency-decay)`, also printed in the dashboard footer.
- **Google Trends**, when integrated later, stays an independent
  search-trend source and is never averaged with social engagement.
- **Finance heat ≠ investment advice** — the disclaimer ships in the UI and
  in every Telegram digest.
- **Summaries are labelled** by mode: `llm` or `extractive`.

## Quick start

Requires Python 3.10+. **Zero third-party dependencies.**

```bash
# 1) collect + process + export dashboard data
python3 run.py

# 2) open the dashboard (works from file:// too)
open web/index.html            # or: python3 run.py --serve 8765

# 3) push the daily digest to a Telegram chat (needs a bot helper
#    compatible with `telegram.py send-message <chat_id> <text>`)
python3 run.py --notify <CHAT_ID>

# re-process without re-fetching
python3 run.py --no-collect
```

Optional LLM summaries (OpenAI-compatible endpoint). Without these variables
the pipeline uses the extractive fallback and still runs end-to-end:

```bash
export TREND_RADAR_LLM_API_KEY=...        # your own key, never committed
export TREND_RADAR_LLM_BASE_URL=https://api.openai.com/v1
export TREND_RADAR_LLM_MODEL=gpt-4o-mini
```

## How it was built with Kiro (spec-driven)

This project was developed spec-first with Kiro's spec-driven workflow —
see `.kiro/` in this repo (kept at the root, never git-ignored):

- `.kiro/specs/trend-radar/requirements.md` — 5 user stories in EARS style
  with acceptance criteria (ingest, cluster/rank, summarise, dashboard,
  Telegram push).
- `.kiro/specs/trend-radar/design.md` — data flow, TrendItem/Cluster model,
  the published heat formula, similarity design, storage choice (SQLite).
- `.kiro/specs/trend-radar/tasks.md` — the four build segments, each ending
  in a runnable state; checkboxes reflect what was actually verified.
- `.kiro/steering/product.md` — the honesty rules above as steering context.

Workflow: requirements → design → tasks, then implementation segment by
segment, verifying each with a real run (real fetch, real digest send)
before moving on.

## Architecture

```
RSS feeds ──▶ collector ──▶ SQLite (data/trends.db)
                               │
                          processor (dedup → cluster → heat)
                               │
                          summariser (LLM opt-in / extractive)
                               ├─▶ web/data.js + data.json ──▶ dashboard
                               └─▶ notify.py ──▶ Telegram digest
```

Layout: `run.py` (CLI) · `src/trendradar/` (`feeds.py`, `collector.py`,
`processor.py`, `summarize.py`, `pipeline.py`, `notify.py`) · `web/`
(static dashboard) · `demo/` (screenshots for the demo video).

## Known limitations & roadmap

- Cross-language clustering is weak: the same story in English and Chinese
  rarely merges (few shared title tokens). Multilingual embeddings are the
  planned fix.
- Telegram private-chat topic queries ("ask the bot about topic X") are
  designed but cut from the MVP; the digest push ships first.
- Google Trends as an independent search-trend panel is planned, kept
  separate from news heat by design.
- Hourly scheduled runs via cron; the collector is idempotent (URL dedup).

## License

MIT © 2026 Xuesong Zhou
