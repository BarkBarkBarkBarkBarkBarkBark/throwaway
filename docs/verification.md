# Verification record

Windows, 2026-12-30. No Backstage server, hosted MCP changes, or cloud resources
were needed.

| Check | Result |
| --- | --- |
| Locked verification toolchain | Node 24.15.0 and `npm ci --ignore-scripts`; the clean install reported zero vulnerabilities. |
| Portable configuration | `just check`: four tests passed. Checked Agent Skills frontmatter, both Backstage descriptors with the upstream validator (including missing-owner rejection), tool/library registry shape, and local/CI template commands. |
| Fresh Git project | With Vercel `skills` 1.13.1, installed `software-architecture` alone, then all seven specialists twice; their installed copies matched source. `skills use` resolved just the requested skill into an activation prompt. The copied headless fixture preserved the authoritative result when a stale write was rejected and a client mutated its own snapshot. |
| Recipes | `just install` and `just update` installed and reapplied the seven specialists. No global skills were written. |
| Native Codex discovery | Codex CLI 0.180.0 `debug prompt-input` saw the canonical `AGENTS.md` guidance and specialist skill metadata in a fresh Git project. In a short, disposable `CODEX_HOME`, the native plugin installer also installed unchanged Superpowers 7.1.0 from the reviewed upstream commit; its TDD skill and the local architecture skill appeared together. |
| Native Codex explicit activation | In the same fresh Git project, `codex exec` with `$software-architecture` and a loopback-only Responses test endpoint sent both the canonical instructions and the full skill body. The endpoint did not produce a model response. This verifies explicit attachment, not automatic activation or model compliance. |
| Native Copilot discovery | `skills` wrote to the shared Codex/Copilot location. Copilot CLI 1.0.80 reported that `plugins list` was unavailable, including with `--experimental`. Native discovery and activation were not verified; use the target client's instruction/skill inventory and a synthetic task in a fresh signed-in session. |
| Other platforms and hosted checks | macOS/Linux checks are configured in CI but were not run here. No private EXP checkout was uploaded; its pinned local observations and remote access gap are in [EXP source review](exp-source-review.md). |

## GitHub CLI discovery benchmark (2026-12-31)

Three separate agents received only public task requirements and the
`discover-before-build` workflow, not the reference repository names. Each
ran live repository, code, and web searches and reviewed pinned public
sources. No candidate was installed or executed. The configuration suite
passed all four checks, and explicit activation returned the CLI workflow.

| Task | Reference hits in top 3 | Source-supported must-have fit | Elapsed | Model input (cache reads) / output |
| --- | ---: | ---: | ---: | ---: |
| Browser CSV: incremental quoted CSV, worker or browser stream | 1/2 | 3/3 | 77.1 s | 491,804 (442,820) / 6,702 |
| Go terminal: concurrent multiline progress on Windows | 2/2 | 2/3 | 84.8 s | 488,073 (466,150) / 7,907 |
| Python watchers: recursive Windows/Linux events and clean stop | 2/2 | 2/3 | 76.6 s | 510,571 (487,318) / 8,365 |

**Scoring:** Recall@3 was 5/6 (83%) against the two preselected references per
task, not against all potentially relevant repositories. All six were found
before shortlisting. Relevance was 7/9 (78%) by the task must-haves and
reviewed evidence; unknown or conditional must-haves did not count as full
matches. Elapsed time is the agent's shell start-to-end interval. Token counts
are summed across model calls from local per-agent telemetry, including
repeated context; cache reads are shown separately, not added to input.
These are not billing figures or a comparison against an MCP baseline.

| Task | Ranked shortlist with representative pinned evidence | Decision |
| --- | --- | --- |
| Browser CSV | [mholt/PapaParse](https://github.com/mholt/PapaParse/blob/c2a4dc1d00b894c362dc4687db11f28a6253df93/papaparse.js), [kamiazya/web-csv-toolbox](https://github.com/kamiazya/web-csv-toolbox/blob/1cf90da2f3cc6fbaa7d933323dc23d0e50426734/src/parser/api/binary/parseBinaryStreamToStream.ts), [uhop/stream-csv-as-json](https://github.com/uhop/stream-csv-as-json/blob/e3a3676b76cefa1d1417da768e638981939dad52/src/web/parser.js) | Adopt Papa Parse for a worker-based upload or Web CSV Toolbox for browser stream backpressure. The other reference, [adaltas/node-csv](https://github.com/adaltas/node-csv/blob/89c558c019cfb46e588277538030013210669d33/packages/csv-parse/lib/stream.js), was found but not shortlisted: its separate stream implementation imports `node:stream/web`. |
| Go terminal | [vbauerster/mpb](https://github.com/vbauerster/mpb/blob/e599a06cd980fad430c6e1c38f9531ac5c90c0be/progress.go), [cheggaaa/pb](https://github.com/cheggaaa/pb/blob/a38af32eb1541750625aa80cb853665f9f26e738/v3/pool_win.go), [fortio/progressbar](https://github.com/fortio/progressbar/blob/68d6a86cb81086621e7565b9f7e08326919f4b9f/progressbar.go) | Adopt `mpb` if Go 1.26 is acceptable; test a plain logging fallback for redirected output. Fortio's multiline mode requires ANSI support. |
| Python watchers | [gorakhargosh/watchdog](https://github.com/gorakhargosh/watchdog/blob/c012432bec2fa7c1301a1a47c4a87adac0f97bac/src/watchdog/observers/api.py), [samuelcolvin/watchfiles](https://github.com/samuelcolvin/watchfiles/blob/e74b8fc7d8d9e35c3b6bb88af0aef5ea82ee815e/watchfiles/main.py), [yyds-fast/yyds-fswatch](https://github.com/yyds-fast/yyds-fswatch/blob/5abb3c95ca69a385c54c43ac02ab6630469b6727/yyds_fswatch/watcher.py) | Adopt Watchdog for an explicit stop/join lifecycle. The third candidate's timed Windows joins left clean shutdown uncertain. |

Repository and web searches supplied most viable leads. Web search found
Papa Parse and watchfiles; dependency and documentation links led to
`notify-rs/notify`, `uhop/stream-chain`, and `fortio/multicurl`. The code
search trials hit malformed queries, sparse results, a projection error, and
HTTP 403 rate limits. The corrected `gh search code` projection and pinned
file retrieval passed on the public `octocat/Hello-World` control. These
limits did not justify a custom backend, and this benchmark did not establish
runtime compatibility or a token-saving percentage.
