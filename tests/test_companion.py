import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from throwaway import core


class Companion(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(core, "DATA", Path(tmp.name)))

    def test_portable_prompt(self):
        text = core.orientation({})
        for term in ("AGENTS.md", "README.md", "Preserve user work", "throwaway status"):
            self.assertIn(term, text)
        self.assertIn("resolve-library-id", text)
        self.assertIn("query-docs", text)
        self.assertIn("concrete gap", text)
        self.assertNotIn(str(Path.home()), text)
        self.assertNotIn(str(Path.cwd()), text)
        self.assertIn("two complete portable drafts", text)
        self.assertIn(".throwaway.toml", text)
        self.assertIn("wait for approval", text)

    def test_empty_workspace(self):
        self.assertEqual(core.supabase(), "Set up project")
        self.assertFalse(list(core.DATA.iterdir()))

    def test_public_settings_only(self):
        for url, key in [("https://x.supabase.co", "sb_secret_fake"),
                         ("https://x.supabase.co.evil.org", ("sb_publishable_" + "0" * 20))]:
            with self.assertRaises(ValueError):
                core.configure(url=url, key=key)
        self.assertFalse(list(core.DATA.iterdir()))

    def test_auth_requires_anonymous_rejection(self):
        core.configure(url="https://x.supabase.co", key=("sb_publishable_" + "0" * 20))
        for code, expected in [(401, "Online · desktop not signed in"), (200, "Unexpected anonymous response")]:
            with patch("throwaway.cloud.vault") as vault, patch.object(core, "request", side_effect=[
                (200, {"external": {"github": True}}), (code, {})]):
                vault.return_value.get_password.return_value = None
                self.assertEqual(core.supabase(), expected)

    def test_no_secret_errors(self):
        with patch.object(core, "request", side_effect=RuntimeError("hidden")):
            self.assertEqual(core.probe(core.zotero), "Unavailable")

    def test_zotero_empty_and_denied(self):
        with patch.object(core, "request", side_effect=[(200, []), (403, None)]):
            self.assertEqual(core.zotero(), "Connected")
            self.assertEqual(core.zotero(), "Enable local API")

    def test_github_probe_requires_public_control(self):
        with patch.object(core.shutil, "which", return_value="gh"), patch.object(
                core.gh, "api", side_effect=[({"login": "demo"}, None), (None, "timeout")]):
            self.assertEqual(core.github(), "Public access failed")

    def test_bounded_history(self):
        core.record("one", "Offline")
        core.record("one", "Connected")
        with closing(sqlite3.connect(core.DATA / "health.sqlite3")) as db:
            self.assertEqual(db.execute("select name,state from health").fetchall(), [("one", "Connected")])

    @unittest.skipUnless(os.name == "nt", "Windows tray")
    def test_default_click(self):
        from throwaway import tray
        t = tray.Tray()
        self.assertIn("discover-before-build", str(t.icon.menu))
        with patch.object(tray.pyperclip, "copy") as copy, patch.object(t.icon, "notify"):
            t.icon()
            copy.assert_called_once_with(core.orientation({}))
