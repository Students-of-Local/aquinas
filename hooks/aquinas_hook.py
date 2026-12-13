#!/usr/bin/env python3
"""Aquinas academic & Socratic learning enforcement hook (PostToolUse + CLI).

Supports standard agent hook JSON on stdin (Claude Code / OpenCode / Local Studio / Antigravity):
  PostToolUse (Write / Edit):
    - On .bib files or manuscripts (.md, .tex, .typ): runs scripts/cite_check.py and flags
      placeholder citations ([citation needed], Author2024, TBD DOI) plus em/en dashes.
    - On grant/scholarship packet JSON (*grant*.json, *packet*.json): runs scripts/grant_check.py
      when applicable and returns failing checklist items directly in additionalContext.
    - On study/quiz/lab HTML files: enforces Aquinas Rule 2.3.7 (no answer leaks inside alt=,
      title=, or aria-label= attributes) and nudges AQUINAS_TIER=small models writing >120 lines
      of raw study HTML to use scripts/build_study_pack.py with a compact JSON spec instead.

Standalone CLI:
  python3 hooks/aquinas_hook.py --check path/to/file.md [--tier small|medium|frontier]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CITE_CHECK = ROOT / "scripts" / "cite_check.py"
GRANT_CHECK = ROOT / "scripts" / "grant_check.py"

VALID_TIERS = ("small", "medium", "frontier")
PLACEHOLDER_CITE_RE = re.compile(
    r"\[(?:citation needed|insert citation|source needed|todo:?\s*cite|tbd)\]|10\.xxxx/|doi:\s*tbd",
    re.IGNORECASE,
)
ANSWER_LEAK_ATTR_RE = re.compile(
    r"""(?:alt|title|aria-label)\s*=\s*["'][^"']*(?:answer\s*is|correct\s+answer|solution:)[^"']*["']""",
    re.IGNORECASE,
)
SMALL_HTML_HINT = (
    "[Aquinas Tier: small] You wrote a large raw interactive study HTML file ({lines} lines). "
    "Small models get cleaner, zero-leak study tools by emitting a compact JSON spec into:\n"
    "  python3 scripts/build_study_pack.py spec.json out.html\n"
    "(supports mode: 'flashcards', 'quiz', or 'guide' with commit-before-reveal UX)."
)


def current_tier(override: str | None = None) -> str:
    raw = (override or os.environ.get("AQUINAS_TIER") or "medium").strip().lower()
    return raw if raw in VALID_TIERS else "medium"


def _strip_code_fences(text: str) -> str:
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def _run_py(script: Path, *args: str) -> tuple[int, str]:
    if not script.is_file():
        return 0, ""
    try:
        proc = subprocess.run(
            [sys.executable, "-B", str(script), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )
    except (subprocess.TimeoutExpired, OSError):
        return 0, ""
    return proc.returncode, (proc.stdout + "\n" + proc.stderr).strip()


def inspect_written_file(path_str: str, tier: str) -> list[str]:
    notes: list[str] = []
    if not path_str or "\x00" in path_str:
        return notes
    try:
        p = Path(path_str)
        if p.is_symlink() or not p.is_file():
            return notes
        resolved = p.resolve()
    except (OSError, ValueError):
        return notes

    ext = p.suffix.lower()
    name_low = p.name.lower()

    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return notes

    if ext == ".bib":
        rc, out = _run_py(CITE_CHECK, "--bib", str(resolved))
        if rc != 0 and out:
            notes.append(f"[Aquinas cite-hook] {p.name} failed cite_check.py:\n{out[:1200]}")
    elif ext in (".md", ".tex", ".typ"):
        if PLACEHOLDER_CITE_RE.search(text):
            notes.append(
                f"[Aquinas citation-guard] {p.name} contains unverified placeholder citations "
                "(e.g. [citation needed] or 10.xxxx/). Verify every source from a primary record "
                "and run `python3 scripts/cite_check.py --bib <file.bib>` before delivering."
            )
        prose = _strip_code_fences(text) if ext == ".md" else text
        if "\u2014" in prose or "\u2013" in prose:
            notes.append(
                f"[Aquinas style-hook] {p.name} contains em/en dashes. Aquinas prose uses plain "
                "punctuation without em or en dashes (Rule 2.4.3)."
            )
    elif ext == ".json" and ("grant" in name_low or "packet" in name_low):
        rc, out = _run_py(GRANT_CHECK, "--spec", str(resolved))
        if rc != 0 and out:
            notes.append(f"[Aquinas grant-hook] {p.name} failed grant_check.py:\n{out[:1200]}")
    elif ext in (".html", ".htm"):
        if ANSWER_LEAK_ATTR_RE.search(text):
            notes.append(
                f"[Aquinas socratic-hook] {p.name} leaks an answer inside an alt/title/aria-label attribute "
                "(violates Aquinas Rule 2.3.7). Remove answer text from accessibility attributes before committing."
            )
        lines = text.count("\n") + 1
        if tier == "small" and lines > 120 and "Aquinas Study Pack" not in text:
            notes.append(SMALL_HTML_HINT.format(lines=lines))

    return notes


def handle_event(payload: dict, tier_override: str | None = None) -> tuple[int, dict]:
    tier = current_tier(tier_override)
    tool = str(payload.get("tool_name") or "")
    inp = payload.get("tool_input") or {}
    if not isinstance(inp, dict):
        inp = {}

    notes: list[str] = []
    if tool.lower() in ("write", "edit", "multiedit", "patch", "apply_patch"):
        fpath = str(inp.get("file_path") or inp.get("filePath") or inp.get("path") or "")
        notes.extend(inspect_written_file(fpath, tier))

    if notes:
        return 0, {
            "hookSpecificOutput": {
                "hookEventName": "PostToolUse",
                "additionalContext": "\n\n".join(notes),
            }
        }
    return 0, {}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Aquinas academic & Socratic enforcement hook and CLI checker.")
    ap.add_argument("--check", dest="check_file", help="Run PostToolUse checks directly on a file.")
    ap.add_argument("--tier", choices=VALID_TIERS, default=None, help="Override model tier (small|medium|frontier).")
    args = ap.parse_args(argv)

    if args.check_file is not None:
        tier = current_tier(args.tier)
        notes = inspect_written_file(args.check_file, tier)
        print(json.dumps({"ok": len(notes) == 0, "tier": tier, "notes": notes}))
        return 0 if not notes else 1

    try:
        raw = sys.stdin.buffer.read().decode("utf-8", errors="replace").strip()
    except OSError:
        return 0
    if not raw:
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0
    if not isinstance(payload, dict):
        return 0
    code, out = handle_event(payload, args.tier)
    if out:
        print(json.dumps(out))
    return code


if __name__ == "__main__":
    sys.exit(main())
