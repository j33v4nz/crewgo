import json
from pathlib import Path
import subprocess
import sys
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/crewgo/scripts/estimate.py"


class Estimate(unittest.TestCase):
    def setUp(self):
        self.steps = {
            "A": {"owner": "a", "minutes": 8, "input": 1000, "output": 200},
            "B": {"owner": "b", "minutes": 5, "input": 500, "output": 100},
            "C": {"owner": "lead", "minutes": 2, "input": 200, "output": 100,
                  "after": ["A", "B"]},
        }

    def run_plan(self, slots=2, fail=False, **kwargs):
        plan = dict(slots=slots, steps=self.steps, **kwargs)
        proc = subprocess.run([sys.executable, SCRIPT], text=True, capture_output=True,
                              input=json.dumps({"example": plan}))
        self.assertEqual(proc.returncode != 0, fail, proc.stderr)
        if not fail:
            return json.loads(proc.stdout)["example"]

    def test_limits_dependencies_and_prices(self):
        result = self.run_plan(input_per_million=2, output_per_million=5)
        self.assertEqual((result["minutes"], result["tokens"], result["workers"]), (10, 2100, 2))
        self.assertAlmostEqual(result["model_cost"], 0.0054)
        self.assertEqual(self.run_plan(1)["minutes"], 15)
        self.steps["B"]["owner"] = "a"
        self.assertEqual(self.run_plan()["minutes"], 15)
        self.steps["B"]["owner"] = "lead"
        self.assertEqual(self.run_plan(1)["minutes"], 10)

    def test_missing_and_invalid_inputs(self):
        self.assertIsNone(self.run_plan()["model_cost"])
        del self.steps["B"]["input"]
        self.assertIsNone(self.run_plan()["tokens"])
        self.run_plan(0, fail=True)
        for dep in ["missing", "C"]:
            self.steps["A"]["after"] = [dep]
            self.run_plan(fail=True)
        self.steps["A"]["after"] = []
        self.steps["A"]["minutes"] = -1
        self.run_plan(fail=True)
