"""Recompute the worked example. A pass covers the named checks only."""
import csv
from collections import Counter
from decimal import Decimal
import json
from pathlib import Path
import re


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify(folder):
    def read(name):
        return (folder / name).read_text(encoding="utf-8")

    brief, report, proposal = map(read, ("brief.txt", "report.md", "proposal.md"))
    for text, names in ((report, ["Decision", "Method", "Results", "Limits", "Sources"]),
                        (proposal, ["Need", "Plan", "Evaluation", "Budget", "Authorization"])):
        check(", ".join(names[:-1]) + " and " + names[-1] in brief, "recheck brief")
        check(re.findall(r"^## (.+)$", text, re.M) == names, "missing or misplaced section")
        check(all(s.partition("\n")[2].strip() for s in text.split("\n## ")[1:]), "empty section")
    cases = list(csv.reader(read("records.csv").splitlines()))
    check(cases.pop(0) == ["pair", "first_icon", "second_label"], "column order")
    check([row[0] for row in cases] == [f"{i:02}" for i in range(1, 13)], "pair IDs")
    check(all(a in "01" and b in "01" and len(a) == len(b) == 1 for _, a, b in cases), "bad trial")
    check(cases[4][1:] == ["1", "0"] and "pair 05" in brief, "recheck observation B")
    counts = Counter((int(a), int(b)) for _, a, b in cases)
    rows = []
    for a, b in [(0, 1), (1, 0), (1, 1), (0, 0)]:
        labels = ["Miss", "Save"]
        rows.append(f"| {labels[a]} | {labels[b]} | {counts[a, b]} |")
    check([s for s in report.splitlines() if s.startswith(("| Miss", "| Save"))] == rows,
          "paired table differs")
    n = len(cases)
    first, second = (sum(int(row[i]) for row in cases) for i in (1, 2))
    check(f"{second} of {n} visitors" in report and f"{first} of {n} did" in report,
          "summary does not match observations")
    check(f"{(second-first)*100/n:g} percentage points" in report and
          counts[0, 1] == 4 and counts[1, 0] == 1, "revisit written comparison")
    words = len(proposal.split())
    check(words <= int(re.search(r"Maximum (\d+) words", brief)[1]), "word limit")
    check("Maximum six weeks" in brief and "Over six weeks" in proposal, "timeline")
    budget = json.loads(read("packet.json"))["budget"]
    cap, voucher, hour = re.findall(r"USD (\d+\.\d\d)", brief)
    check(cap == budget["max_budget"], "changed cap")
    check(len(budget["items"]) == 2, "line count")
    total = Decimal(0)
    lines = []
    for item, (name, qty, cost) in zip(budget["items"], [("Vouchers", 48, voucher),
                                                        ("Staff hours", 8, hour)]):
        amount = Decimal(cost) * qty
        check(item == dict(name=name, quantity=qty, unit_cost=cost, amount=str(amount)),
              "line differs from plan or rates")
        total += amount
        lines.append(f"| {name} | {qty} | {cost} | {amount} |")
    check([s for s in proposal.splitlines() if s.startswith("| ")][2:] == lines, "budget table")
    check(total <= Decimal(cap) and str(total) == budget["claimed_total"], "request")
    check(re.findall(r"^Requested total: (.*)$", proposal, re.M) == [str(total)], "request line")
    check("Hold the application." in proposal and "Neither step has happened." in brief, "signoff")
    return {"pairs": n, "icon": first, "label": second, "words": words,
            "request": str(total), "submission": "HOLD"}


if __name__ == "__main__":
    print(json.dumps(verify(Path(__file__).resolve().parent)))
