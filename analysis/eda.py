"""analysis/eda.py — Exploratory Data Analysis utilities."""

from __future__ import annotations

from typing import Dict, Any

import pandas as pd
import numpy as np
from loguru import logger


# ── Price Analytics ───────────────────────────────────────────────────────────

def brand_pricing_summary(products_df: pd.DataFrame) -> pd.DataFrame:
    """Average, median, min, max price per brand."""
    return (
        products_df.groupby("brand")["current_price"]
        .agg(
            avg_price="mean",
            median_price="median",
            min_price="min",
            max_price="max",
            product_count="count",
        )
        .round(2)
        .sort_values("avg_price", ascending=False)
        .reset_index()
    )


def category_pricing_summary(products_df: pd.DataFrame) -> pd.DataFrame:
    """Average price and discount per category."""
    return (
        products_df.groupby("category")
        .agg(
            avg_price=("current_price", "mean"),
            avg_discount=("discount_pct", "mean"),
            avg_rating=("rating", "mean"),
            product_count=("id", "count"),
            total_reviews=("review_count", "sum"),
        )
        .round(2)
        .sort_values("avg_price", ascending=False)
        .reset_index()
    )


def discount_distribution_bins(products_df: pd.DataFrame) -> pd.DataFrame:
    """Bucket discount percentages into readable ranges."""
    bins = [0, 5, 10, 20, 30, 40, 50, 101]
    labels = ["0-5%", "5-10%", "10-20%", "20-30%", "30-40%", "40-50%", "50%+"]
    df = products_df.copy()
    df["discount_bucket"] = pd.cut(
        df["discount_pct"].fillna(0), bins=bins, labels=labels, right=False
    )
    return df["discount_bucket"].value_counts().sort_index().reset_index(name="count")


def rating_distribution(products_df: pd.DataFrame) -> pd.DataFrame:
    """Count of products per 0.5-star rating bucket."""
    df = products_df.dropna(subset=["rating"]).copy()
    df["rating_bucket"] = (df["rating"] * 2).round(0) / 2
    return (
        df["rating_bucket"]
        .value_counts()
        .sort_index()
        .reset_index()
        .rename(columns={"rating_bucket": "rating", "count": "product_count"})
    )


def price_rating_correlation(products_df: pd.DataFrame) -> Dict[str, float]:
    """Pearson correlation between price and rating."""
    clean = products_df.dropna(subset=["current_price", "rating"])
    corr = clean["current_price"].corr(clean["rating"])
    return {"pearson_r": round(corr, 4)}


def most_reviewed_products(products_df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    """Top products by review count."""
    return (
        products_df.nlargest(top_n, "review_count")[
            ["id", "name", "brand", "category", "current_price", "rating", "review_count"]
        ]
        .reset_index(drop=True)
    )


def best_value_products(
    products_df: pd.DataFrame,
    min_reviews: int = 50,
    top_n: int = 20,
) -> pd.DataFrame:
    """Products with high rating and significant reviews (value score = rating × log(reviews))."""
    df = products_df[products_df["review_count"] >= min_reviews].copy()
    df["value_score"] = df["rating"] * np.log1p(df["review_count"])
    return (
        df.nlargest(top_n, "value_score")[
            ["id", "name", "brand", "category", "current_price",
             "discount_pct", "rating", "review_count", "value_score"]
        ]
        .round(3)
        .reset_index(drop=True)
    )


# ── Price History Analytics ───────────────────────────────────────────────────

def price_trend_for_product(
    history_df: pd.DataFrame, product_id: str
) -> pd.DataFrame:
    """Return chronological price time series for one product."""
    df = history_df[history_df["product_id"] == product_id].copy()
    df["scraped_at"] = pd.to_datetime(df["scraped_at"])
    return df.sort_values("scraped_at")[["scraped_at", "current_price", "discount_pct"]]


def category_price_over_time(
    history_df: pd.DataFrame, products_df: pd.DataFrame
) -> pd.DataFrame:
    """Weekly average price per category over time."""
    merged = history_df.merge(products_df[["id", "category"]], left_on="product_id", right_on="id")
    merged["week"] = pd.to_datetime(merged["scraped_at"]).dt.to_period("W").dt.start_time
    return (
        merged.groupby(["category", "week"])["current_price"]
        .mean()
        .round(2)
        .reset_index()
    )


# ── Full EDA Summary ──────────────────────────────────────────────────────────

def run_full_eda(
    products_df: pd.DataFrame,
    reviews_df: pd.DataFrame,
    history_df: pd.DataFrame,
) -> Dict[str, Any]:
    """Run all EDA computations and return results dict."""
    logger.info("Running full EDA pipeline…")

    results = {
        "brand_pricing":     brand_pricing_summary(products_df),
        "category_pricing":  category_pricing_summary(products_df),
        "discount_dist":     discount_distribution_bins(products_df),
        "rating_dist":       rating_distribution(products_df),
        "price_rating_corr": price_rating_correlation(products_df),
        "most_reviewed":     most_reviewed_products(products_df),
        "best_value":        best_value_products(products_df),
        "category_time":     category_price_over_time(history_df, products_df),
    }

    logger.info("EDA complete.")
    return results
