"""Exercise the real installer with disposable home directories."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Installer(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="crew plan ")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.codex = self.home / ".agents/skills/crewgo"
        self.claude = self.home / ".claude/skills/crewgo"

    def install(self, *args, home=None):
        return subprocess.run(
            ["sh", ROOT / "install.sh", *args], cwd=self.home,
            env=dict(os.environ, HOME=str(home or self.home)), capture_output=True, text=True
        ).returncode

    def test_invalid_arguments_leave_home_empty(self):
        for index, args in enumerate([("codex", "claude"), ("",), ("unknown",)]):
            with self.subTest(args=args):
                home = self.home / str(index)
                home.mkdir()
                self.assertEqual(self.install(*args, home=home), 2)
                self.assertEqual(list(home.iterdir()), [])

    def test_selection_and_repeat(self):
        self.assertEqual(self.install("claude"), 0)
        self.assertFalse(self.codex.exists())
        self.assertEqual(self.install("both"), 0)
        self.assertEqual(self.install(), 0)
        for link in (self.codex, self.claude):
            self.assertTrue(link.is_symlink())
            self.assertTrue(link.samefile(ROOT / "skills/crewgo"))

    def test_relative_home_is_rejected(self):
        self.assertNotEqual(self.install("both", home="relative"), 0)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_project_and_installed_skills_agree(self):
        self.assertEqual(self.install("both"), 0)
        project = ROOT / ".agents/skills/crewgo"
        for link in (self.codex, self.claude):
            self.assertTrue(link.samefile(project))
            self.assertTrue((link / "SKILL.md").is_file())
            self.assertTrue((link / "agents/openai.yaml").is_file())
            for tool in ("estimate", "lessons"):
                self.assertTrue((link / "scripts" / (tool + ".py")).is_file())
            self.assertTrue((link / "references/estimates.md").is_file())

    def test_codex_only(self):
        self.assertEqual(self.install("codex"), 0)
        self.assertTrue(self.codex.samefile(ROOT / "skills/crewgo"))
        self.assertFalse(self.claude.parent.exists())

    def test_existing_directory_is_preserved(self):
        self.claude.mkdir(parents=True)
        marker = self.claude / "SKILL.md"
        marker.write_text("local changes")
        self.assertEqual(self.install("both"), 1)
        self.assertEqual(marker.read_text(), "local changes")
        self.assertFalse(self.codex.parent.exists())

    def test_existing_file_is_preserved(self):
        self.codex.parent.mkdir(parents=True)
        self.codex.write_text("keep me")
        self.assertEqual(self.install(), 1)
        self.assertEqual(self.codex.read_text(), "keep me")
        self.assertFalse(self.claude.parent.exists())

    def test_dangling_link_prevents_partial_install(self):
        self.claude.parent.mkdir(parents=True)
        self.claude.symlink_to("missing")
        self.assertNotEqual(self.install("both"), 0)
        self.assertEqual(os.readlink(self.claude), "missing")
        self.assertFalse(self.codex.is_symlink())


if __name__ == "__main__":
    unittest.main()
