"""Persist one lead's long-running plan. No worker, shell or model calls."""

import argparse
import json
import os
from pathlib import Path
import tempfile

if __package__:
    from .plan import names, recommend, unique_object
else:
    from plan import names, recommend, unique_object


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def write(path, text):
    # The JSON file is authoritative even if rendering a later view fails.
    tmp = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                      dir=path.parent, delete=False)
    try:
        with tmp:
            tmp.write(text)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


def initialize(args):
    plan = read(args.plan)
    recommend(plan)
    require(all(t.get("state", "pending") == "pending" for t in plan["tracks"].values()),
            "init requires a fresh plan")
    require(args.repairs >= 0, "negative repair limit")
    names(args.must)
    return {
        "version": 1, "goal": args.goal, "plan": plan,
        "assignments": plan["assignments_left"], "repairs_left": args.repairs,
        "checks": dict.fromkeys(args.must), "build": None, "final": None,
        "notes": {}, "handoff": "", "history": [],
    }


def state_of(track):
    return track.get("state", "pending")


def invalidate(run):
    run.update(build=None, final=None, checks=dict.fromkeys(run["checks"]))


def update(run, args):
    plan = run["plan"]
    tracks = plan["tracks"]
    cmd = args.command
    ids = getattr(args, "tracks", [])
    require(names(ids) <= tracks.keys(), "unknown track")
    ready = recommend(plan)
    if cmd == "start":
        if args.lead:
            require(len(ids) == 1 and not any(state_of(t) == "running" for t in tracks.values()),
                    "lead pass requires one track and no active workers")
            require(state_of(tracks[ids[0]]) == "pending" and ids[0] not in ready["waiting_for"],
                    "lead track must be pending with accepted prerequisites")
        else:
            require(not any(state_of(t) == "running" and run["notes"][k] == "lead"
                            for k, t in tracks.items()), "lead pass still active")
            require(set(ids) <= set(ready["start"]), f"choose from {ready['start']}")
            plan["assignments_left"] -= len(ids)
        for key in ids:
            tracks[key]["state"] = "running"
            run["notes"][key] = "lead" if args.lead else "worker " + args.owner
    elif cmd in ("accept", "block"):
        key = ids[0]
        require(state_of(tracks[key]) == "running", "track must be running")
        tracks[key]["state"] = "accepted" if cmd == "accept" else "blocked"
        run["notes"][key] = args.evidence
    elif cmd == "repair":
        require(run["repairs_left"] > 0, "repair limit reached")
        require(all(state_of(tracks[k]) in ("accepted", "blocked") for k in ids),
                "repair only stopped, accepted or blocked tracks")
        affected = set(ids)
        while True:
            consumers = {k for k, t in tracks.items() if affected.intersection(t.get("needs", []))}
            if consumers <= affected:
                break
            affected.update(consumers)
        require(not any(state_of(tracks[k]) == "running" for k in affected),
                "reconcile active consumers first")
        for key in affected:
            tracks[key]["state"] = "pending"
            run["notes"].pop(key, None)
        run["repairs_left"] -= 1
        invalidate(run)
    elif cmd in ("check", "finish"):
        require(all(state_of(t) == "accepted" for t in tracks.values()),
                "accept all tracks before integrated verification")
        if cmd == "check":
            require(args.must in run["checks"], "unknown required check")
            if args.build != run["build"]:
                invalidate(run)
            run["final"] = None
            run["build"] = args.build
            run["checks"][args.must] = [args.verdict, args.evidence]
        else:
            require(args.build == run["build"] and all(
                result and result[0] == "PASS" for result in run["checks"].values()
            ), "every required check must pass on this build")
            run["final"] = args.evidence
    elif cmd == "extend":
        extra = read(args.file)
        require(isinstance(extra, dict) and extra and not extra.keys() & tracks.keys(),
                "supply new track IDs only")
        require(all(state_of(t) == "pending" for t in extra.values()), "new tracks must be pending")
        tracks.update(extra)
        invalidate(run)
    elif cmd == "note":
        run["handoff"] = args.text
    recommend(plan)
    run["history"].append({k: v for k, v in vars(args).items() if k not in ("directory", "file")})


def render(run):
    plan = run["plan"]
    result = recommend(plan)
    if any(state_of(track) == "running" and run["notes"][key] == "lead"
           for key, track in plan["tracks"].items()):
        result["start"] = []
    outline = ["# " + run["goal"], "", "## Required checks", ""]
    outline.extend("- " + key for key in run["checks"])
    outline += ["", "## Tracks", ""]
    handoff = ["# Handoff", "", run["goal"], "", "Complete" if run["final"] else "Incomplete", "",
               f"Remaining delegate assignments: {plan['assignments_left']} of {run['assignments']}",
               f"Remaining repair rounds: {run['repairs_left']}", ""]
    for key, track in plan["tracks"].items():
        needs = ", ".join(track.get("needs", [])) or "none"
        outline.append(f"- {key} (requires {needs})")
        handoff.append(f"- {key} [{state_of(track)}] {run['notes'].get(key, '')}")
    if run["final"]:
        handoff += ["", f"Verified build: {run['build']}", run["final"]]
    else:
        handoff += ["", "Reconcile running work before dispatch. Check current usage.",
                    "Eligible delegates: " + (", ".join(result["start"]) or "none"),
                    "Last lead note: " + (run["handoff"] or "none")]
    evidence = ["# Verification", "", f"Integrated build: {run['build'] or 'unverified'}", ""]
    for key, check in run["checks"].items():
        verdict, detail = check or ("UNVERIFIED", "")
        evidence.append(f"- {key} [{verdict}] {detail}")
    evidence += ["", "End-to-end evidence: " + (run["final"] or "pending")]
    return {"PLAN.md": outline, "HANDOFF.md": handoff, "VERIFICATION.md": evidence}


def nonempty(value):
    if not value.strip():
        raise argparse.ArgumentTypeError("provide a nonempty value")
    return value.strip()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path, help="dedicated local run directory")
    commands = cli.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init")
    init.add_argument("plan", type=Path)
    init.add_argument("--goal", required=True, type=nonempty)
    init.add_argument("--must", action="append", required=True, type=nonempty)
    init.add_argument("--repairs", type=int, default=1)
    start = commands.add_parser("start")
    start.add_argument("tracks", nargs="+")
    who = start.add_mutually_exclusive_group(required=True)
    who.add_argument("--owner", type=nonempty)
    who.add_argument("--lead", action="store_true")
    for name in ("accept", "block"):
        stop = commands.add_parser(name)
        stop.add_argument("tracks", nargs=1)
        stop.add_argument("evidence", type=nonempty)
    repair = commands.add_parser("repair")
    repair.add_argument("tracks", nargs="+")
    repair.add_argument("--reason", required=True, type=nonempty)
    check = commands.add_parser("check")
    check.add_argument("must")
    check.add_argument("verdict", choices=["PASS", "FAIL", "UNVERIFIED"])
    for parser in (check, commands.add_parser("finish")):
        parser.add_argument("build", type=nonempty)
        parser.add_argument("evidence", type=nonempty)
    commands.add_parser("extend").add_argument("file", type=Path)
    commands.add_parser("note").add_argument("text", type=nonempty)
    commands.add_parser("status")
    args = cli.parse_args()
    root = args.directory
    path = root / "STATE.json"
    try:
        if args.command == "init":
            run = initialize(args)
            root.mkdir(mode=0o700, parents=True, exist_ok=False)
        else:
            run = read(path)
            require(run["version"] == 1, "unsupported checkpoint version")
            if args.command != "status":
                update(run, args)
        views = render(run)
        if args.command != "status":
            write(path, json.dumps(run, indent=2) + "\n")
        for filename, lines in views.items():
            write(root / filename, "\n".join(lines) + "\n")
        print("\n".join(views["HANDOFF.md"] + [""] + views["VERIFICATION.md"]))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
