"""Compare alternative plans using declared inputs. No network or persisted data."""
import json
import math
import sys


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("expected a finite nonnegative number")
    return value


def estimate(plan):
    slots = plan["slots"]
    if type(slots) is not int or slots < 1:
        raise ValueError("slots must be a positive integer")
    steps = plan["steps"]
    if not isinstance(steps, dict) or not steps:
        raise ValueError("steps must be a nonempty mapping")
    tokens = 0
    cost = 0
    pending = dict(steps)
    for name, step in steps.items():
        deps = step.get("after", [])
        if not isinstance(deps, list) or any(dep not in steps for dep in deps):
            raise ValueError("unknown dependency")
        if not isinstance(step["owner"], str) or not step["owner"].strip():
            raise ValueError("missing owner")
        number(step["minutes"])
        for key in ("input", "output"):
            if key not in step:
                tokens = cost = None
                continue
            count = number(step[key])
            if tokens is not None:
                tokens += count
            rate = step.get(key + "_per_million", plan.get(key + "_per_million"))
            if rate is None and count:
                cost = None
            elif cost is not None and count:
                cost += count * number(rate) / 1_000_000
    done, running, schedule = set(), {}, {}
    now = 0
    while pending or running:
        busy = set(running)
        for name, step in list(pending.items()):
            owner = step["owner"]
            if owner in busy or not done.issuperset(step.get("after", [])):
                continue
            if owner != "lead" and len(busy - {"lead"}) >= slots:
                continue
            finish = now + step["minutes"]
            running[owner] = (name, finish)
            busy.add(owner)
            schedule[name] = [now, finish]
            del pending[name]
        if not running:
            raise ValueError("dependency cycle")
        now = min(end for _, end in running.values())
        for owner, (name, end) in list(running.items()):
            if end == now:
                done.add(name)
                del running[owner]
    return dict(minutes=now, tokens=tokens, model_cost=cost,
                workers=len({s["owner"] for s in steps.values()} - {"lead"}),
                schedule=schedule)


if __name__ == "__main__":
    try:
        plans = json.load(sys.stdin)
        print(json.dumps({name: estimate(plan) for name, plan in plans.items()},
                         indent=2, allow_nan=False))
    except (ValueError, KeyError, AttributeError, TypeError, OverflowError) as error:
        sys.exit("Invalid estimate: " + str(error))
