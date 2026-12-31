import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from throwaway import agents, core


class AgentEvidence(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(Path, "home", return_value=self.home))
        self.enterContext(patch.object(agents, "os")).environ = {"CODEX_HOME": str(self.home / ".codex")}
        self.enterContext(patch.object(agents.shutil, "which", return_value="test"))
        self.native = self.enterContext(patch.object(agents, "native_json"))

    def test_cached_but_not_in_default_prompt(self):
        folder = self.home / ".codex/plugins/cache/market/superpowers/ref/skills/using-superpowers"
        folder.mkdir(parents=True)
        (folder / "SKILL.md").touch()
        self.native.side_effect = [[], [{"content": [{"text": "r1/using-superpowers/SKILL.md"}]}]]
        report = agents.inspect_client("codex", core.RESOURCES)
        self.assertIn("listed 0/1 cached", report)
        self.assertIn("--disable remote_plugin lists 1/1", report)
        self.assertIn("not matched", report)

    def test_disabled_plugin_does_not_count(self):
        self.native.return_value = [
            {"name": "brainstorming", "enabled": False, "path": "/superpowers/skills/brainstorming"}
        ]
        self.assertIn("enabled 0/1", agents.inspect_client("copilot", core.RESOURCES))

    def test_status_never_starts_clients(self):
        with patch.dict(core.PROBES, {"offline": lambda: "Unavailable"}, clear=True):
            self.assertEqual(dict(core.checks()), {"offline": "Unavailable"})
        self.native.assert_not_called()

    def test_orientation_requests_targeted_reads_without_embedding_bodies(self):
        text = core.orientation({})
        self.assertIn("using-superpowers", text)
        self.assertIn("`documentation`", text)
        self.assertIn("never scan the disk", text)
        for path in (core.RESOURCES / "skills").glob("*/SKILL.md"):
            self.assertNotIn(path.read_text(encoding="utf8").strip(), text)
