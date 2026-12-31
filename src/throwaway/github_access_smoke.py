#!/usr/bin/env python3
"""Read-only GitHub CLI smoke test. No third-party Python dependencies."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch
from urllib.parse import urlencode

TARGET = "cli/cli"
CONTROL = "octocat/Hello-World"


def repo_arg(value):
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", value) or value.split("/")[1] in (".", ".."):
        raise argparse.ArgumentTypeError("Use OWNER/REPO, without a URL or .git suffix.")
    return value


def api(endpoint):
    env = os.environ.copy()
    env.update(GH_PROMPT_DISABLED="1", GH_NO_UPDATE_NOTIFIER="1", GH_PAGER="cat")
    try:
        result = subprocess.run(
            ["gh", "api", "--hostname", "github.com", "--method", "GET", endpoint],
            env=env, text=True, encoding="utf-8", errors="replace",
            capture_output=True, timeout=10, check=False,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except subprocess.TimeoutExpired:
        return None, "timeout"
    except OSError:
        return None, "could_not_start_gh"
    if result.returncode:
        # Do not echo raw stderr, headers, authentication values or response bodies.
        match = re.search(r"\bHTTP\s+([1-5][0-9]{2})\b", result.stderr)
        return None, "HTTP_" + match.group(1) if match else "gh_command_failed"
    try:
        obj = json.loads(result.stdout)
        return (obj, None) if isinstance(obj, dict) else (None, "unexpected_response")
    except (ValueError, TypeError):
        return None, "invalid_json"


def make_check(name, endpoint, evidence_func):
    data, error = api(endpoint)
    if not error:
        try:
            evidence = evidence_func(data)
            return {"name": name, "status": "pass", "evidence": evidence}
        except (KeyError, TypeError, ValueError):
            error = "unexpected_response"
    return {"name": name, "status": "fail", "error": error}


def text_field(data, key):
    value = data[key]
    if not isinstance(value, str) or not value:
        raise ValueError(key)
    return value


def inspect_repo(repo, prefix):
    def metadata(data):
        name = text_field(data, "full_name")
        if name.casefold() != repo.casefold():
            raise ValueError("unexpected repository")
        return {"full_name": name, "default_branch": text_field(data, "default_branch"),
                "visibility": data.get("visibility")}
    result = make_check(prefix + "_metadata", "repos/" + repo, metadata)
    if result["status"] != "pass":
        return [result, {"name": prefix + "_readme", "status": "skip",
                         "reason": "metadata_failed"}]
    branch = result["evidence"]["default_branch"]
    endpoint = "repos/" + repo + "/readme?" + urlencode({"ref": branch})
    read = make_check(prefix + "_readme", endpoint,
                      lambda data: {"ref": branch, "path": text_field(data, "path"),
                                    "blob_sha": text_field(data, "sha")})
    return [result, read]


def run(repo, expected_login):
    report = {
        "scope": "local GitHub CLI; not the MCP server",
        "host": "github.com", "repo": repo, "expected_login": expected_login,
        "credential_environment_present": {
            key: bool(os.environ.get(key)) for key in ("GH_TOKEN", "GITHUB_TOKEN")
        },
        "checks": [],
    }
    checks = report["checks"]
    if not shutil.which("gh"):
        checks.append({"name": "gh_installed", "status": "fail", "error": "gh_not_found"})
    else:
        checks.append({"name": "gh_installed", "status": "pass"})
        identity = make_check("authenticated_identity", "user",
                              lambda data: {"login": text_field(data, "login")})
        if identity["status"] == "pass" and expected_login:
            if identity["evidence"]["login"].casefold() != expected_login.casefold():
                identity.update(status="fail", error="unexpected_account")
        checks.append(identity)
        checks.extend(inspect_repo(CONTROL, "public_control"))
        checks.extend(inspect_repo(repo, "target"))
    report["passed"] = all(c["status"] == "pass" for c in checks)
    return report


class SelfTests(unittest.TestCase):
    def fake_api(self, endpoint):
        if endpoint == "user":
            return {"login": "alice"}, None
        if "/readme?" in endpoint:
            return {"path": "README.md", "sha": "example-sha"}, None
        return {"full_name": endpoint.removeprefix("repos/"), "default_branch": "main",
                "visibility": "public"}, None

    @patch("shutil.which", return_value="/example/gh")
    def test_success_and_wrong_identity(self, _):
        with patch(__name__ + ".api", side_effect=self.fake_api):
            self.assertTrue(run(TARGET, "ALICE")["passed"])
            report = run(TARGET, "bob")
            self.assertFalse(report["passed"])
            self.assertEqual(report["checks"][1]["error"], "unexpected_account")

    @patch("shutil.which", return_value="/example/gh")
    def test_target_not_found(self, _):
        def fake(endpoint):
            if endpoint == "repos/" + TARGET:
                return None, "HTTP_404"
            return self.fake_api(endpoint)
        with patch(__name__ + ".api", side_effect=fake):
            report = run(TARGET, "alice")
            self.assertFalse(report["passed"])
            self.assertEqual(report["checks"][-2]["error"], "HTTP_404")
            self.assertEqual(report["checks"][-1]["status"], "skip")

    @patch("shutil.which", return_value=None)
    def test_missing_cli(self, _):
        self.assertFalse(run(TARGET, None)["passed"])

    @patch("subprocess.run")
    def test_sanitized_error(self, process):
        process.return_value = subprocess.CompletedProcess([], 1, "", "sensitive-text (HTTP 404)")
        self.assertEqual(api("user"), (None, "HTTP_404"))

    @patch("subprocess.run")
    def test_timeout(self, process):
        process.side_effect = subprocess.TimeoutExpired("gh", 30)
        self.assertEqual(api("user"), (None, "timeout"))

    @patch("subprocess.run")
    def test_invalid_response(self, process):
        process.return_value = subprocess.CompletedProcess([], 0, "not-json", "")
        self.assertEqual(api("user"), (None, "invalid_json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=repo_arg, default=TARGET)
    parser.add_argument("--expected-login", help="Fail if gh is not using this GitHub account.")
    parser.add_argument("--self-test", action="store_true", help="Run offline unit tests instead.")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(SelfTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    result = run(args.repo, args.expected_login)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
