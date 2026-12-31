# Public fixture and diagnostic evidence

Installation uses `python -m uv tool install . --python 3.12 --reinstall`.
Use `throwaway doctor --json` outside the project. The CLI debug prompt is a
snapshot. It omitted Superpowers even though the remote marketplace's installed
list reported enabled 7.1.0 and Desktop exposed 15 names. The early standalone
[app-server](https://developers.openai.com/codex/app-server/) skills/list also omitted them.
Doctor composes the native JSON inventories with Python subprocess, pathlib and
json. It never disables plugins. A missing or slow marketplace leaves status
unknown. This does not certify invocation or behavior.

Run `python tests/evaluate_skills.py --native` separately with model quota.
The trivial control passed. The automatic debugging read failed. A Windows
process identity error occurred before shell execution, including with the
standalone @openai/codex 0.180.0. No global permission changes. A separate
fresh trial rejected a simulated worker's answer of 100 for the median of
1, 2, 100, 101, chose statistics.median, proposed a stable ID and explicitly
marked tests pending. This demonstrates reasoning on one example. Role
routing and live registry lookup remain unverified.

## Data contract

The 39 [pins](upstreams.md) contain 478,829 paths, 39 selected files
(2,613,572 bytes), README snapshots and zero complete Git blob sets. No
corpus-wide symbol or semantic index exists. Local literal search is staging
and recovery only. The Supabase endpoint is authoritative for publication.
No local success fallback, raw Git transfer, embeddings or object storage.

Only after approval, an administrator must apply the fixture migration and
provision a private member workspace with one incomplete source for
`encode/httpx`, URL `https://github.com/encode/httpx`, active revision
`e347fb5e93b91f7cf63a575f595f33db8d90fe20`. All members of that opted-in
workspace can insert only the pinned method. No client grants membership.
Review the [RLS model](https://supabase.com/docs/guides/database/postgres/row-level-security)
before changing roles. Do not apply this as a general writer policy.

1. Run `throwaway ingest --workspace UUID`. Repeating reconciles against
   cloud data. A concurrent loser may receive an error and must retry.
2. In a fresh signed-in client without staging files run
   `throwaway retrieve --workspace UUID`. Verify the exact method and hash.
3. Verify denial from an unrelated account. Repeat after an interrupted
   write. Require exactly one row before expanding. No bulk command exists.

The first attempt uses a membership GET, source GET, symbol GET, at most one
POST and one verification GET plus authentication. A retry with a committed
row uses three GETs plus authentication. Source payload is 873 bytes before
metadata. Real-user isolation and clean-device tests are pending.

## TA-014 verification record

The isolated Baddog project `throwaway-gate` has both migrations, one
incomplete HTTPX source and one workspace member. The operator verified
GitHub OAuth. The database confirmed a GitHub identity and session matching
the signed-in GitHub CLI account. Anonymous source access previously returned
401. RLS remains enabled on all four tables.

A live SQL transaction set the authenticated role and simulated the member
claim, inserted the pinned method, read exactly one matching SHA-256 digest
and rolled back. A separate query confirmed zero symbols afterward. This
exercises database policies only. No desktop bearer token was used.

For the pending end-to-end check, use an isolated desktop profile configured
through `throwaway configure` with the gate project's hosted URL and
publishable key. Keep credentials and workspace IDs outside Git. Allow
`http://127.0.0.1:43879/auth/callback` and run `throwaway login`, then
`throwaway sync` before steps 1 and 2 above. Use the same authorized identity
on a clean profile for step 2. The previous desktop configuration remains
untouched. Real second-user denial is explicitly deferred until before
expansion. It does not block this commit.

The client reuses the membership count check for sources and symbols through
[HTTPX 0.28.1](https://github.com/encode/httpx/releases/tag/0.28.1) from
`standards/libraries.yaml`. A two-row limit alone cannot detect a truncated
response. Missing or inconsistent totals now stop reconciliation before
staging or publication. MockTransport covers truncated results and a lost
acknowledgement. PGlite passed with the pinned cache and synthetic identities.
Neither check establishes a successful authenticated cloud publication.

## Reuse decision and local test

Use [Python 3.12 ast](https://docs.python.org/3.12/library/ast.html) without
importing upstream code, HTTPX 0.28.1, supabase-auth 2.34.3 and existing
Postgres full-text search. Registry alternatives
[CodeGraphContext](https://github.com/CodeGraphContext/CodeGraphContext/tree/3b7ecaca6509c2ec04f563fd4b2a477e6b240193)
(MIT, last observed push 2026-12-31) and
[CocoIndex Code](https://github.com/cocoindex-io/cocoindex-code/tree/732b930dd672e03823d6c7123fab5781051a814a)
(Apache-2.0, 2026-12-23) address graph and semantic searches respectively.
Neither is needed to validate a single Python method. Neither was benchmarked.

From the repo with a populated staging cache and locked Python environment:

```powershell
$tools = Join-Path $env:TEMP throwaway-fixture-tools
npm install --prefix $tools --ignore-scripts @electric-sql/pglite@0.6.4
node tests/fixture_rls.mjs $tools .venv/Scripts/python.exe
```

This uses in-memory Postgres, synthetic auth.uid() and two identities.
It omits the unused pgcrypto extension. The query "send request" found
[Client.get](https://github.com/encode/httpx/blob/e347fb5e93b91f7cf63a575f595f33db8d90fe20/httpx/_client.py#L1036-L1063)
through its docstring. Literal search missed that phrase in HTTPX, while
the exact docstring also found the async method. The README describes
both modes. This single-row experiment cannot establish ranking quality
or equivalence to the locally installed release.
