import re
from pathlib import Path
from datetime import date


def parse_post_file(filepath: Path) -> str:
    """Read a markdown post file, strip the BOT disclaimer header, return clean text."""
    text = filepath.read_text().strip()

    # Remove the BOT disclaimer line and the --- separator beneath it
    lines = text.splitlines()
    clean_lines = []
    skip_next_separator = False
    for i, line in enumerate(lines):
        if "This is ShaneBrain BOT" in line:
            skip_next_separator = True
            continue
        if skip_next_separator and line.strip() == "---":
            skip_next_separator = False
            continue
        skip_next_separator = False
        clean_lines.append(line)

    return "\n".join(clean_lines).strip()


def parse_calendar(calendar_file: Path) -> dict[str, Path]:
    """
    Parse the post calendar markdown table.
    Returns {date_str: Path} mapping, e.g. {"2026-04-23": Path("posts/...")}
    Date is extracted from the filename (YYYY-MM-DD-*.md pattern).
    """
    root = calendar_file.parent.parent
    schedule = {}
    text = calendar_file.read_text()

    # Find any table row containing a posts/ or github-feed/ .md file
    file_pattern = re.compile(r"\|\s*((posts|github-feed)/(\d{4}-\d{2}-\d{2})-[^\s|]+\.md)\s*\|")
    for match in file_pattern.finditer(text):
        rel_path = match.group(1)
        date_str = match.group(3)
        filepath = root / rel_path
        schedule[date_str] = filepath

    return schedule


def get_todays_post(calendar_file: Path, today: date | None = None) -> Path | None:
    """Return the post file scheduled for today, or None."""
    if today is None:
        today = date.today()
    schedule = parse_calendar(calendar_file)
    return schedule.get(today.isoformat())
