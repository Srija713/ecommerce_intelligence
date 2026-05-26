"""scraper/amazon_scraper.py — Amazon India product & review scraper.

NOTE: For production use, run behind rotating proxies and respect robots.txt.
      This code targets amazon.in product search / listing pages.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Iterator, List, Dict, Any, Optional
from urllib.parse import urljoin, urlencode

from bs4 import BeautifulSoup
from loguru import logger

from scraper.base_scraper import BaseScraper
from utils.helpers import (
    clean_price, clean_rating, clean_review_count,
    compute_discount, generate_product_id, clean_text, now_iso,
)


BASE_URL = "https://www.amazon.in"


class AmazonScraper(BaseScraper):
    """Scrape product listings and reviews from Amazon India."""

    PLATFORM = "amazon_in"

    # ── Search / Listing ──────────────────────────────────────────────────────

    def search_products(
        self,
        keyword: str,
        category: str = "Electronics",
        max_pages: int = 5,
    ) -> Iterator[Dict[str, Any]]:
        """Yield product stub dicts from Amazon search results."""
        for page in range(1, max_pages + 1):
            params = {"k": keyword, "page": page, "i": "electronics"}
            url = f"{BASE_URL}/s?{urlencode(params)}"
            logger.info(f"[Amazon] Listing page {page}: {url}")

            soup = self._get(url)
            if soup is None:
                break

            cards = soup.select('[data-component-type="s-search-result"]')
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
        # Name
        name_el = card.select_one("h2 a span")
        name = name_el.get_text(strip=True) if name_el else None
        if not name:
            return None

        # URL
        href_el = card.select_one("h2 a")
        href = href_el.get("href", "") if href_el else ""
        product_url = urljoin(BASE_URL, href.split("?")[0]) if href else None
        if not product_url:
            return None

        product_id = generate_product_id(product_url)

        # Prices
        current_price  = clean_price(self._safe_text(card, ".a-price .a-offscreen"))
        original_price = clean_price(self._safe_text(card, ".a-price.a-text-price .a-offscreen"))
        if not original_price:
            original_price = current_price
        discount_pct = compute_discount(original_price, current_price)

        # Ratings
        rating_el = card.select_one('[aria-label*="out of 5 stars"]')
        rating_raw = rating_el.get("aria-label", "") if rating_el else ""
        rating = clean_rating(rating_raw)

        review_count_el = card.select_one('[aria-label*="ratings"]')
        review_count_raw = review_count_el.get("aria-label", "") if review_count_el else ""
        review_count = clean_review_count(review_count_raw)

        # Brand (best-effort from name)
        brand = self._extract_brand_from_name(name)

        # Image
        img_el = card.select_one(".s-image")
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
        """Scrape full product detail page for specs and enriched data."""
        logger.info(f"[Amazon] Detail: {url}")
        soup = self._get(url)
        if not soup:
            return None

        specs: Dict[str, str] = {}

        # Technical specifications table
        for row in soup.select("#productDetails_techSpec_section_1 tr"):
            cells = row.select("td, th")
            if len(cells) == 2:
                key   = cells[0].get_text(strip=True)
                value = cells[1].get_text(strip=True)
                specs[key] = value

        # Feature bullets
        bullets = [
            li.get_text(strip=True)
            for li in soup.select("#feature-bullets ul li span")
            if li.get_text(strip=True)
        ]
        if bullets:
            specs["feature_bullets"] = bullets

        product_id = generate_product_id(url)
        return {"id": product_id, "specifications": specs, "product_url": url}

    # ── Reviews ───────────────────────────────────────────────────────────────

    def scrape_reviews(
        self,
        product_id: str,
        url: str,
        max_pages: int = 5,
    ) -> List[Dict[str, Any]]:
        """Scrape customer reviews from the product reviews page."""
        # Derive reviews URL from product URL
        asin_match = re.search(r"/dp/([A-Z0-9]{10})", url)
        if not asin_match:
            logger.warning(f"Cannot find ASIN in {url}")
            return []

        asin = asin_match.group(1)
        reviews = []

        for page in range(1, max_pages + 1):
            reviews_url = (
                f"{BASE_URL}/product-reviews/{asin}/"
                f"?pageNumber={page}&reviewerType=all_reviews&sortBy=recent"
            )
            logger.info(f"[Amazon] Reviews page {page} for {asin}")
            soup = self._get(reviews_url)
            if not soup:
                break

            review_cards = soup.select('[data-hook="review"]')
            if not review_cards:
                break

            for card in review_cards:
                try:
                    review = self._parse_review(card, product_id)
                    if review:
                        reviews.append(review)
                except Exception as exc:
                    logger.warning(f"Review parse error: {exc}")

        logger.info(f"[Amazon] Scraped {len(reviews)} reviews for ASIN {asin}")
        return reviews

    def _parse_review(self, card: BeautifulSoup, product_id: str) -> Optional[Dict[str, Any]]:
        """Extract fields from a single review card."""
        reviewer  = self._safe_text(card, ".a-profile-name")
        title     = self._safe_text(card, '[data-hook="review-title"] span:not(.a-icon-alt)')
        text      = self._safe_text(card, '[data-hook="review-body"] span')
        rating_el = card.select_one('[data-hook="review-star-rating"] .a-icon-alt')
        rating    = clean_rating(rating_el.get_text() if rating_el else "")
        date_el   = card.select_one('[data-hook="review-date"]')
        date_str  = date_el.get_text(strip=True) if date_el else ""
        verified  = bool(card.select_one('[data-hook="avp-badge"]'))
        helpful_el = card.select_one('[data-hook="helpful-vote-statement"]')
        helpful   = clean_review_count(helpful_el.get_text() if helpful_el else "") or 0

        review_date = self._parse_date(date_str)

        return {
            "product_id":       product_id,
            "reviewer_name":    reviewer,
            "review_title":     clean_text(title or ""),
            "review_text":      clean_text(text or ""),
            "review_rating":    rating,
            "review_date":      review_date,
            "verified_purchase": verified,
            "helpful_votes":    helpful,
            "scraped_at":       now_iso(),
        }

    # ── Private helpers ───────────────────────────────────────────────────────

    @staticmethod
    def _extract_brand_from_name(name: str) -> Optional[str]:
        """Heuristic: first word of product name often = brand."""
        KNOWN_BRANDS = {
            "apple", "samsung", "oneplus", "xiaomi", "mi", "redmi", "realme",
            "vivo", "oppo", "asus", "dell", "hp", "lenovo", "sony", "lg",
            "bosch", "whirlpool", "boat", "jbl", "bose", "sennheiser",
        }
        first_word = name.split()[0].lower().rstrip(",") if name else ""
        if first_word in KNOWN_BRANDS:
            return first_word.title()
        return None

    @staticmethod
    def _parse_date(text: str) -> Optional[str]:
        """Try to parse date strings like 'Reviewed in India on 15 March 2024'."""
        match = re.search(r"(\d{1,2})\s+(\w+)\s+(\d{4})", text)
        if not match:
            return None
        try:
            dt = datetime.strptime(
                f"{match.group(1)} {match.group(2)} {match.group(3)}", "%d %B %Y"
            )
            return dt.date().isoformat()
        except ValueError:
            return None
