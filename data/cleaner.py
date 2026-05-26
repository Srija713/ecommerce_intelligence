"""data/cleaner.py — Data cleaning and preprocessing pipeline using Pandas / NumPy."""

from __future__ import annotations

import re
from typing import Tuple

import numpy as np
import pandas as pd
from loguru import logger


# ── Products Cleaner ──────────────────────────────────────────────────────────

class ProductCleaner:
    """Clean and standardise raw product DataFrames."""

    # Canonical brand names (lowercase key → display value)
    BRAND_ALIASES: dict[str, str] = {
        "mi": "Xiaomi", "redmi": "Xiaomi", "poco": "Xiaomi",
        "oneplus": "OnePlus", "one plus": "OnePlus",
        "asus rog": "ASUS", "asus vivobook": "ASUS",
        "boat": "boAt",
        "lg electronics": "LG",
        "samsung electronics": "Samsung",
        "apple inc": "Apple",
    }

    CATEGORY_MAP: dict[str, str] = {
        "phone": "Smartphones", "mobile": "Smartphones",
        "laptop": "Laptops", "notebook": "Laptops",
        "tablet": "Tablets", "ipad": "Tablets",
        "headphone": "Headphones", "earphone": "Headphones", "earbuds": "Headphones",
        "tv": "Smart TVs", "television": "Smart TVs",
        "watch": "Smartwatches",
        "camera": "Cameras",
        "fridge": "Refrigerators", "refrigerator": "Refrigerators",
        "washing": "Washing Machines",
        "ac": "Air Conditioners", "air conditioner": "Air Conditioners",
    }

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info(f"Cleaning products df: {len(df)} rows")
        df = df.copy()

        # ── Deduplicate ────────────────────────────────────────────────────────
        before = len(df)
        df = df.drop_duplicates(subset=["id"])
        logger.info(f"  Duplicates removed: {before - len(df)}")

        # ── Price columns ──────────────────────────────────────────────────────
        for col in ["current_price", "original_price", "discount_pct"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        # current_price cannot be negative
        df.loc[df["current_price"] < 0, "current_price"] = np.nan

        # original_price fallback → current_price
        df["original_price"] = df["original_price"].fillna(df["current_price"])

        # Recalculate discount where missing
        mask = df["discount_pct"].isna() & df["original_price"].gt(0)
        df.loc[mask, "discount_pct"] = (
            (df.loc[mask, "original_price"] - df.loc[mask, "current_price"])
            / df.loc[mask, "original_price"] * 100
        ).clip(0, 100).round(2)

        # ── Rating ────────────────────────────────────────────────────────────
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce").clip(0, 5)

        # ── Review count ──────────────────────────────────────────────────────
        df["review_count"] = pd.to_numeric(df["review_count"], errors="coerce").clip(0)

        # ── Brand standardisation ─────────────────────────────────────────────
        df["brand"] = df["brand"].astype(str).str.strip()
        df["brand"] = df["brand"].apply(self._standardise_brand)

        # ── Category standardisation ──────────────────────────────────────────
        df["category"] = df["category"].astype(str).str.strip()
        df["category"] = df["category"].apply(self._standardise_category)

        # ── Name cleanup ──────────────────────────────────────────────────────
        df["name"] = df["name"].str.strip().str.replace(r"\s+", " ", regex=True)

        # ── Null summary ──────────────────────────────────────────────────────
        null_summary = df.isnull().sum()
        logger.info(f"  Null values after cleaning:\n{null_summary[null_summary > 0]}")

        logger.info(f"  Final product rows: {len(df)}")
        return df

    def _standardise_brand(self, brand: str) -> str:
        lower = brand.lower()
        for alias, canonical in self.BRAND_ALIASES.items():
            if alias in lower:
                return canonical
        # Title-case as fallback
        return brand.title()

    def _standardise_category(self, cat: str) -> str:
        lower = cat.lower()
        for keyword, canonical in self.CATEGORY_MAP.items():
            if keyword in lower:
                return canonical
        return cat.title()


# ── Reviews Cleaner ───────────────────────────────────────────────────────────

class ReviewCleaner:
    """Clean and standardise raw review DataFrames."""

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info(f"Cleaning reviews df: {len(df)} rows")
        df = df.copy()

        # ── Deduplicate on product + reviewer + title ──────────────────────────
        before = len(df)
        df = df.drop_duplicates(subset=["product_id", "reviewer_name", "review_title"])
        logger.info(f"  Duplicates removed: {before - len(df)}")

        # ── Rating ────────────────────────────────────────────────────────────
        df["review_rating"] = pd.to_numeric(df["review_rating"], errors="coerce").clip(1, 5)

        # ── Text ─────────────────────────────────────────────────────────────
        df["review_text"]  = df["review_text"].fillna("").astype(str).apply(self._clean_text)
        df["review_title"] = df["review_title"].fillna("").astype(str).str.strip()

        # Drop rows with empty text
        df = df[df["review_text"].str.len() > 10]

        # ── Boolean ──────────────────────────────────────────────────────────
        df["verified_purchase"] = df["verified_purchase"].fillna(False).astype(bool)

        # ── Dates ─────────────────────────────────────────────────────────────
        df["review_date"] = pd.to_datetime(df["review_date"], errors="coerce").dt.date

        logger.info(f"  Final review rows: {len(df)}")
        return df

    @staticmethod
    def _clean_text(text: str) -> str:
        text = re.sub(r"<[^>]+>", " ", text)              # strip HTML
        text = re.sub(r"[^\w\s.,!?'\"()\-]", " ", text)   # keep readable chars
        text = re.sub(r"\s+", " ", text).strip()
        return text


# ── Pipeline Entry Point ──────────────────────────────────────────────────────

def run_cleaning_pipeline(
    raw_products: list[dict],
    raw_reviews: list[dict],
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Clean raw dicts and return tidy DataFrames."""
    products_df = pd.DataFrame(raw_products)
    reviews_df  = pd.DataFrame(raw_reviews)

    products_clean = ProductCleaner().clean(products_df)
    reviews_clean  = ReviewCleaner().clean(reviews_df)

    return products_clean, reviews_clean
