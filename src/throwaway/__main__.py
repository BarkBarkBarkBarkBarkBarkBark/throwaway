import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from uuid import UUID

from . import core


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="throwaway")
    parser.add_argument("command", choices=["setup", "tray", "status", "doctor", "orient", "skills", "configure", "libraries", "login", "logout", "sync", "ingest", "retrieve"])
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--search", help="Find literal text in local public upstream snapshots")
    parser.add_argument("--workspace", type=UUID, help="Authorized HTTPX fixture workspace for ingest or retrieve")
    args = parser.parse_args()
    if bool(args.workspace) != (args.command in ("ingest", "retrieve")):
        parser.error("Use --workspace UUID only and always with ingest or retrieve")
    if args.search is not None:
        if args.command != "libraries":
            parser.error("--search requires libraries")
        try:
            matches = core.search_upstreams(core.DATA / "upstreams", args.search)
        except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
            parser.error(str(error))
        print(json.dumps(matches) if args.json else "\n".join(matches))
        return
    if args.command == "libraries":
        registry = (core.RESOURCES / "standards/libraries.yaml").read_text(encoding="utf8")
        print(json.dumps({"yaml": registry}) if args.json else registry)
    elif args.command in ("login", "logout", "sync", "ingest", "retrieve"):
        from . import cloud
        result = cloud.run(core.settings(), core.DATA, args.command, workspace=args.workspace)
        print(json.dumps({"action": args.command, "result": result}) if args.json else result)
        if not result.startswith(("Cloud verified", "Connected", "Memberships refreshed:", "Desktop credentials removed")):
            raise SystemExit(1)
    elif args.command == "skills":
        result = sorted(p.parent.name for p in (core.RESOURCES / "skills").glob("*/SKILL.md"))
        print(json.dumps(result) if args.json else "\n".join(result))
    elif args.command in ("setup", "tray", "configure"):
        if os.name != "nt":
            parser.error("The tray requires Windows. Use status or orient instead.")
        from . import tray
        if args.command == "tray":
            tray.run()
        elif args.command == "configure":
            tray.configure()
        else:
            pythonw = Path(sys.executable).with_name("pythonw.exe")
            subprocess.Popen([pythonw, "-I", "-m", "throwaway", "tray"], cwd=core.DATA.parent)
            print("Look for the teal T in the notification area. Right-click to connect services.")
    else:
        states = dict(core.checks(audit_agents=args.command == "doctor"))
        if args.command == "orient":
            result = core.orientation(states)
            print(json.dumps({"prompt": result}) if args.json else result)
        else:
            print(json.dumps(states) if args.json else "\n".join(f"{k}: {v}" for k, v in states.items()))


if __name__ == "__main__":
    main()
