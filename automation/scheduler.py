"""automation/scheduler.py — APScheduler-based pipeline automation."""

from __future__ import annotations

import sys
from pathlib import Path
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from loguru import logger

sys.path.insert(0, str(Path(__file__).parent.parent))


def run_daily_pipeline():
    """Full daily scrape + clean + analyse cycle."""
    logger.info(f"[Scheduler] Daily pipeline started at {datetime.utcnow().isoformat()}")
    try:
        from pipeline import run_pipeline
        run_pipeline(n_products=500, reviews_per_product=12, price_history_days=90)
        logger.info("[Scheduler] Daily pipeline completed successfully.")
    except Exception as exc:
        logger.error(f"[Scheduler] Pipeline failed: {exc}")


def run_hourly_price_check():
    """Lightweight price-only refresh."""
    logger.info(f"[Scheduler] Hourly price check at {datetime.utcnow().isoformat()}")
    # In production: scrape prices only and upsert price_history table
    logger.info("[Scheduler] Price check done.")


def start_scheduler():
    scheduler = BlockingScheduler(timezone="Asia/Kolkata")

    # Full pipeline: daily at 02:00 IST
    scheduler.add_job(
        run_daily_pipeline,
        CronTrigger(hour=2, minute=0),
        id="daily_pipeline",
        name="Full Daily Pipeline",
        misfire_grace_time=3600,
    )

    # Price check: every 6 hours
    scheduler.add_job(
        run_hourly_price_check,
        CronTrigger(hour="*/6", minute=30),
        id="price_check",
        name="6-Hour Price Check",
        misfire_grace_time=600,
    )

    logger.info("Scheduler started. Jobs:")
    for job in scheduler.get_jobs():
        logger.info(f"  • {job.name} — next run: {job.next_run_time}")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped.")


if __name__ == "__main__":
    start_scheduler()
