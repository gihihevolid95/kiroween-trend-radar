# Design — Personal Global Trend Radar

## Architecture

```
            ┌─────────────┐   RSS/Atom    ┌──────────────┐
            │ 9 public    │ ────────────▶ │  collector   │
            │ news feeds  │               │ (stdlib only)│
            └─────────────┘               └──────┬───────┘
                                                 │ TrendItem rows
                                          ┌──────▼───────┐
                                          │ SQLite       │
                                          │ data/trends.db│
                                          └──────┬───────┘
                                                 │ load recent items
                                          ┌──────▼───────┐
                                          │ processor    │
                                          │ dedup→cluster│
                                          │ →heat ranking│
                                          └──────┬───────┘
                                                 │ top clusters
                                          ┌──────▼───────┐
                                          │ summariser   │
                                          │ LLM (opt-in) │
                                          │ or extractive│
                                          └──────┬───────┘
                                    ┌────────────┴────────────┐
                                    ▼                         ▼
                          web/data.js + data.json      notify.py ──▶ Telegram bot
                          (static dashboard)           (daily digest push)
```

Everything is Python 3 standard library only (urllib, xml.etree, sqlite3,
difflib-free custom similarity) — zero third-party dependencies, so the whole
pipeline runs anywhere Python 3.10+ exists.

## Data model

`TrendItem` (one row per fetched article):

| field         | type | notes                                   |
|---------------|------|-----------------------------------------|
| id            | int  | SQLite autoincrement                    |
| title         | text | as published by the source              |
| source        | text | feed display name, e.g. `BBC World`     |
| source_lang   | text | `en` / `zh`                             |
| url           | text | UNIQUE — dedup key                      |
| published_at  | text | ISO 8601 UTC                            |
| description   | text | HTML-stripped, ≤ 600 chars              |
| fetched_at    | text | ISO 8601 UTC                            |

`Cluster` (computed in memory each run, exported to JSON):

| field         | notes                                                    |
|---------------|----------------------------------------------------------|
| title         | title of the newest item in the cluster                  |
| items[]       | member items (title, source, url, published_at)          |
| sources[]     | distinct source names                                    |
| source_count  | len(sources)                                             |
| item_count    | len(items)                                               |
| heat          | composite index, see below                               |
| summary       | LLM or extractive text                                   |
| summary_mode  | `"llm"` or `"extractive"`                                |

## Heat score (transparent, editorial — NOT engagement)

RSS feeds expose no views/likes, so heat is a documented composite:

```
heat = 100 × ( 0.50 × min(distinct_sources, 5) / 5
             + 0.20 × min(item_count, 6) / 6
             + 0.30 × exp(−age_hours / 18) )        # age of newest item
```

Rationale: a story carried by many independent outlets (coverage) matters
most; recency decays with an 18 h half-life-ish curve; cluster size is a weak
tie-breaker. The formula is printed in the dashboard footer so readers can
judge it.

## Similarity / clustering

- Normalise title: lowercase, strip punctuation/HTML, collapse whitespace.
- Tokens: Latin words (len ≥ 3), digit groups, and CJK character bigrams
  (so Chinese titles compare sensibly without a segmenter).
- Similarity = Jaccard(token sets). Greedy single-pass clustering, newest
  first: an item joins the first cluster whose representative similarity
  ≥ 0.34, otherwise it starts a new cluster.
- Known limitation: the same story in English and Chinese rarely clusters
  together (few shared tokens besides digits/names). Accepted for MVP;
  noted in README roadmap (multilingual embeddings would fix it).

## Summarisation

`summarize(cluster)` interface with two backends:

1. **LLM backend** (opt-in): if `TREND_RADAR_LLM_API_KEY` is set, POST to an
   OpenAI-compatible chat endpoint (`TREND_RADAR_LLM_BASE_URL`,
   `TREND_RADAR_LLM_MODEL`) asking for a ≤60-char Simplified-Chinese summary.
   Any failure silently falls back to extractive.
2. **Extractive backend** (default, zero secrets): pick the item with the
   richest description (prefer a Chinese-language item), take its first two
   sentences, cap at 140 chars.

## Storage

SQLite file `data/trends.db`, table `items` (schema above) + `runs`
(run timestamp, per-source fetched/error counts). The dashboard consumes a
generated export (`web/data.js` + `web/data.json`), so the web layer never
touches the DB directly and works from `file://` as well as over HTTP.

## Dashboard

Static HTML/CSS/JS, dark terminal aesthetic, Simplified-Chinese UI,
desktop-first. Hash-routed views: `#/rank` heat ranking, `#/spread`
cross-source clusters, `#/trend` hourly volume + per-source latest.
Header always shows data sources and generation time; footer carries the
Google Trends independence note and the finance disclaimer.

## Notify

`notify.py` reads the latest export, formats the top 8 clusters as a plain
text digest and shells out to the existing Telegram helper
(`~/workspace/custom-connectors/custom.telegram/bin/telegram.py send-message
<chat_id> <text>`). The bot token stays inside that connector — this project
never sees it.
