"""Feed configuration: public RSS/Atom sources only (no login, no scraping).

All URLs below were verified reachable on 2026-12-02. A source that fails at
runtime is skipped and logged by the collector; the rest of the pipeline
continues (requirements, User Story 1.2).
"""

FEEDS = [
    {"name": "BBC World",        "lang": "en", "url": "https://feeds.bbci.co.uk/news/world/rss.xml"},
    {"name": "BBC中文",           "lang": "zh", "url": "https://feeds.bbci.co.uk/zhongwen/simp/rss.xml"},
    {"name": "纽约时报",          "lang": "en", "url": "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml"},
    {"name": "NPR",              "lang": "en", "url": "https://feeds.npr.org/1001/rss.xml"},
    {"name": "卫报",              "lang": "en", "url": "https://www.theguardian.com/world/rss"},
    {"name": "半岛电视台",        "lang": "en", "url": "https://www.aljazeera.com/xml/rss/all.xml"},
    {"name": "Google新闻",        "lang": "zh", "url": "https://news.google.com/rss?hl=zh-CN&gl=CN&ceid=CN:zh-Hans"},
    {"name": "联合早报",          "lang": "zh", "url": "https://www.zaobao.com.sg/rss/realtime.xml"},
    {"name": "Hacker News",      "lang": "en", "url": "https://news.ycombinator.com/rss"},
]
