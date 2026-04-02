import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

TOP_STORIES_PER_SECTOR = 6  # Clusters to feed in; Claude picks the 3-4 most significant


def summarize_sector(client, sector, clusters):
    """Summarize an entire sector as 3-4 bullet points."""
    top_clusters = clusters[:TOP_STORIES_PER_SECTOR]

    # Flatten all articles from top clusters into a single block
    article_blocks = []
    for cluster in top_clusters:
        for a in cluster["articles"]:
            article_blocks.append(f"- [{a['source']}] {a['title']}: {a['summary'][:300]}")

    articles_text = "\n".join(article_blocks)

    prompt = f"""You are summarizing yesterday's most significant {sector} news.

Here are the top stories from multiple sources:
{articles_text}

Instructions:
- Write exactly 3-4 bullet points covering the most significant things that happened.
- Each bullet must be one sentence, maximum. No filler, no opinion, no predictions.
- Only include facts corroborated by multiple sources where possible.
- Do not include headlines, source names, or any labels — just the bullet points.
- Format: one bullet per line, starting with "•"
"""

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=256,
        messages=[{"role": "user", "content": prompt}]
    )

    text = response.content[0].text.strip()
    bullets = [line.strip().lstrip("•").strip() for line in text.splitlines() if line.strip().startswith("•")]
    return bullets


def generate_digest(sectored_clusters):
    """Generate the full daily digest across all sectors."""
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    digest = {}

    for sector, clusters in sectored_clusters.items():
        if not clusters:
            continue
        print(f"Summarizing {sector.upper()} ({len(clusters)} clusters)...")
        digest[sector] = summarize_sector(client, sector, clusters)

    return digest


if __name__ == "__main__":
    from ingest import fetch_articles
    from cluster import cluster_articles
    from classify import classify_clusters_with_llm

    articles = fetch_articles()
    clusters = cluster_articles(articles)
    sectored = classify_clusters_with_llm(clusters)
    digest = generate_digest(sectored)

    for sector, bullets in digest.items():
        print(f"\n{sector.upper()}")
        for b in bullets:
            print(f"  • {b}")
