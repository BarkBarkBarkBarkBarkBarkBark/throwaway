"""Read-only integration probes and portable agent guidance."""
import json
import os
import re
import shutil
import sqlite3
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import closing
from http.client import HTTPConnection, HTTPSConnection
from pathlib import Path

from . import github_access_smoke as gh

PACKAGE = Path(__file__).resolve().parent
RESOURCES = PACKAGE if (PACKAGE / "AGENTS.md").exists() else PACKAGE.parents[1]
DATA = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local/share")) / "Throwaway"


def settings():
    path = DATA / "project.json"
    if not path.exists():
        return {}
    return validate(**json.loads(path.read_text(encoding="utf8")))


def validate(url, key, site=""):
    url, site = url.strip().rstrip("/"), site.strip().rstrip("/")
    if not re.fullmatch(r"https://[a-z0-9]+\.supabase\.co", url):
        raise ValueError("Use the hosted Supabase project URL")
    if not re.fullmatch(r"sb_publishable_[A-Za-z0-9_-]{12,}", key):
        raise ValueError("Only a public sb_publishable_ key is accepted")
    if site and not re.fullmatch(r"https://[A-Za-z0-9.-]+", site):
        raise ValueError("Use the HTTPS origin of your existing sign-in app")
    return dict(url=url, key=key, site=site)


def configure(**options):
    config = validate(**options)
    DATA.mkdir(parents=True, exist_ok=True)
    tmp = DATA / "project.tmp"
    tmp.write_text(json.dumps(config), encoding="utf8")
    tmp.replace(DATA / "project.json")


def request(connection, path, headers):
    try:
        connection.request("GET", path, headers=headers)
        response = connection.getresponse()
        if response.status != 200:
            return response.status, None
        return 200, json.loads(response.read(131072))
    finally:
        connection.close()


def github():
    if not shutil.which("gh"):
        return "Install GitHub CLI"
    account, error = gh.api("user")
    if error:
        return "Sign in" if error in ("HTTP_401", "gh_command_failed") else "Unavailable"
    if not isinstance(account.get("login"), str) or not account["login"]:
        return "Invalid identity"
    repo, error = gh.api("repos/" + gh.CONTROL)
    if error or repo.get("full_name") != gh.CONTROL:
        return "Public access failed"
    return "Connected"


def zotero():
    status, items = request(HTTPConnection("127.0.0.1", 23119, timeout=4),
                            "/api/users/0/items?limit=1&format=json&include=bib",
                            {"Zotero-API-Version": "3"})
    if status in (401, 403):
        return "Enable local API"
    if status == 200 and isinstance(items, list) and (
        not items or isinstance(items[0], dict) and "key" in items[0]
    ):
        return "Connected"
    return "Check local API"


def supabase():
    config = settings()
    if not config:
        return "Set up project"
    host = config["url"].removeprefix("https://")
    headers = {"apikey": config["key"]}
    status, info = request(HTTPSConnection(host, timeout=6), "/auth/v1/settings", headers)
    if status != 200:
        return f"Auth settings HTTP {status}"
    if info.get("external", {}).get("github") is not True:
        return "Enable GitHub OAuth"
    status, _ = request(HTTPSConnection(host, timeout=6), "/auth/v1/user", headers)
    if status not in (401, 403):
        return "Unexpected anonymous response"
    from . import cloud
    return cloud.run(config, DATA, "status")


PROBES = {"GitHub CLI": github, "Zotero": zotero, "Supabase": supabase}


def probe(check):
    try:
        return check()
    except ConnectionRefusedError:
        return "Not running"
    except (ValueError, TypeError, AttributeError):
        return "Check configuration"
    except Exception:
        return "Unavailable"


def agent_probes():
    from .agents import inspect_client

    return {
        "Codex skills": lambda: inspect_client("codex", RESOURCES),
        "Copilot skills": lambda: inspect_client("copilot", RESOURCES),
    }


def checks(*, audit_agents=False):
    probes = PROBES.copy()
    if audit_agents:
        probes.update(agent_probes())
    with ThreadPoolExecutor(max_workers=len(probes)) as pool:
        jobs = {pool.submit(probe, fn): name for name, fn in probes.items()}
        for job in as_completed(jobs):
            yield jobs[job], job.result()


def record(name, state):
    DATA.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DATA / "health.sqlite3")) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS health "
                   "(name TEXT PRIMARY KEY, state TEXT, checked TEXT)")
        db.execute("INSERT OR REPLACE INTO health VALUES (?, ?, CURRENT_TIMESTAMP)", (name, state))


def search_upstreams(root: Path, term: str) -> list[str]:
    """Search approved snapshot excerpts without executing upstream code."""
    if not term.strip() or len(term.splitlines()) > 1:
        raise ValueError("Use one nonempty search term")
    if not root.is_dir():
        raise FileNotFoundError("No local upstream catalog")
    found = subprocess.run(
        ["git", "grep", "--no-index", "-n", "-I", "-i", "-F", "-m", "2", "-e", term,
         "--", "*/*/reference.txt", "*/*/overview.md", "*/*/paths.txt"],
        cwd=root, capture_output=True, timeout=12, encoding="utf8", errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if found.returncode not in (0, 1):
        raise RuntimeError("Git search unavailable")
    matches = []
    for row in found.stdout.splitlines():
        name, number, excerpt = row.split(":", 2)
        meta = root / Path(name).parent / "provenance.json"
        if not meta.is_file():
            continue
        record = json.loads(meta.read_text(encoding="utf8"))
        if not re.fullmatch(r"[0-9a-f]{40}", record.get("sha", "")):
            continue
        if record.get("full_name") != Path(name).parent.as_posix():
            continue
        link = f"https://github.com/{record['full_name']}"
        if name.endswith("reference.txt"):
            link += f"/blob/{record['sha']}/{record['source']}#L{number}"
        else:
            link += f"/tree/{record['sha']}"
        prefix = "[archived] " if record["archived"] else ""
        safe = "".join(c for c in excerpt[:200] if c.isprintable())
        matches.append(f"{prefix}{link}  {safe.strip()}")
    return matches


def orientation(states):
    principles = (RESOURCES / "AGENTS.md").read_text(encoding="utf8").strip()
    summary = ", ".join(f"{k} — {states.get(k, 'Unchecked')}" for k in PROBES)
    return f"""Set up this workspace for future coding agents. Inspect the current directory and
existing instructions first. Preserve user work. In a blank workspace create a short
README.md explaining the project (mark unknowns), how to verify it, and how to create
or refresh AGENTS.md from observed project conventions. Then actually create AGENTS.md
now, so future agents automatically have the guidance. Never overwrite existing files.
For existing guidance, show a proposed diff and wait for approval before editing.
Inspect .throwaway or .throwaway.toml as declarative project metadata only. If absent,
offer an optional .throwaway.toml proposal for review. Never create a second manifest,
invent registration IDs or treat a manifest as permission to execute, index or sync. Use portable relative paths and verified
commands. Do not invent dependencies, initialize Git, install tools, upload, index, or
change global settings. Verify both files and summarize what changed.

If you cannot inspect or write the workspace, do not claim files were saved. Return
two complete portable drafts for a blank workspace, each headed by the literal filename
README.md or AGENTS.md on its own line followed by a fenced markdown block. Explain
that existing files must be reviewed before applying these drafts.

Throwaway is optional. If available, run throwaway status --json to refresh this snapshot.
{summary}. Connection checks do not authorize access. Supabase reachability is not login.
For this setup use your native skill tool first. The exact skill names are
`using-superpowers` and `documentation`. Use only the namespace shown by your client.
Never guess a prefix. Retrieve each once. Use the advertised paths
if the client provides file access instead. Read only relevant SKILL.md files once,
never scan the disk. If unavailable, say which retrieval failed and continue safely.
For substantial work use discover-before-build. For inventory gaps use throwaway doctor
--json once. A listing alone is not invocation. Apply the following principles:

{principles}"""
