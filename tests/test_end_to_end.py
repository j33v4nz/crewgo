"""Exercise the installation, estimates, a revised constraint and cross-session recall."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RELAY = ROOT / "benchmarks/sections/relay"


class Workflow(unittest.TestCase):
    def test_installed_workflow(self):
        with tempfile.TemporaryDirectory(prefix="crewgo release ") as temp:
            root = Path(temp)
            project = root / "project"
            project.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=project, check=True)
            (project / ".git/info/exclude").write_text("/.crewgo/\n")
            shutil.copytree(ROOT / "skills/crewgo", root / "skills/crewgo")
            shutil.copy(ROOT / "install.sh", root)
            subprocess.run(["sh", root / "install.sh", "both"], cwd=project,
                           env=dict(os.environ, HOME=str(root)), check=True,
                           capture_output=True)
            codex = root / ".agents/skills/crewgo/scripts"
            claude = root / ".claude/skills/crewgo/scripts"

            def invoke(folder, script, *args, data=None):
                result = subprocess.run([sys.executable, folder / script, *args],
                                        cwd=project, input=json.dumps(data),
                                        capture_output=True, text=True, check=True)
                return json.loads(result.stdout)

            plans = json.loads((RELAY / "plans.json").read_text())
            first = invoke(codex, "estimate.py", data=plans)
            self.assertEqual(first, json.loads((RELAY / "report.json").read_text()))
            self.assertEqual(first["team"]["minutes"], first["solo"]["minutes"])
            self.assertEqual(first["team"]["tokens"] - first["solo"]["tokens"], 500)
            self.assertFalse((project / ".crewgo").exists())
            plans["team"]["slots"] = 2
            second = invoke(claude, "estimate.py", data=plans)
            self.assertEqual(second["team"]["minutes"], 11)
            self.assertEqual(second["team"]["tokens"], first["team"]["tokens"])
            self.assertIsNone(second["team"]["model_cost"])
            lesson = dict(trigger="Comparing plans", adjustment="Check slot limits",
                          check="Changing slots changed the faster plan", outcome="confirmed")
            invoke(codex, "lessons.py", "record", data=lesson)
            self.assertEqual(invoke(claude, "lessons.py", "list", "--limit", "5"),
                             [dict(lesson, helped=0, neutral=0)])
            invoke(claude, "lessons.py", "record", data=dict(lesson, outcome="retired"))
            self.assertEqual(invoke(codex, "lessons.py", "list"), [])
            self.assertEqual(subprocess.check_output(["git", "status", "--porcelain"],
                                                     cwd=project), b"")
