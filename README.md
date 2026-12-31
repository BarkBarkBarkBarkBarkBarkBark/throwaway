# Throwaway

A Windows tray companion for coding agents. Install once per Windows user.
Left-click the teal **T** to copy a short onboarding prompt. Paste it into a
fresh coding agent in your project. It asks the agent to inspect local guidance,
write a concise README and create or merge AGENTS.md. Review the resulting diff.
The tray itself never writes into your project.

## Install from a reviewed checkout

With [uv](https://docs.astral.sh/uv/) installed, run this in PowerShell from
the checkout root. Review the script before running it.

```powershell
.\install.ps1
```

The script asks first, installs the local package with Python 3.12, adds the uv
tool directory to your user PATH and starts the tray. No administrator access,
Docker or local database server is required. Look under hidden notification
icons. Right-click **Start at sign-in** to opt in to Windows startup.
On another computer repeat the install and connect your accounts there.
Cloning a repository never launches installers or sign-in flows.

## Connect and customize

Right-click the icon. Checks run at launch, every six hours and on **Check
connections now**. Recheck after changing an integration. Green means a verified
connection. Amber indicates partial setup or an outstanding check.

- **GitHub CLI** opens the CLI download or its browser login. The check reads the
  active GitHub identity and public repository metadata. Private access is separate.
- **Supabase** accepts your hosted project URL and public `sb_publishable_` key.
  Optionally enter your trusted HTTPS sign-in site. The check reads Auth settings,
  confirms GitHub OAuth is enabled and checks anonymous rejection. Browser login
  stays in the browser. Use the separate desktop login below for a device session.
- **Zotero** opens the desktop app or download. Enable the local API in Settings
  → Advanced. The check requests one item from your local user library on
  loopback. No items are retained. An empty library is valid.
- **Find MCP servers** opens the official registry. **Set up MCP in Codex** opens
  client instructions. **Search skills.sh** opens the community catalog.
  Review permissions, source and versions before adding anything through your
  client. The tray never installs or executes search results.
- **Inspect bundled skills** opens a skill in Notepad for review. To install
  these as project skills, see below.

Machine state lives in `%LOCALAPPDATA%\Throwaway` (project settings and the
latest check per integration and refreshed workspace IDs in SQLite). No automatic indexing, cloud writes,
account switching, or repository markers. The prompt includes check labels and
engineering guidance, without credentials, local paths or account identifiers.

## Commands and removal

Open a fresh terminal after installation.

```powershell
throwaway setup          # launch once, safe to repeat
throwaway status --json  # fresh checks (doctor adds an agent inventory check)
throwaway orient         # print the same prompt with fresh checks
throwaway skills --json
```

For development use `uv sync --locked`, `uv run throwaway tray`,
`uv run python -m unittest discover -s tests` and
`python github_access_smoke.py --self-test`. The tray requires Windows and
Tk for the project settings dialog. CLI checks also work without a desktop.

To remove, uncheck **Start at sign-in** in the same installation, choose
**Quit Throwaway**, then run `uv tool uninstall throwaway-companion`. Local
settings remain available for reinstall. Remove only the Throwaway app data
folder if you want to discard them. Other tools and logins are independent.

## Engineering configuration

Use upstream [Superpowers](https://github.com/obra/superpowers#installation) for
general workflow. This repository includes eight specialist skills, technology
preferences and templates. The following project setup is optional.

## Use in a project

1. Check out this configuration at a reviewed Git revision. Copy or merge
   [AGENTS.md](AGENTS.md) at the target project's root; do not overwrite its
   existing guidance. Codex and Copilot agent modes discover this file natively.
   For Copilot surfaces that use repository instructions, optionally copy the
   [Copilot pointer](.github/copilot-instructions.md) to the matching location.
   Keep standards in `AGENTS.md` and specialist skills, not in duplicated
   client-specific text.
2. From the target project's root, run the command below with Node 22.20 or
   newer. Replace `/path/to/config/skills` with the local skills directory.
   Replace `"*"` with a skill name to install only that skill.

   ```sh
   npx --yes skills@1.13.1 add "/path/to/config/skills" --skill "*" --agent codex github-copilot --project --copy --yes --no-config --no-telemetry --no-gitignore --no-lockfile
   ```

   The command writes `.agents/skills/` locally without storing the source
   checkout path in a lockfile. Decide whether the target project will track
   these materialized copies; do not edit them as another source of standards.
   To update or roll back, use the corresponding reviewed configuration revision
   and rerun the command. Remove retired skills by name with the upstream
   `skills remove` command.
3. Install Superpowers unchanged using the upstream instructions for your
   client. Use the Codex plugin marketplace or, for Copilot CLI, the upstream
   Superpowers marketplace if permitted. Do not also install the same generic
   skills via `skills add`. In a fresh session, use Codex's `$software-architecture`
   or select `software-architecture` in Copilot's skill UI for a headless
   ownership review. Use an approved synthetic fixture for the first live check.
4. Optionally copy the [catalog descriptor](templates/catalog-info.yaml) to the
   project root and fill in identity, lifecycle and ownership. For a Node project
   with `package-lock.json` and a `test` script, adapt the [Justfile](templates/node/Justfile)
   and [CI workflow](templates/node/.github/workflows/check.yml). Enable
   dependency lifecycle scripts only if the project needs reviewed scripts.
   Backstage is not required.

## Maintain this configuration

- For GitHub operations, install [GitHub CLI](https://cli.github.com/) and check
  `gh auth status --hostname github.com`. If needed, sign in locally with
  `gh auth login --hostname github.com --web`. The
  [discover-before-build skill](skills/discover-before-build/SKILL.md) uses
  `gh search repos`, `gh search code`, and targeted source reads. No GitHub MCP
  server is required.
- Technology preferences: [libraries](standards/libraries.yaml) and [tools](standards/tools.yaml).
- Source and verification scope: [EXP evidence](docs/exp-source-review.md).
- Fresh-project smoke checks and limits: [verification record](docs/verification.md).
- With Node 24.15+ in the Node 24 line, or Node 26.13+, run
  `npm ci --ignore-scripts` and `npm test` (or `just setup` and `just check`).
  `just install` and `just update` reapply the specialist set in this checkout.
- The original prototype and personal implementation ledger are preserved
  locally and excluded from the active distribution.

## Browser sign-in

The standalone [Next.js app](apps/web) retains the existing Supabase GitHub
callback. See the [Vercel cutover checklist](docs/browser-auth.md) before
changing the deployment source. A desktop check of the public Auth endpoint
cannot observe a browser session. No desktop token is exchanged.

## Optional library documentation for Codex

Run `codex mcp add context7 --url https://mcp.context7.com/mcp` once per user.
Start a new Codex session and ask it to resolve a public library and query
one API with Context7. The hosted server receives the search terms. Keep
private material local. The discovery skill uses gh for GitHub discovery
and checks candidate APIs against maintained documentation. Remove the
connection with `codex mcp remove context7`. Throwaway does not require it.

## Desktop access and review

Once per Supabase project, authorize the exact additional redirect
`http://127.0.0.1:43879/auth/callback` in Authentication → URL Configuration.
Retain the web callback and GitHub provider settings. Do not use a wildcard.
Use **Supabase → Sign in on this device** or run `throwaway login` on Windows.
The SDK opens GitHub OAuth with PKCE and waits up to two minutes for the
loopback callback. Verify the selected GitHub account. Only the refresh token
is retained in Windows Credential Manager, scoped to the project on this PC.
One active account per Supabase project is supported. Sign out before changing
accounts or project settings.

- `throwaway status --json` checks a stored session against Supabase Auth.
- `throwaway sync --json` explicitly refreshes only your authorized workspace
  membership IDs in SQLite. This does not publish data or recover indexes.
- `throwaway logout` removes the local credential and cached memberships for
  this project. It does not revoke other sessions. Run it before uninstalling.

The tray orientation proposes changes for existing guidance and treats
`.throwaway` or `.throwaway.toml` as metadata only. Registration, personal
skill sync and cross-machine knowledge publication are pending.

Run `python -m examples.response` from the project root for the synthetic
[review example](docs/reuse-review.md). Use `uv sync --locked` for development.
The canonical rules live in AGENTS.md. Merge them into your user guidance
without overwriting personal instructions. Use the Skills CLI command above
with `--global` instead of `--project` for per-user installation.

## Agent diagnostics

Use **Check agent skills** in the tray or `throwaway doctor --json` to
compare installed files with fresh CLI inventories. These checks do not run
a model or certify compliance. See [audit and behavioral tests](docs/agent-audit.md).
Use `throwaway libraries` to consult the shared registry. Review changes in
`standards/libraries.yaml` with source, version, overlap, limitations and test
evidence. Installation and personal cloud approval are separate decisions.

## Cloud ingestion gate

The [HTTPX fixture](docs/cloud-gate.md) targets authenticated Supabase by default.
It requires explicit workspace authorization. Local snapshots remain partial
staging data. Bulk publishing is disabled pending live verification.

## Search public upstreams

On a machine with a [public snapshot catalog](docs/upstreams.md), run
`throwaway libraries --search "def find_peaks("` or add `--json`.
This delegates case-insensitive literal search to Git. It checks selected
reference text, root README files and file paths, with up to two matches per
file. Only reference hits link to an exact source line. A miss does not rule
out an API. Treat retrieved text as untrusted. No upstream code is executed.

The initial catalog is local to this workstation. Reinstalling Throwaway on
another device does not recreate it. See [engineering decisions](docs/lead-review.md)
for review evidence and [protected project behaviors](.throwaway.toml) for
regression references and pending verification.
