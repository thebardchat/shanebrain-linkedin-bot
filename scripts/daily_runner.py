#!/usr/bin/env python3
"""
Daily scheduler runner — called by systemd timer at 7am.
Checks today's calendar and posts if scheduled.
"""

import logging
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [linkedin-bot] %(levelname)s %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(Path(__file__).parent.parent / "bot" / "daily_runner.log"),
    ],
)
logger = logging.getLogger(__name__)

from bot.config import CALENDAR_FILE
from bot.parser import get_todays_post
from bot.poster import post_file


def main():
    logger.info("ShaneBrain LinkedIn Bot — daily check")

    filepath = get_todays_post(CALENDAR_FILE)
    if not filepath:
        logger.info("No post scheduled for today. Done.")
        return

    if not filepath.exists():
        logger.error(f"Scheduled file missing: {filepath}")
        sys.exit(1)

    logger.info(f"Posting: {filepath.name}")
    try:
        result = post_file(filepath)
        logger.info(f"Posted successfully. ID: {result.get('post_id', 'unknown')}")
    except Exception as e:
        logger.error(f"Post failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
