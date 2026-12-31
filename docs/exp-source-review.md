# EXP source review

Reviewed 2026-12-30. `git status --short` returned no changes in the
neighboring checkout. The source pins and paths below refer to its tracked
commit `369380fe8a90d2fee4b1aa1fbf4a3a3ea9461fc6`. **Observed** means inspected
at that local commit, not exercised in an EXP runtime. The bootstrap's earlier
pin `4e9bde826ce4d45f1963be72bbacb7f5293b8982` is not in the local object
database, and GitHub MCP returned 404 for it, the local HEAD, and the repository's
main ref. The remote provenance and comparison to the earlier pin are blocked;
a 404 is not proof of nonexistence. No EXP code or personal settings were copied.

| Convention | Status | Local source anchors |
| --- | --- | --- |
| Component IDs, ownership, one writer, intended vs. implemented; coordination and material-change approval | Observed policy and source mapping | `AGENTS.md`, `development_directive.md`, `neural-workstation.components-2.yaml:65,456` |
| Headless backend lifecycle, internal read-window adapter, pure numerical functions and UI-owned layout preferences | Observed design and mapped implementation; not every proposed API exists | `docs/architecture/0007-headless-ownership.md`, `docs/OWNERSHIP.md`, `backend/recordings.py`, `frontend/src/DockedWorkspace.tsx:27` |
| React/TypeScript/Vite; Dockview lifecycle; native button wrapper and Radix select/slider adapters | Observed | `package.json:45`, `docs/DEPENDENCIES.md:47,53`, `frontend/src/DockedWorkspace.tsx:14,36`, `frontend/src/controls/UIControls.tsx:3,11,56` |
| Dense dark control tokens, keyboard focus, hover/focus help, long-label containment | Observed visual patterns, not universal defaults | `frontend/src/controls/controls.css:1,2,4,5`, `frontend/src/ContextHelp.tsx:30`, `frontend/tests/ui-controls.spec.ts` |
| Logging queue (512), rotation (10 MiB/four backups), INFO default, 64 KiB/500-line tail and bounded viewer | Observed; dynamic verbosity and production-wide quotas/redaction remain proposed standards | `backend/diagnostics.py:23,24,28`, `backend/log_api.py:9,54`, `frontend/src/LogsPanel.tsx:8,24,28`, `neural-workstation.components-2.yaml:624` |
| Bounded waveform cache, worker, invalidation, multiresolution reads | Observed; 32 MiB is an eviction target with a retained last tile, not a measured memory ceiling | `frontend/src/waveform/cache.ts:3,14,22,27,32`, `backend/waveform_pyramid.py`, `docs/benchmarks/waveforms.md` |
| Explicit, repo-bound GitHub issue submission and issue history | Not verified at this pin: the earlier issue UI and ADR paths were absent; retain confirmation/no-auto-upload as proposed policy | Expected `frontend/src/IssueReporting.tsx` and `docs/architecture/0037-github-issue-reporting.md`, not present in the tree |
| FastAPI/Pydantic; NumPy/SciPy/SpikeInterface/PyNWB/h5py; exact dependency and license review | Observed in documentation/locks; NeuroConv is a candidate, not proven installed by this review; Rust/C++ choices are guidance gated by profiling | `docs/DEPENDENCIES.md:13,24,32`, `backend/requirements.lock.txt:13,28,38,48,49`, `neural-workstation.components-2.yaml:195,252` |
| Real headless/API/browser workflows and scientific result validation | Observed in test definitions and documentation, not rerun | `docs/TESTING.md:15,40,49,55`, `testing/parity/scientific_comparator.py` |
| Generated README ownership and API catalog; check mode, ownership/contract/change checks and CI | Observed source areas; a retired-item negative test is recommended, not attributed to EXP | `scripts/project_docs.py:1,17,45`, `scripts/check_ownership.py`, `scripts/check_change_docs.py`, `scripts/check_ui_controls.mjs`, `.github/workflows/check.yml:36,37,38,47` |
| PubMed/Zotero workflow, exact remote scopes, legacy hosted checks | Not verified here; retained as specialist procedures, not active integrations | See the literature skill and the official tools registry |
