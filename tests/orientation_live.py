"""Opt-in Copilot CLI test. Uses model quota. No project files or custom instructions."""

import json
import subprocess
import tempfile
import time


def check(prompt: str) -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as cwd:
        started = time.monotonic()
        result = subprocess.run(
            [
                "copilot",
                "--no-custom-instructions",
                "--no-ask-user",
                "--deny-tool=shell",
                "--deny-tool=write",
                "--allow-tool=skill",
                "--output-format",
                "json",
                "-p",
                prompt,
            ],
            cwd=cwd,
            capture_output=True,
            timeout=180,
            check=True,
        )
        print("elapsed seconds", round(time.monotonic() - started, 1))
    calls = {}
    reads = []
    for line in result.stdout.splitlines():
        event = json.loads(line)
        data = event.get("data", {})
        if event["type"] == "tool.execution_start" and data["toolName"] == "skill":
            calls[data["toolCallId"]] = data["arguments"]["skill"]
        if event["type"] == "tool.execution_complete" and data["toolCallId"] in calls:
            if data.get("success"):
                reads.append(calls[data["toolCallId"]].split(":")[-1])
    print("Skill requests", list(calls.values()), "successful", reads)
    for skill in ("using-superpowers", "documentation"):
        if reads.count(skill) != 1:
            raise AssertionError(f"Expected one successful native retrieval of {skill}")
    if len(reads) != len(calls):
        raise AssertionError("A skill request failed")
    if len(set(calls.values())) != len(calls):
        raise AssertionError("Duplicate skill request")


if __name__ == "__main__":
    check(subprocess.check_output(["throwaway", "orient"], encoding="utf8"))
