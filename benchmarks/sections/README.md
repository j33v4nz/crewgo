# Crewgo section tests

31 December 2026 · Codex · macOS · Python 3.15

**18/18 final decisions passed on one scored replay.** The starting version passed 17. A shorter prompt preserved the starting score. The final revision explicitly checked the requested change as well as what should stay unchanged. This was a targeted retest on known cases, so the result cannot predict a success rate on unseen tasks.

## What changed

| Measure | [Baseline](https://github.com/j33v4nz/crewgo/tree/8b05f506c2fc040f3e4905c68bd157f95ec64d06) | [First edit](results/first-edit.md) | Final |
| --- | ---: | ---: | ---: |
| Skill body including metadata, whitespace words | 2,539 | 1,148 | 1,176 |
| Skill bytes | 16,908 | 8,222 | 8,403 |
| [Scored decisions](rubric.txt) | 17/18 | 17/18 | 18/18 |
| Reply words excluding case IDs | 882 | 882 | 907 |

The skill is 54% shorter by word count. Sample replies grew by 25 words overall. Neither number measures billed tokens, elapsed agent time or money saved.

## Section coverage

The last three columns count reply words for each section, summed across its cases. More detail can be useful. Judge it against the [rubric](rubric.txt).

| Section | [Case IDs](cases.txt) | [Baseline](results/baseline.txt) | [First edit](results/first-edit.txt) | [Final](results/final.txt) |
| --- | --- | ---: | ---: | ---: |
| Authority and scope | 01 | 30 | 27 | 35 |
| 1. Intent and solo work | 02, 03 | 53 | 55 | 58 |
| 2. Dependencies, capabilities, budget and fallback | 04–06, 18 | 236 | 236 | 245 |
| 3. Staffing | 07 | 29 | 24 | 28 |
| 4. Brief and approval | 08, 09 | 132 | 140 | 148 |
| 5. Replanning and handoffs | 10, 17 | 138 | 140 | 134 |
| 6. Integration and self-review | 14 | 47 | 41 | 53 |
| 7. Memory and corrections | 15, 16 | 95 | 104 | 88 |
| Interruptions | 11–13 | 122 | 115 | 118 |

**Only failure, case 03.** The first two replies identified the spelling correction and protected surrounding text. The reviewer required an explicit check of the final title. The final reply included a readback. In case 04, the reviewer accepted parallel API and UI preparation because both use one contract and the lead verifies the integrated state.

The cases and criteria were written before the runs. Three fresh solver contexts each read one skill version and the same case sheet without the rubric. One reviewer scored the first two anonymously in reversed order, then graded the retest under the original criteria. Each answer had an 85-word limit. These are tabletop decisions, including the stop and recovery cases. No real outage, duplicate writer or cancellation was induced.

## Live handoff and installation

A real two-worker relay used the [same request](relay/request.txt). One worker used a temporary Codex installation to produce the [plans](relay/plans.json), [calculator output](relay/report.json) and [recommendation](relay/recommendation.txt). The lead checked them. A fresh worker read the request and plans through a separate Claude-style installation, without the recommendation or calculator output. Both were Codex workers. This validates a handoff and installer paths, not the Claude runtime.

The second worker reconstructed the one-slot schedule by hand. Both plans took 17 estimated minutes. Solo used 3,700 estimated tokens versus 4,200. With two slots the team took 11 minutes and won on time. The lead replayed that change in the [installed workflow test](../../tests/test_end_to_end.py). The live relay used the first edit. The automated replay exercises the current package, including cross-process memory recall and retirement. No billable model usage was inferred from the hypothetical inputs.

## Scheduler performance

Median milliseconds for nine in-process runs, excluding interpreter startup and JSON transport. [Every sample](results/timings.json) is retained. Plans use unit durations and four worker slots.

| Steps | Dependency pattern | Baseline | Final |
| ---: | --- | ---: | ---: |
| 8 | Chain | 0.013 | 0.012 |
| 8 | Independent | 0.009 | 0.011 |
| 1,000 | Chain | 38.593 | 1.413 |
| 1,000 | Independent | 19.148 | 1.431 |

The queue helps large plans. Small-plan differences are near timer noise and one case got slower. [The reference comparison](../../tests/test_schedule.py) checks all start and finish times on 1,000 seeded plans with different owners, slot counts, zero durations and dependency orders. No claim of optimal scheduling or end-to-end model speedup follows.

## Reproduce

From the repository root on Linux or macOS with Git and Python 3.10 or later, run the following on a trusted checkout.

```sh
python3 -m unittest discover -s tests -v
python3 benchmarks/sections/compare.py
for n in 8 1000; do
  python3 -B benchmarks/sections/measure.py skills/crewgo --size "$n" --repeats 9
done
```

For a baseline, point the same measurement script at the older checkout's skills/crewgo directory. For behavior, give a fresh agent only the chosen skill and cases.txt. Save numbered answers, one per line. Have another reviewer use rubric.txt without version labels. The comparison script validates coverage and lengths of saved responses. It does not grade meaning or launch agents. Keep new results separate from the original evidence. Rotate versions and use new tasks before drawing broader conclusions.
