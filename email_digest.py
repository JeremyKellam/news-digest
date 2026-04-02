import resend
import os
from dotenv import load_dotenv
from datetime import date

load_dotenv()

resend.api_key = os.getenv("RESEND_API_KEY")

SECTOR_LABELS = {
    "politics": "Politics",
    "finance": "Finance",
    "business": "Business",
    "sports": "Sports",
    "technology": "Technology",
    "world": "World",
    "health": "Health",
}


def build_html(digest, selected_sectors=None):
    sectors_to_include = selected_sectors or list(SECTOR_LABELS.keys())
    today = date.today().strftime("%B %d, %Y")

    html = f"""
    <html>
    <body style="font-family:Georgia,serif;max-width:680px;margin:auto;padding:24px;color:#222;">
    <h1 style="font-size:1.4em;border-bottom:2px solid #222;padding-bottom:8px;">
        Daily Digest &mdash; {today}
    </h1>
    """

    for sector in sectors_to_include:
        bullets = digest.get(sector)
        if not bullets:
            continue

        label = SECTOR_LABELS.get(sector, sector.title())
        html += f"""
        <h2 style="font-size:1.1em;margin-top:32px;text-transform:uppercase;
                   letter-spacing:0.08em;color:#555;">{label}</h2>
        <ul style="padding-left:20px;margin:8px 0 0 0;">
        """
        for bullet in bullets:
            html += f"<li style='margin-bottom:8px;line-height:1.5;'>{bullet}</li>"
        html += "</ul>"

    html += """
    <p style="font-size:0.8em;color:#aaa;margin-top:40px;">
        Facts corroborated across ideologically diverse sources only.
    </p>
    </body>
    </html>
    """
    return html


def send_digest(digest, to_email, selected_sectors=None):
    html = build_html(digest, selected_sectors)
    today = date.today().strftime("%B %d, %Y")

    response = resend.Emails.send({
        "from": "Daily Digest <onboarding@resend.dev>",
        "to": to_email,
        "subject": f"Daily Digest — {today}",
        "html": html,
    })

    return response


if __name__ == "__main__":
    from ingest import fetch_articles
    from cluster import cluster_articles
    from classify import classify_clusters_with_llm
    from summarize import generate_digest

    articles = fetch_articles()
    clusters = cluster_articles(articles)
    sectored = classify_clusters_with_llm(clusters)
    digest = generate_digest(sectored)

    to = os.getenv("DIGEST_TO_EMAIL") or input("Send to email: ").strip()
    response = send_digest(digest, to)
    print(f"Sent: {response}")
