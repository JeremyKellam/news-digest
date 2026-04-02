import anthropic
import os
import json
from dotenv import load_dotenv
from sources import SECTORS, DOMAIN_SECTORS, CATEGORY_SOURCE_WEIGHTS

load_dotenv()

NOISE_PATTERNS = [
    "best products", "you can buy", "deals to shop", "gift guide", "review:",
    "ranked:", "vs.", "how to", "recipe", "travel products", "amazon deals",
    "coupon", "promo", "% off", "sale:", "quiz:", "horoscope", "crossword",
    "mother's day", "father's day", "gift ideas", "things to buy", "products to",
    "you need to know", "things you", "ways to", "tips for", "here's what",
    "we tested", "best options", "should you buy", "worth it?", "hands on",
    "what's next", "offseason options", "preview and predictions", "six offseason",
    "power rankings", "mock draft", "fantasy", "picks and predictions",
]


def is_noise(article):
    """Filter out listicles, product roundups, and non-news content."""
    title = article["title"].lower()
    return any(pattern in title for pattern in NOISE_PATTERNS)


def classify_clusters_with_llm(clusters):
    """Use Claude to classify each cluster into a sector."""
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    # Filter noise articles from each cluster first
    filtered_clusters = []
    for cluster in clusters:
        clean_articles = [a for a in cluster["articles"] if not is_noise(a)]
        if not clean_articles:
            continue
        cluster["articles"] = clean_articles
        cluster["size"] = len(clean_articles)
        cluster["sources"] = [a["source"] for a in clean_articles]
        filtered_clusters.append(cluster)

    # Build classifications in batches of 30
    classifications = {}
    batch_size = 30

    for batch_start in range(0, len(filtered_clusters), batch_size):
        batch = filtered_clusters[batch_start:batch_start + batch_size]
        cluster_summaries = []
        for i, cluster in enumerate(batch):
            global_i = batch_start + i
            titles = " | ".join(a["title"] for a in cluster["articles"][:3])
            cluster_summaries.append(f"{global_i}: {titles}")

        prompt = f"""Classify each news story into exactly one of these sectors: {", ".join(SECTORS)}, or "skip".

Sector definitions:
- politics: government, elections, legislation, diplomacy, military, geopolitics, political figures
- finance: markets, stocks, interest rates, inflation, banking, economic indicators, personal finance
- business: companies, corporate strategy, industries, trade, labor, startups, mergers
- sports: athletic competitions, teams, players, leagues, sports organizations
- technology: tech products, software, AI, science, engineering, research
- world: international events and news that don't fit a more specific sector; NOT entertainment, crime, or human interest stories
- health: medicine, public health, drugs, medical research, fitness, nutrition

Edge cases:
- Celebrity, entertainment, human interest stories, local crime, and accidents involving non-public figures should be classified as "skip"
- "world" is for international or national news with genuine significance, not for dumping stories that don't fit elsewhere
- University/education news → politics or world, not business
- Live blogs → classify by the underlying topic
- Defense industry → business if about companies, politics if about policy

Stories (index: headlines):
{chr(10).join(cluster_summaries)}

Respond with a JSON object mapping each index to its sector. Example: {{"0": "politics", "1": "sports"}}
Only output the JSON, nothing else."""

        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        raw = response.content[0].text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        batch_classifications = json.loads(raw)
        classifications.update(batch_classifications)

    # Group clusters by sector, dropping anything classified as "skip"
    sectored = {sector: [] for sector in SECTORS}
    for i, cluster in enumerate(filtered_clusters):
        sector = classifications.get(str(i), "world")
        if sector not in sectored:
            continue
        cluster["sector"] = sector
        sectored[sector].append(cluster)

    # Sort each sector: domain sectors by category-weighted reliability, hard news by ideological spread
    for sector in sectored:
        if sector in DOMAIN_SECTORS:
            weights = CATEGORY_SOURCE_WEIGHTS.get(sector, {})
            def domain_score(cluster, w=weights):
                scores = [a["reliability"] * w.get(a["source"], 0.3) for a in cluster["articles"]]
                return sum(scores) / len(scores) if scores else 0
            sectored[sector].sort(key=domain_score, reverse=True)
        else:
            sectored[sector].sort(key=lambda c: (c["ideological_spread"], c["size"]), reverse=True)

    return sectored


if __name__ == "__main__":
    from ingest import fetch_articles
    from cluster import cluster_articles

    articles = fetch_articles()
    clusters = cluster_articles(articles)
    sectored = classify_clusters_with_llm(clusters)

    for sector, sector_clusters in sectored.items():
        print(f"\n{sector.upper()} ({len(sector_clusters)} stories)")
        for c in sector_clusters[:3]:
            if sector in DOMAIN_SECTORS:
                print(f"  [{c['size']} sources] {c['articles'][0]['title'][:80]}")
            else:
                print(f"  [{c['ideological_spread']}/3] {c['articles'][0]['title'][:80]}")
