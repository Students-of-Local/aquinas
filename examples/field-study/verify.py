"""Recompute the worked example. A pass covers the named checks only."""
import csv
from collections import Counter
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re


def check(condition, message):
    if not condition:
        raise ValueError(message)


def table(text):
    blocks = [s for s in text.split("\n\n") if s.lstrip().startswith("|")]
    check(len(blocks) == 1, "expected one contiguous table")
    return [[cell.strip() for cell in row.strip().strip("|").split("|")]
            for row in blocks[0].splitlines()]


def verify(folder):
    def read(name):
        return (folder / name).read_text(encoding="utf-8")

    brief, report, proposal = map(read, ("brief.txt", "report.md", "proposal.md"))
    for text, names in ((report, ["Decision", "Method", "Results", "Limits", "Sources"]),
                        (proposal, ["Need", "Plan", "Evaluation", "Budget", "Authorization"])):
        check(", ".join(names[:-1]) + " and " + names[-1] in brief, "recheck brief")
        check(re.findall(r"^## (.+)$", text, re.M) == names, "missing or misplaced section")
        check(all(s.partition("\n")[2].strip() for s in text.split("\n## ")[1:]), "empty section")
    sources = {"brief.txt": brief, "records.csv": read("records.csv")}
    for name, draft in (("report.json", report), ("grant.json", proposal)):
        for entry in json.loads(read(name))["evidence"]:
            section = draft.partition("## " + entry["section"] + "\n")[2].partition("\n## ")[0]
            lines = sources.get(entry["source"], "").splitlines()
            check(entry["claim"] and entry["claim"] in section and 1 <= entry["line"] <= len(lines)
                  and entry["quote"] and entry["quote"] in lines[entry["line"] - 1], name + " evidence")
    cases = list(csv.reader(sources["records.csv"].splitlines()))
    check(cases.pop(0) == ["pair", "first_icon", "second_label"], "column order")
    check([row[0] for row in cases] == [f"{i:02}" for i in range(1, 13)], "pair IDs")
    check(all(a in "01" and b in "01" and len(a) == len(b) == 1 for _, a, b in cases), "bad trial")
    check(cases[4][1:] == ["1", "0"] and
          "In pair 05 the visitor succeeded with the icon and missed the labeled button." in brief,
          "recheck observation B")
    counts = Counter((int(a), int(b)) for _, a, b in cases)
    rows = [["Icon first", "Label second", "Visitors"], ["---", "---", "---:"]]
    for a, b in [(0, 1), (1, 0), (1, 1), (0, 0)]:
        labels = ["Miss", "Save"]
        rows.append([labels[a], labels[b], str(counts[a, b])])
    check(table(report) == rows, "paired table differs")
    n = len(cases)
    first, second = (sum(int(row[i]) for row in cases) for i in (1, 2))
    check(f"{second} of {n} visitors" in report and f"{first} of {n} did" in report,
          "summary does not match observations")
    numbers = {1: "One", 3: "three", 4: "Four"}
    gain, loss, net = (numbers.get(i) for i in (counts[0, 1], counts[1, 0], second-first))
    check(f"{gain} visitors succeeded only on the second try. {loss} went the other way. "
          f"That leaves a difference of {net} saves in {n} pairs, or {(second-first)*100/n:g} "
          "percentage points." in report, "report comparison")
    check(f"{gain} visitors saved only with the label. {loss} saved only with the icon."
          in proposal, "proposal comparison")
    words = len(proposal.split())
    check(words <= int(re.search(r"Maximum (\d+) words", brief)[1]), "word limit")
    check("Maximum six weeks" in brief and "Over six weeks" in proposal and
          re.findall(r"\bweek (\w+)", proposal) == ["one", "two", "four", "five", "six"], "timeline")
    check("any rate is undefined or" in proposal and
          "A tie in only one comparison counts as disagreement." in proposal, "withdrawal rule")
    budget = json.loads(read("packet.json"))["budget"]
    cap, voucher, hour = re.findall(r"USD (\d+\.\d\d)", brief)
    check(cap == budget["max_budget"], "changed cap")
    check(len(budget["items"]) == 2, "line count")
    total = Decimal(0)
    lines = [["Direct cost in USD", "Quantity", "Unit cost", "Amount"], ["---", "---:", "---:", "---:"]]
    visits, hours = (item["quantity"] for item in budget["items"])
    check(f"until {visits} start" in proposal and visits == 2 * 24 and
          "24 icon slots and 24 label slots" in proposal, "voucher coverage")
    check("four hours at five minutes per visit" in proposal and visits * 5 == 4 * 60 and
          "Setup and analysis take two hours each." in proposal and hours == 4 + 2 * 2, "staff time")
    for item, (name, qty, cost) in zip(budget["items"], [("Vouchers", visits, voucher),
                                                        ("Staff hours", hours, hour)]):
        amount = Decimal(cost) * qty
        check(item == dict(name=name, quantity=qty, unit_cost=cost, amount=str(amount)),
              "line differs from plan or rates")
        total += amount
        lines.append([name, str(qty), cost, str(amount)])
    check(table(proposal) == lines, "budget table")
    check(total <= Decimal(cap) and str(total) == budget["claimed_total"], "request")
    check(re.findall(r"^Requested total: (.*)$", proposal, re.M) == [str(total)], "request line")
    check("Hold the application." in proposal and "Neither step has happened." in brief, "signoff")
    # Catch edits outside the checks above. Renew only after reading the entire revised example.
    files = ("brief.txt", "records.csv", "report.md", "proposal.md", "report.json", "grant.json", "packet.json")
    digest = sha256("\0".join(map(read, files)).encode()).hexdigest()
    check(digest == "0727e11fa640a81bb8eb41d34122733624732436ab7fc769a10ee5ea98e958e0",
          "reviewed example changed: " + digest)
    return {"pairs": n, "icon": first, "label": second, "words": words,
            "request": str(total), "submission": "HOLD"}


if __name__ == "__main__":
    print(json.dumps(verify(Path(__file__).resolve().parent)))
