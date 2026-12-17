# Working through interruptions

A milestone is a checkpoint. The run ends successfully when the integrated result satisfies the request and the lead verifies the end-to-end scenario on that result. For software, exercise a real user journey. For a report, open the delivered export, follow the citations and reconcile its central calculation.

## What to save

Use one lead writer and a new private directory per run. Prefer a location outside the repository that persists across sessions. Share only the relevant slice with a worker. Exclude credentials, private source data, account details and raw transcripts. Keep the underlying artifacts accessible as well. Saving a path does not preserve the file it names.

| File | What a fresh session needs |
| --- | --- |
| `PLAN.md` | Goal, acceptance checks, milestones and dependencies |
| `STATE.json` | Track ownership and status, remaining assignments and repairs, changes and current results |
| `VERIFICATION.md` | Build identity, requirement verdicts, evidence and final journey |
| `HANDOFF.md` | Open workers, blockers, limits, decisions and the next concrete action |

Maintain these manually or use the optional helper below. If storage is unavailable, put the equivalent summary in chat before pausing. Checkpoint after material changes and before context rollover. Capture outstanding launches and external effects before a transition that could leave their status ambiguous.

## A complete example

Run these commands from the skill directory using Python 3.9+. This rehearsal records illustrative results for the [dashboard plan](dashboard.json). For real work supply your own [plan](planning.md), actual worker identifiers, evidence and build ID. The helper never launches a worker, runs a test, inspects your code or measures your account.

```sh
run=$(mktemp -d)/dashboard
python3 scripts/checkpoint.py "$run" init references/dashboard.json \
  --goal "Import CSV into the dashboard" --repairs 1 \
  --must "Duplicate safety" --must "Keyboard navigation"

python3 scripts/checkpoint.py "$run" start api ui import --owner "api=A, ui=B, import=C"
python3 scripts/checkpoint.py "$run" accept ui "UI states rendered on fixture 42"
python3 scripts/checkpoint.py "$run" start audit --owner D
python3 scripts/checkpoint.py "$run" note "Fixture 42. Check A, C and D before more work. Reserve final verification."
```

Save the actual value of `$run` for the next session. A temporary directory is suitable for this rehearsal only. For a durable run use a persistent path such as `$HOME/.local/state/gauntlet-mini/dashboard-01`. The run directory must be new. Keep the placeholder build and evidence below only for this rehearsal. Use `status` to recover an existing run.

```sh
python3 scripts/checkpoint.py "$run" status
python3 scripts/checkpoint.py "$run" accept api "Response matched fixture 42"
python3 scripts/checkpoint.py "$run" accept import "Duplicate row test passed"
python3 scripts/checkpoint.py "$run" accept audit "All controls reachable by Tab"
python3 scripts/checkpoint.py "$run" start end-to-end --owner E
python3 scripts/checkpoint.py "$run" accept end-to-end "Browser import passed"

python3 scripts/checkpoint.py "$run" check "Duplicate safety" PASS build-42 "Two imports produced 12 rows"
python3 scripts/checkpoint.py "$run" check "Keyboard navigation" PASS build-42 "Tab and Enter completed the flow"
python3 scripts/checkpoint.py "$run" finish build-42 "Lead imported twice in browser and reconciled 12 rows with API"
```

## Rules for live runs

- **Dispatch.** Use only eligible delegates. Record each assignment at dispatch. Count a failed launch conservatively. A serial lead can use `start api --lead` when no worker is active and the prerequisites pass. This consumes no delegated assignment. All other limits still apply.
- **Handoff.** Use `note "…"` to replace the current lead summary with the constraints, usage, changed paths, outstanding side effects, decisions and next step. Prior notes remain in history. Treat notes as potentially stale. Only the JSON file is authoritative for helper state. Each update replaces it atomically. The three Markdown views regenerate on `status`. Never edit generated views or run concurrent writers.
- **Interruptions.** Inspect the current brief, workspace, actual worker status, last output and metered usage first. A running record may be stale. Reconnect or check whether the work landed before issuing a replacement. If status is unknown, hold affected resources. Avoid repeating pushes, messages or purchases. Continue independent work.
- **Recovery.** Once a failed worker has stopped, record `block api "contract mismatch"`. Use `repair api --reason "fix the response shape"` for a bounded retry. List multiple affected roots in one repair round. Stop and reconcile their active consumers first. This resets those tracks and downstream consumers to pending, clears integrated evidence and preserves unrelated work and spent assignments.
- **Replanning.** To add a newly discovered prerequisite for completion, use `extend extra.json` with a map of new track IDs, for example `{"audit2":{"needs":["ui"],"writes":[]}}`. Existing IDs and limits stay intact. Record changes to the brief in the handoff. Check any additional requirements explicitly before finishing.
- **Verification.** Use `PASS`, `FAIL` or `UNVERIFIED` with evidence after all tracks are accepted. Identify the exact integrated artifact, including uncommitted changes. A check on a different build clears old verdicts. If results are stale, record `UNVERIFIED` for the current build immediately. The helper trusts supplied evidence. Only record `finish` after personally verifying the complete flow.
- **Limits.** The helper tracks assignment and repair counts. The lead enforces time, quota, consent and progress limits. If blocked, record the reason, remaining work and exact recovery condition. Resume only when the host is running and the condition has been resolved.
