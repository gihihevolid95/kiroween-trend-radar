# Tasks — Personal Global Trend Radar (MVP)

Status as of 2026-12-02. Checked = implemented AND verified by a real run.

## 1. Ingestion layer
- [x] Feed config: 9 public RSS/Atom sources (BBC World, BBC中文, NYT, NPR,
      The Guardian, Al Jazeera, Google News, Lianhe Zaobao, Hacker News)
- [x] RSS 2.0 + Atom parser (stdlib xml.etree), HTML-stripped descriptions
- [x] TrendItem normalisation (title/source/url/published_at/description)
- [x] SQLite storage, UNIQUE(url) dedup, per-run source report
- [x] Skip-and-log failure policy per feed
- [x] Verified: real run fetched 326 items, 0 feed errors (2026-12-02)

## 2. Processing layer
- [x] Title tokenisation (Latin words + digits + CJK bigrams)
- [x] Greedy similarity clustering (Jaccard >= 0.34)
- [x] Heat score per published formula (coverage / size / recency)
- [x] Cross-source flagging (source_count >= 2)
- [x] Verified: 289 clusters, 4 cross-source; Buffett story correctly merged
      across NYT + Al Jazeera + NPR

## 3. Summarisation
- [x] Summariser interface with mode label (llm / extractive)
- [x] Extractive fallback (richest description, Chinese item preferred)
- [x] Optional LLM backend via env vars only (no hard-coded keys)
- [x] Verified end-to-end with zero secrets (extractive mode)

## 4. Dashboard
- [x] Static dark terminal-style UI, Simplified Chinese, desktop-first
- [x] Views: heat ranking / cross-source spread / trend+sources (hash routes)
- [x] Renders generated data.js only — no mock data anywhere
- [x] Sources + generation time shown; heat formula + disclaimers in footer
- [x] data.js payload verified loadable; app.js syntax-checked
- [ ] Screenshots in demo/ (pending a headless-browser download approval)

## 5. Delivery layer (Telegram)
- [x] Digest composer (top 8 clusters from latest export)
- [x] Send via existing telegram.py helper; fails loudly if export missing
- [x] Verified: real test message delivered to the owner's private chat
      (ok:true, labelled "Kiroween demo test"), 2026-12-02
- [ ] Private-chat topic query (roadmap — cut from MVP, see README)

## 6. Submission package
- [x] README (EN + Chinese intro), MIT LICENSE, .kiro specs in repo root
- [x] SUBMISSION.md with all Devpost form copy pre-written
- [ ] Public GitHub repo + demo video (handled outside this codebase)
