"""Cron scraper: scrape the gym's route list, log what changed, remember the current state.

Run regularly (e.g. hourly via cron). Each run:
1. scrapes the current state of the wall,
2. diffs it against the previous scrape,
3. appends the differences to the changelog CSV,
4. saves the current scrape as the new baseline for the next run.
"""

import json
from pathlib import Path

from changelog import update_changelog
from climbing_routes import get_routes
from diff import diff_scrapes

BASE_DIR = Path(__file__).parent
STATE_FILE = BASE_DIR / "state.json"          # previous scrape, for the next diff
CHANGELOG_FILE = BASE_DIR / "changelog.csv"   # full change history


def load_previous_state():
    """Return the previous scrape (empty list on the very first run)."""
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return []


def save_state(routes):
    """Remember the current scrape so the next run can diff against it."""
    STATE_FILE.write_text(json.dumps(routes))


def main():
    current = get_routes()                    # 1. scrape the current state
    previous = load_previous_state()          #    what the wall looked like last time
    diff = diff_scrapes(previous, current)    # 2. what changed since then
    update_changelog(CHANGELOG_FILE, diff)    # 3. append to the changelog CSV
    save_state(current)                       # 4. save for the next run

    print(f"{len(current)} routes on the wall: "
          f"{len(diff['added'])} added, "
          f"{len(diff['removed'])} removed, "
          f"{len(diff['changed'])} modified")


if __name__ == "__main__":
    main()