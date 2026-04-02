from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

SIMILARITY_THRESHOLD = 0.3  # Tune this: higher = stricter matching


def cluster_articles(articles):
    """Group articles about the same story together."""
    if not articles:
        return []

    # Use title + summary as the text to compare
    texts = [f"{a['title']} {a['summary']}" for a in articles]

    # Convert text to TF-IDF vectors
    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    tfidf_matrix = vectorizer.fit_transform(texts)

    # Compute pairwise similarity
    similarity_matrix = cosine_similarity(tfidf_matrix)

    # Greedy clustering: assign each article to the first cluster it's similar to
    clusters = []
    assigned = [False] * len(articles)

    for i in range(len(articles)):
        if assigned[i]:
            continue

        cluster = [i]
        assigned[i] = True

        for j in range(i + 1, len(articles)):
            if not assigned[j] and similarity_matrix[i][j] >= SIMILARITY_THRESHOLD:
                cluster.append(j)
                assigned[j] = True

        clusters.append(cluster)

    # Convert index clusters to article clusters
    article_clusters = []
    for cluster in clusters:
        # Deduplicate: keep only one article per source
        seen_sources = set()
        deduped = []
        for i in cluster:
            source = articles[i]["source"]
            if source not in seen_sources:
                seen_sources.add(source)
                deduped.append(articles[i])
        cluster_articles = deduped

        # Calculate ideological spread (how many sides of the spectrum are represented)
        biases = [a["bias"] for a in cluster_articles]
        has_left = any(b <= -0.5 for b in biases)
        has_center = any(-0.5 < b < 0.5 for b in biases)
        has_right = any(b >= 0.5 for b in biases)
        ideological_spread = sum([has_left, has_center, has_right])

        article_clusters.append({
            "articles": cluster_articles,
            "size": len(cluster_articles),
            "sources": [a["source"] for a in cluster_articles],
            "ideological_spread": ideological_spread,  # 1-3, higher = more balanced coverage
        })

    # Sort by ideological spread first, then size
    article_clusters.sort(key=lambda c: (c["ideological_spread"], c["size"]), reverse=True)

    return article_clusters


if __name__ == "__main__":
    from ingest import fetch_articles

    articles = fetch_articles()
    clusters = cluster_articles(articles)

    print(f"\nFormed {len(clusters)} clusters from {len(articles)} articles.\n")
    print("Top 10 clusters by ideological spread and coverage:\n")
    for i, cluster in enumerate(clusters[:10]):
        print(f"Cluster {i+1} ({cluster['size']} articles, spread: {cluster['ideological_spread']}/3)")
        print(f"  Sources: {', '.join(cluster['sources'])}")
        print(f"  Lead: {cluster['articles'][0]['title']}")
        print()
