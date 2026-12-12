"""Replay this invented lab using a local Aquinas practice.py and no learner data."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PACK = ROOT / "traces.json"


def check(condition, cause):
    if not condition:
        raise ValueError(cause)


def solve():
    # Independent traces. Never evaluate the pack's prompt text as code.
    count = 9
    count = 4
    n = 12
    saved = n
    n = n - 5
    total = 3
    for x in [5, 2, -1]:
        total = total + x
    for x in [6, 3, 4]:
        reset = 0
        reset = reset + x
    inputs = [3, 0, 6]
    first = next(i for i, x in enumerate(inputs, 1) if x != sum(inputs[:i]))
    readings = [5, 8, 10]
    excess = sum(readings) - readings[-1]
    tests = [[8], [5, -5, 6], [6, -2, 4]]
    exposes = [i for i, events in enumerate(tests, 1) if sum(events) != events[-1]]
    # A replacement at row i discards precisely the sum of all earlier events.
    changes = [4, -2, 7, -3]
    outcomes = [sum(changes[start:]) for start in range(len(changes))]
    suspects = [i for i, result in enumerate(outcomes, 1) if result == 4]
    check(len(exposes) == len(suspects) == 1, "transfer questions must have unique answers")

    queue = [-3, 2, 0]
    splits = [i for i, x in enumerate(queue, 1) if 8 + x != 8 + sum(queue[:i])]
    check(splits[0] == 2, "next-day trace")
    meter = [11, 14, 20, 21]
    check([b-a for a, b in zip(meter, meter[1:])] == [3, 6, 1], "week trace")
    return list(map(str, [count, saved, total, reset, first, excess, exposes[0], suspects[0]]))


def verify(runner):
    keys = solve()
    pack = json.loads(PACK.read_text(encoding="utf-8"))
    items = pack["items"]
    tutor = (ROOT / "TUTOR.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\d+) \| (-?\d+) \|", tutor, re.M)
    check(rows == [(str(i), k) for i, k in enumerate(keys, 1)], "tutor key differs")
    check([row["answers"] for row in items] == [[k] for k in keys], "pack key differs")
    check([r["kind"] for r in items] == ["prerequisite"]*2 + ["near"]*3 + ["transfer"]*3,
          "unexpected sequence")
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        state = Path(folder) / "simulated.json"

        def call(action, value="", reject=False):
            result = subprocess.run(
                [sys.executable, "-I", "-B", str(runner), str(PACK), str(state), action],
                cwd=folder, input=value + "\n", capture_output=True, text=True, timeout=20,
            )
            if reject:
                check(result.returncode == 2 and "Use show to resume" in result.stderr,
                      "duplicate start did not protect progress")
                return
            check(result.returncode == 0, result.stderr)
            return json.loads(result.stdout)

        view = call("start")
        expected = []
        for i, key in enumerate(keys):
            check(view["number"] == i+1 and view["prompt"] == items[i]["prompt"], "prompt order")
            check(view["helped"] is False, "assistance leaked to a new question")
            if i == 0:
                wrong = call("answer", "13")
                check(wrong["verdict"] == "retry" and wrong["repair"] == items[0]["errors"]["13"],
                      "specific repair missing")
                call("start", reject=True)
                resumed = call("show")
                check(resumed["helped"] and resumed["number"] == 1 and resumed["results"] == [],
                      "assistance lost on restart")
            if i == 3:
                hinted = call("hint")
                check(hinted["repair"] == items[i]["hint"] and hinted["example"] == pack["worked"],
                      "hint or worked example missing")
            if i == 5:
                resumed = call("show")
                check(resumed["results"] == expected and resumed["number"] == 6
                      and resumed["kind"] == "transfer" and not resumed["helped"], "transfer restart")
            expected.append("supported" if i in (0, 3) else "independent")
            view = call("answer", key)
            check(view["verdict"] == expected[-1] and view["results"] == expected, "history")
        check(view["exhausted"] and view["request_fresh"] == [], "final state")
        check(call("show")["results"] == expected, "completed history lost")
        return {
            "scope": "Simulated CLI answers only. No human learning or reasoning assessed.",
            "pack": PACK.name, "keys_recomputed": len(keys), "delayed_examples_checked": 2,
            "new_process_per_action": True, "restart_kept_repair": True,
            "duplicate_start_refused": True, "hint_recorded": True,
            "results": expected, "transfer_without_help": expected[-3:].count("independent"),
            "exhausted": True,
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runner", type=Path, help="trusted local Aquinas scripts/practice.py")
    print(json.dumps(verify(parser.parse_args().runner.resolve(strict=True)), indent=2))
