#!/usr/bin/env python3
"""
Manual CLI to post a specific file to LinkedIn immediately.

Usage:
    python scripts/post_now.py posts/2026-04-23-concrete-fleet-ai.md
    python scripts/post_now.py --dry-run posts/2026-04-23-concrete-fleet-ai.md
    python scripts/post_now.py --today          # post whatever is on today's calendar
    python scripts/post_now.py --list-scheduled  # show full post calendar
"""

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

from bot.config import CALENDAR_FILE
from bot.parser import get_todays_post, parse_calendar, parse_post_file
from bot.poster import post_file


def main():
    parser = argparse.ArgumentParser(description="ShaneBrain LinkedIn Bot — manual post CLI")
    parser.add_argument("file", nargs="?", help="Path to post markdown file")
    parser.add_argument("--dry-run", action="store_true", help="Print post content without sending")
    parser.add_argument("--today", action="store_true", help="Post whatever is scheduled for today")
    parser.add_argument("--list-scheduled", action="store_true", help="Show full post calendar")
    args = parser.parse_args()

    if args.list_scheduled:
        schedule = parse_calendar(CALENDAR_FILE)
        if not schedule:
            print("No posts found in calendar.")
            return
        print("\nScheduled posts:")
        for date_str, path in sorted(schedule.items()):
            exists = "✓" if path.exists() else "✗ MISSING"
            print(f"  {date_str}  {exists}  {path.name}")
        return

    if args.today:
        filepath = get_todays_post(CALENDAR_FILE)
        if not filepath:
            print("No post scheduled for today.")
            return
        print(f"Posting today's scheduled post: {filepath.name}")
    elif args.file:
        filepath = Path(args.file)
        if not filepath.is_absolute():
            filepath = Path(__file__).parent.parent / filepath
    else:
        parser.print_help()
        return

    if not filepath.exists():
        print(f"ERROR: File not found: {filepath}")
        sys.exit(1)

    if args.dry_run:
        print(f"\n--- DRY RUN: {filepath.name} ---")
        print(parse_post_file(filepath))
        print("--- end ---")
        return

    print(f"Posting: {filepath.name}")
    result = post_file(filepath, dry_run=False)
    print(f"Posted. LinkedIn post ID: {result.get('post_id', 'unknown')}")


if __name__ == "__main__":
    main()
