"""Recommend a bounded batch from a JSON snapshot. Never launch workers."""

import json
import sys
from graphlib import CycleError, TopologicalSorter
from pathlib import Path


def fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys():
        raise ValueError(f"expected an object containing {required}")
    extra = obj.keys() - set(required) - set(optional)
    if extra:
        raise ValueError(f"unknown fields: {sorted(extra)}")


def names(values):
    if not isinstance(values, list) or any(
        not isinstance(v, str) or not v or v.strip() != v for v in values
    ):
        raise ValueError("expected a list of nonempty names")
    if len(set(values)) != len(values):
        raise ValueError(f"duplicate names in {values}")
    return set(values)


def recommend(plan):
    fields(plan, ("max_parallel", "assignments_left", "tracks"))
    limit, remaining = plan["max_parallel"], plan["assignments_left"]
    if any(type(n) is not int or n < 0 for n in (limit, remaining)):
        raise ValueError("limits must be nonnegative integers")

    tracks = plan["tracks"]
    if not isinstance(tracks, dict) or not tracks:
        raise ValueError("tracks must be a nonempty object")
    names(list(tracks))
    needs, states, reads, writes = {}, {}, {}, {}
    for key, track in tracks.items():
        fields(track, ("writes",), ("needs", "state", "reads"))
        needs[key] = names(track.get("needs", []))
        if needs[key] - tracks.keys():
            raise ValueError(f"{key} has unknown prerequisites")
        reads[key] = names(track.get("reads", []))
        writes[key] = names(track["writes"])
        states[key] = track.get("state", "pending")
        if states[key] not in ("pending", "running", "accepted", "blocked"):
            raise ValueError(f"{key} has invalid state")

    try:
        order = list(TopologicalSorter(needs).static_order())
    except CycleError as error:
        raise ValueError(f"dependency cycle: {error.args[1]}") from error

    # Count the longest remaining chain through each track, ignoring blocked paths.
    blocked = set()
    waiting = {}
    for key in order:
        if states[key] == "blocked" or needs[key] & blocked:
            blocked.add(key)
        unmet = sorted(dep for dep in needs[key] if states[dep] != "accepted")
        if unmet and states[key] in ("running", "accepted"):
            raise ValueError(f"{key} has unmet prerequisites: {unmet}")
        if states[key] == "pending" and unmet:
            waiting[key] = unmet

    depth = dict.fromkeys(tracks, 1)
    for key in reversed(order):
        if key not in blocked:
            for dep in needs[key]:
                depth[dep] = max(depth[dep], depth[key] + 1)

    occupied = []

    def conflicts(key):
        return [other for other in occupied if
                writes[key] & (reads[other] | writes[other]) or
                reads[key] & writes[other]]

    for key in tracks:
        if states[key] == "running":
            clash = conflicts(key)
            if clash:
                raise ValueError(f"{key} conflicts with active tracks {clash}")
            occupied.append(key)

    free = min(remaining, max(0, limit - len(occupied)))
    start, held = [], {}
    for key in sorted(tracks, key=lambda k: -depth[k]):
        if states[key] != "pending" or key in waiting:
            continue
        clash = conflicts(key)
        if clash:
            held[key] = {"conflicts_with": clash}
        elif len(start) >= free:
            held[key] = "capacity"
        else:
            start.append(key)
            occupied.append(key)
    return {"start": start, "held": held, "waiting_for": waiting, "blocked": sorted(blocked)}


def unique_object(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate JSON key")
    return dict(pairs)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 scripts/plan.py PLAN.json")
    try:
        snapshot = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"),
                              object_pairs_hook=unique_object)
        print(json.dumps(recommend(snapshot), indent=2))
    except (OSError, ValueError) as error:
        sys.exit(f"invalid plan: {error}")
