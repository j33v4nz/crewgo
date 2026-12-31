"""Compare the queue scheduler with a simple time-stepped oracle."""
import importlib.util
from pathlib import Path
from random import Random
import unittest

path = Path(__file__).resolve().parents[1] / "skills/crewgo/scripts/estimate.py"
spec = importlib.util.spec_from_file_location("estimate", path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def reference(steps, slots):
    pending = steps.copy()
    running, result, done = {}, {}, set()
    minute = 0
    while pending or running:
        for name, step in list(pending.items()):
            owner = step["owner"]
            if owner in running or not done.issuperset(step["after"]):
                continue
            if owner != "lead" and len(set(running) - {"lead"}) >= slots:
                continue
            end = minute + step["minutes"]
            result[name] = [minute, end]
            running[owner] = (name, end)
            del pending[name]
        if not running:
            raise ValueError("cycle")
        minute = min(end for name, end in running.values())
        for owner, (name, end) in list(running.items()):
            if end == minute:
                done.add(name)
                del running[owner]
    return result


class Schedule(unittest.TestCase):
    def test_mixed_owners_zero_lengths_and_dependencies(self):
        rng = Random(731)
        for trial in range(1000):
            names = [str(i) for i in range(rng.randint(1, 32))]
            steps = {key: dict(owner=rng.choice(["a", "b", "c", "lead"]),
                               minutes=rng.randint(0, 8),
                               after=rng.sample(names[:i], rng.randint(0, min(4, i))))
                     for i, key in enumerate(names)}
            rng.shuffle(names)
            steps = {key: steps[key] for key in names}
            slots = rng.randint(1, 3)
            with self.subTest(trial=trial):
                self.assertEqual(reference(steps, slots),
                                 module.estimate(dict(steps=steps, slots=slots))["schedule"])
