import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/crewgo/scripts/lessons.py"


class Lessons(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.file = self.root / ".crewgo/lessons.jsonl"
        self.git("init", "-q")
        (self.root / ".git/info/exclude").write_text("/.crewgo/\n")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True)

    def call(self, result=None, fail=False):
        event = dict(trigger="rates", adjustment="match periods", check="control", outcome=result)
        proc = subprocess.run([sys.executable, SCRIPT, "record" if result else "list"],
                              cwd=self.root, input=json.dumps(event), capture_output=True, text=True)
        self.assertEqual(proc.returncode != 0, fail, proc.stderr)
        if not fail:
            return json.loads(proc.stdout)

    def test_reuse_and_retire(self):
        self.assertEqual(self.call(), [])
        self.assertFalse(self.file.exists())
        self.call("confirmed")
        self.call("confirmed")
        self.call("helped")
        self.call("neutral")
        self.assertEqual(len(self.file.read_text().splitlines()), 3)
        row, = self.call()
        self.assertEqual((row["helped"], row["neutral"]), (1, 1))
        self.call("hurt")
        self.assertEqual(self.call(), [])
        self.call("helped", fail=True)
        self.call("confirmed")
        self.call("retired")
        self.assertEqual(self.call(), [])

    def test_limited_recall(self):
        self.call("confirmed")
        record = self.file.read_text()
        self.file.write_text(record + record.replace("rates", "ages"))
        def latest():
            output = subprocess.check_output(
                [sys.executable, SCRIPT, "list", "--limit", "1"], cwd=self.root)
            return [r["trigger"] for r in json.loads(output)]
        self.assertEqual(latest(), ["ages"])
        self.call("neutral")
        self.assertEqual(latest(), ["rates"])
        self.assertEqual(len(self.call()), 2)
        self.call("hurt")
        self.assertEqual(latest(), ["ages"])

    def test_unsafe_storage(self):
        self.file.parent.symlink_to(self.root)
        self.call("confirmed", fail=True)
        self.file.parent.unlink()
        self.file.parent.mkdir()
        outside = self.root / "original"
        outside.write_text("unchanged")
        self.file.symlink_to(outside)
        self.call(fail=True)
        self.call("confirmed", fail=True)
        self.file.unlink()
        self.file.write_text("broken")
        self.call("confirmed", fail=True)
        self.assertEqual(self.file.read_text(), "broken")
        self.assertEqual(outside.read_text(), "unchanged")

    def test_tracked_or_visible(self):
        (self.root / ".git/info/exclude").write_text("!/.crewgo/\n!/.crewgo/lessons.jsonl\n")
        self.call("confirmed", fail=True)
        self.assertFalse(self.file.exists())
        self.file.parent.mkdir()
        self.file.touch()
        self.git("add", "-f", ".crewgo/lessons.jsonl")
        self.call("confirmed", fail=True)
        self.call(fail=True)
