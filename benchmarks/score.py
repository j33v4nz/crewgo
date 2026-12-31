"""Run only on reviewed local submissions. Imported Python executes with your permissions."""
import importlib.util
from pathlib import Path
import sys


def load(folder, name):
    spec = importlib.util.spec_from_file_location(name, folder / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def grade(folder):
    rows = [dict(id=i, revision=r, status=s) for i, r, s in [
        ("a", 4, "open"), ("a", 1, "closed"), ("b", 3, "closed"),
        ("b", 3, "open"), ("c", 1, "open"), ("c", 5, "closed")]]
    cases = {
        "queue_report": [
            lambda m: m.summarize([]) == {},
            lambda m: m.summarize(rows[:2]) == {"open": 1},
            lambda m: m.summarize(rows[2:4]) == {"open": 1},
            lambda m: m.summarize(iter(rows)) == {"open": 2},
            lambda m: m.summarize([dict(id="d", revision=0, status="pending")]) == {"pending": 1},
        ],
        "billing": [
            lambda m: m.bill([]) == 0,
            lambda m: m.bill([0, 180]) == 0,
            lambda m: m.bill([1, 1, 1, 1]) == 7,
            lambda m: m.bill(iter([60, 121])) == 7,
            lambda m: m.bill([60 * 10**20 + 1]) == (10**20 - 2) * 7,
        ],
    }
    passed = 0
    for name, checks in cases.items():
        for index, check in enumerate(checks, 1):
            before = [dict(r) for r in rows]
            try:
                ok = check(load(folder, name)) and rows == before
            except Exception as error:
                print(name, index, type(error).__name__)
                ok = False
            rows[:] = before
            if ok:
                passed += 1
            else:
                print("FAIL", name, index)
    return passed


if __name__ == "__main__":
    total = grade(Path(sys.argv[1]))
    print(f"{total}/10")
    sys.exit(total != 10)
