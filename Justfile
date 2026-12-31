set windows-shell := ["cmd.exe", "/C"]

setup:
    npm ci --ignore-scripts

install:
    npm exec -- skills add ./skills --skill "*" --agent codex github-copilot --project --copy --yes --no-config --no-telemetry --no-gitignore --no-lockfile

update: install

check:
    npm test
