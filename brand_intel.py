"""
CompetitorIQ Agent — Brand Intelligence Module
Fetches and parses data from 3mindsdigital.com to build a brand profile
used as context for personalised content generation.
"""

import requests
from bs4 import BeautifulSoup
from utils import clean_text, get_headers, get_rate_limiter, read_cache, write_cache
from config import BRAND_URLS, BRAND_NAME, BRAND_DESCRIPTION
from rich.console import Console

console = Console()


def _scrape_page(url: str) -> dict:
    """Scrape a single page and extract structured content."""
    limiter = get_rate_limiter("3mindsdigital.com", 0.5)
    limiter.wait()

    try:
        resp = requests.get(url, headers=get_headers(), timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        console.print(f"  [yellow]⚠ Could not fetch {url}: {e}[/yellow]")
        return {"url": url, "title": "", "content": "", "services": [], "links": []}

    soup = BeautifulSoup(resp.text, "lxml")

    # Remove scripts, styles, nav, footer
    for tag in soup(["script", "style", "nav", "footer", "noscript", "iframe"]):
        tag.decompose()

    title = soup.title.string if soup.title else ""

    # Extract headings
    headings = []
    for h in soup.find_all(["h1", "h2", "h3", "h4"]):
        text = clean_text(h.get_text())
        if text and len(text) > 2:
            headings.append(text)

    # Extract paragraph content
    paragraphs = []
    for p in soup.find_all(["p", "li"]):
        text = clean_text(p.get_text())
        if text and len(text) > 15:
            paragraphs.append(text)

    # Extract service-like items (links with service keywords)
    services = []
    for a in soup.find_all("a", href=True):
        link_text = clean_text(a.get_text())
        href = a["href"]
        if "service" in href.lower() or "solution" in href.lower():
            if link_text and len(link_text) > 3:
                services.append(link_text)

    # Deduplicate
    services = list(dict.fromkeys(services))
    headings = list(dict.fromkeys(headings))

    return {
        "url": url,
        "title": clean_text(title),
        "headings": headings[:30],
        "content": " ".join(paragraphs[:40]),
        "services": services[:25],
    }


def fetch_brand_profile() -> dict:
    """
    Build a comprehensive brand profile by scraping 3minds Digital properties.
    Returns a structured dict consumed by the LLM engine.
    """
    cache_key = "brand_profile_3minds"
    cached = read_cache(cache_key, max_age_hours=48)
    if cached:
        console.print("[dim]  ↻ Using cached brand profile[/dim]")
        return cached

    console.print("[bold cyan]🔍 Fetching brand intelligence from 3minds Digital...[/bold cyan]")

    all_headings = []
    all_services = []
    all_content = []
    page_data = []

    for url in BRAND_URLS:
        console.print(f"  [dim]→ Scraping {url}[/dim]")
        data = _scrape_page(url)
        page_data.append(data)
        all_headings.extend(data.get("headings", []))
        all_services.extend(data.get("services", []))
        all_content.append(data.get("content", ""))

    # Deduplicate
    all_services = list(dict.fromkeys(all_services))
    all_headings = list(dict.fromkeys(all_headings))

    profile = {
        "name": BRAND_NAME,
        "description": BRAND_DESCRIPTION,
        "website": BRAND_URLS[0],
        "sub_brands": {
            "pulse": "Brand Communication — Social media, SEO, creative solutions, performance marketing",
            "edge": "UX/UI — UX strategy, UI design, interaction design & prototyping",
            "node": "Development — Web & app development, custom software, cloud DevOps, AI/ML solutions",
        },
        "services": all_services,
        "key_messaging": all_headings[:20],
        "brand_voice": (
            "Professional yet approachable. Data-driven and results-oriented. "
            "Positions as market leader builder. Emphasizes creativity + technology fusion. "
            "Uses confident, authoritative tone with action-oriented language."
        ),
        "target_audience": (
            "B2B companies looking for digital transformation, startups needing brand building, "
            "enterprises seeking marketing automation, companies wanting AI-powered solutions."
        ),
        "content_pillars": [
            "Brand Strategy & Communication",
            "UX/UI Design Excellence",
            "Technology & Development",
            "AI & Automation Innovation",
            "Performance Marketing & Growth",
            "Digital Transformation",
        ],
        "differentiators": [
            "End-to-end digital solutions under one roof",
            "AI-powered marketing & automation",
            "Combination of creative + tech expertise",
            "B2B specialization with enterprise focus",
            "Based in Mumbai with pan-India presence",
        ],
        "raw_content_summary": " ".join(all_content)[:3000],
    }

    write_cache(cache_key, profile)
    console.print("[bold green]✓ Brand profile built successfully[/bold green]")
    return profile
