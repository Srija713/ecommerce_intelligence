"""scraper/base_scraper.py — Abstract base class for all platform scrapers."""

from __future__ import annotations

import abc
import time
import random
from typing import Iterator, List, Dict, Any, Optional

import requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from loguru import logger

from utils.helpers import get_random_headers, random_delay
from utils.config import config


class BaseScraper(abc.ABC):
    """All platform scrapers inherit from this class."""

    PLATFORM: str = "base"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(get_random_headers())

    # ── Abstract interface ────────────────────────────────────────────────────

    @abc.abstractmethod
    def search_products(self, keyword: str, category: str, max_pages: int) -> Iterator[Dict[str, Any]]:
        """Yield raw product dicts from search/listing pages."""

    @abc.abstractmethod
    def scrape_product_detail(self, url: str) -> Optional[Dict[str, Any]]:
        """Return enriched product dict from product detail page."""

    @abc.abstractmethod
    def scrape_reviews(self, product_id: str, url: str, max_pages: int) -> List[Dict[str, Any]]:
        """Return list of review dicts for a given product."""

    # ── Shared HTTP helpers ───────────────────────────────────────────────────

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=3, max=15),
        retry=retry_if_exception_type((requests.RequestException, ConnectionError)),
        reraise=True,
    )
    def _get(self, url: str, params: dict = None) -> Optional[BeautifulSoup]:
        """GET with retries, rotating headers, and random delay."""
        self.session.headers.update(get_random_headers())
        try:
            resp = self.session.get(url, params=params, timeout=config.timeout)
            resp.raise_for_status()
            random_delay(config.delay_min, config.delay_max)
            return BeautifulSoup(resp.text, "lxml")
        except requests.HTTPError as exc:
            if exc.response.status_code == 429:
                logger.warning("Rate-limited. Sleeping 30s…")
                time.sleep(30)
            raise
        except Exception as exc:
            logger.error(f"GET {url} failed: {exc}")
            raise

    def _safe_text(self, soup: BeautifulSoup, selector: str, attr: str = None) -> Optional[str]:
        """CSS-select the first element and return its text or attribute."""
        el = soup.select_one(selector)
        if not el:
            return None
        if attr:
            return el.get(attr, "").strip() or None
        return el.get_text(separator=" ", strip=True) or None
