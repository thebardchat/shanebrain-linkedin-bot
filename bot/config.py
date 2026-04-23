import os
from pathlib import Path

ROOT = Path(__file__).parent.parent

LINKEDIN_CLIENT_ID = os.getenv("LINKEDIN_CLIENT_ID", "")
LINKEDIN_CLIENT_SECRET = os.getenv("LINKEDIN_CLIENT_SECRET", "")
LINKEDIN_ACCESS_TOKEN = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
LINKEDIN_PERSON_URN = os.getenv("LINKEDIN_PERSON_URN", "")  # urn:li:person:XXXXX

POSTS_DIR = ROOT / "posts"
GITHUB_FEED_DIR = ROOT / "github-feed"
CALENDAR_FILE = ROOT / "scheduler" / "post-calendar.md"
LOG_FILE = ROOT / "bot" / "post_log.jsonl"

LINKEDIN_API_BASE = "https://api.linkedin.com/v2"
OAUTH_REDIRECT_URI = "http://localhost:8765/callback"
OAUTH_SCOPES = ["openid", "profile", "w_member_social"]
