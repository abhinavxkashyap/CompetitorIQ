"""
CompetitorIQ Agent — Multi-Platform Competitor Scraper
Scrapes public content from Instagram, LinkedIn, X, YouTube, and TikTok.
Returns standardised CompetitorPost dicts for each platform.
"""

import re
import json
import subprocess
import requests
from datetime import datetime, timezone
from bs4 import BeautifulSoup
from rich.console import Console

from config import MAX_POSTS_PER_PLATFORM
from utils import (
    clean_text,
    extract_hashtags,
    get_headers,
    get_rate_limiter,
    read_cache,
    write_cache,
    truncate_text,
)

console = Console()


# ─── Standardised Post Schema ────────────────────────────────────────

def _make_post(
    platform: str,
    handle: str,
    content: str,
    hashtags: list[str] | None = None,
    engagement: dict | None = None,
    posted_at: str = "",
    media_type: str = "text",
    url: str = "",
) -> dict:
    """Create a standardised post dict."""
    return {
        "platform": platform,
        "handle": handle,
        "content": truncate_text(clean_text(content), 1000),
        "hashtags": hashtags or extract_hashtags(content),
        "engagement": engagement or {"likes": 0, "comments": 0, "shares": 0},
        "posted_at": posted_at,
        "media_type": media_type,
        "url": url,
    }


# ─── Instagram Scraper ───────────────────────────────────────────────

def scrape_instagram(handle: str) -> list[dict]:
    """Scrape public Instagram posts via web scraping."""
    if not handle:
        return []

    cache_key = f"ig_{handle}"
    cached = read_cache(cache_key, max_age_hours=12)
    if cached:
        return cached

    posts = []
    url = f"https://www.instagram.com/{handle}/"
    limiter = get_rate_limiter("instagram.com", 0.3)
    limiter.wait()

    try:
        resp = requests.get(url, headers={
            **get_headers(),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }, timeout=15)

        if resp.status_code == 200:
            # Try to extract from meta tags and page content
            soup = BeautifulSoup(resp.text, "lxml")

            # Extract from meta description
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc:
                desc = meta_desc.get("content", "")
                posts.append(_make_post(
                    platform="instagram",
                    handle=handle,
                    content=f"Profile: {desc}",
                    media_type="profile",
                    url=url,
                ))

            # Extract from og:description
            og_desc = soup.find("meta", property="og:description")
            if og_desc:
                desc = og_desc.get("content", "")
                if desc and desc != posts[0]["content"] if posts else True:
                    posts.append(_make_post(
                        platform="instagram",
                        handle=handle,
                        content=desc,
                        media_type="profile_meta",
                        url=url,
                    ))

            # Try to extract JSON-LD data
            for script in soup.find_all("script", type="application/ld+json"):
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict):
                        if data.get("description"):
                            posts.append(_make_post(
                                platform="instagram",
                                handle=handle,
                                content=data["description"],
                                media_type="structured",
                                url=url,
                            ))
                except (json.JSONDecodeError, TypeError):
                    pass

        if not posts:
            # Fallback: generate placeholder from handle
            posts.append(_make_post(
                platform="instagram",
                handle=handle,
                content=f"Instagram profile @{handle} — content analysis pending deeper scraping",
                media_type="placeholder",
                url=url,
            ))

    except requests.RequestException as e:
        console.print(f"  [yellow]⚠ Instagram @{handle}: {e}[/yellow]")
        posts.append(_make_post(
            platform="instagram",
            handle=handle,
            content=f"Unable to fetch Instagram data for @{handle}",
            media_type="error",
        ))

    write_cache(cache_key, posts)
    return posts[:MAX_POSTS_PER_PLATFORM]


# ─── LinkedIn Scraper ────────────────────────────────────────────────

def scrape_linkedin(handle: str) -> list[dict]:
    """Scrape public LinkedIn company page data."""
    if not handle:
        return []

    cache_key = f"li_{handle}"
    cached = read_cache(cache_key, max_age_hours=12)
    if cached:
        return cached

    posts = []
    url = f"https://www.linkedin.com/company/{handle}/"
    limiter = get_rate_limiter("linkedin.com", 0.3)
    limiter.wait()

    try:
        resp = requests.get(url, headers=get_headers(), timeout=15)

        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "lxml")

            # Extract company description from meta
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc:
                posts.append(_make_post(
                    platform="linkedin",
                    handle=handle,
                    content=meta_desc.get("content", ""),
                    media_type="company_profile",
                    url=url,
                ))

            # Extract from title
            if soup.title:
                title_text = clean_text(soup.title.string or "")
                if title_text:
                    posts.append(_make_post(
                        platform="linkedin",
                        handle=handle,
                        content=f"Company page: {title_text}",
                        media_type="title",
                        url=url,
                    ))

            # Extract structured data
            for script in soup.find_all("script", type="application/ld+json"):
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict) and data.get("description"):
                        posts.append(_make_post(
                            platform="linkedin",
                            handle=handle,
                            content=data["description"],
                            media_type="structured",
                            url=url,
                        ))
                except (json.JSONDecodeError, TypeError):
                    pass

        if not posts:
            posts.append(_make_post(
                platform="linkedin",
                handle=handle,
                content=f"LinkedIn company page /{handle}/ — public data limited",
                media_type="placeholder",
                url=url,
            ))

    except requests.RequestException as e:
        console.print(f"  [yellow]⚠ LinkedIn {handle}: {e}[/yellow]")
        posts.append(_make_post(
            platform="linkedin",
            handle=handle,
            content=f"Unable to fetch LinkedIn data for {handle}",
            media_type="error",
        ))

    write_cache(cache_key, posts)
    return posts[:MAX_POSTS_PER_PLATFORM]


# ─── X (Twitter) Scraper ─────────────────────────────────────────────

def scrape_twitter(handle: str) -> list[dict]:
    """Scrape public X/Twitter profile data."""
    if not handle:
        return []

    cache_key = f"tw_{handle}"
    cached = read_cache(cache_key, max_age_hours=12)
    if cached:
        return cached

    posts = []

    # Try Nitter instances for public data (Twitter blocks scraping)
    nitter_instances = [
        f"https://nitter.poast.org/{handle}",
        f"https://nitter.privacydev.net/{handle}",
    ]

    for nitter_url in nitter_instances:
        limiter = get_rate_limiter("nitter", 0.3)
        limiter.wait()
        try:
            resp = requests.get(nitter_url, headers=get_headers(), timeout=10)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "lxml")

                # Extract tweets
                tweet_divs = soup.find_all("div", class_="tweet-content")
                for tweet_div in tweet_divs[:MAX_POSTS_PER_PLATFORM]:
                    text = clean_text(tweet_div.get_text())
                    if text:
                        posts.append(_make_post(
                            platform="twitter",
                            handle=handle,
                            content=text,
                            media_type="tweet",
                            url=f"https://x.com/{handle}",
                        ))

                # Extract bio
                bio = soup.find("div", class_="profile-bio")
                if bio:
                    posts.insert(0, _make_post(
                        platform="twitter",
                        handle=handle,
                        content=f"Bio: {clean_text(bio.get_text())}",
                        media_type="bio",
                        url=f"https://x.com/{handle}",
                    ))

                if posts:
                    break

        except requests.RequestException:
            continue

    # Fallback to x.com meta scraping
    if not posts:
        try:
            resp = requests.get(
                f"https://x.com/{handle}",
                headers=get_headers(),
                timeout=10,
            )
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "lxml")
                meta_desc = soup.find("meta", attrs={"name": "description"})
                if meta_desc:
                    posts.append(_make_post(
                        platform="twitter",
                        handle=handle,
                        content=meta_desc.get("content", ""),
                        media_type="profile",
                        url=f"https://x.com/{handle}",
                    ))
        except requests.RequestException:
            pass

    if not posts:
        posts.append(_make_post(
            platform="twitter",
            handle=handle,
            content=f"X/Twitter @{handle} — content analysis based on public signals",
            media_type="placeholder",
            url=f"https://x.com/{handle}",
        ))

    write_cache(cache_key, posts)
    return posts[:MAX_POSTS_PER_PLATFORM]


# ─── YouTube Scraper ─────────────────────────────────────────────────

def scrape_youtube(handle: str) -> list[dict]:
    """Scrape YouTube channel data using yt-dlp for metadata."""
    if not handle:
        return []

    cache_key = f"yt_{handle}"
    cached = read_cache(cache_key, max_age_hours=12)
    if cached:
        return cached

    posts = []
    channel_url = f"https://www.youtube.com/@{handle}/videos"

    try:
        # Use yt-dlp to extract video metadata (no download)
        result = subprocess.run(
            [
                "yt-dlp",
                "--flat-playlist",
                "--dump-json",
                "--no-download",
                "--playlist-end", str(MAX_POSTS_PER_PLATFORM),
                channel_url,
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )

        if result.returncode == 0 and result.stdout.strip():
            for line in result.stdout.strip().split("\n"):
                try:
                    video = json.loads(line)
                    title = video.get("title", "")
                    description = video.get("description", "")
                    view_count = video.get("view_count", 0)

                    content = f"{title}"
                    if description:
                        content += f" — {truncate_text(description, 300)}"

                    posts.append(_make_post(
                        platform="youtube",
                        handle=handle,
                        content=content,
                        hashtags=extract_hashtags(description or ""),
                        engagement={
                            "likes": video.get("like_count", 0) or 0,
                            "comments": video.get("comment_count", 0) or 0,
                            "views": view_count or 0,
                        },
                        posted_at=video.get("upload_date", ""),
                        media_type="video",
                        url=video.get("url", f"https://youtube.com/watch?v={video.get('id', '')}"),
                    ))
                except json.JSONDecodeError:
                    continue

    except (subprocess.TimeoutExpired, FileNotFoundError) as e:
        console.print(f"  [yellow]⚠ YouTube @{handle}: yt-dlp error — {e}[/yellow]")

    # Fallback: scrape channel page directly
    if not posts:
        try:
            resp = requests.get(channel_url, headers=get_headers(), timeout=15)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "lxml")
                meta_desc = soup.find("meta", attrs={"name": "description"})
                if meta_desc:
                    posts.append(_make_post(
                        platform="youtube",
                        handle=handle,
                        content=meta_desc.get("content", ""),
                        media_type="channel",
                        url=channel_url,
                    ))
        except requests.RequestException:
            pass

    if not posts:
        posts.append(_make_post(
            platform="youtube",
            handle=handle,
            content=f"YouTube @{handle} — channel analysis pending",
            media_type="placeholder",
            url=channel_url,
        ))

    write_cache(cache_key, posts)
    return posts[:MAX_POSTS_PER_PLATFORM]


# ─── TikTok Scraper ──────────────────────────────────────────────────

def scrape_tiktok(handle: str) -> list[dict]:
    """Scrape public TikTok profile data."""
    if not handle:
        return []

    cache_key = f"tt_{handle}"
    cached = read_cache(cache_key, max_age_hours=12)
    if cached:
        return cached

    posts = []
    url = f"https://www.tiktok.com/@{handle}"

    try:
        resp = requests.get(url, headers=get_headers(), timeout=15)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "lxml")

            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc:
                posts.append(_make_post(
                    platform="tiktok",
                    handle=handle,
                    content=meta_desc.get("content", ""),
                    media_type="profile",
                    url=url,
                ))

            # Try JSON-LD
            for script in soup.find_all("script", type="application/ld+json"):
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict) and data.get("description"):
                        posts.append(_make_post(
                            platform="tiktok",
                            handle=handle,
                            content=data["description"],
                            media_type="structured",
                            url=url,
                        ))
                except (json.JSONDecodeError, TypeError):
                    pass

    except requests.RequestException as e:
        console.print(f"  [yellow]⚠ TikTok @{handle}: {e}[/yellow]")

    if not posts:
        posts.append(_make_post(
            platform="tiktok",
            handle=handle,
            content=f"TikTok @{handle} — content pending",
            media_type="placeholder",
            url=url,
        ))

    write_cache(cache_key, posts)
    return posts[:MAX_POSTS_PER_PLATFORM]


# ─── Website Scraper ─────────────────────────────────────────────────

def scrape_website(url: str, competitor_name: str) -> list[dict]:
    """Scrape a competitor's website for content signals."""
    if not url:
        return []

    cache_key = f"web_{competitor_name}"
    cached = read_cache(cache_key, max_age_hours=24)
    if cached:
        return cached

    posts = []
    limiter = get_rate_limiter(url.split("//")[1].split("/")[0], 0.3)
    limiter.wait()

    try:
        resp = requests.get(url, headers=get_headers(), timeout=15)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "lxml")
            for tag in soup(["script", "style", "nav", "footer"]):
                tag.decompose()

            # Extract headings and key messaging
            headings = []
            for h in soup.find_all(["h1", "h2", "h3"]):
                text = clean_text(h.get_text())
                if text and len(text) > 3:
                    headings.append(text)

            # Extract service/offering descriptions
            paragraphs = []
            for p in soup.find_all("p"):
                text = clean_text(p.get_text())
                if text and len(text) > 20:
                    paragraphs.append(text)

            content = f"Key messaging: {' | '.join(headings[:10])}. "
            content += f"Content: {' '.join(paragraphs[:10])}"

            posts.append(_make_post(
                platform="website",
                handle=competitor_name,
                content=content,
                media_type="website",
                url=url,
            ))

    except requests.RequestException as e:
        console.print(f"  [yellow]⚠ Website {url}: {e}[/yellow]")

    if not posts:
        posts.append(_make_post(
            platform="website",
            handle=competitor_name,
            content=f"{competitor_name} website content unavailable",
            media_type="placeholder",
            url=url,
        ))

    write_cache(cache_key, posts)
    return posts


# ─── Master Scraper ──────────────────────────────────────────────────

PLATFORM_SCRAPERS = {
    "instagram": scrape_instagram,
    "linkedin": scrape_linkedin,
    "twitter": scrape_twitter,
    "youtube": scrape_youtube,
    "tiktok": scrape_tiktok,
}


def scrape_all_competitors(competitors: dict) -> dict:
    """
    Scrape all competitors across all platforms.

    Args:
        competitors: dict from config.COMPETITORS

    Returns:
        {
            "CompetitorName": {
                "instagram": [posts...],
                "linkedin": [posts...],
                ...
                "website": [posts...],
            }
        }
    """
    console.print("\n[bold cyan]🕸️  Scraping competitor content across platforms...[/bold cyan]")
    all_data = {}

    for name, handles in competitors.items():
        console.print(f"\n  [bold]{name}[/bold]")
        competitor_posts = {}

        # Scrape social platforms
        for platform, scraper_fn in PLATFORM_SCRAPERS.items():
            handle = handles.get(platform)
            if handle:
                console.print(f"    [dim]→ {platform}: @{handle}[/dim]")
                posts = scraper_fn(handle)
                competitor_posts[platform] = posts
                console.print(f"    [green]  ✓ {len(posts)} items[/green]")
            else:
                competitor_posts[platform] = []

        # Scrape website
        website_url = handles.get("website")
        if website_url:
            console.print(f"    [dim]→ website: {website_url}[/dim]")
            competitor_posts["website"] = scrape_website(website_url, name)
            console.print(f"    [green]  ✓ {len(competitor_posts['website'])} items[/green]")

        all_data[name] = competitor_posts

    total = sum(
        len(posts)
        for comp in all_data.values()
        for posts in comp.values()
    )
    console.print(f"\n[bold green]✓ Scraped {total} total content items from {len(all_data)} competitors[/bold green]")
    return all_data
