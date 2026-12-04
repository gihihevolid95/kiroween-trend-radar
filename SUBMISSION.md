# Devpost Submission Copy — Kiroween 2026

All form text pre-written. Placeholders in [brackets] to be filled at
submission time. Category: **Frankenstein**.

## Project name

Personal Global Trend Radar

## Tagline (one-liner)

Nine public news feeds, one brain: a self-hosted radar that clusters the
world's headlines, ranks them with an honest heat index, and pushes a
Chinese-language digest to Telegram.

## Inspiration

As a solo short-video creator I was drowning in tabs every morning — BBC,
Zaobao, Twitter lists, trending pages — trying to spot which global stories
were actually worth a video. I had already built a pretty static "GLOBAL
TREND RADAR" dashboard, but it ran on mock data. For Kiroween I gave the
board a working body: real ingestion, a real processing brain, and a voice
on Telegram.

## What it does

- Ingests 9 public RSS/Atom sources (BBC World, BBC中文, NYT, NPR, The
  Guardian, Al Jazeera, Google News, Lianhe Zaobao, Hacker News) into SQLite
  as normalised TrendItems — zero third-party Python dependencies.
- Deduplicates and clusters reports of the same story using title-token
  similarity (Latin words + digits + CJK bigrams), and ranks clusters with a
  published, transparent heat formula (cross-source coverage, cluster size,
  recency decay). RSS has no view counts, so the index never pretends to be
  engagement.
- Summarises top stories in Chinese: an LLM backend when the operator
  provides a key, and an extractive fallback so the pipeline runs end-to-end
  with zero secrets. Every summary is labelled by mode.
- Renders a dark, terminal-style dashboard (Simplified Chinese, three views:
  heat ranking, cross-source spread, hourly trend + per-source latest) from
  the generated export — real data only, sources and update time always
  visible.
- Pushes a daily top-8 digest to Telegram through an existing bot connector.

## How I built it

Spec-driven with Kiro: requirements (5 EARS user stories) → design (data
flow, TrendItem/Cluster model, heat formula) → tasks (four independently
runnable segments), all kept in `.kiro/` at the repo root. Each segment was
verified with a real run before moving on: a live fetch (326 items, 9/9
sources), a live clustering check (the Buffett story correctly merged
across NYT/Al Jazeera/NPR), and a live Telegram digest delivery.

## Challenges

- No `feedparser`, no problem: RSS 2.0 + Atom parsing with stdlib
  `xml.etree`, plus tolerant date normalisation across feeds.
- Chinese titles without a segmenter: CJK character bigrams make Jaccard
  similarity work reasonably across Chinese headlines.
- Honesty as a feature: designing a heat metric that admits what it is
  (editorial composite) instead of fabricating engagement numbers.
- Cross-language clustering (EN story vs ZH story) remains weak — documented
  as the top roadmap item (multilingual embeddings).

## Accomplishments

- End-to-end pipeline runs with `python3 run.py` — no dependencies, no keys.
- The previously mock-data dashboard now renders 100% real collected data.
- A real Telegram digest was delivered from real pipeline output.

## What's next

- Multilingual embedding-based clustering.
- Google Trends as an independent search-trend panel (never mixed with
  engagement metrics, by design).
- Telegram private-chat topic queries; short-video topic suggestions per
  cluster.

## Built with

Python 3 (standard library only), SQLite, RSS/Atom, HTML/CSS/JS, Telegram
Bot API, Kiro (spec-driven development).

## Links (fill in at submission)

- GitHub repo (public, MIT, `/.kiro` at root): https://github.com/gihihevolid95/kiroween-trend-radar
- Try it / app link: https://github.com/gihihevolid95/kiroween-trend-radar — clone & `python3 run.py`, then open
  `web/index.html`; screenshots in `demo/`]
- Demo video (< 3 min, public on YouTube): [TODO: video URL]

## Submission checklist reminders

- [ ] Repo public, LICENSE (MIT) present, `/.kiro` at root and NOT in
      .gitignore (verified: .gitignore only excludes data/web outputs)
- [ ] Project started after 2026-10-30 — the working service is new;
      the earlier static board is disclosed in README as design heritage
- [ ] Demo video < 3 min, public, shows the app running, no unlicensed
      music/trademarks
- [ ] All teammates accepted the Devpost invitation (solo: n/a)
