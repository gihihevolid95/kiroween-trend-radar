# Requirements — Personal Global Trend Radar

Category: **Frankenstein** (Kiroween 2026). The system stitches together public
RSS/news feeds, a text-processing pipeline (dedup, clustering, ranking,
summarisation), a static dashboard, and a Telegram bot into one working app.

All requirements are written in EARS style (Easy Approach to Requirements
Syntax): *When/While/If … the system shall …*

## User Story 1 — Scheduled ingestion of public feeds

As a solo media creator, I want the radar to pull public RSS/news feeds on a
schedule, so that I always have a fresh pool of candidate stories without
opening a dozen sites.

Acceptance criteria:

1. WHEN the collector runs, the system SHALL fetch every feed configured in
   `feeds.py` (9 public sources at MVP) and normalise each entry into a
   `TrendItem` (title, source, url, published_at, description).
2. WHEN a feed is unreachable or returns invalid XML, the system SHALL log the
   failure, skip that source, and continue with the remaining sources.
3. WHEN an item's URL already exists in storage, the system SHALL NOT insert a
   duplicate row (SQLite `UNIQUE` on url).
4. The system SHALL store items in a local SQLite database (`data/trends.db`)
   so the pipeline runs fully offline after the fetch step.

## User Story 2 — Dedup, clustering and heat ranking

As a creator scanning for topics, I want near-duplicate reports of the same
story merged into one cluster ranked by a transparent heat score, so that I
can see at a glance what the world is covering most.

Acceptance criteria:

1. WHEN processing runs, the system SHALL group items whose normalised titles
   are similar (token Jaccard over Latin words, digits and CJK bigrams above
   threshold) into a single cluster.
2. The system SHALL compute a heat score (0–100) per cluster from documented
   components only: distinct-source coverage, item count, and recency. The
   formula SHALL be published in `design.md` and in the dashboard footer.
3. The system SHALL NOT present RSS-derived heat as platform engagement
   (views/likes); RSS feeds carry no such metrics and the UI SHALL label heat
   as a composite editorial index.
4. WHEN a cluster is covered by ≥2 distinct sources, the system SHALL mark it
   as cross-source so the dashboard can show its spread.

## User Story 3 — Chinese summaries with a no-key fallback

As a Chinese-speaking creator, I want a short summary for each top story, so
that I can judge a topic in seconds.

Acceptance criteria:

1. WHEN an LLM endpoint is configured via environment variables
   (`TREND_RADAR_LLM_API_KEY` etc.), the system SHALL request a ≤60-character
   Simplified-Chinese summary per top cluster.
2. IF no LLM key is configured, THEN the system SHALL fall back to extractive
   summarisation (first sentences of the richest item description) and label
   the result `summary_mode = "extractive"` — the pipeline SHALL still run
   end-to-end with zero secrets.
3. The system SHALL NOT contain any hard-coded API key or personal credential.

## User Story 4 — Dashboard shows real data only

As the radar's user, I want a dark, terminal-style dashboard (Simplified
Chinese UI, desktop-first) that renders the pipeline's real output, so that I
can trust what I see.

Acceptance criteria:

1. WHEN the dashboard loads, it SHALL render the generated `data.js` produced
   by the latest pipeline run — never bundled mock data.
2. The dashboard SHALL display the data sources used and the generation time
   of the data on every view.
3. The dashboard SHALL provide at least three views: heat ranking, cross-source
   spread, and trend/sources (hourly volume + per-source latest items).
4. WHILE Google Trends is not integrated in this version, the UI SHALL state
   that search-trend data is shown as an independent source and is never mixed
   with social engagement metrics (standing editorial rule); the finance
   disclaimer "热度不等于投资建议" SHALL appear in the footer.

## User Story 5 — Telegram daily digest push

As a creator on the move, I want the top stories pushed to me on Telegram, so
that I can spot topics without opening the dashboard.

Acceptance criteria:

1. WHEN the notify step runs, the system SHALL compose a digest of the top 8
   clusters (rank, title, source count, summary, link) from the latest export.
2. The system SHALL send the digest through the existing Telegram bot helper
   (`telegram.py send-message`) and report the API result.
3. IF the export is missing or stale, THEN the notify step SHALL fail loudly
   instead of sending empty or fabricated content.
4. Private-chat topic queries are OUT of scope for the MVP and SHALL be listed
   as roadmap in the README, not faked.
