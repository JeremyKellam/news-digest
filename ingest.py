import feedparser
import requests
from datetime import datetime, timedelta, timezone
from sources import SOURCES
import time

def fetch_articles(hours_back=24):
    """Fetch articles from all RSS sources published in the last N hours."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours_back)
    articles = []

    for source in SOURCES:
        print(f"Fetching {source['name']}...")
        try:
            feed = feedparser.parse(source["url"])
            for entry in feed.entries:
                # Parse publish date
                published = None
                if hasattr(entry, "published_parsed") and entry.published_parsed:
                    published = datetime(*entry.published_parsed[:6])
                elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                    published = datetime(*entry.updated_parsed[:6])

                if not published:
                    continue  # Skip articles with no parseable date
                if published.replace(tzinfo=timezone.utc) < cutoff:
                    continue  # Skip old articles

                summary = entry.get("summary", "")
                if not summary or summary.startswith("http") or len(summary) < 50:
                    continue  # Skip articles with no usable content

                articles.append({
                    "source": source["name"],
                    "bias": source["bias"],
                    "reliability": source["reliability"],
                    "title": entry.get("title", ""),
                    "summary": summary,
                    "url": entry.get("link", ""),
                    "published": published.isoformat() if published else None,
                })

        except Exception as e:
            print(f"  Error fetching {source['name']}: {e}")

        time.sleep(0.5)  # Be polite to servers

    print(f"\nFetched {len(articles)} articles from {len(SOURCES)} sources.")
    return articles


if __name__ == "__main__":
    articles = fetch_articles()
    for a in articles[:5]:
        print(f"[{a['source']}] {a['title']}")
