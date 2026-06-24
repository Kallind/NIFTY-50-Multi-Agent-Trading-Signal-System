"""
Entry point for the NIFTY 50 Signal Agent.

Usage:
  python main.py            # Start scheduler (runs daily at 09:30 IST)
  python main.py --now      # Run immediately once and exit
"""

import argparse
import logging
import os
from dotenv import load_dotenv

# ── Load .env ─────────────────────────────────────────────────────────────────
load_dotenv()

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from config.settings import SCHEDULE_HOUR, SCHEDULE_MINUTE, SCHEDULE_TZ
from orchestrator import run_daily

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


def _check_env():
    missing = []
    for var in ("GROQ_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"):
        if not os.getenv(var):
            missing.append(var)
    if missing:
        log.error(f"Missing environment variables: {', '.join(missing)}")
        log.error("Copy .env.example → .env and fill in your keys.")
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description="NIFTY 50 Signal Agent")
    parser.add_argument(
        "--now", action="store_true",
        help="Run analysis immediately instead of waiting for schedule"
    )
    args = parser.parse_args()

    _check_env()

    if args.now:
        log.info("Running immediately (--now flag)…")
        run_daily()
        return

    # ── Scheduler ─────────────────────────────────────────────────────────────
    scheduler = BlockingScheduler(timezone=SCHEDULE_TZ)
    scheduler.add_job(
        run_daily,
        trigger=CronTrigger(
            hour=SCHEDULE_HOUR,
            minute=SCHEDULE_MINUTE,
            timezone=SCHEDULE_TZ,
        ),
        id="nifty50_daily",
        name="NIFTY 50 Daily Analysis",
        misfire_grace_time=300,   # allow 5-min late start
    )

    log.info(
        f"Scheduler started — will run daily at "
        f"{SCHEDULE_HOUR:02d}:{SCHEDULE_MINUTE:02d} IST. Press Ctrl+C to stop."
    )
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        log.info("Scheduler stopped.")


if __name__ == "__main__":
    main()
