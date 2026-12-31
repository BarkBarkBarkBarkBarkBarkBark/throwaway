# Portable engineering configuration

Use upstream [Superpowers](https://github.com/obra/superpowers#installation) for
the general engineering workflow. This repository adds seven specialist
skills, technology preferences, and project templates. It ships no application,
catalog server, or custom CLI.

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
# throwaway
