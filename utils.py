"""
CompetitorIQ Agent — Shared Utilities
Rate limiting, text cleaning, timestamp helpers.
"""

import time
import re
import json
import hashlib
import os
from datetime import datetime, timezone
from pathlib import Path


# ─── Rate Limiter ──────────────────────────────────────────────────────

class RateLimiter:
    """Simple token-bucket style rate limiter."""

    def __init__(self, calls_per_second: float = 1.0):
        self.min_interval = 1.0 / calls_per_second
        self._last_call = 0.0

    def wait(self):
        now = time.time()
        elapsed = now - self._last_call
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self._last_call = time.time()


# Global rate limiters per domain
_rate_limiters: dict[str, RateLimiter] = {}


def get_rate_limiter(domain: str, calls_per_second: float = 0.5) -> RateLimiter:
    if domain not in _rate_limiters:
        _rate_limiters[domain] = RateLimiter(calls_per_second)
    return _rate_limiters[domain]


# ─── Text Cleaning ─────────────────────────────────────────────────────

def clean_text(text: str) -> str:
    """Remove excess whitespace and normalize text."""
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text


def extract_hashtags(text: str) -> list[str]:
    """Extract hashtags from a post."""
    if not text:
        return []
    return re.findall(r'#\w+', text)


def extract_mentions(text: str) -> list[str]:
    """Extract @mentions from a post."""
    if not text:
        return []
    return re.findall(r'@\w+', text)


def truncate_text(text: str, max_length: int = 500) -> str:
    """Truncate text to max_length, adding ellipsis if needed."""
    if not text or len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


# ─── Caching ───────────────────────────────────────────────────────────

CACHE_DIR = Path(".cache")


def get_cache_path(key: str) -> Path:
    CACHE_DIR.mkdir(exist_ok=True)
    hashed = hashlib.md5(key.encode()).hexdigest()
    return CACHE_DIR / f"{hashed}.json"


def read_cache(key: str, max_age_hours: int = 24) -> dict | None:
    """Read from cache if exists and not expired."""
    path = get_cache_path(key)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text())
        cached_at = datetime.fromisoformat(data.get("_cached_at", ""))
        age = (datetime.now(timezone.utc) - cached_at).total_seconds() / 3600
        if age > max_age_hours:
            return None
        return data.get("payload")
    except (json.JSONDecodeError, ValueError, KeyError):
        return None


def write_cache(key: str, payload: dict):
    """Write data to cache."""
    path = get_cache_path(key)
    data = {
        "_cached_at": datetime.now(timezone.utc).isoformat(),
        "payload": payload,
    }
    path.write_text(json.dumps(data, indent=2, default=str))


# ─── Timestamp Helpers ─────────────────────────────────────────────────

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def format_timestamp(ts: str) -> str:
    """Format ISO timestamp to human-readable."""
    try:
        dt = datetime.fromisoformat(ts)
        return dt.strftime("%b %d, %Y at %I:%M %p")
    except (ValueError, TypeError):
        return ts or "Unknown"


# ─── Safe HTTP Headers ────────────────────────────────────────────────

def get_headers() -> dict:
    return {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
