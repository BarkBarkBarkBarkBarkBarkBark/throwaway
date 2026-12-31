# Agent and doctor audit

Windows, 2026-12-31. Codex CLI 0.180.0-alpha.5.1 and Copilot CLI 1.0.80.
The desktop and IDE clients may assemble different context. No transcript or
machine-specific account data is committed.

## Reproduce outside the checkout

Run in a new empty directory. Inspect the prompt locally because it can contain
personal instructions. Never upload raw prompts or logs.

```powershell
throwaway doctor --json
codex plugin list --marketplace openai-curated --json
codex debug prompt-input Hello
codex debug prompt-input --disable remote_plugin Hello
copilot plugin list
copilot skill list --json
```

The user policy is materialized from AGENTS.md to ~/.codex/AGENTS.md and
~/.copilot/copilot-instructions.md. The former matched the actual rendered
prompt. A new Copilot session reproduced the exact sentence after being given
only its opening words. This is partial evidence, not a full prompt capture.

Skills CLI 1.13.1 copied seven specialists into ~/.agents/skills. Each
directory below contains SKILL.md. The seven matched the sources by hash.

- diagnostics, discover-before-build, documentation, frontend-design,
  literature-review, scientific-computing, software-architecture.

Codex's ~/.codex/plugins/cache/openai-curated/superpowers/981b02c0/skills
contains the following 14 skills (manifest version 6.3.0).

- brainstorming, dispatching-parallel-agents, executing-plans,
  finishing-a-development-branch, receiving-code-review, requesting-code-review,
  subagent-driven-development, systematic-debugging, test-driven-development,
  using-git-worktrees, using-superpowers, verification-before-completion,
  writing-plans, writing-skills.

The installed and enabled local plugin was missing from the default rendered
prompt. On this workstation, disabling remote_plugin for one CLI process
exposed all 14. Disabling description omission alone did not. The remote
marketplace query timed out. The underlying client cause remains unconfirmed.
Use `codex --disable remote_plugin` for a local-plugin session. This can affect
other remote plugins. No global feature switch was changed.

Copilot initially listed only the seven inherited specialists and unrelated
plugins. After `copilot plugin marketplace add obra/superpowers-marketplace`
and `copilot plugin install superpowers@superpowers-marketplace`, the native
list reported 15 enabled plugin skills in
~/.copilot/installed-plugins/superpowers-marketplace/superpowers/skills.
It includes the same names plus diagnosing-superpowers, version 7.1.0.

## Trial evidence

Run `python tests/evaluate_skills.py` only when model usage is approved. Eight
ephemeral, read-only Codex sessions in separate empty directories use the CLI's
per-run skills.config exclusions and verify the resulting inventory. The
baseline disables both collections. Global guidance and built-in skills remain
common, so this is a skill ablation, not a factory-clean Codex baseline.
Two trials run concurrently. One observation per cell, no timing or cost
inference. Input includes cached tokens. Results are local JSON. Review code
before testing it. The runner never executes generated code.

| Collections | Median task input / output | Seconds | Lowercase input / output | Seconds |
|---|---:|---:|---:|---:|
| Neither | 17,226 / 186 | 7.4 | 17,138 / 6 | 4.3 |
| Superpowers | 17,593 / 178 | 11.4 | 17,505 / 6 | 5.5 |
| Throwaway | 17,370 / 183 | 7.5 | 15,030 / 6 | 6.6 |
| Both | 15,483 / 186 | 11.9 | 15,395 / 6 | 16.6 |

Each answer used statistics.median, a typed signature, named units and explicit
validation. Human assessment was a tie on those three readability criteria.
After inspection, each passed spike [1,2,1000], even [4,1,3,2], singleton
[-1], empty, NaN and infinity checks. Each negative returned only cobalt.
No confirmed skill reads in 4 positive or 4 negative runs. No demonstrated
incremental benefit or evidence that these correct results required a skill.

A second synthetic task asked about bounded logging in a Python desktop worker,
without naming skills. Copilot emitted skill(diagnostics) and a successful
tool.execution_complete. Codex tried diagnostics by default and also
systematic-debugging in a local-plugin trial. Shell events failed, including a
Windows process identity error. Attempted reads are not successful invocation.
The extra diagnostics task was outside the eight-run comparison.

## Orientation regression

Run `python tests/orientation_live.py` with the updated throwaway and copilot
commands on PATH. This opt-in model test passes only the orientation text in
a blank folder with custom instructions, shell and writes disabled. It joins
skill requests and successful completions by tool call ID and rejects failed
or repeated retrievals. This checks directed retrieval, not automatic selection.

The initial live run guessed a prefix and wasted a request. With exact names,
a fresh run using the orientation renderer with an unchecked health snapshot
retrieved using-superpowers and documentation once each, without other skill
requests (59.6 seconds end to end). A single run cannot establish future
latency. Ordinary doctor and status never launch paid behavioral evaluations.

## Why doctor remains small

Existing probes own health labels, timeouts and SQLite. The default tray
refresh checks services. The on-demand agent checks delegate inventory to
each native CLI, discard prompt bodies and report counts. Only matching
the two client formats to expected files and checking the fallback mode
requires application code. No skill loader, dashboard or telemetry service.

- [uv](https://docs.astral.sh/uv/reference/cli/) pip check and lock checks
  cover dependency consistency. Use uv tree --outdated, npm outdated and
  skills check for review. Keep updates in a branch and repeat the checks.
- [HTTPX](https://www.python-httpx.org/) already backs the Supabase SDK.
  Use its mock transport for tests. Existing bounded HTTP probes have
  integration-specific response checks that TCP reachability cannot replace.
- [unittest](https://docs.python.org/3/library/unittest.html) and Node tests
  cover the assertions. [pytest](https://github.com/pytest-dev/pytest/releases/tag/9.2.0)
  adds fixtures but no missing client inventory API.
- [psutil](https://github.com/giampaolo/psutil) is useful for resource
  metrics, not evidence of user sign-in. [Healthchecks](https://github.com/healthchecks/healthchecks/tree/v5.1)
  monitors scheduled jobs but would require an external heartbeat.
- [RotatingFileHandler](https://docs.python.org/3/library/logging.handlers.html)
  supports bounded logs. [structlog](https://github.com/hynek/structlog/tree/26.1.0)
  adds structured pipelines. Neither is necessary for the current single
  latest status record. Do not log client prompts.
- [Renovate](https://github.com/renovatebot/renovate) and
  [Dependabot](https://docs.github.com/en/code-security/dependabot) are
  future options for update PRs. Neither is enabled by this audit.

These alternatives were evaluated for scope, not benchmarked or installed.
Use throwaway libraries for exact package, capability and symbol lookups.
Reviewed public knowledge remains in standards/libraries.yaml. Personal
preference sync requires separately authorized storage and write policies.
The membership-only sync command cannot publish registries.
