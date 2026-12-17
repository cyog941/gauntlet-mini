# Gauntlet Mini

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

An agent skill for **Claude Code, Codex and Antigravity CLI**. Split large jobs into independently testable pieces, run ready work in parallel, then verify the combined result. Small jobs stay with one agent.

One [SKILL.md](SKILL.md) defines the workflow. Your agent provides the workers, tools and usage controls. No API keys, background service or Python installation are required for the skill itself.

## Install

Installation paths and invocation syntax checked against the December 2026 documentation linked below.

### Codex and Antigravity CLI

Both tools discover personal skills in the same directory. Run this once even if you use both.

```sh
git clone https://github.com/cyog941/gauntlet-mini.git ~/.agents/skills/gauntlet-mini
```

Open a new session in your project.

| Client | Invoke in the interactive prompt | Documentation |
| --- | --- | --- |
| Codex | `$gauntlet-mini` followed by your task | [Skills](https://developers.openai.com/codex/skills/) · [Subagents](https://developers.openai.com/codex/subagents/) |
| Antigravity CLI | Start `agy`, then use `/gauntlet-mini` followed by your task | [CLI](https://antigravity.google/docs/cli/) · [Skills](https://antigravity.google/docs/skills/) · [Subagents](https://antigravity.google/docs/subagents/) |

For a project-only installation, use `.agents/skills/gauntlet-mini/` in the project instead. If Antigravity loads an older copy, check for a higher-priority skill under `~/.gemini/config/skills/gauntlet-mini/`.

### Claude Code

```sh
git clone https://github.com/cyog941/gauntlet-mini.git ~/.claude/skills/gauntlet-mini
```

Start a new session and enter `/gauntlet-mini` followed by your task. See [Claude Code skills](https://code.claude.com/docs/en/skills) and [subagents](https://code.claude.com/docs/en/sub-agents).

### Upgrading or using another host

- Existing Git installs can run `git pull --ff-only` inside the skill directory. Review local modifications first.
- The old Codex prompt and Gemini CLI TOML command were separate copies. Install the native skill above. After verifying discovery, retire any obsolete copies you installed at `~/.codex/prompts/gauntlet-mini.md` or `~/.gemini/commands/gauntlet-mini.toml`. Antigravity CLI uses the skill directly.
- Another skills client can load the same directory. For a prompt-only host such as a custom assistant, copy the body of [SKILL.md](SKILL.md) after the frontmatter. All essential instructions work without the linked references.

## Try it

In Codex, for example, enter the following in the chat prompt.

> $gauntlet-mini Add CSV import to the dashboard. Use parallel subagents for independent work, at most three at once and five assignments total. Keep one repair round. Verify duplicate imports, keyboard navigation and matching totals across the API and UI.

For a specification without execution, ask “Convert this into a gauntlet prompt only” or “Improve this existing gauntlet prompt.”

## How a large run works

First the lead agrees on a schema, fixture and acceptance checks. Then each worker takes a whole testable piece. The lead owns shared configuration and integration.

| Track | Can start when | Evidence |
| --- | --- | --- |
| API | Contract is stable | Response matches fixture |
| UI | Contract is stable | Loading, error and success states render |
| Importer | Contract is stable | Importing twice preserves row counts |
| Keyboard audit | UI passes | All actions reachable with visible focus |
| End-to-end test | API, UI and importer pass | Imported totals appear in the dashboard |

The keyboard audit can start while the importer is still running. A failed importer blocks the end-to-end test. The lead checks evidence, routes only the failed work back for repair and verifies the merged result before reporting success.

The [optional planner](references/planning.md) checks dependencies, resource conflicts, free slots and remaining assignments. Try it from this repository with Python 3.9 or later.

```sh
python3 scripts/plan.py references/dashboard.json
```

It recommends work. The host agent decides what it can actually launch. When delegation is unavailable or disallowed, the lead uses sequential passes and reports that limitation.

## Usage and quality

Concurrency limits how many delegates run at once. Total assignments limit how many times work can be dispatched, including reviews and retries. A repair round can contain several assignments.

| Default scope | Concurrent delegates | Total assignments | Repair rounds |
| --- | ---: | ---: | ---: |
| Direct or solo | 0 | 0 | 1 |
| Standard | 2 | 4 | 1 |
| Explicitly requested large parallel build | 4 | 8 | 2 |

These ceilings apply across the run. You can lower them in your request. The lead reserves time and usage for final verification and stops early on success or stalled progress. Model selection depends on host capabilities.

**Assignment limits cannot guarantee a token, dollar or subscription cap.** For a strict cap, use host-enforced limits covering all workers. The skill checks available usage signals and reports unknown consumption when no meter exists. Context space and remaining account quota are different measurements. In Antigravity CLI 1.5.32, `agy usage --json` reports account quota. Use it for planning only, since other sessions can draw from the same account.

Quality checks start with tests, execution and sources. For subjective work, a fresh reviewer can compare anonymous alternatives against a real reference. Without one, the reviewer uses the written acceptance criteria. Missing proof leaves a required check unverified.

See [worked examples](references/examples.md) and [evaluator patterns](references/evaluator-patterns.md). This earlier landing-page demonstration illustrates why the evidence matters. A fictional product's press claims need sources just as much as its signup flow needs testing.

![Landing page comparison showing unsupported press claims and an evidence checklist](assets/demo/receipts.png)

## Development and credit

Run `python3 -m unittest discover -s tests -v` from the repository root. The tests run offline without launching agents.

[MIT](LICENSE). Inspired by Matt Shumer's gauntlet loop, [RoboNuggets' skill](https://github.com/robonuggets/gauntlet-loop) and Anthropic's [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents).
