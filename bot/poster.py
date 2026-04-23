import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import requests

from bot.config import (
    LINKEDIN_ACCESS_TOKEN,
    LINKEDIN_API_BASE,
    LINKEDIN_PERSON_URN,
    LOG_FILE,
)
from bot.parser import parse_post_file

logger = logging.getLogger(__name__)


def get_person_urn(access_token: str) -> str:
    """Fetch the authenticated user's person URN via the userinfo endpoint."""
    resp = requests.get(
        "https://api.linkedin.com/v2/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=10,
    )
    resp.raise_for_status()
    sub = resp.json().get("sub")
    if not sub:
        raise ValueError(f"No 'sub' in userinfo response: {resp.json()}")
    return f"urn:li:person:{sub}"


def post_to_linkedin(text: str, access_token: str = "", person_urn: str = "") -> dict:
    """Post text content to LinkedIn. Returns the API response dict."""
    token = access_token or LINKEDIN_ACCESS_TOKEN
    urn = person_urn or LINKEDIN_PERSON_URN

    if not token:
        raise ValueError("LINKEDIN_ACCESS_TOKEN not set")
    if not urn:
        urn = get_person_urn(token)

    payload = {
        "author": urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {"text": text},
                "shareMediaCategory": "NONE",
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
        },
    }

    resp = requests.post(
        f"{LINKEDIN_API_BASE}/ugcPosts",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "X-Restli-Protocol-Version": "2.0.0",
        },
        json=payload,
        timeout=15,
    )
    resp.raise_for_status()

    post_id = resp.headers.get("x-restli-id", "unknown")
    result = {"post_id": post_id, "status": resp.status_code}
    logger.info(f"Posted successfully: {post_id}")
    return result


def post_file(filepath: Path, dry_run: bool = False) -> dict:
    """Parse a post file and send it to LinkedIn. Log the result."""
    text = parse_post_file(filepath)
    if not text:
        raise ValueError(f"No content parsed from {filepath}")

    if dry_run:
        print(f"\n--- DRY RUN: would post ---\n{text}\n--- end ---\n")
        return {"dry_run": True, "file": str(filepath), "chars": len(text)}

    result = post_to_linkedin(text)
    _log_post(filepath, text, result)
    return result


def _log_post(filepath: Path, text: str, result: dict) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "file": str(filepath),
        "chars": len(text),
        "result": result,
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")
