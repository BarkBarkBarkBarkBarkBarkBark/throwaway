"""Read native client inventories in an empty directory, without model calls."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def native_json(cwd: str, executable: str, *args: str):
    result = subprocess.run(
        [executable, *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        stdin=subprocess.DEVNULL,
        timeout=15,
        encoding="utf-8",
        errors="replace",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return json.loads(result.stdout)


def skill_names(directory: Path) -> set[str]:
    return {p.parent.name for p in directory.glob("*/SKILL.md")}


def prompt_inventory(cwd: str, executable: str, *flags: str) -> str:
    items = native_json(cwd, executable, "debug", "prompt-input", *flags, "Hello")
    return "\n".join(
        part.get("text", "") for item in items for part in item.get("content", []) if isinstance(part, dict)
    ).replace("\r\n", "\n")


def inspect_client(client: str, resources: Path) -> str:
    executable = shutil.which(client)
    if not executable:
        return "CLI missing"
    home = Path.home()
    expected = skill_names(resources / "skills")
    installed = expected & skill_names(home / ".agents/skills")
    details = [f"shared Throwaway files {len(installed)}/{len(expected)}"]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as cwd:
        if client == "copilot":
            items = native_json(cwd, executable, "skill", "list", "--json")
            enabled = [i for i in items if i.get("enabled")]
            specialists = {i["name"] for i in enabled if i["source"] == "inherited"}
            plugin = [i for i in items if "superpowers" in Path(i.get("path", "")).parts]
            count = sum(bool(i.get("enabled")) for i in plugin)
            details += [
                f"Throwaway listed {len(installed & specialists)}/{len(expected)}",
                f"Superpowers enabled {count}/{len(plugin)}" if plugin else "Superpowers absent",
            ]
        else:
            text = prompt_inventory(cwd, executable)
            guidance = (resources / "AGENTS.md").read_text(encoding="utf8").strip()
            details.append("canonical instructions " + ("present" if guidance in text else "not matched"))
            listed = sum(f"/{name}/SKILL.md" in text for name in installed)
            details.append(f"Throwaway listed {listed}/{len(expected)}")
            cache = Path(os.environ.get("CODEX_HOME", home / ".codex")) / "plugins/cache"
            names = {p.parent.name for p in cache.glob("*/superpowers/*/skills/*/SKILL.md")}
            count = sum(f"/{name}/SKILL.md" in text for name in names)
            details.append(
                f"Superpowers listed {count}/{len(names)} cached" if names else "Superpowers cache absent"
            )
            if count < len(names):
                try:
                    local = prompt_inventory(cwd, executable, "--disable", "remote_plugin")
                    found = sum(f"/{name}/SKILL.md" in local for name in names)
                    details.append(f"codex --disable remote_plugin lists {found}/{len(names)}")
                except (ValueError, OSError, subprocess.SubprocessError):
                    details.append("local plugin probe unavailable")
    return "; ".join(details + ["invocation, adherence and benefit untested"])
