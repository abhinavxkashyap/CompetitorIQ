"""
CompetitorIQ Agent — Configuration
Defines competitors, platforms, API settings, and brand context.
"""

# ─── Brand Configuration ───────────────────────────────────────────────
BRAND_URL = "https://www.3mindsdigital.com"
BRAND_NAME = "3minds Digital"
BRAND_DESCRIPTION = (
    "A B2B brand marketing agency in Mumbai offering end-to-end digital "
    "marketing, branding, UX/UI design, web/app development, and AI-powered "
    "automation solutions. Sub-brands: Pulse (brand communication), "
    "Edge (UX/UI), Node (development)."
)
BRAND_URLS = [
    "https://www.3mindsdigital.com",
    "http://pulse.3mindsdigital.com",
    "https://edge.3mindsdigital.com",
    "https://node.3mindsdigital.com",
]

# ─── Competitor Definitions ────────────────────────────────────────────
# Add/remove competitors here. Each entry maps a competitor name to
# their social handles across platforms.
COMPETITORS = {
    "WATConsult": {
        "instagram": "watconsult",
        "linkedin": "watconsult",
        "twitter": "WATConsult",
        "youtube": "WATConsult",
        "tiktok": None,
        "website": "https://www.watconsult.com",
    },
    "Dentsu Creative India": {
        "instagram": "daboraasia",
        "linkedin": "dentsu-creative-india",
        "twitter": "DentsuIn",
        "youtube": "DentsuCreativeIndia",
        "tiktok": None,
        "website": "https://www.dentsucreative.com/en-in",
    },
    "Social Beat": {
        "instagram": "socialbeat",
        "linkedin": "social-beat",
        "twitter": "social_beat",
        "youtube": "SocialBeat",
        "tiktok": None,
        "website": "https://www.socialbeat.in",
    },
    "FoxyMoron": {
        "instagram": "foxymoron",
        "linkedin": "foxymoron",
        "twitter": "FoxyMoron",
        "youtube": None,
        "tiktok": None,
        "website": "https://www.foxymoron.in",
    },
}

# ─── Platform Settings ─────────────────────────────────────────────────
PLATFORMS = ["instagram", "linkedin", "twitter", "youtube", "tiktok"]

# Max posts to scrape per competitor per platform
MAX_POSTS_PER_PLATFORM = 15

# ─── Groq LLM Settings ────────────────────────────────────────────────
GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_TEMPERATURE = 0.7
GROQ_MAX_TOKENS = 8000

# ─── Output Settings ──────────────────────────────────────────────────
OUTPUT_DIR = "output"
OUTPUT_FILE = "competitoriq_output.json"
NUM_CONTENT_IDEAS = 20
TOP_N_SUMMARY = 5
