"""database/insert_data.py
Bulk-load cleaned CSV data into PostgreSQL.
Handles brand/category lookups, upserts, and price-history insertion.

Usage:
    python database/insert_data.py                  # load from data/cleaned/
    python database/insert_data.py --dry-run        # validate only, no DB writes
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from datetime import datetime

import pandas as pd
from loguru import logger
from sqlalchemy.orm import Session

sys.path.insert(0, str(Path(__file__).parent.parent))

from database.db import (
    SessionLocal, init_db,
    Product, Brand, Category, Review, PriceHistory, ScrapeJob,
    upsert_product,
)
from utils.config import config

CLEAN_DIR = Path("data/cleaned")


# ── Helpers ───────────────────────────────────────────────────────────────────

def _get_or_create_brand(session: Session, name: str) -> int:
    """Return brand.id, creating the record if it doesn't exist."""
    slug = name.lower().replace(" ", "-").replace("/", "-")[:120]
    brand = session.query(Brand).filter_by(slug=slug).first()
    if not brand:
        brand = Brand(name=name[:120], slug=slug)
        session.add(brand)
        session.flush()
    return brand.id


def _get_or_create_category(session: Session, name: str) -> int:
    """Return category.id, creating the record if it doesn't exist."""
    slug = name.lower().replace(" ", "-")[:120]
    cat = session.query(Category).filter_by(slug=slug).first()
    if not cat:
        cat = Category(name=name[:120], slug=slug)
        session.add(cat)
        session.flush()
    return cat.id


# ── Loaders ───────────────────────────────────────────────────────────────────

def load_products(session: Session, df: pd.DataFrame, dry_run: bool = False) -> int:
    """Upsert products and record price history. Returns inserted/updated count."""
    logger.info(f"Loading {len(df)} products…")
    count = 0

    for _, row in df.iterrows():
        brand_name = str(row.get("brand") or "Unknown").strip()
        cat_name   = str(row.get("category") or "Other").strip()

        if not dry_run:
            brand_id = _get_or_create_brand(session, brand_name)
            cat_id   = _get_or_create_category(session, cat_name)

        product_data = {
            "id":             str(row["id"]),
            "name":           str(row["name"])[:500],
            "brand_id":       brand_id if not dry_run else None,
            "category_id":    cat_id   if not dry_run else None,
            "current_price":  float(row["current_price"]) if pd.notna(row.get("current_price")) else None,
            "original_price": float(row["original_price"]) if pd.notna(row.get("original_price")) else None,
            "discount_pct":   float(row["discount_pct"]) if pd.notna(row.get("discount_pct")) else None,
            "rating":         float(row["rating"]) if pd.notna(row.get("rating")) else None,
            "review_count":   int(row["review_count"]) if pd.notna(row.get("review_count")) else None,
            "product_url":    str(row["product_url"]),
            "platform":       str(row.get("platform", "amazon_in")),
        }

        if not dry_run:
            upsert_product(session, product_data)
        count += 1

        if count % 100 == 0:
            logger.info(f"  … {count}/{len(df)} products processed")
            if not dry_run:
                session.commit()

    if not dry_run:
        session.commit()

    logger.info(f"Products loaded: {count}")
    return count


def load_reviews(session: Session, df: pd.DataFrame, dry_run: bool = False) -> int:
    """Insert reviews (skip if product_id not found). Returns inserted count."""
    logger.info(f"Loading {len(df)} reviews…")
    count = 0
    skipped = 0

    for _, row in df.iterrows():
        pid = str(row["product_id"])

        if not dry_run:
            exists = session.get(Product, pid)
            if not exists:
                skipped += 1
                continue

        review = Review(
            product_id        = pid,
            reviewer_name     = str(row.get("reviewer_name", "") or "")[:200],
            review_title      = str(row.get("review_title", "") or ""),
            review_text       = str(row.get("review_text", "") or ""),
            review_rating     = float(row["review_rating"]) if pd.notna(row.get("review_rating")) else None,
            verified_purchase = bool(row.get("verified_purchase", False)),
            helpful_votes     = int(row["helpful_votes"]) if pd.notna(row.get("helpful_votes")) else 0,
            sentiment_label   = str(row.get("sentiment_label", "") or "") or None,
            sentiment_score   = float(row["sentiment_score"]) if pd.notna(row.get("sentiment_score")) else None,
            subjectivity      = float(row["subjectivity"]) if pd.notna(row.get("subjectivity")) else None,
        )

        # review_date
        if pd.notna(row.get("review_date")):
            try:
                review.review_date = pd.to_datetime(row["review_date"]).date()
            except Exception:
                pass

        if not dry_run:
            session.add(review)
        count += 1

        if count % 500 == 0:
            logger.info(f"  … {count} reviews inserted")
            if not dry_run:
                session.commit()

    if not dry_run:
        session.commit()

    logger.info(f"Reviews loaded: {count} (skipped {skipped} orphans)")
    return count


def load_price_history(session: Session, df: pd.DataFrame, dry_run: bool = False) -> int:
    """Bulk-insert price history records."""
    logger.info(f"Loading {len(df)} price history records…")
    count = 0

    for _, row in df.iterrows():
        ph = PriceHistory(
            product_id     = str(row["product_id"]),
            current_price  = float(row["current_price"])  if pd.notna(row.get("current_price"))  else None,
            original_price = float(row["original_price"]) if pd.notna(row.get("original_price")) else None,
            discount_pct   = float(row["discount_pct"])   if pd.notna(row.get("discount_pct"))   else None,
        )
        if pd.notna(row.get("scraped_at")):
            try:
                ph.scraped_at = pd.to_datetime(row["scraped_at"])
            except Exception:
                pass

        if not dry_run:
            session.add(ph)
        count += 1

        if count % 1000 == 0:
            logger.info(f"  … {count} history rows inserted")
            if not dry_run:
                session.commit()

    if not dry_run:
        session.commit()

    logger.info(f"Price history loaded: {count}")
    return count


# ── Main ──────────────────────────────────────────────────────────────────────

def run_insertion(dry_run: bool = False) -> None:
    """End-to-end DB insertion pipeline."""
    logger.info(f"DB insertion starting (dry_run={dry_run}) → {config.db_url.split('@')[-1]}")

    products_path = CLEAN_DIR / "products.csv"
    reviews_path  = CLEAN_DIR / "reviews.csv"
    history_path  = CLEAN_DIR / "price_history.csv"

    for p in [products_path, reviews_path, history_path]:
        if not p.exists():
            raise FileNotFoundError(f"Required file not found: {p}. Run pipeline.py first.")

    # ── Init DB schema (idempotent) ────────────────────────────────────────
    if not dry_run:
        init_db()

    # ── Load DataFrames ───────────────────────────────────────────────────
    products_df = pd.read_csv(products_path)
    reviews_df  = pd.read_csv(reviews_path)
    history_df  = pd.read_csv(history_path)

    logger.info(f"Loaded CSVs: {len(products_df)} products, "
                f"{len(reviews_df)} reviews, {len(history_df)} history rows")

    if dry_run:
        logger.info("[DRY RUN] Validation only — no DB writes.")
        null_ids = products_df["id"].isna().sum()
        dup_ids  = products_df["id"].duplicated().sum()
        logger.info(f"  Products: {len(products_df)} rows, {null_ids} null IDs, {dup_ids} duplicate IDs")
        null_pid = reviews_df["product_id"].isna().sum()
        logger.info(f"  Reviews: {len(reviews_df)} rows, {null_pid} null product_ids")
        logger.info("[DRY RUN] Validation complete.")
        return

    # ── Log scrape job ────────────────────────────────────────────────────
    session = SessionLocal()
    job = ScrapeJob(
        platform="pipeline",
        category="all",
        keyword="bulk_load",
        products_found=len(products_df),
        reviews_found=len(reviews_df),
        status="running",
        started_at=datetime.utcnow(),
    )
    session.add(job)
    session.commit()

    try:
        n_products = load_products(session, products_df)
        n_reviews  = load_reviews(session, reviews_df)
        n_history  = load_price_history(session, history_df)

        job.products_found = n_products
        job.reviews_found  = n_reviews
        job.pages_scraped  = 0
        job.status         = "success"
        job.finished_at    = datetime.utcnow()
        session.commit()

        logger.info(
            f"Insertion complete ✓\n"
            f"  Products:      {n_products:,}\n"
            f"  Reviews:       {n_reviews:,}\n"
            f"  Price history: {n_history:,}"
        )

    except Exception as exc:
        job.status        = "failed"
        job.error_message = str(exc)[:2000]
        job.finished_at   = datetime.utcnow()
        session.commit()
        logger.error(f"Insertion failed: {exc}")
        raise

    finally:
        session.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Load cleaned CSV data into PostgreSQL")
    parser.add_argument("--dry-run", action="store_true", help="Validate only; no DB writes")
    args = parser.parse_args()
    run_insertion(dry_run=args.dry_run)
