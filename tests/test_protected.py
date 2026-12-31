"""Test references are data. Resolve them against unittest discovery, never eval."""

import json
import tempfile
import tomllib
import unittest
from pathlib import Path

from throwaway import core

ROOT = Path(__file__).resolve().parents[1]


def discovered_ids(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from discovered_ids(test)
        else:
            yield test.id()


class ProtectedBehavior(unittest.TestCase):
    def test_references_resolve(self):
        manifest = tomllib.loads((ROOT / ".throwaway.toml").read_text(encoding="utf8"))
        suite = unittest.TestLoader().discover(str(ROOT / "tests"))
        available = set(discovered_ids(suite))
        self.assertTrue(manifest["protected"])
        for key, item in manifest["protected"].items():
            with self.subTest(requirement=key):
                self.assertTrue(item["acceptance"].strip())
                self.assertTrue(item.get("tests") or item.get("pending", "").strip())
                for target in item.get("tests", []):
                    self.assertIn(target, available)

    def test_upstream_lookup_is_literal_and_pinned(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / "org/lib"
            repo.mkdir(parents=True)
            (repo / "reference.txt").write_text("def median(x): pass")
            (repo / "provenance.json").write_text(
                json.dumps(
                    {"sha": "a" * 40, "full_name": "org/lib", "source": "lib/math.py", "archived": False}
                )
            )
            result = core.search_upstreams(root, "median(")
            self.assertEqual(len(result), 1)
            self.assertIn("/blob/" + "a" * 40 + "/lib/math.py#L1", result[0])
            self.assertEqual(core.search_upstreams(root, ".*"), [])
            self.assertEqual(core.search_upstreams(root, "--help"), [])
            meta = repo / "provenance.json"
            meta.write_text(meta.read_text().replace("a" * 40, "main"))
            self.assertEqual(core.search_upstreams(root, "median("), [])

    def test_unregistered_source_is_not_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "org/lib").mkdir(parents=True)
            (root / "org/lib/reference.txt").write_text("needle")
            self.assertEqual(core.search_upstreams(root, "needle"), [])
