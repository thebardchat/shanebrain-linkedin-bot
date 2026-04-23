# ShaneBrain LinkedIn Bot — Deploy Guide

## Step 1 — Install dependencies

```bash
cd /mnt/shanebrain-raid/shanebrain-linkedin-bot
pip install -r requirements.txt --break-system-packages
```

---

## Step 2 — Create a LinkedIn Developer App

1. Go to: https://developer.linkedin.com/apps
2. Click **Create app**
3. Fill in:
   - App name: `ShaneBrain LinkedIn Bot`
   - LinkedIn Page: your personal profile URL
   - App logo: anything (can be ShaneBrain logo)
4. After creation, go to **Auth** tab:
   - Copy **Client ID** and **Client Secret**
   - Add Authorized Redirect URL: `http://localhost:8765/callback`
5. Go to **Products** tab:
   - Request access to **Share on LinkedIn** (instant, no review needed)
   - Request access to **Sign In with LinkedIn using OpenID Connect** (instant)

---

## Step 3 — Create your .env file

```bash
cp .env.example .env
nano .env
# Fill in LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET
```

---

## Step 4 — Run OAuth setup (one time)

This opens a browser, you approve, it prints your access token.

```bash
python scripts/setup_auth.py
```

Copy the two lines it prints into your `.env` file:
```
LINKEDIN_ACCESS_TOKEN=...
LINKEDIN_PERSON_URN=urn:li:person:...
```

Token lasts 60 days. When it expires, run `setup_auth.py` again.

---

## Step 5 — Test with a dry run

```bash
python scripts/post_now.py --dry-run posts/2026-04-23-concrete-fleet-ai.md
```

This prints what would be posted without sending anything.

---

## Step 6 — Post manually (first time)

```bash
python scripts/post_now.py posts/2026-04-23-concrete-fleet-ai.md
```

Check your LinkedIn profile — it should be live within seconds.

---

## Step 7 — Install the systemd timer (auto-post daily at 7am)

```bash
# Copy service files
sudo cp systemd/shanebrain-linkedin-bot.service /etc/systemd/system/
sudo cp systemd/shanebrain-linkedin-bot.timer /etc/systemd/system/

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable shanebrain-linkedin-bot.timer
sudo systemctl start shanebrain-linkedin-bot.timer

# Verify
sudo systemctl status shanebrain-linkedin-bot.timer
```

The timer fires every day at 7am and checks the post calendar. If today has a scheduled post, it sends it. If not, it does nothing.

---

## Day-to-day commands

```bash
# See what's scheduled
python scripts/post_now.py --list-scheduled

# Post today's scheduled item right now
python scripts/post_now.py --today

# Post a specific file
python scripts/post_now.py posts/2026-05-01-book-launch.md

# Dry run any file
python scripts/post_now.py --dry-run posts/2026-05-01-book-launch.md

# Check logs
tail -f bot/daily_runner.log
journalctl -u shanebrain-linkedin-bot.service -f
```

---

## Token renewal (every ~60 days)

```bash
python scripts/setup_auth.py
# Copy new LINKEDIN_ACCESS_TOKEN into .env
sudo systemctl restart shanebrain-linkedin-bot.timer
```

---

## Add new posts to the schedule

1. Write the post as a `.md` file in `/posts/` or `/github-feed/`
2. Add a row to `scheduler/post-calendar.md` table with the date and filename
3. Done — the bot picks it up automatically on that date
