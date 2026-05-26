#!/usr/bin/env python3
"""
run.py — PriceIQ Master Entry Point
====================================
Usage:
    python run.py pipeline          # Run full data pipeline
    python run.py dashboard         # Launch Streamlit dashboard
    python run.py report            # Generate business insights report
    python run.py scheduler         # Start automation scheduler
    python run.py all               # Pipeline + report (no dashboard)
"""

import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent


def cmd_pipeline():
    print("🔄  Running data pipeline…")
    from pipeline import run_pipeline
    run_pipeline(n_products=500, reviews_per_product=12, price_history_days=90)
    print("✅  Pipeline complete. Data saved to data/cleaned/")


def cmd_dashboard():
    print("🚀  Launching Streamlit dashboard…")
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        str(ROOT / "dashboard" / "app.py"),
        "--server.port", "8501",
        "--server.headless", "true",
    ])


def cmd_report():
    print("📄  Generating business insights report…")
    sys.path.insert(0, str(ROOT))
    from reports.generate_report import generate_insights_report
    generate_insights_report()

    print("🗺   Generating architecture diagram…")
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "gen_arch", ROOT / "reports" / "generate_architecture.py"
    )
    mod = importlib.util.load_from_spec(spec)
    spec.loader.exec_module(mod)

    print("✅  Reports saved to reports/")


def cmd_scheduler():
    print("⏰  Starting automation scheduler…")
    sys.path.insert(0, str(ROOT))
    from automation.scheduler import start_scheduler
    start_scheduler()


def cmd_all():
    cmd_pipeline()
    cmd_report()
    print("\n📊  All tasks complete. Run `python run.py dashboard` to open the dashboard.")


COMMANDS = {
    "pipeline":   cmd_pipeline,
    "dashboard":  cmd_dashboard,
    "report":     cmd_report,
    "scheduler":  cmd_scheduler,
    "all":        cmd_all,
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        sys.exit(1)
    COMMANDS[sys.argv[1]]()
