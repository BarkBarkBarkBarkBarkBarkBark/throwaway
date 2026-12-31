# Browser authentication cutover

The only Vercel application is the Next.js project in `apps/web`. It handles
GitHub sign-in through Supabase, callback, session verification and local
browser sign-out. It does not expose a database proxy, repository search,
indexing, ingestion, or a desktop token endpoint.

## Before switching production

1. Push the reviewed Throwaway changes. In the **existing** Vercel project,
   record the current Git connection, root, build overrides, domains and last
   known good deployment for rollback. Check for clients still using the old
   evidence routes. Those routes will return 404 after the switch.
2. Use the Throwaway repository and set the Root Directory to `apps/web`.
   Choose Next.js, Node 24, install command `npm ci`, build `npm run build`,
   and the framework default output. Clear any old overrides that build
   `apps/web` from the repository root. Keep the existing project and domains.
   Use main for production. The path-filtered CI workflow tests only and
   does not deploy. Configure Vercel separately for Git deployments.
3. Keep the existing NEXT_PUBLIC_SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY
   in the Vercel environment. Never add a service-role key or GitHub secret.
   Leave ENGRAM_ISOLATION_FIXTURE unset for normal use.
4. Keep the Supabase Site URL and exact existing app origin plus
   `/auth/callback`. GitHub's callback stays on the same Supabase project
   at `/auth/v1/callback`. Do not add wildcard preview origins. Use an
   explicitly authorized test origin for a full preview sign-in.
5. Before production promotion verify the signed-out session, GitHub sign-in,
   signed-in session and sign-out. Confirm the browser account page shows
   Throwaway and no search endpoints. Check another browser profile stays
   signed out. Gate the switch on live isolation and any required sync checks.
   Revert to the recorded deployment and restore the previous Git settings
   if verification fails. Do not roll back the database.

## Verification

From apps/web run `npm ci --ignore-scripts`, `npm test`, `npm run build` and
`npm start`. For local OAuth use a gitignored .env.local based on .env.example
and an already approved local callback. Never commit credentials.

For an authorized synthetic RLS test only, set ENGRAM_ISOLATION_FIXTURE to
five colon-separated UUIDs (workspace, source, symbol, member, nonmember).
Use two GitHub-linked browser profiles at /auth/isolation. The designated
member must see the fixture ID and the nonmember must see no row. The route
selects only the ID and reports pass/fail. Remove the setting afterward.
Mock tests do not establish deployed RLS or cross-profile isolation.

## Scope and provenance

Imported from Engram commit 7d27ea996990915c6aec84b856a038bd588b8fb2.
The original SQL migration is preserved byte-for-byte under supabase/migrations.
It includes historical search columns and read-only membership policies.
Do not replay it on the existing database. No database migration runs on build.
The original project retains its experiments. Its five commits are also held
locally at refs/archive/engram/7d27ea9, outside the main branch.

The portability amendment makes Supabase authoritative for future shared
knowledge. The current SQLite database stores machine health only. Existing
installation and orientation work independently. The manifest, registration,
profile separation, durable publication queue, revision cache
and cross-machine recovery tests remain separate work. Read-only grants cannot
support publication. Introduce narrowly authorized writes only after a separate
schema review. A browser cookie cannot establish tray identity.

## Deployment rehearsal

The production domain was observed serving Throwaway 8b48895. Anonymous
checks returned the account page, an empty session, and 404 for both old
evidence routes and the disabled isolation fixture. A local rehearsal started
the existing Engram build, the Throwaway build, then Engram again on the same
loopback port. All three served the expected branding, returned anonymous
sessions and redirected to Supabase with the correct callback. No OAuth
response was followed. This is not a production rollback or two-user RLS test.

Before any live rollback, verify the previous known-good deployment still
exists in the same Vercel project and meets the current access policy.
Use the deployment rollback control only with approval. Repeat the anonymous
and signed-in checks, including the expected routing for that version.
Reverting to Engram would restore evidence routes. Keep its repository
available until the authenticated checks and rollback decision are complete.
