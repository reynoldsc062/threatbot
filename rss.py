import feedparser
from datetime import datetime, timezone, timedelta

FEEDS = {
    "Bleeping Computer": "https://www.bleepingcomputer.com/feed/",
    "Krebs on Security": "https://krebsonsecurity.com/feed/",
    "SANS ISC": "https://isc.sans.edu/rssfeed_full.xml",
    "MS Security Blog": "https://www.microsoft.com/en-us/security/blog/feed/",
    "The Hacker News": "https://feeds.feedburner.com/TheHackersNews",
}

def fetch_rss_entries(days=1):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    results = []

    for source, url in FEEDS.items():
        feed = feedparser.parse(url)
        for entry in feed.entries:
            try:
                published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            except Exception:
                continue
            if published >= cutoff:
                results.append({
                    "source": source,
                    "title": entry.title,
                    "link": entry.link,
                    "published": published.strftime("%Y-%m-%d %H:%M UTC")
                })

    results.sort(key=lambda x: x["published"], reverse=True)
    return results

entries = fetch_rss_entries(days=1)

print(f"Articles in the last 24 hours: {len(entries)}\n")
for e in entries:
    print(f"[{e['source']}] {e['published']}")
    print(f"  {e['title']}")
    print(f"  {e['link']}\n")