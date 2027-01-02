def diff_scrapes(old_routes, new_routes, ignore=("url",)):
    """Compare two scrapes (lists of route dicts) and return a dict with three keys:

    - "added":   routes in `new_routes` but not in `old_routes` (set since last scrape)
    - "removed": routes in `old_routes` but not in `new_routes` (taken off the wall)
    - "changed": routes present in both but with modified properties; each entry holds
                 the route id, the per-field changes {field: (before, after)}, and the
                 full before/after route dicts.

    Routes are matched by their "id" (the data-route attribute). The "url" field is
    ignored by default because it contains a cache hash that can change without the
    route itself changing.
    """
    old = {r["id"]: r for r in old_routes}
    new = {r["id"]: r for r in new_routes}

    added = [new[rid] for rid in new if rid not in old]
    removed = [old[rid] for rid in old if rid not in new]

    changed = []
    for rid, after in new.items():
        if rid not in old:
            continue
        before = old[rid]
        fields = (set(before) | set(after)) - set(ignore)
        changes = {f: (before.get(f), after.get(f)) for f in fields if before.get(f) != after.get(f)}
        if changes:
            changed.append({"id": rid, "changes": changes, "before": before, "after": after})

    return {"added": added, "removed": removed, "changed": changed}