"""Changelog management: append scrape differences to a CSV history."""

import json
from pathlib import Path

import pandas as pd

COLUMNS = ["timestamp", "route_id", "change", "changes", "route"]


def update_changelog(csv_path, diff, when=None):
    """Append the differences in `diff` (output of diff_scrapes) to the changelog CSV.

    - The CSV file is created if it does not exist yet.
    - Each difference becomes one row: the timestamp of the scrape (hour precision),
      the route id, the change type ("added", "deleted", "modified"), and — for
      modified routes — a JSON object {field: [before, after]} of everything that
      changed.
    - Added and deleted rows also carry the full route as JSON, so the state at any
      past date can be rebuilt by reversing the changes recorded after that date
      (a deleted route is restorable, a modification is reversible from before/after).
    - Returns the full changelog as a DataFrame: the history up to now, augmented
      with this scrape's changes.
    """
    csv_path = Path(csv_path)
    if csv_path.exists():
        log = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    else:
        log = pd.DataFrame(columns=COLUMNS)

    stamp = (when if when is not None else pd.Timestamp.now()).floor("h")
    stamp = stamp.strftime("%Y-%m-%d %H:00")

    rows = []
    for route in diff["added"]:                        # newly set routes
        rows.append([stamp, route["id"], "added", "", json.dumps(route)])
    for route in diff["removed"]:                      # routes taken off the wall
        rows.append([stamp, route["id"], "deleted", "", json.dumps(route)])
    for entry in diff["changed"]:                      # routes whose properties changed
        rows.append([stamp, entry["id"], "modified", json.dumps(entry["changes"]), ""])

    log = pd.concat([log, pd.DataFrame(rows, columns=COLUMNS)], ignore_index=True)
    log.to_csv(csv_path, index=False)
    return log


if __name__ == "__main__":
    import copy

    from climbing_routes import get_routes
    from diff_routes import diff_scrapes

    log_path = "/tmp/opencode/changelog.csv"
    Path(log_path).unlink(missing_ok=True)             # start the demo from scratch

    scrape_1 = get_routes()
    log = update_changelog(log_path, diff_scrapes([], scrape_1))
    print(f"after first scrape: {len(log)} rows (file created)")

    scrape_2 = copy.deepcopy(scrape_1)                 # pretend it's a week later
    scrape_2.pop(0)                                    # one route taken down
    scrape_2.append({**copy.deepcopy(scrape_1[1]), "id": "99999"})   # one new route
    scrape_2[5]["grade"] = "Noir"                      # one regaded route
    log = update_changelog(log_path, diff_scrapes(scrape_1, scrape_2),
                           when=pd.Timestamp("2027-01-01 14:37"))
    print(f"after second scrape: {len(log)} rows\n")
    print(log.tail(3).to_string(index=False))