#!/usr/bin/env python3
"""Deterministic scholarship, fellowship, and grant packet auditor (stdlib only).

Audits a JSON application packet (or a JSON spec paired with external Markdown/text
response files) for:
- Required fields present and non-empty (top-level/fields and required prompts)
- Exact word-count and character-count limits per prompt (max_words, max_chars,
  plus optional min_words, min_chars)
- Budget arithmetic: non-negative line items, quantity * unit_cost consistency,
  indirect/F&A rate cap check, claimed total accuracy, and max_budget cap
- Zero placeholder strings (TODO, TBD, [INSERT, XXX, LOREM IPSUM)
- Zero em/en dashes outside Markdown code fences (error by default; configurable)
- Deadline status against today (or --today YYYY-MM-DD for deterministic runs)

Exit codes:
  0: No errors (warnings may be present)
  1: One or more errors found
  2: CLI usage, missing input file, or malformed JSON error
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

PLACEHOLDER_RE = re.compile(
    r"(?i)\b(?:TODO|TBD|XXX|LOREM\s+IPSUM)\b|\[INSERT\b"
)

PENNY = Decimal("0.01")


@dataclass
class AuditResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    prompts: list[dict[str, Any]] = field(default_factory=list)
    budget_summary: dict[str, Any] | None = None
    deadline_summary: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": len(self.errors) == 0,
            "error_count": len(self.errors),
            "warning_count": len(self.warnings),
            "errors": self.errors,
            "warnings": self.warnings,
            "prompts": self.prompts,
            "budget": self.budget_summary,
            "deadline": self.deadline_summary,
        }


def _strip_code_fences(text: str) -> str:
    out_lines: list[str] = []
    in_fence = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            out_lines.append("")
            continue
        out_lines.append("" if in_fence else line)
    return "\n".join(out_lines)


def _to_decimal(val: Any, label: str, errors: list[str]) -> Decimal | None:
    if isinstance(val, bool) or val is None:
        errors.append(f"Invalid numeric value for {label}: {val!r}")
        return None
    try:
        return Decimal(str(val))
    except (InvalidOperation, ValueError):
        errors.append(f"Invalid numeric value for {label}: {val!r}")
        return None


def _round_money(val: Decimal) -> Decimal:
    return val.quantize(PENNY, rounding=ROUND_HALF_UP)


def _scan_text_hygiene(
    text: str,
    label: str,
    dash_policy: str,
    errors: list[str],
    warnings: list[str],
) -> None:
    clean = _strip_code_fences(text)
    for lineno, line in enumerate(clean.splitlines(), 1):
        for m in PLACEHOLDER_RE.finditer(line):
            errors.append(f"Placeholder '{m.group(0)}' found in {label} (line {lineno})")
        if dash_policy != "ignore" and ("\u2014" in line or "\u2013" in line):
            msg = f"Em/en dash found in {label} (line {lineno})"
            if dash_policy == "error":
                errors.append(msg)
            else:
                warnings.append(msg)


def _is_non_empty(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return len(value) > 0
    return True


def _resolve_prompt_text(
    prompt_id: str,
    entry: dict[str, Any],
    base_dir: Path | None,
    responses_dir: Path | None,
    response_overrides: dict[str, Path],
    errors: list[str],
) -> str:
    if prompt_id in response_overrides:
        rp = response_overrides[prompt_id]
        if not rp.is_file():
            errors.append(f"Prompt '{prompt_id}': response file not found: {rp}")
            return ""
        return rp.read_text(encoding="utf-8")

    if "file" in entry and entry["file"]:
        raw_path = Path(str(entry["file"]))
        candidates: list[Path] = []
        if raw_path.is_absolute():
            candidates.append(raw_path)
        else:
            if responses_dir is not None:
                candidates.append(responses_dir / raw_path)
            if base_dir is not None:
                candidates.append(base_dir / raw_path)
            candidates.append(raw_path)
        for cand in candidates:
            if cand.is_file():
                return cand.read_text(encoding="utf-8")
        errors.append(f"Prompt '{prompt_id}': referenced file not found: {entry['file']}")
        return ""

    if "text" in entry and entry["text"] is not None:
        return str(entry["text"])

    if responses_dir is not None:
        for ext in (".md", ".txt"):
            cand = responses_dir / f"{prompt_id}{ext}"
            if cand.is_file():
                return cand.read_text(encoding="utf-8")

    return ""


def _parse_iso_date(raw: str) -> dt.date | None:
    s = raw.strip()
    if not s:
        return None
    date_part = s.split("T", 1)[0].split(" ", 1)[0]
    try:
        return dt.date.fromisoformat(date_part)
    except ValueError:
        return None


def _audit_budget(budget: dict[str, Any], result: AuditResult, dash_policy: str) -> None:
    items = budget.get("items", [])
    if not isinstance(items, list):
        result.errors.append("Budget 'items' must be a list")
        return

    direct_total = Decimal("0.00")
    indirect_base = Decimal("0.00")
    has_item_error = False

    for idx, item in enumerate(items, 1):
        if not isinstance(item, dict):
            result.errors.append(f"Budget item #{idx} must be an object")
            has_item_error = True
            continue
        name = str(item.get("name", f"item_{idx}")).strip() or f"item_{idx}"
        _scan_text_hygiene(name, f"budget.items[{idx}].name", dash_policy, result.errors, result.warnings)
        if "notes" in item and isinstance(item["notes"], str):
            _scan_text_hygiene(item["notes"], f"budget.items[{idx}].notes", dash_policy, result.errors, result.warnings)

        if "amount" in item:
            amt = _to_decimal(item["amount"], f"budget item '{name}' amount", result.errors)
        elif "quantity" in item and "unit_cost" in item:
            q = _to_decimal(item["quantity"], f"budget item '{name}' quantity", result.errors)
            uc = _to_decimal(item["unit_cost"], f"budget item '{name}' unit_cost", result.errors)
            if q is None or uc is None:
                has_item_error = True
                continue
            if q < 0 or uc < 0:
                result.errors.append(f"Budget item '{name}' has negative quantity or unit_cost")
                has_item_error = True
                continue
            amt = _round_money(q * uc)
        else:
            result.errors.append(f"Budget item '{name}' missing 'amount' (or 'quantity' and 'unit_cost')")
            has_item_error = True
            continue

        if amt is None:
            has_item_error = True
            continue

        if amt < 0:
            result.errors.append(f"Budget item '{name}' has negative amount: {amt}")
            has_item_error = True
            continue

        if "quantity" in item and "unit_cost" in item and "amount" in item:
            q = _to_decimal(item["quantity"], f"budget item '{name}' quantity", result.errors)
            uc = _to_decimal(item["unit_cost"], f"budget item '{name}' unit_cost", result.errors)
            if q is not None and uc is not None:
                if q < 0 or uc < 0:
                    result.errors.append(f"Budget item '{name}' has negative quantity or unit_cost")
                else:
                    expected_line = _round_money(q * uc)
                    if abs(_round_money(amt) - expected_line) > PENNY:
                        result.errors.append(
                            f"Budget item '{name}' math mismatch: quantity ({q}) * unit_cost ({uc}) = {expected_line}, got amount {amt}"
                        )

        amt_rounded = _round_money(amt)
        direct_total += amt_rounded
        if not item.get("indirect_exempt", False):
            indirect_base += amt_rounded

    indirect_amount = Decimal("0.00")
    indirect_rate_dec: Decimal | None = None

    if "indirect_rate" in budget and budget["indirect_rate"] is not None:
        indirect_rate_dec = _to_decimal(budget["indirect_rate"], "budget.indirect_rate", result.errors)
        if indirect_rate_dec is not None:
            if indirect_rate_dec < 0:
                result.errors.append(f"Budget indirect_rate cannot be negative: {indirect_rate_dec}")
            if "max_indirect_rate" in budget and budget["max_indirect_rate"] is not None:
                max_ir = _to_decimal(budget["max_indirect_rate"], "budget.max_indirect_rate", result.errors)
                if max_ir is not None and indirect_rate_dec > max_ir:
                    result.errors.append(
                        f"Budget indirect_rate ({indirect_rate_dec}) exceeds max_indirect_rate ({max_ir})"
                    )
            indirect_amount = _round_money(indirect_base * indirect_rate_dec)

    if "indirect_amount" in budget and budget["indirect_amount"] is not None:
        claimed_indirect = _to_decimal(budget["indirect_amount"], "budget.indirect_amount", result.errors)
        if claimed_indirect is not None:
            if claimed_indirect < 0:
                result.errors.append(f"Budget indirect_amount cannot be negative: {claimed_indirect}")
            elif indirect_rate_dec is not None:
                if abs(_round_money(claimed_indirect) - indirect_amount) > PENNY:
                    result.errors.append(
                        f"Budget indirect_amount mismatch: expected {indirect_amount} "
                        f"({indirect_rate_dec} * {indirect_base}), got {claimed_indirect}"
                    )
            else:
                indirect_amount = _round_money(claimed_indirect)

    computed_total = _round_money(direct_total + indirect_amount)

    claimed_key = "claimed_total" if "claimed_total" in budget else ("total" if "total" in budget else None)
    claimed_total_dec: Decimal | None = None
    if claimed_key is not None and budget[claimed_key] is not None:
        claimed_total_dec = _to_decimal(budget[claimed_key], f"budget.{claimed_key}", result.errors)
        if claimed_total_dec is not None:
            if claimed_total_dec < 0:
                result.errors.append(f"Budget {claimed_key} cannot be negative: {claimed_total_dec}")
            elif not has_item_error and abs(_round_money(claimed_total_dec) - computed_total) > PENNY:
                result.errors.append(
                    f"Budget total mismatch: items + indirect = {computed_total}, but {claimed_key} = {claimed_total_dec}"
                )

    max_budget_dec: Decimal | None = None
    if "max_budget" in budget and budget["max_budget"] is not None:
        max_budget_dec = _to_decimal(budget["max_budget"], "budget.max_budget", result.errors)
        if max_budget_dec is not None:
            if max_budget_dec < 0:
                result.errors.append(f"Budget max_budget cannot be negative: {max_budget_dec}")
            elif computed_total > _round_money(max_budget_dec):
                result.errors.append(
                    f"Budget total ({computed_total}) exceeds max_budget ({_round_money(max_budget_dec)})"
                )

    result.budget_summary = {
        "direct_total": float(direct_total),
        "indirect_amount": float(indirect_amount),
        "computed_total": float(computed_total),
        "claimed_total": float(claimed_total_dec) if claimed_total_dec is not None else None,
        "max_budget": float(max_budget_dec) if max_budget_dec is not None else None,
        "item_count": len(items),
    }


def audit_packet(
    packet: dict[str, Any],
    *,
    base_dir: Path | None = None,
    responses_dir: Path | None = None,
    response_overrides: dict[str, Path] | None = None,
    today: dt.date | None = None,
    dash_policy: str = "error",
) -> AuditResult:
    result = AuditResult()
    overrides = response_overrides or {}
    today_date = today or dt.date.today()

    if not isinstance(packet, dict):
        result.errors.append("Packet root must be a JSON object")
        return result

    # 1. Scan top-level string metadata for placeholders/dashes
    for meta_key in ("award", "funder", "applicant", "url", "notes"):
        val = packet.get(meta_key)
        if isinstance(val, str):
            _scan_text_hygiene(val, meta_key, dash_policy, result.errors, result.warnings)

    # 2. Required fields and form fields check
    fields_obj = packet.get("fields", {})
    if fields_obj is not None and not isinstance(fields_obj, dict):
        result.errors.append("'fields' must be a JSON object")
        fields_obj = {}

    for fname, fval in fields_obj.items():
        if isinstance(fval, str):
            _scan_text_hygiene(fval, f"fields.{fname}", dash_policy, result.errors, result.warnings)

    req_fields = packet.get("required_fields", [])
    if not isinstance(req_fields, list):
        result.errors.append("'required_fields' must be a list of field names")
    else:
        for req in req_fields:
            key = str(req)
            if key in fields_obj:
                val = fields_obj[key]
            elif key in packet:
                val = packet[key]
            else:
                val = None
            if not _is_non_empty(val):
                result.errors.append(f"Missing or empty required field: '{key}'")

    # 3. Deadline check
    if "deadline" in packet and packet["deadline"] is not None:
        raw_deadline = str(packet["deadline"]).strip()
        if not raw_deadline:
            result.errors.append("Deadline field is empty")
        else:
            dl_date = _parse_iso_date(raw_deadline)
            if dl_date is None:
                result.errors.append(f"Invalid deadline date format (expected YYYY-MM-DD): {raw_deadline!r}")
            else:
                days_remaining = (dl_date - today_date).days
                result.deadline_summary = {
                    "deadline": dl_date.isoformat(),
                    "today": today_date.isoformat(),
                    "days_remaining": days_remaining,
                }
                if days_remaining < 0:
                    result.errors.append(
                        f"Deadline {dl_date.isoformat()} has passed ({abs(days_remaining)} day(s) before {today_date.isoformat()})"
                    )
                elif days_remaining <= 7:
                    result.warnings.append(
                        f"Deadline {dl_date.isoformat()} is approaching ({days_remaining} day(s) remaining from {today_date.isoformat()})"
                    )

    # 4. Prompt responses check (required, word/char limits, placeholders, dashes)
    prompts = packet.get("prompts", [])
    if not isinstance(prompts, list):
        result.errors.append("'prompts' must be a list")
    else:
        seen_ids: set[str] = set()
        for idx, entry in enumerate(prompts, 1):
            if not isinstance(entry, dict):
                result.errors.append(f"Prompt entry #{idx} must be an object")
                continue
            pid = str(entry.get("id", f"prompt_{idx}")).strip() or f"prompt_{idx}"
            if pid in seen_ids:
                result.errors.append(f"Duplicate prompt id: '{pid}'")
            seen_ids.add(pid)

            required = bool(entry.get("required", True))
            text = _resolve_prompt_text(pid, entry, base_dir, responses_dir, overrides, result.errors)
            stripped = text.strip()
            count_spaces = bool(entry.get("count_spaces", True))

            words = len(stripped.split()) if stripped else 0
            chars = len(stripped) if count_spaces else len(re.sub(r"\s+", "", stripped))

            max_words = entry.get("max_words")
            min_words = entry.get("min_words")
            max_chars = entry.get("max_chars")
            min_chars = entry.get("min_chars")

            result.prompts.append(
                {
                    "id": pid,
                    "required": required,
                    "words": words,
                    "max_words": max_words,
                    "min_words": min_words,
                    "chars": chars,
                    "max_chars": max_chars,
                    "min_chars": min_chars,
                }
            )

            if required and not stripped:
                result.errors.append(f"Required prompt '{pid}' is missing or empty")
                continue

            if stripped:
                _scan_text_hygiene(text, f"prompt '{pid}'", dash_policy, result.errors, result.warnings)

            if max_words is not None and words > int(max_words):
                result.errors.append(
                    f"Prompt '{pid}' exceeds max_words: {words} > {int(max_words)}"
                )
            if min_words is not None and stripped and words < int(min_words):
                result.errors.append(
                    f"Prompt '{pid}' is below min_words: {words} < {int(min_words)}"
                )
            if max_chars is not None and chars > int(max_chars):
                result.errors.append(
                    f"Prompt '{pid}' exceeds max_chars: {chars} > {int(max_chars)}"
                )
            if min_chars is not None and stripped and chars < int(min_chars):
                result.errors.append(
                    f"Prompt '{pid}' is below min_chars: {chars} < {int(min_chars)}"
                )

    # 5. Budget check
    if "budget" in packet and packet["budget"] is not None:
        if not isinstance(packet["budget"], dict):
            result.errors.append("'budget' must be a JSON object")
        else:
            _audit_budget(packet["budget"], result, dash_policy)

    return result


def _parse_response_override(raw: str) -> tuple[str, Path]:
    if "=" not in raw:
        raise argparse.ArgumentTypeError("expected format PROMPT_ID=PATH")
    pid, path_str = raw.split("=", 1)
    pid = pid.strip()
    path_str = path_str.strip()
    if not pid or not path_str:
        raise argparse.ArgumentTypeError("expected non-empty PROMPT_ID=PATH")
    return pid, Path(path_str)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit a scholarship, fellowship, or research grant application packet."
    )
    parser.add_argument(
        "packet",
        nargs="?",
        type=Path,
        help="Path to a JSON application packet file",
    )
    parser.add_argument(
        "--spec",
        type=Path,
        help="Path to a JSON packet/spec file (alternative to positional packet)",
    )
    parser.add_argument(
        "--responses-dir",
        type=Path,
        help="Directory containing <prompt_id>.md or <prompt_id>.txt response files",
    )
    parser.add_argument(
        "--response",
        action="append",
        default=[],
        type=_parse_response_override,
        metavar="ID=PATH",
        help="Bind a specific prompt ID to an external response file (repeatable)",
    )
    parser.add_argument(
        "--today",
        help="Override current date (YYYY-MM-DD) for deterministic deadline checking",
    )
    parser.add_argument(
        "--dash-policy",
        choices=("error", "warn", "ignore"),
        default="error",
        help="How to treat em/en dashes outside code fences (default: error)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit structured JSON output",
    )
    args = parser.parse_args(argv)

    input_path = args.spec or args.packet
    if input_path is None:
        parser.error("provide a packet JSON path or --spec PATH")
    if args.packet is not None and args.spec is not None:
        parser.error("provide either a positional packet path or --spec, not both")

    if not input_path.is_file():
        print(f"Error: file not found: {input_path}", file=sys.stderr)
        return 2

    if args.responses_dir is not None and not args.responses_dir.is_dir():
        print(f"Error: responses directory not found: {args.responses_dir}", file=sys.stderr)
        return 2

    today_date: dt.date | None = None
    if args.today is not None:
        today_date = _parse_iso_date(args.today)
        if today_date is None:
            print(f"Error: invalid --today date (expected YYYY-MM-DD): {args.today}", file=sys.stderr)
            return 2

    try:
        packet = json.loads(input_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Error: invalid JSON in {input_path}: {exc}", file=sys.stderr)
        return 2

    overrides = dict(args.response)
    res = audit_packet(
        packet,
        base_dir=input_path.parent,
        responses_dir=args.responses_dir,
        response_overrides=overrides,
        today=today_date,
        dash_policy=args.dash_policy,
    )

    if args.as_json:
        print(json.dumps(res.to_dict(), indent=2))
    else:
        for w in res.warnings:
            print(f"WARN: {w}")
        for e in res.errors:
            print(f"ERROR: {e}")
        status = "PASS" if not res.errors else "FAIL"
        budget_part = ""
        if res.budget_summary is not None:
            budget_part = f", budget={res.budget_summary['computed_total']:.2f}"
        print(
            f"grant_check {status}: {len(res.prompts)} prompt(s){budget_part}, "
            f"{len(res.errors)} error(s), {len(res.warnings)} warning(s)"
        )

    return 0 if not res.errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
