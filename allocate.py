"""Auditable small-scale cryostat slot allocation with fairness limits."""
import argparse
import itertools
import json
from pathlib import Path


def solve(data):
    slots = data["slots"]
    requests = data["requests"]
    groups = data["groups"]
    if not slots or len(slots) != len(set(slots)) or not 1 <= len(requests) <= 15:
        raise ValueError("Expect unique slots and 1..15 requests")
    if len({r["id"] for r in requests}) != len(requests):
        raise ValueError("Request IDs must be unique")
    for r in requests:
        if r["group"] not in groups or r["value"] < 0 or not set(r["available"]) <= set(slots):
            raise ValueError("Invalid request")
    if any(v < 0 for v in groups.values()):
        raise ValueError("Group caps must be nonnegative")
    best = None
    options = [[None] + [slot for slot in slots if slot in r["available"]] for r in requests]
    for choices in itertools.product(*options):
        used = [s for s in choices if s is not None]
        if len(used) != len(set(used)):
            continue
        counts = {g: sum(s is not None and r["group"] == g for r, s in zip(requests, choices)) for g in groups}
        if any(counts[g] > groups[g] for g in groups):
            continue
        value = sum(r["value"] for r, s in zip(requests, choices) if s is not None)
        # First maximize scientific value, then minimize allocation imbalance.
        imbalance = max(counts.values()) - min(counts.values())
        score = (value, -imbalance, tuple("" if s is None else s for s in choices))
        if best is None or score > best[0]:
            best = (score, choices, counts)
    return {"total_value": best[0][0], "group_counts": best[2],
            "allocations": [{"request": r["id"], "group": r["group"], "slot": s}
                            for r, s in zip(requests, best[1]) if s is not None],
            "rejected": [r["id"] for r, s in zip(requests, best[1]) if s is None]}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("instance", nargs="?", default=str(Path(__file__).with_name("example.json")))
    args = p.parse_args()
    print(json.dumps(solve(json.loads(Path(args.instance).read_text())), indent=2))
