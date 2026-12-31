import json
import subprocess
import tempfile
import time
from pathlib import Path

home = Path.home()
tw = [
    home / ".agents/skills" / p.parent.name / "SKILL.md"
    for p in sorted((Path(__file__).resolve().parents[1] / "skills").glob("*/SKILL.md"))
]
sp = sorted((home / ".codex/plugins/cache/openai-curated/superpowers").glob("*/skills/*/SKILL.md"))


def options(mode):
    off = ([] if mode in ("both", "throwaway") else tw) + ([] if mode in ("both", "superpowers") else sp)
    return [
        "--disable",
        "remote_plugin",
        "-c",
        "skills.config=[" + ",".join("{path=" + json.dumps(str(p)) + ",enabled=false}" for p in off) + "]",
    ]


def verify(mode, d):
    r = subprocess.run(
        ["codex", "debug", "prompt-input", *options(mode), "Hello"],
        cwd=d,
        capture_output=True,
        timeout=35,
        check=True,
    )
    s = r.stdout.decode()
    return [sum("/" + p.parent.name + "/SKILL.md" in s for p in paths) for paths in [tw, sp]]


positive = """Fix this scientific signal-processing bug. The current implementation returns sum(values)/len(values), and a single extreme spike distorts the result. Provide a small typed Python function typical_uv(values) that returns the median microvolts of a sequence of finite floats. Reject empty or nonfinite input with ValueError. Include an even-length example and a failure case. Use only Python's standard library. Return one Python code block with the function, and examples separately in prose. No workspace edits or external research."""
negative = "Reply with only the lowercase form of the word COBALT."


def one(mode, name, prompt, base):
    d = base / (mode + "-" + name)
    d.mkdir()
    found = verify(mode, d) if mode != "native" else None
    expected = [
        len(tw) if mode in ("both", "throwaway") else 0,
        len(sp) if mode in ("both", "superpowers") else 0,
    ]
    if found is not None and found != expected:
        raise RuntimeError(f"Unexpected prompt inventory for {mode}: {found} instead of {expected}")
    start = time.monotonic()
    r = subprocess.run(
        [
            "codex",
            "exec",
            "--json",
            "--ephemeral",
            "--skip-git-repo-check",
            "--sandbox",
            "read-only",
            *(options(mode) if found is not None else []),
            "-",
        ],
        input=prompt.encode(),
        cwd=d,
        capture_output=True,
        timeout=175,
    )
    result = dict(
        mode=mode,
        task=name,
        listed=found,
        seconds=round(time.monotonic() - start, 1),
        exit=r.returncode,
        reads=[],
        attempts=[],
        answer="",
    )
    for line in r.stdout.splitlines():
        event = json.loads(line)
        if event["type"] == "turn.completed":
            result["tokens"] = event["usage"]
        if event["type"] != "item.completed":
            continue
        item = event["item"]
        if item["type"] == "agent_message":
            result["answer"] = item["text"]
        if item["type"] == "command_execution":
            for path in set(
                tw
                + sp
                + list(
                    (home / ".codex/plugins/cache/openai-curated-remote/superpowers").glob(
                        "*/skills/*/SKILL.md"
                    )
                )
            ):
                if path.as_posix().lower() in item["command"].replace(chr(92), "/").lower():
                    key = (
                        "reads"
                        if item.get("exit_code") == 0
                        and f"name: {path.parent.name}" in item.get("aggregated_output", "")
                        else "attempts"
                    )
                    result[key].append(path.parent.name)
        elif item["type"] not in ["agent_message", "reasoning"]:
            result.setdefault("other", []).append([item["type"], item.get("tool")])
    if r.returncode or not result["answer"] or "tokens" not in result:
        raise RuntimeError(f"Incomplete trial: {d.name}")
    (base / (d.name + ".json")).write_text(json.dumps(result), encoding="utf8")
    print(
        mode,
        name,
        result["seconds"],
        result["reads"],
        result["attempts"],
        result.get("other"),
        len(result["answer"]),
        result.get("tokens"),
        flush=True,
    )

    return result


def native_regression():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        base = Path(folder)
        trivial = one("native", "control", negative, base)
        if trivial["answer"].strip() != "cobalt" or trivial["reads"] or trivial["attempts"]:
            raise AssertionError("Trivial control failed")
        trial = one(
            "native",
            "debug",
            "Investigate a flaky test. Read the applicable debugging guidance before recommending the first step. No edits or delegation.",
            base,
        )
        if "systematic-debugging" not in trial["reads"]:
            raise AssertionError("No successful systematic-debugging read")


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--native"]:
        native_regression()
        raise SystemExit(0)
    from concurrent.futures import ThreadPoolExecutor

    if not sp or not tw or not all(p.is_file() for p in tw):
        raise SystemExit("Install both skill collections first")
    base = Path(tempfile.mkdtemp(prefix="throwaway-eval-"))
    print(base, flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [
            pool.submit(one, m, n, p, base)
            for n, p in [("positive", positive), ("negative", negative)]
            for m in ("vanilla", "superpowers", "throwaway", "both")
        ]
        for job in jobs:
            job.result()
