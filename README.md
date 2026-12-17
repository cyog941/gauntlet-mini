![Gauntlet Mini • Work in parallel. Resume with evidence.](assets/gauntlet.svg)

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#try-it">Try it</a> ·
  <a href="#long-horizon-runs">Resume a run</a> ·
  <a href="#usage-controls">Usage controls</a> ·
  <a href="references/examples.md">Examples</a>
</p>

**Gauntlet Mini** helps **Codex, Claude Code and Antigravity CLI** finish jobs that span multiple files, workers or sessions. Set a limit on parallel work and retries. Come back to a record of what passed, what failed and where to pick up.

> **Example** · You ask for CSV import. The API, interface and importer pass their own tests. Then the agent imports the same file twice in a browser and finds 24 rows where there should be 12. It sends the duplicate bug back for repair and checks the final count against the API.

[See the example report](#example-report) · [Read the skill](SKILL.md) · [MIT license](LICENSE)

## Install

One Git clone installs the skill. The agent you already use runs it. No extra service or API key is required.

**Codex and Antigravity CLI** share one installation.

```sh
git clone https://github.com/cyog941/gauntlet-mini.git ~/.agents/skills/gauntlet-mini
```

**Claude Code** uses its own skills directory.

```sh
git clone https://github.com/cyog941/gauntlet-mini.git ~/.claude/skills/gauntlet-mini
```

Open a new session in your project. Type the invocation in the interactive prompt, followed by your task.

| Client | Invoke | Official guides |
| --- | --- | --- |
| Codex | `$gauntlet-mini` | [Skills](https://developers.openai.com/codex/skills/) · [Subagents](https://developers.openai.com/codex/subagents/) |
| Antigravity CLI | `/gauntlet-mini` in `agy` | [Skills](https://antigravity.google/docs/skills/) · [Subagents](https://antigravity.google/docs/subagents/) |
| Claude Code | `/gauntlet-mini` | [Skills](https://code.claude.com/docs/en/skills) · [Subagents](https://code.claude.com/docs/en/sub-agents) |

<details>
<summary>Updating, migrating or installing for just one project</summary>

For a project-only install, clone into `.agents/skills/gauntlet-mini/` for Codex and Antigravity CLI or `.claude/skills/gauntlet-mini/` for Claude Code. If Antigravity loads an older copy, check for a higher-priority skill under `~/.gemini/config/skills/gauntlet-mini/`.

- Existing Git installs can run `git pull --ff-only` inside the skill directory. Review local modifications first.
- The old Codex prompt and Gemini CLI TOML command were separate copies. Install the native skill above. After verifying discovery, retire any obsolete copies you installed at `~/.codex/prompts/gauntlet-mini.md` or `~/.gemini/commands/gauntlet-mini.toml`. Antigravity CLI uses the skill directly.
- Another skills client can load the same directory. For a prompt-only host such as a custom assistant, copy the body of [SKILL.md](SKILL.md) after the frontmatter. All essential instructions work without the linked references.

</details>

## Try it

Start with a read-only review in an existing project. Use `/` in place of `$` for Claude Code or Antigravity CLI.

```text
$gauntlet-mini Review the current branch against the default branch.
Check for regressions and missing tests in parallel with at most two workers.
Report only findings you can back up with a file location or a failing check.
Leave the files unchanged.
```

For a larger build, give the agent an outcome it can verify and a place to save progress.

```text
$gauntlet-mini Add CSV import to the dashboard. Work through end-to-end
verification. Run independent work in parallel with at most three workers
at once and five assignments total. Save checkpoints in
~/.local/state/gauntlet-mini/dashboard-01.
Verify keyboard navigation and prove that importing the same file twice
leaves both the API total and the visible row count unchanged.
```

The lead agrees on a sample CSV and a response schema. That lets three substantial pieces start together. As each piece passes, the next eligible task can start immediately.

| Work | Ready when | Evidence to collect |
| --- | --- | --- |
| API, UI and importer | The contract is stable | Matching responses, rendered states and row counts |
| Keyboard audit | The UI passes | Every action is reachable with visible focus |
| Integration test | All three pieces pass | Two imports yield the same total in the API and browser |

## Example report

An illustrative handoff after fixing the duplicate import might look like this.

```text
Dashboard CSV import  ·  build 42

PASS  Import twice     12 rows after each import
PASS  API and browser  Both show 12 rows
PASS  Keyboard         Tab and Enter complete the import

Repair   The importer now skips previously imported rows.
Recheck  The lead repeated the full flow on the integrated build.
```

A missing required check leaves the run incomplete. [Try the checkpoint walkthrough](references/long-horizon.md) to see how the helper records those results.

**Want just the plan?** Ask for “a copy-ready gauntlet prompt only” to skip execution.

## Long-horizon runs

An extended run can span multiple milestones or sessions. The lead keeps going while authorized work remains, records blockers and preserves the next safe action before a pause.

| Checkpoint | What survives a session change |
| --- | --- |
| `PLAN.md` | Goal, required checks and dependencies |
| `STATE.json` | Current work, ownership, history and remaining assignments and repairs |
| `VERIFICATION.md` | Evidence for each requirement on the integrated build |
| `HANDOFF.md` | Open workers, decisions, blockers and next action |

Keep the run directory and the working files in persistent, private storage. To continue in a new session, point your agent at both.

```text
$gauntlet-mini Resume the dashboard run from ~/.local/state/gauntlet-mini/dashboard-01
in this project. Reconcile the checkpoint with current files and active workers.
Keep the remaining limits and continue through end-to-end verification.
```

**A checkpoint cannot wake an agent.** Your host must be running to continue. The skill can maintain the record manually. The [checkpoint helper](scripts/checkpoint.py) also enforces recorded assignment and repair limits and rejects completion when required checks are missing, failing or from different builds. The lead supplies and verifies the evidence.

[Walk through a complete save and resume example →](references/long-horizon.md)

## Usage controls

| Default scope | Concurrent delegates | Total assignments | Repair rounds |
| --- | ---: | ---: | ---: |
| Direct or solo | 0 | 0 | 1 |
| Standard | 2 | 4 | 1 |
| Explicitly requested large parallel build | 4 | 8 | 2 |

Each new delegated assignment counts, including retries and reviews. The lead reserves capacity for integration and final verification. Resuming a checkpoint preserves the remaining limits. When delegation is unavailable, the lead works sequentially.

For a strict spending cap, use host-enforced limits that cover every worker. Assignment counts cannot guarantee a particular token or dollar cost. The lead reports unknown usage when the host provides no reliable meter.

## Explore the workflow

- [Scheduling guide](references/planning.md) · Check resource conflicts, dependencies and available capacity.
- [Evaluator patterns](references/evaluator-patterns.md) · Choose evidence for software, research, design, spreadsheets and writing.
- [Worked examples](references/examples.md) · Adapt the skill for a product launch, research report or accessibility audit.

<details>
<summary>See a landing page review with evidence</summary>

A fictional product's press claims need sources. Its signup flow needs a working browser test. This earlier example shows both kinds of evidence.

![Landing page comparison showing unsupported press claims and an evidence checklist](assets/demo/receipts.png)

</details>

## Development

Both optional tools use Python 3.9+ and the standard library. Run the example planner and offline tests from the repository root.

```sh
python3 scripts/plan.py references/dashboard.json
python3 -m unittest discover -s tests -v
```

[MIT](LICENSE). Inspired by Matt Shumer's gauntlet loop, [RoboNuggets' skill](https://github.com/robonuggets/gauntlet-loop) and Anthropic's [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents).
