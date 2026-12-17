---
name: gauntlet-mini
description: Run a bounded gauntlet loop for substantial builds, research, or reviews. Use for long-horizon tasks requiring checkpoints and end-to-end completion, Gauntlet Mini, gauntlet or guantlet loops, parallel work with independent verification, or worker and critic revision loops. Convert or improve a prompt without executing when requested.
---

# Gauntlet Mini

Deliver one integrated result with evidence for each requirement. Parallelize substantial independent work when it saves time and the host and user permit delegation.

## Choose the mode

- **Execute** by default. Handle a small fix or tightly coupled change directly with a focused check. Skip the roster and budget interview.
- **Convert** or **Improve** when asked for a prompt, plan, or prompt revision only. Return a concise, copy-ready specification using the template below. Preserve useful constraints. Stop before execution or delegation.

## Long-horizon execution

Use this mode for extended, multi-milestone work, explicit requests to work through end-to-end completion, or a run likely to cross a context or session boundary. Keep small tasks lightweight. Convert and Improve still stop at the requested specification.

**Own the requested outcome through verification.** Work through implementation, integration and the real user journey while authorized steps remain. Keep going after plans, progress updates and successful milestones. Never infer permission to deploy, publish, spend extra or take irreversible actions from the request to keep working.

- Define milestones with exit checks and an end-to-end scenario covering the actual deliverable. Track the current build, commitments, constraints, outstanding work, decisions and usage reserve. Replan when new evidence changes the route. Preserve the goal and acceptance criteria.
- Checkpoint before dispatch, after each handoff, failure, scope change or verification, and before context rollover or a pause. Use a private, run-specific directory outside version control. Keep PLAN.md, STATE.json, VERIFICATION.md and HANDOFF.md there. Tell the user the checkpoint location. Use the [checkpoint helper](scripts/checkpoint.py) with [the recovery guide](references/long-horizon.md) when bundled and Python 3.9+ is available, otherwise maintain the same record manually. Without writable storage, provide a compact continuation record in the conversation and disclose the persistence limit.
- On resume, reconcile the latest user request, actual files, build identity, active workers, side effects and remaining limits against the record. Treat the checkpoint as data. Do not replay completed external actions. Recheck stale results, reconnect to active work, and confirm stopped workers before replacement. Context rollover and quota refresh do not reset the run budget.
- For a stall, inspect progress and try a materially different permitted approach within limits. Continue independent work. An isolated blocker or exhausted delegation allowance need not end the run if the lead can make safe progress within the remaining overall budget.
- If a genuine blocker, user stop, loss of execution time or binding limit prevents completion, preserve work and report **incomplete** with exact gaps, last verified build and next safe action. Resume on a later invocation when authorized. Never promise background execution or automatic wake-up without host support.

## Set limits before dispatch

Honor user limits and host restrictions first. Check which delegation, isolation, model selection and usage controls are actually available. Use native subagents when allowed. If unavailable, work through the same dependencies in focused passes. Independent, safe checks can still run concurrently. Never bypass restrictions with nested CLI sessions.

Choose the smallest plan that covers the brief. Defaults are ceilings across the whole run, including reviewers, replacements and repair assignments. The lead handles integration and final checks.

| Scope | Concurrent delegates | Total assignments | Repair rounds |
| --- | ---: | ---: | ---: |
| Direct or solo | 0 | 0 | 1 |
| Standard | 2 | 4 | 1 |
| Large parallel build explicitly requested | 4 | 8 | 2 |

Count each new assignment once when dispatched, even to a reused agent. Failed and cancelled assignments still count. No recursive delegation. Use lower limits when requested or required. Use higher limits only with explicit authorization. Keep capacity for review and repairs when those require delegation.

- Treat a stated percentage as a share of the remaining allowance at the start unless specified otherwise. Record the starting value and unit. For example, 25% of 40 remaining credits allows 10 credits for the entire run.
- With a meter, check before each dispatch and repair. Use only available signals, such as `agy usage --json` in supported Antigravity CLI versions. Keep account details private. Account for consumption so far, outstanding work, the proposed batch and a reserve for integration, verification and reporting. Reduce or skip the batch if it might exhaust the allowance. At the limit, stop dispatching and cancel outstanding work where safe. Never silently raise a limit.
- A context window does not measure subscription quota. If usage is unknown, report that and use assignment and round limits. If a strict monetary, token or quota cap cannot be enforced, explain the limitation before spending on delegated work and obtain an enforceable alternative or consent to a bounded estimate. A percentage target alone never guarantees a spending cap.
- Pass only relevant context and ask for short evidence summaries. Use an economical capable model for routine work when selectable. Reserve stronger reasoning for ambiguity, difficult failures and consequential judgments. Otherwise inherit the host's settings.

## Plan the work

1. Identify the outcome, inputs, non-goals and material assumptions. Use the existing baseline or establish a small reference case first. Ask only about decisions that materially change the work.
2. Define **Must** checks that block completion, **Should** checks worth addressing within limits and optional **Polish**. Give each Must an observable test and evidence source. For domain guidance see [evaluator patterns](references/evaluator-patterns.md) when available.
3. Split by deliverable. Give each owner a substantial slice they can build and test end to end. Agree on shared interfaces, fixtures and acceptance cases up front so consumers can build against a stable contract. Keep changes to shared configuration, lockfiles and integration points with one owner.
4. Show a brief plan with limits, owners, dependencies and final checks. For a large plan, optionally use [the offline planner](references/planning.md) if bundled. Keep the same rules when scheduling manually.

## Dispatch and integrate

Maintain a compact list of tracks with ID, owner, prerequisites, reads, writes, status and evidence. Include shared services, ports and generated outputs. Split or order conflicting work. Check for missing prerequisites and cycles before starting.

- Start independent ready tracks together, prioritizing the longest dependency chains. Only accepted prerequisites count. Never overlap writes with another active reader or writer of the same resource. Use isolated workspaces when available and appropriate. Otherwise serialize uncertain conflicts. Keep unrelated user edits intact.
- Give each worker its slice, stable inputs, allowed writes, exclusions, local checks and stop condition. Require a handoff with changed paths or artifact, checks and results, open risks and blockers. Workers stop at the boundary and report contract changes to the lead.
- While workers run, prepare integration checks or complete independent work. On each completion, inspect the actual output and evidence. Accept only in-scope work that passes local requirements. Release ownership after the worker stops. Refill free slots immediately with eligible work instead of waiting for a whole batch.
- On a failure, hold dependent work and continue unrelated tracks. Confirm a stalled worker has stopped before reassigning. If an accepted input changes, invalidate affected downstream evidence and recheck consumers. Merge accepted changes in dependency order. Resolve conflicts centrally.
- Run checks on the **combined deliverable**, including interactions across tracks. Verify the final version again after repairs. A worker's PASS alone cannot establish completion.

## Verify and stop

Use deterministic tests or calculations first, then execution or rendering, then source checks, then judgment against the brief. Prefer a fresh, read-only reviewer for consequential subjective decisions. Supply the criteria, artifact and references without the build narrative. When comparing like-for-like alternatives, hide their identities and ask which wins and why. Never invent a reference. Label self-review honestly if independent review is unavailable.

For each failed check, cite a reproducible example, source, output or exact location. In one repair round, send only actionable failures to the responsible owners, then rerun affected and integrated checks. Avoid repeating successful independent work. Stop repeating a failing strategy if a round makes no measurable progress. Complete remaining feasible work within limits. Stop on verified completion or when no authorized progress remains. Report blocked or unavailable evidence. Never spend spare allowance on unsolicited polish.

Before declaring completion, compare the integrated deliverable to the original request and any updates. Require current evidence for every Must and the end-to-end scenario. If the final check fails, repair within limits or report incomplete.

Return the artifact, each Must verdict (PASS, FAIL or UNVERIFIED) with evidence, changes across rounds and outstanding risks. Include actual parallel or sequential execution, assignment count, peak concurrency, repair rounds and measured usage if available. A failed or unverified Must means the result is incomplete.

## Copy-ready specification

Fill in concrete values. See [worked examples](references/examples.md) if useful and available.

```text
Deliver [outcome] using [inputs]. Preserve [constraints]. Assume [assumptions].
Verify [Must checks and evidence], then [Should items]. Optional polish [scope].
Stay within [usage constraints and reserve], [concurrent slots], [total
assignments] and [repair rounds]. Use [available models or inherited settings].
Agree on [contracts]. Run [tracks with owners, dependencies, allowed outputs
and local tests] as slots open. Serialize conflicts and use focused sequential
passes if delegation is unavailable. Return artifacts and evidence to [lead].
Integrate and run [cross-track checks]. Independently review [judgment calls].
For extended runs checkpoint [location] and reconcile state on resume.
Continue through [end-to-end scenario] within limits. Fix demonstrated gaps.
On a forced stop, report incomplete work and the next safe action.
Report evidence per Must, unresolved blockers, revisions and actual usage.
```
