import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

TOP_STORIES_PER_SECTOR = 5  # How many stories to include per sector


def summarize_cluster(client, cluster):
    """Extract corroborated facts and generate a neutral summary for one story cluster."""
    articles = cluster["articles"]

    if len(articles) == 1:
        # Single source — summarize but flag it
        article = articles[0]
        prompt = f"""The following news article is from a single source ({article['source']}).
Summarize only the verifiable facts stated in the article. Remove all opinion, framing, and conjecture.
Keep it to 2-3 sentences. Note at the end: "(Single source: {article['source']})"

Title: {article['title']}
Content: {article['summary']}"""
    else:
        # Multiple sources — extract and cross-reference facts
        source_texts = []
        for a in articles:
            source_texts.append(f"SOURCE: {a['source']} (bias score: {a['bias']:+.1f})\nTitle: {a['title']}\nContent: {a['summary']}")

        sources_block = "\n\n".join(source_texts)
        source_names = ", ".join(a['source'] for a in articles)

        prompt = f"""You are extracting factual information from multiple news sources covering the same story.

Sources covering this story: {source_names}

{sources_block}

Instructions:
1. Extract every discrete factual claim (who, what, when, where, specific numbers/quotes).
2. Identify which facts appear in multiple sources — these are high-confidence facts.
3. Note any factual contradictions between sources.
4. Write a 2-4 sentence neutral summary using ONLY the high-confidence facts.
5. Do not include opinions, predictions, adjectives implying judgment, or facts from only one source.
6. End with a "Sources:" line listing which outlets covered this.

Format your response as:
SUMMARY: [neutral factual summary]
SOURCES: [comma-separated list of outlets]
DIVERGENCE: [any factual contradictions between sources, or "None"]"""

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}]
    )

    return response.content[0].text.strip()


def summarize_sector(client, sector, clusters):
    """Summarize the top stories in a sector."""
    top_clusters = clusters[:TOP_STORIES_PER_SECTOR]
    story_summaries = []

    for i, cluster in enumerate(top_clusters):
        print(f"    Summarizing story {i+1}/{len(top_clusters)}: {cluster['articles'][0]['title'][:60]}...")
        summary = summarize_cluster(client, cluster)
        story_summaries.append({
            "headline": cluster["articles"][0]["title"],
            "summary": summary,
            "ideological_spread": cluster["ideological_spread"],
            "source_count": cluster["size"],
        })

    return story_summaries


def generate_digest(sectored_clusters):
    """Generate the full daily digest across all sectors."""
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    digest = {}

    for sector, clusters in sectored_clusters.items():
        if not clusters:
            continue
        print(f"\nSummarizing {sector.upper()} ({len(clusters)} stories, taking top {TOP_STORIES_PER_SECTOR})...")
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

    for sector, stories in digest.items():
        print(f"\n{'='*60}")
        print(f"{sector.upper()}")
        print('='*60)
        for story in stories:
            print(f"\n[{story['source_count']} sources, {story['ideological_spread']}/3 spread]")
            print(f"Headline: {story['headline']}")
            print(story['summary'])
