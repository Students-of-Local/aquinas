#!/usr/bin/env python3
"""Check local evidence anchors and direct costs. A reviewer decides what they mean."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import grant_check


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def unique(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, f"Duplicate JSON key {key}")
        obj[key] = value
    return obj


def reject_constant(value):
    raise ValueError(f"Remove non-JSON value {value}.")


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject_constant)


def cents(amount):
    require(isinstance(amount, str) and re.fullmatch(r"(0|[1-9][0-9]{0,14})\.[0-9]{2}", amount),
            "Use nonnegative cost strings with two decimal places.")
    return int(amount.replace(".", ""))


def grant(job, packet, draft):
    budget = packet["budget"]
    require(set(budget) == {"items", "claimed_total", "max_budget"}, "Use a direct-cost budget only.")
    require(isinstance(budget["items"], list) and budget["items"], "List direct costs.")
    total = 0
    for i, item in enumerate(budget["items"], 1):
        q = item["quantity"]
        require(text(item["name"]) and type(q) is int and q > 0, f"Check name and quantity on item {i}.")
        cost = q * cents(item["unit_cost"])
        require(cost == cents(item["amount"]), f"Recalculate cost on item {i}.")
        total += cost
    require(total == cents(budget["claimed_total"]), "Reconcile claimed total.")
    require(total <= cents(budget["max_budget"]), "Request exceeds cap.")
    declarations = [s for s in draft.splitlines() if s.lstrip().lower().startswith("requested total")]
    require(declarations == ["Requested total: " + budget["claimed_total"]],
            "Use one Requested total line matching the packet.")
    require(all("file" not in p for p in packet.get("prompts", [])), "Use inline packet responses.")
    result = grant_check.audit_packet(packet)
    if result.errors:
        raise ValueError("Fix packet. " + result.errors[0])
    approvals = job.get("approvals")
    require(isinstance(approvals, dict) and approvals, "List required approvals.")
    for label, value in approvals.items():
        require(text(label) and value is True, f"Confirm outstanding approval for {label}.")
    return len(result.warnings)


def check(path, expect=None):
    files = {}
    roles_by_file = {}

    def read(name, role="source"):
        require(text(name) and Path(name).name == name and name not in (".", "..") and "\\" not in name,
                "Use sibling filenames for the draft, brief, packet and evidence.")
        if name not in files:
            p = path.parent / name
            require(not p.is_symlink() and p.is_file(), f"Supply local file {name}.")
            files[name] = p.read_bytes()
        if role != "source":
            record = (path.parent / name).stat()
            key = (record.st_dev, record.st_ino)
            require(key not in roles_by_file, "Separate the job, draft, brief and packet.")
            roles_by_file[key] = role
        return files[name].decode("utf-8")

    job = decode(read(path.name, "job"))
    require(job["kind"] in ("report", "grant"), "Select report or grant.")
    brief, draft = read(job["brief"], "brief"), read(job["draft"], "draft")
    draft_path = path.parent / job["draft"]
    require(not re.search(r"[\v\f\x1c-\x1e\x85\u2028\u2029]", draft), "Use plain line breaks.")
    draft = draft.replace("\r\n", "\n").replace("\r", "\n")
    require(not re.search(r"(?m)```|~~~|<!--|^(?: {4}| *\t| *>[ >]*)", draft),
            "Use plain sections without code, quotations or comments.")
    require("[MISSING]" not in draft and not grant_check.PLACEHOLDER_RE.search(draft), "Resolve draft placeholders.")
    sections = job["sections"]
    require(isinstance(sections, dict) and sections, "List required sections from the brief.")
    bodies = {}
    current = None
    for line in draft.splitlines():
        if re.match(r"^\s*#{1,2}(?:\s|$)", line):
            require(re.fullmatch(r"#{1,2} [^\s#].*", line) and line == line.rstrip()
                    and not re.search(r"\s#+$", line),
                    "Use plain headings at column one.")
            current = line[3:] if line.startswith("## ") else None
            if current is not None:
                require(current not in sections or current not in bodies, f"Duplicate heading {current}")
                bodies[current] = []
        elif re.fullmatch(r"\s*(?:-+|=+)\s*", line):
            raise ValueError("Use plain headings without underlines.")
        elif current is not None:
            bodies[current].append(line)
    for heading, excerpt in sections.items():
        require(text(heading) and text(excerpt) and excerpt in brief, f"Check brief requirement for {heading}.")
        require(any(s.strip() for s in bodies.get(heading, [])), f"Draft section {heading}.")
    roles = set()
    require(isinstance(job["evidence"], list), "List evidence rows.")
    for i, row in enumerate(job["evidence"], 1):
        label = f"Check evidence row {i}"
        section, claim, role = row["section"], row["claim"], row["role"]
        require(role in ("support", "counter", "limit"), label + " role.")
        require(section in sections and text(claim) and claim in "\n".join(bodies[section]),
                label + f" claim in {section}.")
        n, quote = row["line"], row["quote"]
        lines = read(row["source"]).splitlines()
        source = path.parent / row["source"]
        require(not source.samefile(draft_path) and not source.samefile(path), label + " needs an external source.")
        require(type(n) is int and 1 <= n <= len(lines) and text(quote) and quote in lines[n - 1],
                label + f" quote at {row['source']} line {n}.")
        roles.add(role)
    require("support" in roles and roles & {"limit", "counter"}, "Add support and counter or limit evidence.")
    warnings = 0
    if job["kind"] == "grant":
        warnings = grant(job, decode(read(job["packet"], "packet")), draft)
    else:
        require("packet" not in job and "approvals" not in job, "Use grant mode for a packet.")
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
    digest = hashlib.sha256(json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    require(expect is None or expect == digest, "Inputs changed. Review the new files.")
    return {"status": "REVIEW", "sha256": digest, "packet_warnings": warnings,
            "next": "Independently check meaning, omitted requirements and authority. No submission."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("--expect")
    args = parser.parse_args()
    try:
        result = check(args.job, args.expect)
    except (KeyError, OSError, ValueError, TypeError, AttributeError, ArithmeticError, RecursionError) as e:
        message = f"Check missing field {e}" if isinstance(e, KeyError) else str(e)
        result = {"status": "BLOCKED", "next": message[:180]}
        while len(json.dumps(result)) >= 768:
            result["next"] = result["next"][:-20]
    print(json.dumps(result))
    return 0 if result["status"] == "REVIEW" else 2


if __name__ == "__main__":
    sys.exit(main())
