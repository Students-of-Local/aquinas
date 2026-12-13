#!/usr/bin/env python3
"""Repository integrity validator for Students-of-Local/aquinas (stdlib only).

Checks:
1. Root SKILL.md is byte-identical to skills/aquinas/SKILL.md.
2. Every skills/*/SKILL.md has valid YAML front matter (name matches directory,
   non-empty description <= 1024 chars).
3. Every routed skills/<name>/SKILL.md and references/<file>, templates/<file>,
   scripts/<file> named in SKILL.md exists on disk.
4. Zero em/en dashes outside code fences in every SKILL.md and references/*.md.
5. Zero private-info strings across the entire repository.
6. All plugin JSON manifests parse cleanly and have name == "aquinas".
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MANIFEST_PATHS = [
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
    ".cursor-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
]

# Generic structural privacy and secret patterns (zero personal strings or hostnames in public code).
FORBIDDEN_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        label,
        re.compile(pat, flags),
    )
    for label, pat, flags in [
        ("local-macos-path", r"/Us" + r"ers/", 0),
        ("local-linux-path", r"/ho" + r"me/", 0),
        ("local-windows-path", r"[A-Za-z]:\\Us" + r"ers\\", 0),
        ("scratch-session-path", r"\.t3/(?:scratch|userdata)/|/tmp/claude-\d+/-home-", 0),
        ("private-key-header", r"-----BEGIN (?:RSA |OPENSSH |EC |DSA |PGP )?PRIVATE KEY-----", 0),
        ("github-token", r"\b(?:ghp_[A-Za-z0-9]{36}|gho_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,})\b", 0),
        ("aws-access-key", r"\bAKIA[0-9A-Z]{16}\b", 0),
        ("google-api-key", r"\bAIza[0-9A-Za-z_-]{35}\b", 0),
        ("tailscale-cgnat-ip", r"\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}\b(?!/\d)", 0),
    ]
]

BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".woff", ".woff2", ".mp3", ".mp4", ".zip"
}

PATH_REF_RE = re.compile(
    r"`((?:skills/[a-z0-9-]+/SKILL\.md)|(?:(?:references|templates|scripts)/[A-Za-z0-9_.-]+\.[A-Za-z0-9]+))`"
)


def parse_front_matter(text: str) -> tuple[dict[str, str] | None, str | None]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "missing opening '---' YAML front matter"
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, "missing closing '---' YAML front matter"

    data: dict[str, str] = {}
    i = 1
    while i < end_idx:
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m:
            return None, f"malformed YAML front matter line {i + 1}: {line!r}"
        key, val = m.group(1), m.group(2).strip()
        if val in {">", ">-", "|", "|-"}:
            folded = val.startswith(">")
            block_lines: list[str] = []
            i += 1
            while i < end_idx and (lines[i].startswith(" ") or lines[i].startswith("\t") or not lines[i].strip()):
                block_lines.append(lines[i].strip())
                i += 1
            data[key] = (" ".join(b for b in block_lines if b) if folded else "\n".join(block_lines)).strip()
            continue
        if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
            val = val[1:-1]
        data[key] = val
        i += 1
    return data, None


def find_dashes_outside_fences(text: str) -> list[int]:
    hits: list[int] = []
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if not in_fence and ("\u2014" in line or "\u2013" in line):
            hits.append(lineno)
    return hits


def validate_repo(root: Path) -> list[str]:
    errors: list[str] = []

    # 1. Root SKILL.md == skills/aquinas/SKILL.md
    root_skill = root / "SKILL.md"
    router_skill = root / "skills" / "aquinas" / "SKILL.md"
    if not root_skill.is_file():
        errors.append("Missing root SKILL.md")
    if not router_skill.is_file():
        errors.append("Missing skills/aquinas/SKILL.md")
    if root_skill.is_file() and router_skill.is_file():
        if root_skill.read_bytes() != router_skill.read_bytes():
            errors.append("Root SKILL.md is not byte-identical to skills/aquinas/SKILL.md")

    # 2. Every skills/*/SKILL.md has valid YAML front matter
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        errors.append("Missing skills/ directory")
        skill_files: list[Path] = []
    else:
        skill_files = sorted(skills_dir.glob("*/SKILL.md"))
        if not skill_files:
            errors.append("No skills/*/SKILL.md files found")

    for sf in skill_files:
        rel = sf.relative_to(root)
        expected_name = sf.parent.name
        text = sf.read_text(encoding="utf-8")
        fm, err = parse_front_matter(text)
        if err:
            errors.append(f"{rel}: {err}")
            continue
        assert fm is not None
        name = fm.get("name", "")
        desc = fm.get("description", "")
        if name != expected_name:
            errors.append(f"{rel}: front matter name '{name}' does not match directory '{expected_name}'")
        if not desc:
            errors.append(f"{rel}: front matter description is empty")
        elif len(desc) > 1024:
            errors.append(f"{rel}: front matter description exceeds 1024 chars ({len(desc)})")

    # 3. Every routed skills/<name>/SKILL.md and references/templates/scripts path in SKILL.md exists
    if root_skill.is_file():
        root_text = root_skill.read_text(encoding="utf-8")
        for m in PATH_REF_RE.finditer(root_text):
            ref_rel = m.group(1)
            if not (root / ref_rel).is_file():
                errors.append(f"SKILL.md references missing file: {ref_rel}")

    # 4. Zero em/en dashes outside code fences in every SKILL.md and references/*.md
    dash_targets: list[Path] = []
    if root_skill.is_file():
        dash_targets.append(root_skill)
    dash_targets.extend(skill_files)
    refs_dir = root / "references"
    if refs_dir.is_dir():
        dash_targets.extend(sorted(refs_dir.glob("*.md")))

    for md in dash_targets:
        bad_lines = find_dashes_outside_fences(md.read_text(encoding="utf-8"))
        if bad_lines:
            rel = md.relative_to(root)
            errors.append(f"{rel}: em/en dash found on lines {bad_lines}")

    # 5. Zero private-info strings across the entire repo
    for p in sorted(root.rglob("*")):
        if not p.is_file() or ".git" in p.parts or "__pycache__" in p.parts:
            continue
        if p.suffix.lower() in BINARY_EXTS:
            continue
        rel = p.relative_to(root)
        try:
            content = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for label, pat in FORBIDDEN_PATTERNS:
            for lineno, line in enumerate(content.splitlines(), 1):
                if pat.search(line):
                    errors.append(f"Private-info violation ({label}) in {rel}:{lineno}")
                    break

    # 6. All plugin JSON manifests parse cleanly and have name == "aquinas"
    for mrel in MANIFEST_PATHS:
        mp = root / mrel
        if not mp.is_file():
            errors.append(f"Missing plugin manifest: {mrel}")
            continue
        try:
            payload = json.loads(mp.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {mrel}: {exc}")
            continue
        if not isinstance(payload, dict) or payload.get("name") != "aquinas":
            errors.append(f"{mrel}: expected top-level name == 'aquinas', got {payload.get('name')!r}")
        if "plugins" in payload and isinstance(payload["plugins"], list):
            for idx, item in enumerate(payload["plugins"]):
                if not isinstance(item, dict) or item.get("name") != "aquinas":
                    errors.append(
                        f"{mrel}: plugins[{idx}].name must be 'aquinas', got {item.get('name') if isinstance(item, dict) else item!r}"
                    )

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the Aquinas repository.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (defaults to parent of scripts/)",
    )
    args = parser.parse_args(argv)
    errors = validate_repo(args.root)
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        print(f"check.py FAILED ({len(errors)} error(s))", file=sys.stderr)
        return 1
    skill_count = len(list((args.root / "skills").glob("*/SKILL.md")))
    ref_count = len(list((args.root / "references").glob("*.md")))
    print(f"check.py PASSED ({skill_count} skills, {ref_count} references, {len(MANIFEST_PATHS)} manifests, 0 errors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
