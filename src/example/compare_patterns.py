"""Work out what an agent design does to accuracy, review work, cost and time.

  python3 src/example/compare_patterns.py                    compare the invented designs, offline
  python3 src/example/compare_patterns.py --steps            show where each design goes wrong
  python3 src/example/compare_patterns.py --data my.json     use your own designs and measurements

Needs only Python 3.9 or later. It calls no model: it calculates from the numbers you give it.

How it works. A case is right only if every step is right. A step can be wrong, and a check
after it can notice. A noticed step is tried again, and when no tries are left, a person takes
the case. "same" is the chance that a second try, or another vote, repeats the first mistake.
"""
import argparse, json, math, pathlib

HERE = pathlib.Path(__file__).parent
DEFAULTS = {"calls": 1, "votes": 1, "catch": 0, "alarm": 0, "retries": 0, "in": 0, "out": 0, "seconds": 0, "group": None}


def vote(p, n, same):
    """Chance that most of n answers are right. Wrong answers are assumed to agree, which is the hard case."""
    apart = sum(math.comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n // 2 + 1, n + 1))
    return same * p + (1 - same) * apart


def run_step(step, same):
    """Returns the chances of right, wrong and unnoticed, sent to a person, and the average number of tries."""
    p = vote(step["right"], step["votes"], same)
    good, bad = p, 1 - p                       # chance that this try happens and is right, or wrong
    right = wrong = person = tries = 0.0
    for left in range(step["retries"], -1, -1):
        tries += good + bad
        right += good * (1 - step["alarm"])
        wrong += bad * (1 - step["catch"])
        good, bad = good * step["alarm"], bad * step["catch"]          # noticed, rightly or not
        if left:
            fixed = bad * (1 - same) * p                               # a real mistake that the next try repairs
            good, bad = good * p + fixed, good * (1 - p) + bad - fixed
        else:
            person = good + bad
    return {"right": right, "wrong": wrong, "person": person, "tries": tries}


def check(data):
    same, prices = data["same"], data["prices"]
    if not 0 <= same <= 1 or min(prices["in"], prices["out"]) < 0:
        raise ValueError("same must be between 0 and 1, and prices must not be negative")
    if not data["designs"]:
        raise ValueError("there are no designs")
    for d in data["designs"]:
        if not d["steps"]:
            raise ValueError(f"{d['name']}: there are no steps")
        for s in d["steps"]:
            where = f"{d['name']}, {s.get('name', 'a step without a name')}"
            if set(s) - set(DEFAULTS) - {"name", "right"} or not {"name", "right"} <= set(s):
                raise ValueError(f"{where}: a step needs name and right, and may have {', '.join(DEFAULTS)}")
            f = {**DEFAULTS, **s}
            if any(not 0 <= f[k] <= 1 for k in ("right", "catch", "alarm")):
                raise ValueError(f"{where}: right, catch and alarm must be between 0 and 1")
            if any(type(f[k]) is not int for k in ("calls", "votes", "retries")) or f["calls"] < 0 or f["votes"] < 1 or f["votes"] % 2 == 0 or f["retries"] < 0:
                raise ValueError(f"{where}: calls, votes and retries must be whole numbers, and votes must be odd")
            if min(f["in"], f["out"], f["seconds"]) < 0:
                raise ValueError(f"{where}: tokens and seconds must not be negative")


def compare(data):
    check(data)
    out = []
    for d in data["designs"]:
        right = unseen = 1.0
        cost = calls = 0.0
        spans, steps = {}, []
        for i, s in enumerate(d["steps"]):
            f = {**DEFAULTS, **s}
            r = run_step(f, data["same"])
            right *= r["right"]
            unseen *= 1 - r["person"]
            n = r["tries"] * f["votes"] * f["calls"]
            calls += n
            cost += n * (f["in"] * data["prices"]["in"] + f["out"] * data["prices"]["out"]) / 1e6
            key = f["group"] or i                               # steps in one group run at the same time
            spans[key] = max(spans.get(key, 0), r["tries"] * f["seconds"])
            steps.append({"name": f["name"], **r})
        out.append({"name": d["name"], "right": right, "wrong": unseen - right, "person": 1 - unseen, "calls": calls,
                    "cost": cost, "seconds": sum(spans.values()), "steps": steps})
    return out


def main():
    ap = argparse.ArgumentParser(description="Compare agent designs by accuracy, review work, cost and time.")
    ap.add_argument("--data", default=HERE / "designs.json", help="JSON with prices, same and designs")
    ap.add_argument("--steps", action="store_true", help="show each step")
    args = ap.parse_args()
    try:
        results = compare(json.loads(pathlib.Path(args.data).read_text(encoding="utf-8")))
    except (OSError, KeyError, TypeError, AttributeError, ValueError) as e:
        ap.exit(1, f"Cannot compare: {e}\n")
    w = max(len(r["name"]) for r in results) + 2
    if args.steps:
        for r in results:
            print(r["name"])
            for s in r["steps"]:
                print(f"   {s['name']:<34}right {s['right']:>6.1%}   wrong {s['wrong']:>5.1%}   to a person {s['person']:>5.1%}")
        return
    print(f"Per 1,000 cases\n\n{'Design':<{w}}{'Right':>7}{'Wrong, unnoticed':>18}{'To a person':>13}{'Calls':>8}{'Cost':>8}{'Seconds each':>14}")
    for r in results:
        print(f"{r['name']:<{w}}{1000 * r['right']:>7.0f}{1000 * r['wrong']:>18.0f}{1000 * r['person']:>13.0f}{1000 * r['calls']:>8,.0f}{'$' + format(1000 * r['cost'], '.0f'):>8}{r['seconds']:>14.0f}")


if __name__ == "__main__":
    main()
