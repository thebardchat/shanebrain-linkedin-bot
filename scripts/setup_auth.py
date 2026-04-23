#!/usr/bin/env python3
"""
One-time LinkedIn OAuth setup.
Run this once to get your access token, then add it to your .env file.

Usage:
    python scripts/setup_auth.py
"""

import os
import sys
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from bot.config import (
    LINKEDIN_CLIENT_ID,
    LINKEDIN_CLIENT_SECRET,
    OAUTH_REDIRECT_URI,
    OAUTH_SCOPES,
)

AUTH_URL = "https://www.linkedin.com/oauth/v2/authorization"
TOKEN_URL = "https://www.linkedin.com/oauth/v2/accessToken"

_auth_code = None


class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global _auth_code
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)

        if "code" in params:
            _auth_code = params["code"][0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"<h2>Auth complete. You can close this tab.</h2>")
        else:
            self.send_response(400)
            self.end_headers()
            error = params.get("error_description", ["unknown error"])[0]
            self.wfile.write(f"<h2>Auth failed: {error}</h2>".encode())

    def log_message(self, *args):
        pass  # silence request logs


def main():
    if not LINKEDIN_CLIENT_ID or not LINKEDIN_CLIENT_SECRET:
        print("ERROR: Set LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET in your .env first.")
        sys.exit(1)

    params = {
        "response_type": "code",
        "client_id": LINKEDIN_CLIENT_ID,
        "redirect_uri": OAUTH_REDIRECT_URI,
        "scope": " ".join(OAUTH_SCOPES),
        "state": "shanebrain_linkedin_bot",
    }
    url = f"{AUTH_URL}?{urllib.parse.urlencode(params)}"

    print(f"\nOpening LinkedIn auth in browser...")
    print(f"If it doesn't open, visit:\n  {url}\n")
    webbrowser.open(url)

    print("Waiting for LinkedIn callback on localhost:8765...")
    server = HTTPServer(("localhost", 8765), CallbackHandler)
    server.handle_request()

    if not _auth_code:
        print("ERROR: No auth code received.")
        sys.exit(1)

    # Exchange code for token
    resp = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "authorization_code",
            "code": _auth_code,
            "redirect_uri": OAUTH_REDIRECT_URI,
            "client_id": LINKEDIN_CLIENT_ID,
            "client_secret": LINKEDIN_CLIENT_SECRET,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=15,
    )
    resp.raise_for_status()
    data = resp.json()

    access_token = data.get("access_token")
    expires_in = data.get("expires_in", 0)

    if not access_token:
        print(f"ERROR: No access token in response: {data}")
        sys.exit(1)

    # Fetch person URN
    user_resp = requests.get(
        "https://api.linkedin.com/v2/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=10,
    )
    user_resp.raise_for_status()
    sub = user_resp.json().get("sub", "")
    person_urn = f"urn:li:person:{sub}"

    print("\n" + "="*60)
    print("SUCCESS. Add these to your .env file:")
    print("="*60)
    print(f"LINKEDIN_ACCESS_TOKEN={access_token}")
    print(f"LINKEDIN_PERSON_URN={person_urn}")
    print(f"\nToken expires in: {expires_in // 86400} days")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
