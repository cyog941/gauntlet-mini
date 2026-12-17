# Scheduling a large run

Use the optional planner when there are enough dependencies to make manual tracking difficult. It reads a snapshot and prints recommendations. It never calls a model, runs a worker, edits the snapshot or measures quota. Python 3.9+ with the standard library is sufficient.

From the skill directory, try the [dashboard snapshot](dashboard.json).

```sh
python3 scripts/plan.py references/dashboard.json
```

Use a separate scratch copy for a live run. One lead maintains the snapshot.

- Set `max_parallel` to the allowed concurrent delegates. Set `assignments_left` to **new** assignments still affordable after reserving review, repair and final verification. Already dispatched jobs have already been deducted. Either limit can be zero.
- Each track needs a unique name and a `writes` list (empty for read-only). Optional `reads` and `needs` lists default to empty. Use `needs` for ordering, even if two tracks touch disjoint resources.
- Resource names are exact, case-sensitive labels. Assign the **same label** to overlapping files, directories, aliases, generated artifacts, stores or ports. The planner cannot infer that `src` includes `src/page.ts` or detect undeclared access. Two readers can share. A writer excludes every other reader or writer of that label.
- A track's `state` starts as `pending`. Review the recommended `start` list against actual host permissions, quota and ownership. Immediately mark dispatched tracks `running` and decrement `assignments_left` by the number started before planning again. Never run two schedulers on the same snapshot.
- After a worker stops and evidence passes, mark it `accepted`. Use `blocked` for stopped failures. Keep active workers marked running until stopped. For a repair, reset the affected track and downstream consumers to pending after stopping affected workers. Count the repair against the same limits.

The planner prefers longer dependency chains, breaking ties in input order. It lists ready work deferred by conflict or capacity under `held`, unmet prerequisites under `waiting_for`, and blocked tracks plus their descendants under `blocked`. An empty start list can mean wait, resolve a blocker or finish. Inspect states before drawing a conclusion.

## Dashboard walkthrough

The lead freezes the response schema and sample records. API, UI and import owners can now build and test separately. The first call recommends all three. If UI passes first, mark it accepted, keep the other two running and set assignments left to two. The next call recommends the keyboard audit immediately. End-to-end tests still need the API and importer.

If the importer fails a duplicate-row check, the audit can finish while end-to-end stays blocked. Use a reserved repair if available and rerun the affected checks. After integration the lead verifies that importing the fixture twice shows the same totals in the API and rendered dashboard. A passing keyboard audit cannot establish that.
