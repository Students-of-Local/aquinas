"""Read anonymous observations from stdin. No files, network or progress tracking."""
import json
import math
import re
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    value = dict(pairs)
    require(len(value) == len(pairs), "Repeated field. Check the source.")
    return value


def integer(n, bound=10**9):
    return type(n) is int and abs(n) <= bound


def rows(values, width, minimum=1):
    require(type(values) is list and minimum <= len(values) <= 500 and
            all(type(row) is list and len(row) == width for row in values),
            f"Use {minimum} to 500 rows with {width} entries each.")
    return values


def shape(reference, attempt):
    """Corresponding points in equal-axis units. Up and right are positive."""
    def offsets(points):
        rows(points, 2, 3)
        require(all(integer(v) for pair in points for v in pair), "Use whole coordinate units.")
        (x, y), second = points[:2]
        unit = math.dist((x, y), second)
        require(unit > 0, "Choose two distinct anchors.")
        return [((a-x)/unit, (b-y)/unit) for a, b in points[1:]]

    expected, seen = offsets(reference), offsets(attempt)
    require(len(expected) == len(seen), "Match the same landmarks in the same order.")
    errors = [(b-x, c-y) for (x, y), (b, c) in zip(expected, seen)]
    return {"offsets_per_100": [[round(100*x, 3), round(100*y, 3)] for x, y in errors],
            "first_measured_point": 2}


def timing(reference, attempt):
    """Compare in milliseconds from an independently marked count-in."""
    def track(data):
        require(type(data) is list and 1 < len(data) <= 501 and
                all(integer(x) and x >= 0 for x in data) and
                all(b > a for a, b in zip(data, data[1:])),
                "Supply a count-in mark and 1 to 500 increasing attack times in whole ms.")
        return [t-data[0] for t in data[1:]]

    expected, seen = track(reference), track(attempt)
    if len(expected) != len(seen):
        return {"expected_attacks": len(expected), "observed_attacks": len(seen),
                "alignment": "unresolved", "net_extra": len(seen)-len(expected)}
    # Index pairing is conditional. Equal counts cannot exclude a skip plus a double.
    return {"by_position_ms": [b-a for a, b in zip(expected, seen)],
            "alignment": "check event identity by ear"}


def orders(reference, attempt):
    """One order per row, including rows awaiting an amount or confirmation."""
    def identity(key):
        require(type(key) is str and re.fullmatch(r"[A-Za-z0-9_-]{1,32}", key),
                "Use a short anonymous ID.")
        return key

    expected = {}
    for key, units, cents, state in rows(reference, 4):
        identity(key)
        require(key not in expected, "Resolve duplicate source IDs first.")
        require(state in ("confirmed", "pending", "cancelled") and
                all(x is None or integer(x) and x >= 0 for x in (units, cents)),
                "Use the documented state and whole, nonnegative amounts or null.")
        if state == "cancelled":
            value = ("exclude", 0)
        elif state == "pending" or None in (units, cents):
            value = ("hold", None)
        else:
            value = ("include", units*cents)
        expected[key] = value
    proposed = {}
    for key, decision, total in rows(attempt, 3, minimum=0):
        identity(key)
        require(key not in proposed, "Repeated proposal ID. Review each row once.")
        require(decision in ("include", "exclude", "hold") and
                (total is None or integer(total, 10**18) and total >= 0),
                "Check proposal decisions and integer cents.")
        proposed[key] = (decision, total)
    return {"missing": sorted(expected.keys()-proposed.keys()),
            "extra": sorted(proposed.keys()-expected.keys()),
            "recheck": sorted(k for k in expected.keys() & proposed.keys() if expected[k] != proposed[k]),
            "on_hold": sorted(k for k, v in expected.items() if v[0] == "hold")}


def feedback(mode, result):
    """One coaching observation. Leave independent tests and artistic decisions to the learner."""
    if mode == "orders":
        parts = [f"{note} {', '.join(result[k])}." for k, note in
                 (("missing", "Missing"), ("extra", "Unexpected"), ("recheck", "Recheck"),
                  ("on_hold", "Keep on hold")) if result[k]]
        if not parts:
            return "Rows agree with the supplied rules. Check one source row independently."
        return " ".join(parts) + " Compare the first flagged ID with the original record before acting."
    if mode == "timing":
        if result["alignment"] == "unresolved":
            return (f"Expected {result['expected_attacks']} attacks and counted {result['observed_attacks']}. "
                    "Listen for a missed or doubled sound before comparing timing.")
        offsets = result["by_position_ms"]
        index = max(range(len(offsets)), key=lambda i: abs(offsets[i]))
        error = offsets[index]
        finding = (f"Attack {index + 1} lands {abs(error)} ms {'late' if error > 0 else 'early'} by position."
                   if error else "The supplied attack times agree by position.")
        return finding + " Listen back to check that the sounds correspond. Try the entry again."
    points = result["offsets_per_100"]
    index = max(range(len(points)), key=lambda i: math.hypot(*points[i]))
    x, y = points[index]
    if x == y == 0:
        return "The marked points agree to the reported precision. Compare the contours between them."
    parts = []
    if x:
        parts.append(f"{abs(x):g} {'right' if x > 0 else 'left'}")
    if y:
        parts.append(f"{abs(y):g} {'above' if y > 0 else 'below'}")
    return (f"Point {index + 2} is {' and '.join(parts)} relative to its reference per 100 anchor units. "
            "Check the adjacent space. Does that change serve your drawing?")


def main():
    modes = {"shape": shape, "timing": timing, "orders": orders}
    try:
        show = sys.argv[2:] == ["--feedback"]
        require((len(sys.argv) == 2 or show) and sys.argv[1] in modes,
                "Choose shape, timing or orders, optionally followed by --feedback.")
        raw = sys.stdin.buffer.read(65537)
        require(len(raw) <= 65536, "Use a smaller excerpt (64 KiB maximum).")
        data = json.loads(raw.decode(), object_pairs_hook=unique)
        require(type(data) is dict and data.keys() == {"reference", "attempt"},
                "Provide reference and attempt together.")
        result = modes[sys.argv[1]](**data)
        print(feedback(sys.argv[1], result) if show else json.dumps(result, sort_keys=True))
    except (ValueError, RecursionError) as exc:
        note = str(exc) if type(exc) is ValueError and len(str(exc)) < 100 else "Check the input format."
        sys.exit("Cannot compare. " + note)


if __name__ == "__main__":
    main()
