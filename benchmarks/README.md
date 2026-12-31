# Measuring the delivered code

This small sample compares the first submissions from one solo agent, two workers with a plain task split, and two workers with Crewgo handoffs. The same lead coordinates the two teams. Use the same model and tool permissions in each run. Keep the scoring code out of the assignment and freeze it before collecting answers.

1. Copy only [tasks.md](tasks.md) into a fresh temporary directory. Create separate empty output folders for each strategy.
2. Give the solo agent both tasks. Give ordinary workers one task each. For the Crewgo run, the lead reads the skill and writes its brief and handoffs. Keep requirements, data and tool access identical. Use fresh contexts, with no access to competing answers or the scorer.
3. Inspect each submission before executing it. Run untrusted submissions only in an isolated sandbox. Run `python3 benchmarks/score.py PATH_TO_OUTPUT` for each reviewed folder. Record first attempts, including failures. After corrections report separate results.
4. Compare correct checks out of ten. Record worker counts and observed resource use when available. Do not infer speed, quality on unrelated tasks or cost savings from this sample.

The cases cover two independent functions. They do not test multi-file integration, live cancellation, ambiguous goals or repeated learning. Use [behavior trials](../tests/behavior.md) for those decisions. For a larger evaluation, rotate run order and repeat with new tasks kept separate from development.

## First run · 31 December 2026

| Strategy | Solver agents | First submission |
| --- | ---: | ---: |
| Solo | 1 | 10/10 |
| Ordinary task split | 2 | 10/10 |
| Crewgo swarm | 2 | 10/10 |

All three chose essentially the same algorithms. These tasks were too easy to discriminate. The result gives no evidence that extra workers improved correctness. Prefer solo for similarly small jobs unless an independent check has specific value.

One Codex session coordinated five fresh worker contexts in the order shown. The solo solver received both tasks. Ordinary workers received separate tasks. Crewgo workers also received task-specific checks and explicit handoff boundaries. The same lead wrote the scorer and briefs, so this was not a blind test. The scorer was frozen before dispatch (Git blob `97de9d31b7b1caf9bc5b8b3ddf91c4c6155d0083`). Token counts and comparable elapsed times were unavailable. This evaluates the handoff pattern, not automatic skill discovery. Replay the reviewed [submissions](first-run/) from the repository root.

```sh
for run in solo ordinary crewgo; do
  python3 -I -B benchmarks/score.py "benchmarks/first-run/$run"
done
```
