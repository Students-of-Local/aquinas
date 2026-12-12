#!/usr/bin/env python3
"""Offline short-answer practice for one trusted pack and one local writer."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import tempfile

KINDS = ("prerequisite", "near", "transfer")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def words(value):
    check(isinstance(value, str) and value.strip() and len(value) <= 500, "Expected short text.")
    return " ".join(value.split())


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), "Duplicate field.")
    return obj


def load(raw):
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    check(isinstance(obj, dict), "Expected an object.")
    return obj


def lesson(path):
    raw = path.read_bytes()
    pack = load(raw)
    name, line = pack["source"], pack["line"]
    words(name)
    check(Path(name).name == name, "Use a handout beside the pack.")
    source = (path.parent / name).read_bytes()
    lines = source.decode("utf-8").splitlines()
    check(type(line) is int and 1 <= line <= len(lines) and
          words(pack["quote"]) == words(lines[line - 1]), "Check the cited handout line.")
    words(pack["objective"])
    words(pack["worked"])
    items = pack["items"]
    check(isinstance(items, list) and 3 <= len(items) <= 24, "Use 3 to 24 items.")
    kinds = [item["kind"] for item in items]
    check(set(kinds) == set(KINDS) and kinds == sorted(kinds, key=KINDS.index),
          "Order prerequisite, near and transfer checks.")
    seen = set()
    for item in items:
        prompt = words(item["prompt"]).casefold()
        check(prompt not in seen, "Use distinct questions.")
        seen.add(prompt)
        words(item["hint"])
        answers, errors = item["answers"], item["errors"]
        check(isinstance(answers, list) and answers and isinstance(errors, dict) and errors,
              "Provide keys and repairs.")
        keys = [words(key) for key in [*answers, *errors]]
        check(len(keys) == len(set(keys)), "Ambiguous answer or repair.")
        item["answers"] = set(map(words, answers))
        item["errors"] = {words(k): words(v) for k, v in errors.items()}
    return pack, hashlib.sha256(raw + hashlib.sha256(source).digest()).hexdigest()


def persist(path, state, first):
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
            tmp = Path(file.name)
            file.write(json.dumps(state).encode())
        if first:
            path.hardlink_to(tmp)  # Exclusive creation, including on a repeated start.
        else:
            tmp.replace(path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def practice(pack_path, path, action):
    check(not path.is_symlink(), "Use the original progress file.")
    pack, binding = lesson(pack_path)
    items = pack["items"]
    first = action == "start"
    state = dict(binding=binding, results=[], helped=False) if first else load(path.read_bytes())
    check(set(state) == {"binding", "results", "helped"} and state["binding"] == binding,
          "Pack or source changed. Restore the originals.")
    history, helped = state["results"], state["helped"]
    check(isinstance(history, list) and len(history) <= len(items) and
          all(r in ("independent", "supported") for r in history) and
          type(helped) is bool and (not helped or len(history) < len(items)), "Invalid progress.")
    view = dict(objective=pack["objective"], source=pack["source"], line=pack["line"],
                results=history, explanation="Check reasoning separately.")
    if action in ("hint", "answer"):
        check(len(history) < len(items), "No unseen items left.")
        item = items[len(history)]
        if action == "hint":
            state["helped"] = True
            view.update(repair=item["hint"], example=pack["worked"])
        else:
            answer = words(sys.stdin.readline(502).removesuffix("\n"))
            if answer in item["answers"]:
                history.append("supported" if helped else "independent")
                state["helped"] = False
                view["verdict"] = history[-1]
            else:
                state["helped"] = True
                view.update(verdict="retry", repair=item["errors"].get(answer, item["hint"]))
    evidence = dict.fromkeys(KINDS, "unchecked")
    for item, result in zip(items, history):
        evidence[item["kind"]] = result
    if len(history) < len(items):
        item = items[len(history)]
        if state["helped"]:
            evidence[item["kind"]] = "supported"
        view.update(number=len(history) + 1, kind=item["kind"], prompt=item["prompt"],
                    helped=state["helped"])
    else:
        view["exhausted"] = True
        view["request_fresh"] = [k for k, result in evidence.items() if result != "independent"]
    if action == "next":
        # An agent can present a fresh check directly without inferring mastery from the history.
        if "prompt" in view:
            return dict(action="retry" if helped else "ask", question=view["prompt"], mastery_verified=False)
        if view["request_fresh"]:
            return dict(action="request_fresh", kinds=view["request_fresh"], mastery_verified=False)
        return dict(action="check_reasoning", mastery_verified=False)
    if action != "show":
        persist(path, state, first)
    return dict(view, evidence=evidence)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("state", type=Path)
    parser.add_argument("action", choices=["start", "show", "next", "hint", "answer"],
                        help="answer reads one line from standard input")
    args = parser.parse_args()
    try:
        print(json.dumps(practice(args.pack, args.state, args.action)))
    except FileExistsError:
        parser.error("This run exists. Use show to resume.")
    except FileNotFoundError:
        parser.error("Check pack, handout and progress paths. Use start only for a new run.")
    except (KeyError, TypeError, ValueError, OSError, RecursionError) as exc:
        message = str(exc) if type(exc) is ValueError else "Check pack, local handout and state."
        parser.error(message)
