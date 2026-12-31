"""Measure the same installed skill surface and scheduler workloads across releases."""
import argparse
import importlib.util
import json
from pathlib import Path
import statistics
import time


def exercise(estimator, size, repeats):
    results = {}
    for shape in ("chain", "parallel"):
        steps = {str(i): dict(owner=str(i), minutes=1, input=10, output=5,
                              after=[str(i - 1)] if i and shape == "chain" else [])
                 for i in range(size)}
        plan = dict(slots=4, steps=steps)
        samples = []
        for _ in range(repeats):
            start = time.perf_counter_ns()
            result = estimator.estimate(plan)
            samples.append((time.perf_counter_ns() - start) / 1e6)
            expected = size if shape == "chain" else (size + 3) // 4
            if result["minutes"] != expected or result["tokens"] != size * 15:
                raise ValueError("incorrect schedule")
        results[shape] = dict(median_ms=round(statistics.median(samples), 3),
                              samples_ms=[round(s, 3) for s in samples])
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("skill", type=Path)
    parser.add_argument("--size", type=int, default=1000)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()
    if min(args.size, args.repeats) < 1:
        parser.error("positive size and repeats required")
    spec = importlib.util.spec_from_file_location("estimate", args.skill / "scripts/estimate.py")
    estimator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(estimator)
    body = (args.skill / "SKILL.md").read_bytes()
    print(json.dumps(dict(words=len(body.split()), bytes=len(body), steps=args.size,
                          **exercise(estimator, args.size, args.repeats)), indent=2))


if __name__ == "__main__":
    main()
