# Compare plans

Run `python3 <skill-dir>/scripts/estimate.py` with plans as JSON on stdin. These illustrative inputs use minutes and token counts. Replace them with observed ranges from comparable runs. Supply separate low and high plans for uncertain inputs. Omit unavailable counts. Include total repeated context for each worker, the lead's coordination and final verification.

```json
{
  "solo": {"slots": 1, "steps": {
    "build": {"owner": "lead", "minutes": 12, "input": 900, "output": 400},
    "test": {"owner": "lead", "minutes": 4, "after": ["build"], "input": 500, "output": 120}
  }},
  "pair": {"slots": 1, "steps": {
    "brief": {"owner": "lead", "minutes": 1, "input": 300, "output": 100},
    "build": {"owner": "lead", "minutes": 10, "after": ["brief"], "input": 800, "output": 300},
    "fixtures": {"owner": "tester", "minutes": 6, "after": ["brief"], "input": 700, "output": 250},
    "verify": {"owner": "lead", "minutes": 3, "after": ["fixtures", "build"], "input": 500, "output": 150}
  }}
}
```

Here the pair saves two estimated minutes and uses 1,180 extra estimated tokens. The tool schedules ready steps in input order. Each owner handles one step at a time. Slots limit simultaneous workers excluding the lead. Distinct worker names count toward total approvals. Include idle capacity retained by the host in your feasibility check. The schedule is a feasible estimate under these assumptions, with no optimality guarantee.

Optional `input_per_million` and `output_per_million` may be set per plan or overridden per step in a consistent currency. Include only verified applicable rates. Null means unknown. Model cost excludes tools, special pricing and unmodeled retries. This tool cannot enforce a hard spending limit.
