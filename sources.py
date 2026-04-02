
# News sources with bias ratings from AllSides/Ad Fontes Media
# bias: -2 (far left) to +2 (far right), 0 = center
# reliability: 0-1 score
# bias is not meaningful for domain-specific sources (YouTube, sports) — set to 0.0

SOURCES = [
    # Left
    {"name": "CNN", "url": "http://rss.cnn.com/rss/cnn_topstories.rss", "bias": -1.5, "reliability": 0.7},
    {"name": "NYT", "url": "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml", "bias": -1.0, "reliability": 0.85},
    {"name": "Guardian", "url": "https://www.theguardian.com/world/rss", "bias": -1.0, "reliability": 0.8},
    {"name": "NPR", "url": "https://feeds.npr.org/1001/rss.xml", "bias": -0.5, "reliability": 0.9},

    # Center
    {"name": "AP", "url": "https://feeds.apnews.com/rss/apf-topnews", "bias": 0.0, "reliability": 0.95},
    {"name": "Reuters", "url": "https://feeds.reuters.com/reuters/topNews", "bias": 0.0, "reliability": 0.95},
    {"name": "BBC", "url": "http://feeds.bbci.co.uk/news/rss.xml", "bias": -0.25, "reliability": 0.9},
    {"name": "Axios", "url": "https://api.axios.com/feed/", "bias": 0.0, "reliability": 0.85},

    # Right
    {"name": "Fox News", "url": "https://moxie.foxnews.com/google-publisher/latest.xml", "bias": 1.5, "reliability": 0.65},
    {"name": "WSJ", "url": "https://feeds.a.dj.com/rss/RSSWorldNews.xml", "bias": 0.75, "reliability": 0.85},
    {"name": "NY Post", "url": "https://nypost.com/feed/", "bias": 1.5, "reliability": 0.65},
    {"name": "Washington Examiner", "url": "https://www.washingtonexaminer.com/feed", "bias": 1.75, "reliability": 0.65},

    # Sports
    {"name": "ESPN", "url": "https://www.espn.com/espn/rss/news", "bias": 0.0, "reliability": 0.9},
    {"name": "CBS Sports", "url": "https://www.cbssports.com/rss/headlines/", "bias": 0.0, "reliability": 0.85},
    {"name": "Bleacher Report", "url": "https://bleacherreport.com/articles/feed", "bias": 0.0, "reliability": 0.75},

    # YouTube - Tech (bias not applicable; verify channel IDs if feeds return nothing)
    {"name": "MKBHD", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCBJycsmduvYEL83R_U4JriQ", "bias": 0.0, "reliability": 0.8},
    {"name": "Linus Tech Tips", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCXuqSBlHAE6Xw-yeJA0Tunw", "bias": 0.0, "reliability": 0.75},
    {"name": "Fireship", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCsBjURrPoezykLs9EqgamOA", "bias": 0.0, "reliability": 0.8},
    {"name": "Veritasium", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCHnyfMqiRRG1u-2MsSQLbXA", "bias": 0.0, "reliability": 0.85},
    {"name": "Two Minute Papers", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCbfYPyITQ-7l4upoX8nvctg", "bias": 0.0, "reliability": 0.85},

    # YouTube - Health (verify channel IDs if feeds return nothing)
    {"name": "MedCram", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCG-iSMVtWbbwDDe-gPN07q", "bias": 0.0, "reliability": 0.9},
    {"name": "Huberman Lab", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UC2D2CMWXMOVWx7giW1n3LIg", "bias": 0.0, "reliability": 0.8},
    {"name": "Doctor Mike", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCLfUmeeHAzmBFBpBbpNJ6cg", "bias": 0.0, "reliability": 0.75},
    {"name": "Peter Attia", "url": "https://www.youtube.com/feeds/videos.xml?channel_id=UCFASnurZL_40tgfZFbxCOww", "bias": 0.0, "reliability": 0.85},
]

SECTORS = ["politics", "finance", "business", "sports", "technology", "world", "health"]

# Sectors where domain authority matters more than ideological spread.
# These are ranked by category-weighted reliability instead of ideological spread.
DOMAIN_SECTORS = {"sports", "technology", "health"}

# Per-category source weights. Unlisted sources get a default weight of 0.3.
# Multiply by source reliability to get the final score for ranking.
CATEGORY_SOURCE_WEIGHTS = {
    "sports": {
        "ESPN": 1.0,
        "CBS Sports": 0.9,
        "Bleacher Report": 0.75,
        "AP": 0.5,
        "Reuters": 0.5,
        "NYT": 0.4,
        "BBC": 0.3,
        "CNN": 0.2,
        "Fox News": 0.2,
        "NY Post": 0.3,
        "WSJ": 0.2,
        "Guardian": 0.2,
        "NPR": 0.2,
        "Axios": 0.2,
        "Washington Examiner": 0.1,
    },
    "technology": {
        "MKBHD": 1.0,
        "Linus Tech Tips": 0.9,
        "Fireship": 0.95,
        "Veritasium": 0.85,
        "Two Minute Papers": 0.9,
        "Reuters": 0.6,
        "AP": 0.55,
        "Axios": 0.7,
        "WSJ": 0.65,
        "NYT": 0.55,
        "BBC": 0.5,
        "Guardian": 0.45,
        "NPR": 0.45,
        "CNN": 0.3,
        "Fox News": 0.2,
        "NY Post": 0.2,
        "Washington Examiner": 0.1,
    },
    "health": {
        "MedCram": 1.0,
        "Peter Attia": 0.9,
        "Huberman Lab": 0.8,
        "Doctor Mike": 0.75,
        "NPR": 0.75,
        "NYT": 0.65,
        "Reuters": 0.65,
        "AP": 0.65,
        "BBC": 0.6,
        "Guardian": 0.55,
        "Axios": 0.5,
        "WSJ": 0.5,
        "CNN": 0.4,
        "Fox News": 0.3,
        "NY Post": 0.2,
        "Washington Examiner": 0.15,
    },
}
