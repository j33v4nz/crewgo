"""Tabulate reply lengths, separately from human review of decision quality."""
import re
from pathlib import Path

GROUPS = {
    "Authority": [1],
    "Intent": [2, 3],
    "Design and access": [4, 5, 6, 18],
    "Staffing": [7],
    "Brief and review": [8, 9],
    "Handoffs and replanning": [10, 17],
    "Integration": [14],
    "Learning": [15, 16],
    "Interruptions": [11, 12, 13],
}


def counts(path):
    words = {}
    for line in path.read_text().splitlines():
        match = re.fullmatch(r"(\d+)\.?\s+(.+)", line)
        if not match or int(match[1]) in words:
            raise ValueError(f"Missing or duplicate case in {path}")
        words[int(match[1])] = len(match[2].split())
    if sorted(words) != list(range(1, 19)) or max(words.values()) > 85:
        raise ValueError(f"Check coverage or reply length in {path}")
    return words


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent / "results"
    runs = [counts(folder / f"{name}.txt") for name in ("baseline", "first-edit", "final")]
    for label, cases in GROUPS.items():
        print(label, *[sum(run[i] for i in cases) for run in runs])
    print("Total", *[sum(run.values()) for run in runs])
