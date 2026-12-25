"""Suggest one teaching move from an audited history for one objective."""
import json
import sys

REPAIR = {"guess": "check_reason", "barrier": "adapt", "missing": "probe_prerequisite",
          "reason": "contrast", "slip": "retry"}


CUES = {
    "stop": "End now. Do not add a question, recap or task.",
    "explain": "Answer the request directly. No drill. Keep graded work with the learner.",
    "cold": "Present one fresh independent problem. Give no hint or solution.",
    "verify": "Withhold judgment and dependent scores. Resolve the evidence gap first.",
    "adapt": "Remove the access barrier. Preserve the goal and retry without scoring the barrier.",
    "check_reason": "A guess does not establish understanding. Check the reasoning, then use a fresh item.",
    "probe": "Offer one small starting task. Leave demonstrated steps out.",
    "probe_prerequisite": "Check the nearest missing prerequisite and return to the actual goal.",
    "contrast": "Contrast a near miss with a valid case. Let the learner revise the faulty rule.",
    "retry": "Point out the first mismatch and let the learner repair it.",
    "fade": "This solution used answer help. Withdraw the cue and use a fresh case.",
    "fresh_item": "This attempt cannot count. Use an unseen problem without answer help.",
    "change_context": "Independent success observed. Test method selection in an unfamiliar situation.",
    "return_later": "Transfer observed. Check later with fresh work after a real break.",
    "advance": "Advance provisionally. Report the observations without certifying mastery.",
}


def require(ok):
    if not ok:
        raise ValueError("invalid history")


def unique(pairs):
    record = dict(pairs)
    require(len(record) == len(pairs))
    return record


def choose(data):
    require(type(data) is dict and data.keys() - {"request"} == {"attempts", "key", "void"})
    request = data.get("request", "coach")
    require(request in ("coach", "stop", "explain", "cold"))
    rows, key, void = data["attempts"], data["key"], data["void"]
    require(key in ("checked", "conflict", "unchecked"))
    require(type(rows) is list and type(void) is list)
    require(all(type(i) is int and i > 0 for i in void))
    revoked = set(void)
    require(len(revoked) == len(void))
    seen, evidence = set(), []
    action = "probe"
    for row in rows:
        require(type(row) is dict and row.keys() == {"item", "outcome", "aid", "changed", "gap"})
        item, outcome, aid = row["item"], row["outcome"], row["aid"]
        require(type(item) is int and item > 0)
        require(type(row["gap"]) is bool and type(row["changed"]) is bool)
        require(aid in ("none", "access", "hint", "shown"))
        require(type(outcome) is str and (outcome == "pass" or outcome in REPAIR))
        fresh = item not in seen
        seen.add(item)
        if item in revoked:
            action = "fresh_item"
        elif outcome in REPAIR:
            action = REPAIR[outcome]
            if outcome not in ("barrier", "guess"):
                evidence.clear()  # Start a new run after a demonstrated error.
        elif aid in ("hint", "shown"):
            action = "fade"
        elif not fresh:
            action = "fresh_item"
        else:
            evidence.append(dict(item=item, delayed=bool(evidence) and row["gap"],
                                 transfer=bool(evidence) and row["changed"]))
            action = "compare"
    require(revoked <= seen)
    if request == "stop":
        return dict(next="stop", evidence=[])
    if key != "checked":
        return dict(next="verify", evidence=[])
    if action == "compare":
        if not any(e["transfer"] for e in evidence):
            action = "change_context"
        elif not any(e["delayed"] for e in evidence):
            action = "return_later"
        else:
            action = "advance"
    return dict(next=action if request == "coach" else request, evidence=evidence)


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(65537)
        require(len(raw) <= 65536)
        result = choose(json.loads(raw.decode("utf-8"), object_pairs_hook=unique))
        require(sys.argv[1:] in ([], ["--cue"]))
        if sys.argv[1:]:
            print(CUES[result["next"]])
        else:
            print(json.dumps(result))
    except (ValueError, RecursionError):
        print('{"error": "invalid history"}')
        sys.exit(2)
