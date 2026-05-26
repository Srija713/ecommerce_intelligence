"""utils/helpers.py — Shared utility functions."""

import re
import time
import random
import hashlib
from datetime import datetime
from typing import Optional
from loguru import logger


# ── String / Number Helpers ───────────────────────────────────────────────────

def clean_price(raw: str) -> Optional[float]:
    """Extract numeric price from strings like '₹1,29,999' or 'Rs. 999'."""
    if not raw:
        return None
    digits = re.sub(r"[^\d.]", "", str(raw))
    try:
        return float(digits) if digits else None
    except ValueError:
        return None


def clean_rating(raw: str) -> Optional[float]:
    """Parse rating strings like '4.3 out of 5' or '4.3★'."""
    if not raw:
        return None
    match = re.search(r"(\d+\.?\d*)", str(raw))
    if match:
        val = float(match.group(1))
        return val if 0 <= val <= 5 else None
    return None


def clean_review_count(raw: str) -> Optional[int]:
    """Parse strings like '1,234 ratings' or '12K reviews'."""
    if not raw:
        return None
    raw = str(raw).upper().replace(",", "")
    match = re.search(r"(\d+\.?\d*)\s*([KM]?)", raw)
    if not match:
        return None
    num = float(match.group(1))
    suffix = match.group(2)
    if suffix == "K":
        num *= 1_000
    elif suffix == "M":
        num *= 1_000_000
    return int(num)


def compute_discount(original: float, current: float) -> Optional[float]:
    """Return discount % or None if inputs are invalid."""
    if original and current and original > 0 and current <= original:
        return round((original - current) / original * 100, 2)
    return None


def generate_product_id(url: str) -> str:
    """Stable 12-char hash from URL for deduplication."""
    return hashlib.md5(url.encode()).hexdigest()[:12]


def clean_text(text: str) -> str:
    """Basic text sanitation for NLP pipeline."""
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)          # strip HTML
    text = re.sub(r"[^\w\s.,!?'\"()-]", " ", text) # remove specials
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ── Network Helpers ───────────────────────────────────────────────────────────

def random_delay(min_s: float = 2.0, max_s: float = 5.0) -> None:
    """Sleep for a random interval to avoid rate-limiting."""
    delay = random.uniform(min_s, max_s)
    logger.debug(f"Sleeping {delay:.2f}s")
    time.sleep(delay)


HEADERS_POOL = [
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/122.0.0.0 Safari/537.36",
        "Accept-Language": "en-IN,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    },
    {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                      "AppleWebKit/605.1.15 (KHTML, like Gecko) "
                      "Version/17.2.1 Safari/605.1.15",
        "Accept-Language": "en-GB,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    },
    {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:123.0) "
                      "Gecko/20100101 Firefox/123.0",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    },
]


def get_random_headers() -> dict:
    return random.choice(HEADERS_POOL)


# ── Date Helpers ──────────────────────────────────────────────────────────────

def now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds")
