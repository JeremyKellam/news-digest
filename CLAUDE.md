# News Digest

Multi-source daily news digest that extracts factual consensus across ideologically diverse outlets.

**GitHub:** https://github.com/JeremyKellam/news-digest

## Stack
Python, Anthropic SDK, feedparser, scikit-learn, python-dotenv, resend

## Pipeline
1. `ingest.py` — fetches RSS feeds + YouTube channel feeds; filters by date and minimum content length (drops bare URLs / empty summaries, len < 50)
2. `cluster.py` — TF-IDF cosine similarity clustering (threshold 0.3), deduped per source, scores ideological spread 1-3
3. `classify.py` — Claude API batch classification into sectors; uses `"skip"` to drop human interest/entertainment/crime
4. `summarize.py` — one Claude call per sector; returns 3-4 bullet points (one sentence each) of most significant corroborated facts
5. `email_digest.py` — formats as HTML email (bullet list per sector) and sends via Resend API

## Sources (24 total)
- General news (12): CNN, NYT, Guardian, NPR, AP, Reuters, BBC, Axios, Fox News, WSJ, NY Post, Washington Examiner
- Sports (3): ESPN, CBS Sports, Bleacher Report
- YouTube Tech (5): MKBHD, Linus Tech Tips, Fireship, Veritasium, Two Minute Papers
- YouTube Health (4): MedCram, Huberman Lab, Doctor Mike, Peter Attia

## Sector Ranking
- Hard news (politics, world, finance, business): ranked by ideological spread then size
- Domain sectors (sports, tech, health): ranked by category-weighted reliability score (`CATEGORY_SOURCE_WEIGHTS` in sources.py)

## Email Delivery
- Resend API (free tier, `onboarding@resend.dev`)
- Recipient: `DIGEST_TO_EMAIL` env var
- Free tier can only send to the account owner's email until a custom domain is added

## Scheduling
GitHub Actions (`.github/workflows/daily.yml`) runs at 8am EST daily. Secrets: `ANTHROPIC_API_KEY`, `RESEND_API_KEY`, `DIGEST_TO_EMAIL`.

## Current Status
Fully working and scheduled.

## Next Steps (deferred until custom domain acquired)
1. Build subscriber system (email + category preferences) — Supabase
2. Add custom sending domain to Resend to allow arbitrary subscribers
