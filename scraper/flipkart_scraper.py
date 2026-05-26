"""scraper/flipkart_scraper.py — Flipkart product & review scraper.

Targets: https://www.flipkart.com
NOTE: Use rotating proxies in production and respect robots.txt.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Iterator, List, Dict, Any, Optional
from urllib.parse import urljoin, urlencode, urlparse, parse_qs

from bs4 import BeautifulSoup
from loguru import logger

from scraper.base_scraper import BaseScraper
from utils.helpers import (
    clean_price, clean_rating, clean_review_count,
    compute_discount, generate_product_id, clean_text, now_iso,
)

BASE_URL = "https://www.flipkart.com"


class FlipkartScraper(BaseScraper):
    """Scrape product listings and reviews from Flipkart India."""

    PLATFORM = "flipkart"

    # ── Search / Listing ──────────────────────────────────────────────────────

    def search_products(
        self,
        keyword: str,
        category: str = "Electronics",
        max_pages: int = 5,
    ) -> Iterator[Dict[str, Any]]:
        """Yield product stub dicts from Flipkart search results."""
        for page in range(1, max_pages + 1):
            params = {"q": keyword, "page": page}
            url = f"{BASE_URL}/search?{urlencode(params)}"
            logger.info(f"[Flipkart] Listing page {page}: {url}")

            soup = self._get(url)
            if soup is None:
                break

            # Flipkart uses multiple card patterns; try both
            cards = soup.select("div[data-id]") or soup.select("._1AtVbE")
            if not cards:
                logger.info(f"No more results at page {page}.")
                break

            for card in cards:
                try:
                    product = self._parse_card(card, category)
                    if product:
                        yield product
                except Exception as exc:
                    logger.warning(f"Card parse error: {exc}")

    def _parse_card(self, card: BeautifulSoup, category: str) -> Optional[Dict[str, Any]]:
        """Extract fields from a search-result card."""
        # Name — Flipkart uses ._4rR01T or .s1Q9rs
        name_el = card.select_one("._4rR01T") or card.select_one(".s1Q9rs") or card.select_one(".IRpwTa")
        name = name_el.get_text(strip=True) if name_el else None
        if not name:
            return None

        # URL
        link_el = card.select_one("a._1fQZEK") or card.select_one("a.s1Q9rs") or card.select_one("a")
        href = link_el.get("href", "") if link_el else ""
        product_url = urljoin(BASE_URL, href) if href else None
        if not product_url:
            return None

        product_id = generate_product_id(product_url)

        # Prices — Flipkart uses ._30jeq3 for current, ._3I9_wc for original
        current_price  = clean_price(self._safe_text(card, "._30jeq3"))
        original_price = clean_price(self._safe_text(card, "._3I9_wc"))
        if not original_price:
            original_price = current_price
        discount_pct = compute_discount(original_price, current_price)

        # Ratings
        rating_el = card.select_one("._3LWZlK")
        rating = clean_rating(rating_el.get_text() if rating_el else "")

        review_count_raw = self._safe_text(card, "._2_R_DZ span") or ""
        review_count = clean_review_count(review_count_raw)

        # Brand from name
        brand = self._extract_brand_from_name(name)

        # Image
        img_el = card.select_one("img._396cs4") or card.select_one("img._2r_T1I")
        image_url = img_el.get("src") if img_el else None

        return {
            "id":             product_id,
            "name":           name,
            "brand":          brand,
            "category":       category,
            "current_price":  current_price,
            "original_price": original_price,
            "discount_pct":   discount_pct,
            "rating":         rating,
            "review_count":   review_count,
            "product_url":    product_url,
            "image_url":      image_url,
            "platform":       self.PLATFORM,
            "scraped_at":     now_iso(),
        }

    # ── Product Detail ────────────────────────────────────────────────────────

    def scrape_product_detail(self, url: str) -> Optional[Dict[str, Any]]:
        """Scrape full product detail page for specs."""
        logger.info(f"[Flipkart] Detail: {url}")
        soup = self._get(url)
        if not soup:
            return None

        specs: Dict[str, Any] = {}

        # Specifications table — Flipkart uses ._14cfVK rows
        for row in soup.select("._14cfVK"):
            cells = row.select("td")
            if len(cells) == 2:
                key   = cells[0].get_text(strip=True)
                value = cells[1].get_text(strip=True)
                specs[key] = value

        # Highlights (bullet list)
        highlights = [
            li.get_text(strip=True)
            for li in soup.select("._21Ahn- li")
            if li.get_text(strip=True)
        ]
        if highlights:
            specs["highlights"] = highlights

        product_id = generate_product_id(url)
        return {"id": product_id, "specifications": specs, "product_url": url}

    # ── Reviews ───────────────────────────────────────────────────────────────

    def scrape_reviews(
        self,
        product_id: str,
        url: str,
        max_pages: int = 5,
    ) -> List[Dict[str, Any]]:
        """Scrape customer reviews from the Flipkart product page."""
        # Extract PID from URL: /p/pid=XXXXXXXX
        pid_match = re.search(r"pid=([A-Z0-9]+)", url)
        if not pid_match:
            logger.warning(f"Cannot find Flipkart PID in {url}")
            return []

        fk_pid = pid_match.group(1)
        reviews = []

        for page in range(1, max_pages + 1):
            reviews_url = (
                f"{BASE_URL}/product/{fk_pid}/reviews?"
                f"pid={fk_pid}&lid=LSTVCOMPONENT&page={page}"
            )
            logger.info(f"[Flipkart] Reviews page {page} for {fk_pid}")
            soup = self._get(reviews_url)
            if not soup:
                break

            review_cards = soup.select("._16PBlm") or soup.select(".col._2wzgFH")
            if not review_cards:
                break

            for card in review_cards:
                try:
                    review = self._parse_review(card, product_id)
                    if review:
                        reviews.append(review)
                except Exception as exc:
                    logger.warning(f"Review parse error: {exc}")

        logger.info(f"[Flipkart] Scraped {len(reviews)} reviews for {fk_pid}")
        return reviews

    def _parse_review(self, card: BeautifulSoup, product_id: str) -> Optional[Dict[str, Any]]:
        """Extract fields from a Flipkart review card."""
        rating_el = card.select_one("._3LWZlK")
        rating    = clean_rating(rating_el.get_text() if rating_el else "")
        title_el  = card.select_one("._2-N8zT")
        title     = title_el.get_text(strip=True) if title_el else ""
        text_el   = card.select_one(".t-ZTKy")
        text      = text_el.get_text(separator=" ", strip=True) if text_el else ""
        author_el = card.select_one("._2sc7ZR span")
        reviewer  = author_el.get_text(strip=True) if author_el else ""
        date_el   = card.select_one("._2sc7ZR:last-child") or card.select_one("._2NsDsF")
        date_str  = date_el.get_text(strip=True) if date_el else ""

        return {
            "product_id":        product_id,
            "reviewer_name":     reviewer,
            "review_title":      clean_text(title),
            "review_text":       clean_text(text),
            "review_rating":     rating,
            "review_date":       self._parse_date(date_str),
            "verified_purchase": bool(card.select_one("._1kFbOc")),
            "helpful_votes":     0,
            "scraped_at":        now_iso(),
        }

    # ── Helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _extract_brand_from_name(name: str) -> Optional[str]:
        KNOWN = {
            "samsung","apple","oneplus","xiaomi","mi","redmi","realme","vivo","oppo",
            "asus","dell","hp","lenovo","sony","lg","boat","jbl","bose","daikin","voltas",
        }
        first = name.split()[0].lower().rstrip(",") if name else ""
        return first.title() if first in KNOWN else None

    @staticmethod
    def _parse_date(text: str) -> Optional[str]:
        """Parse 'Mar 2024' or '15 March 2024' formats."""
        match = re.search(r"(\w+ \d{4}|\d{1,2} \w+ \d{4})", text)
        if not match:
            return None
        for fmt in ("%B %Y", "%b %Y", "%d %B %Y", "%d %b %Y"):
            try:
                dt = datetime.strptime(match.group(1), fmt)
                return dt.date().isoformat()
            except ValueError:
                continue
        return None
