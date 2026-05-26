"""pipeline.py — Master pipeline: generate → clean → analyse → export CSVs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
from loguru import logger

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from scraper.data_generator import generate_products, generate_reviews, generate_price_history
from data.cleaner import run_cleaning_pipeline
from analysis.sentiment import analyse_reviews_df
from analysis.eda import run_full_eda


DATA_DIR = Path("data")
CLEAN_DIR = DATA_DIR / "cleaned"
RAW_DIR   = DATA_DIR / "raw"

for d in [CLEAN_DIR, RAW_DIR]:
    d.mkdir(parents=True, exist_ok=True)


def run_pipeline(
    n_products: int = 500,
    reviews_per_product: int = 12,
    price_history_days: int = 90,
) -> dict:
    """End-to-end pipeline. Returns dict of DataFrames."""

    # ── 1. Generate / Scrape ──────────────────────────────────────────────────
    logger.info("Step 1 — Generating synthetic e-commerce data…")
    raw_products = generate_products(n_products)
    raw_reviews  = generate_reviews(raw_products, reviews_per_product)
    raw_history  = generate_price_history(raw_products, price_history_days)
    logger.info(f"  Generated: {len(raw_products)} products, "
                f"{len(raw_reviews)} reviews, {len(raw_history)} history records")

    # ── Save raw ─────────────────────────────────────────────────────────────
    pd.DataFrame(raw_products).to_csv(RAW_DIR / "raw_products.csv", index=False)
    pd.DataFrame(raw_reviews).to_csv(RAW_DIR / "raw_reviews.csv", index=False)
    pd.DataFrame(raw_history).to_csv(RAW_DIR / "raw_price_history.csv", index=False)
    logger.info("  Raw CSVs saved.")

    # ── 2. Clean ──────────────────────────────────────────────────────────────
    logger.info("Step 2 — Cleaning and preprocessing…")
    products_df, reviews_df = run_cleaning_pipeline(raw_products, raw_reviews)
    history_df = pd.DataFrame(raw_history)
    history_df["scraped_at"] = pd.to_datetime(history_df["scraped_at"])

    # ── 3. Sentiment Analysis ─────────────────────────────────────────────────
    logger.info("Step 3 — Sentiment analysis…")
    reviews_df = analyse_reviews_df(reviews_df)

    # ── 4. EDA ────────────────────────────────────────────────────────────────
    logger.info("Step 4 — EDA…")
    eda = run_full_eda(products_df, reviews_df, history_df)

    # ── 5. Save clean outputs ────────────────────────────────────────────────
    logger.info("Step 5 — Saving clean CSVs…")
    products_df.to_csv(CLEAN_DIR / "products.csv", index=False)
    reviews_df.to_csv(CLEAN_DIR / "reviews.csv", index=False)
    history_df.to_csv(CLEAN_DIR / "price_history.csv", index=False)

    for name, df in eda.items():
        if isinstance(df, pd.DataFrame):
            df.to_csv(CLEAN_DIR / f"eda_{name}.csv", index=False)
        elif isinstance(df, dict):
            with open(CLEAN_DIR / f"eda_{name}.json", "w") as f:
                json.dump(df, f)

    logger.info(f"  All outputs saved to {CLEAN_DIR}")
    logger.info("Pipeline complete ✓")

    return {
        "products":    products_df,
        "reviews":     reviews_df,
        "history":     history_df,
        "eda":         eda,
    }


if __name__ == "__main__":
    run_pipeline()
