"""Compare alternative plans using declared inputs. No network or persisted data."""
from collections import defaultdict
from heapq import heappop, heappush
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
    followers = defaultdict(list)
    remaining = {}
    order = {name: i for i, name in enumerate(steps)}
    for name, step in steps.items():
        deps = step.get("after", [])
        if not isinstance(deps, list) or any(dep not in steps for dep in deps):
            raise ValueError("unknown dependency")
        remaining[name] = len(deps)
        for dep in deps:
            followers[dep].append(name)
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
    # Only revisit a step when its last dependency or its owner becomes free.
    waiting = defaultdict(list)
    available, running, schedule, busy = [], [], {}, set()

    def offer(owner):
        if owner != "lead" and owner not in busy and waiting[owner]:
            heappush(available, (waiting[owner][0][0], owner))

    def ready(name):
        owner = steps[name]["owner"]
        heappush(waiting[owner], (order[name], name))
        if waiting[owner][0][1] == name:
            offer(owner)

    def start(owner):
        index, name = heappop(waiting[owner])
        finish = now + steps[name]["minutes"]
        schedule[name] = [now, finish]
        busy.add(owner)
        heappush(running, (finish, index, name))

    for name in steps:
        if remaining[name] == 0:
            ready(name)
    now = 0
    while len(schedule) < len(steps) or running:
        if waiting["lead"] and "lead" not in busy:
            start("lead")
        while available and len(busy) - ("lead" in busy) < slots:
            index, owner = heappop(available)
            # Earlier steps may have become ready since this entry was queued.
            if owner not in busy and waiting[owner] and waiting[owner][0][0] == index:
                start(owner)
        if not running:
            raise ValueError("dependency cycle")
        now = running[0][0]
        while running and running[0][0] == now:
            _, _, name = heappop(running)
            owner = steps[name]["owner"]
            busy.remove(owner)
            offer(owner)
            for child in followers[name]:
                remaining[child] -= 1
                if remaining[child] == 0:
                    ready(child)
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
