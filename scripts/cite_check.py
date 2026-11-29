#!/usr/bin/env python3
"""Deterministic bibliography and manuscript citation auditor (stdlib only).

Checks a BibTeX (.bib) file and/or a Markdown/LaTeX manuscript for:
- Valid BibTeX brace balance and entry syntax
- Duplicate BibTeX citation keys
- Missing required fields per entry type
- Malformed DOIs (must match 10.\\d{4,9}/...)
- Citation keys referenced in manuscript text missing from the .bib file
- Uncited entries in the .bib file (reported as warnings)
- Placeholder markers (CITATION NEEDED, TODO, TBD, [CITE], et al., YYYY)

Exit codes:
  0: No errors (warnings may be present)
  1: One or more errors found
  2: CLI usage or missing input file error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

REQUIRED_FIELDS: dict[str, tuple[tuple[str, ...], ...]] = {
    "article": (("author",), ("title",), ("journal", "journaltitle"), ("year", "date")),
    "book": (("author", "editor"), ("title",), ("publisher",), ("year", "date")),
    "incollection": (("author",), ("title",), ("booktitle",), ("publisher",), ("year", "date")),
    "inproceedings": (("author",), ("title",), ("booktitle",), ("year", "date")),
    "conference": (("author",), ("title",), ("booktitle",), ("year", "date")),
    "phdthesis": (("author",), ("title",), ("school", "institution"), ("year", "date")),
    "mastersthesis": (("author",), ("title",), ("school", "institution"), ("year", "date")),
    "techreport": (("author",), ("title",), ("institution",), ("year", "date")),
    "misc": (("title",),),
    "online": (("title",), ("url", "doi")),
    "dataset": (("author",), ("title",), ("year", "date")),
}

DOI_RE = re.compile(r"^10\.\d{4,9}/[^\s\"<>]+$")
PLACEHOLDER_RE = re.compile(
    r"(?i)\b(?:CITATION\s+NEEDED|TODO|TBD)\b|\[CITE\]|et\s+al\.,?\s*YYYY\b"
)

LATEX_CITE_RE = re.compile(
    r"\\(?:(?:no|paren|text|auto|foot|full|super|smart)?cite[a-zA-Z]*)\*?(?:\[[^\]]*\])*\{([^}]*)\}"
)
PANDOC_BRACKET_RE = re.compile(r"\[([^\]]*@[A-Za-z0-9_:.#$%&\-+?<>~/][^\]]*)\]")
PANDOC_KEY_RE = re.compile(r"(?<![A-Za-z0-9._%+-])@([A-Za-z0-9_][A-Za-z0-9_:.#$%&\-+?<>~/]*)")


@dataclass
class BibEntry:
    entry_type: str
    key: str
    fields: dict[str, str] = field(default_factory=dict)
    line: int = 1


@dataclass
class AuditResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    bib_keys: list[str] = field(default_factory=list)
    cited_keys: list[str] = field(default_factory=list)
    uncited_keys: list[str] = field(default_factory=list)
    missing_keys: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "ok": len(self.errors) == 0,
            "error_count": len(self.errors),
            "warning_count": len(self.warnings),
            "errors": self.errors,
            "warnings": self.warnings,
            "bib_keys": self.bib_keys,
            "cited_keys": self.cited_keys,
            "missing_keys": self.missing_keys,
            "uncited_keys": self.uncited_keys,
        }


def _strip_code_fences(text: str) -> str:
    out_lines: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```") or line.strip().startswith("~~~"):
            in_fence = not in_fence
            out_lines.append("")
            continue
        out_lines.append("" if in_fence else line)
    return "\n".join(out_lines)


def _strip_latex_comments(text: str) -> str:
    cleaned: list[str] = []
    for line in text.splitlines():
        out = []
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == "\\" and i + 1 < len(line):
                out.append(line[i : i + 2])
                i += 2
                continue
            if ch == "%":
                break
            out.append(ch)
            i += 1
        cleaned.append("".join(out))
    return "\n".join(cleaned)


def parse_bibtex(text: str, errors: list[str]) -> list[BibEntry]:
    entries: list[BibEntry] = []
    n = len(text)
    i = 0

    def line_at(pos: int) -> int:
        return text.count("\n", 0, pos) + 1

    # Global brace balance check across non-comment text
    depth = 0
    in_quote = False
    escaped = False
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == '"' and depth == 1:
            in_quote = not in_quote
            continue
        if not in_quote:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth < 0:
                    errors.append(f"BibTeX syntax error: unmatched '}}' at line {line_at(idx)}")
                    depth = 0
    if depth != 0:
        errors.append(f"BibTeX syntax error: unclosed '{{' (remaining brace depth {depth})")

    while i < n:
        at = text.find("@", i)
        if at == -1:
            break
        start_line = line_at(at)
        m = re.match(r"@([A-Za-z]+)\s*([{(])", text[at:])
        if not m:
            i = at + 1
            continue
        etype = m.group(1).lower()
        open_delim = m.group(2)
        close_delim = "}" if open_delim == "{" else ")"
        pos = at + m.end()

        # Scan to matching closing delimiter
        d = 1
        q = False
        esc = False
        body_start = pos
        while pos < n and d > 0:
            ch = text[pos]
            if esc:
                esc = False
                pos += 1
                continue
            if ch == "\\":
                esc = True
                pos += 1
                continue
            if ch == '"' and d == 1:
                q = not q
                pos += 1
                continue
            if not q:
                if ch == open_delim:
                    d += 1
                elif ch == close_delim:
                    d -= 1
            pos += 1

        if d != 0:
            errors.append(f"BibTeX syntax error: unclosed @{etype} starting at line {start_line}")
            break

        body = text[body_start : pos - 1].strip()
        i = pos

        if etype in {"comment", "preamble", "string"}:
            continue

        comma = body.find(",")
        if comma == -1:
            errors.append(f"BibTeX syntax error: missing comma after key in @{etype} at line {start_line}")
            continue
        key = body[:comma].strip()
        if not key:
            errors.append(f"BibTeX syntax error: empty citation key in @{etype} at line {start_line}")
            continue

        fields_str = body[comma + 1 :]
        fields: dict[str, str] = {}
        fpos = 0
        flen = len(fields_str)
        while fpos < flen:
            while fpos < flen and fields_str[fpos] in " \t\r\n,":
                fpos += 1
            if fpos >= flen:
                break
            fm = re.match(r"([A-Za-z][A-Za-z0-9_-]*)\s*=\s*", fields_str[fpos:])
            if not fm:
                break
            fname = fm.group(1).lower()
            fpos += fm.end()
            if fpos >= flen:
                break
            parts: list[str] = []
            while fpos < flen:
                while fpos < flen and fields_str[fpos] in " \t\r\n":
                    fpos += 1
                if fpos >= flen or fields_str[fpos] == ",":
                    break
                if fields_str[fpos] == "{":
                    fpos += 1
                    vstart = fpos
                    vd = 1
                    vesc = False
                    while fpos < flen and vd > 0:
                        ch = fields_str[fpos]
                        if vesc:
                            vesc = False
                        elif ch == "\\":
                            vesc = True
                        elif ch == "{":
                            vd += 1
                        elif ch == "}":
                            vd -= 1
                        fpos += 1
                    vend = fpos - 1 if vd == 0 else fpos
                    parts.append(fields_str[vstart:vend])
                elif fields_str[fpos] == '"':
                    fpos += 1
                    vstart = fpos
                    vd = 0
                    vesc = False
                    vend = flen
                    while fpos < flen:
                        ch = fields_str[fpos]
                        if vesc:
                            vesc = False
                        elif ch == "\\":
                            vesc = True
                        elif ch == "{":
                            vd += 1
                        elif ch == "}" and vd > 0:
                            vd -= 1
                        elif ch == '"' and vd == 0:
                            vend = fpos
                            fpos += 1
                            break
                        fpos += 1
                    parts.append(fields_str[vstart:vend])
                else:
                    vstart = fpos
                    while fpos < flen and fields_str[fpos] not in ",#\t\r\n ":
                        fpos += 1
                    if fpos == vstart:
                        break
                    parts.append(fields_str[vstart:fpos])

                while fpos < flen and fields_str[fpos] in " \t\r\n":
                    fpos += 1
                if fpos < flen and fields_str[fpos] == "#":
                    fpos += 1
                    continue
                break
            val = "".join(parts).strip()
            fields[fname] = val

        entries.append(BibEntry(entry_type=etype, key=key, fields=fields, line=start_line))

    return entries


def normalize_doi(raw: str) -> str:
    s = raw.strip()
    s = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", s, flags=re.I)
    s = re.sub(r"^doi:\s*", "", s, flags=re.I)
    return s.strip()


def extract_manuscript_keys(text: str, suffix: str) -> list[str]:
    clean = _strip_code_fences(text)
    if suffix.lower() == ".tex":
        clean = _strip_latex_comments(clean)
    keys: list[str] = []
    seen: set[str] = set()

    def add(k: str) -> None:
        k = k.strip()
        if k and k != "*" and k not in seen:
            seen.add(k)
            keys.append(k)

    for m in LATEX_CITE_RE.finditer(clean):
        for part in m.group(1).split(","):
            add(part)

    for bm in PANDOC_BRACKET_RE.finditer(clean):
        inside = bm.group(1)
        for km in PANDOC_KEY_RE.finditer(inside):
            add(km.group(1).rstrip(".,;:"))

    return keys


def find_placeholders(text: str, label: str, errors: list[str]) -> None:
    clean = _strip_code_fences(text)
    for lineno, line in enumerate(clean.splitlines(), 1):
        for m in PLACEHOLDER_RE.finditer(line):
            errors.append(f"Placeholder marker '{m.group(0)}' in {label}:{lineno}")


def audit(bib_path: Path | None, manuscript_path: Path | None) -> AuditResult:
    res = AuditResult()
    bib_key_set: set[str] = set()

    if bib_path is not None:
        bib_text = bib_path.read_text(encoding="utf-8")
        find_placeholders(bib_text, bib_path.name, res.errors)
        entries = parse_bibtex(bib_text, res.errors)
        seen: dict[str, int] = {}
        for entry in entries:
            if entry.key in seen:
                res.errors.append(
                    f"Duplicate BibTeX key '{entry.key}' at line {entry.line} (first seen at line {seen[entry.key]})"
                )
            else:
                seen[entry.key] = entry.line
                res.bib_keys.append(entry.key)
                bib_key_set.add(entry.key)

            req_groups = REQUIRED_FIELDS.get(entry.entry_type, (("title",),))
            for group in req_groups:
                if not any(entry.fields.get(f, "").strip() for f in group):
                    label = "/".join(group)
                    res.errors.append(
                        f"Missing required field '{label}' in @{entry.entry_type}{{{entry.key}}} (line {entry.line})"
                    )

            doi_val = entry.fields.get("doi", "").strip()
            if doi_val:
                norm = normalize_doi(doi_val)
                if not DOI_RE.match(norm):
                    res.errors.append(
                        f"Malformed DOI '{doi_val}' in @{entry.entry_type}{{{entry.key}}} (line {entry.line})"
                    )

    if manuscript_path is not None:
        ms_text = manuscript_path.read_text(encoding="utf-8")
        find_placeholders(ms_text, manuscript_path.name, res.errors)
        cited = extract_manuscript_keys(ms_text, manuscript_path.suffix)
        res.cited_keys = cited

        # Validate inline DOIs in manuscript if present as doi.org URLs
        for lineno, line in enumerate(_strip_code_fences(ms_text).splitlines(), 1):
            for m in re.finditer(r"https?://(?:dx\.)?doi\.org/([^\s)\]>\"']+)", line, flags=re.I):
                cand = m.group(1).rstrip(".,;:")
                if not DOI_RE.match(cand):
                    res.errors.append(
                        f"Malformed DOI URL '{m.group(0)}' in {manuscript_path.name}:{lineno}"
                    )

        if bib_path is not None:
            cited_set = set(cited)
            for k in cited:
                if k not in bib_key_set:
                    res.missing_keys.append(k)
                    res.errors.append(
                        f"Missing BibTeX entry for cited key '{k}' (referenced in {manuscript_path.name})"
                    )
            for k in res.bib_keys:
                if k not in cited_set:
                    res.uncited_keys.append(k)
                    res.warnings.append(
                        f"Uncited BibTeX entry '{k}' in {bib_path.name}"
                    )

    return res


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit a BibTeX (.bib) file and/or Markdown/LaTeX manuscript."
    )
    parser.add_argument("--bib", type=Path, help="Path to .bib bibliography file")
    parser.add_argument("--manuscript", type=Path, help="Path to .md, .qmd, or .tex manuscript")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output")
    args = parser.parse_args(argv)

    if args.bib is None and args.manuscript is None:
        parser.error("provide at least one of --bib or --manuscript")

    for p in (args.bib, args.manuscript):
        if p is not None and not p.is_file():
            print(f"Error: file not found: {p}", file=sys.stderr)
            return 2

    res = audit(args.bib, args.manuscript)

    if args.as_json:
        print(json.dumps(res.to_dict(), indent=2))
    else:
        for w in res.warnings:
            print(f"WARN: {w}")
        for e in res.errors:
            print(f"ERROR: {e}")
        status = "PASS" if not res.errors else "FAIL"
        print(
            f"cite_check {status}: {len(res.bib_keys)} bib entries, "
            f"{len(res.cited_keys)} cited keys, {len(res.errors)} errors, {len(res.warnings)} warnings"
        )

    return 0 if not res.errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
