#!/usr/bin/env python3
"""Aquinas zero-CDN JSON-driven interactive study pack builder (stdlib only).

Lets Small (1B-9B), Medium (14B-35B), and Frontier models generate clean, accessible,
answer-leak-free interactive flashcard decks, retrieval quizzes, and slim study guides
from one compact JSON spec:

  python3 scripts/build_study_pack.py spec.json out.html

Spec schema:
  {
    "mode": "flashcards" | "quiz" | "guide",
    "title": "Cell Respiration Mastery",
    "topic": "AP Biology Unit 3",
    "theme": "parchment" | "slate",
    "items": [
      {
        "prompt": "Where does the citric acid cycle take place in eukaryotes?",
        "answer": "In the mitochondrial matrix.",
        "hint": "Think inside the inner membrane, not the intermembrane space.",
        "source": "OpenStax Biology 2e, Ch. 7.3"
      }
    ]
  }
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

VALID_MODES = ("flashcards", "quiz", "guide")
VALID_THEMES = ("parchment", "slate")


def fail(msg: str) -> None:
    sys.stderr.write(f"build_study_pack.py: {msg}\n")
    sys.exit(1)


def _str(val: object, name: str, max_len: int = 320, required: bool = False) -> str:
    if val is None:
        if required:
            fail(f"{name} is required")
        return ""
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        val = str(val)
    if not isinstance(val, str):
        fail(f"{name} must be a string")
    s = val.strip()
    if required and not s:
        fail(f"{name} must be non-empty")
    return s[:max_len]


def _first_present(entry: dict, *keys: str):
    for key in keys:
        val = entry.get(key)
        if val is not None and val != "":
            return val
    return None


def validate_spec(raw: object) -> dict:
    if not isinstance(raw, dict):
        fail("spec root must be a JSON object")
    if "items" not in raw and isinstance(raw.get("spec"), dict):
        raw = raw["spec"]

    mode = _str(raw.get("mode", "flashcards"), "mode", 24).lower()
    if mode not in VALID_MODES:
        fail(f"mode must be one of {', '.join(VALID_MODES)}")
    theme = _str(raw.get("theme", "parchment"), "theme", 24).lower()
    if theme not in VALID_THEMES:
        fail(f"theme must be one of {', '.join(VALID_THEMES)}")

    title = _str(raw.get("title"), "title", 120, required=True)
    topic = _str(raw.get("topic", "Active Retrieval Study Pack"), "topic", 96)

    raw_items = raw.get("items") or raw.get("cards") or raw.get("questions")
    if not isinstance(raw_items, list) or not raw_items or len(raw_items) > 60:
        fail("items must be a non-empty list of 1 to 60 objects")

    items = []
    for idx, entry in enumerate(raw_items):
        if not isinstance(entry, dict):
            fail(f"items[{idx}] must be an object")
        prompt = _str(_first_present(entry, "prompt", "question", "front"), f"items[{idx}].prompt", 400, required=True)
        answer = _str(_first_present(entry, "answer", "back"), f"items[{idx}].answer", 600, required=True)
        hint = _str(entry.get("hint", ""), f"items[{idx}].hint", 240)
        source = _str(entry.get("source", ""), f"items[{idx}].source", 160)
        items.append({"prompt": prompt, "answer": answer, "hint": hint, "source": source})

    return {"mode": mode, "theme": theme, "title": title, "topic": topic, "items": items}


def render_html(spec: dict) -> str:
    is_slate = spec["theme"] == "slate"
    bg = "#0f141d" if is_slate else "#f6f1e7"
    surface = "#171e2b" if is_slate else "#ffffff"
    ink = "#f2eee6" if is_slate else "#1a1e24"
    muted = "#9aa5b6" if is_slate else "#555f6e"
    line = "rgba(242, 238, 230, 0.14)" if is_slate else "rgba(26, 30, 36, 0.14)"
    accent = "#d9a441" if is_slate else "#1c4d7a"
    btn_ink = "#0f141d" if is_slate else "#ffffff"
    good = "#2a9d6f"
    warn = "#c85a32"

    safe_json = json.dumps(spec, ensure_ascii=True).replace("<", "\\u003c")
    title_e = html.escape(spec["title"])
    topic_e = html.escape(spec["topic"])
    mode_label = {"flashcards": "SPACED RETRIEVAL DECK", "quiz": "COMMIT-FIRST QUIZ", "guide": "SLIM STUDY GUIDE"}[spec["mode"]]

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="{'dark' if is_slate else 'light'}">
<title>{title_e} | Aquinas Study Pack</title>
<style>
:root {{
  color-scheme: {'dark' if is_slate else 'light'};
  --bg: {bg};
  --surface: {surface};
  --ink: {ink};
  --muted: {muted};
  --line: {line};
  --accent: {accent};
  --btn-ink: {btn_ink};
  --good: {good};
  --warn: {warn};
  --font-display: Georgia, "Times New Roman", serif;
  --font-sans: system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif;
  --font-mono: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
}}
*, *::before, *::after {{ box-sizing: border-box; }}
[hidden] {{ display: none !important; }}
html, body {{
  margin: 0;
  padding: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: var(--font-sans);
  overflow-x: clip;
  scrollbar-width: thin;
  scrollbar-color: var(--line) var(--bg);
}}
.wrap {{
  max-width: 820px;
  margin: 0 auto;
  padding: clamp(20px, 4vw, 44px);
  display: flex;
  flex-direction: column;
  gap: 24px;
}}
header {{
  border-bottom: 1px solid var(--line);
  padding-bottom: 16px;
}}
.eyebrow {{
  margin: 0 0 8px 0;
  font-family: var(--font-mono);
  font-size: 0.74rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--accent);
}}
h1 {{
  margin: 0 0 6px 0;
  font-family: var(--font-display);
  font-weight: 500;
  font-size: clamp(1.8rem, 4vw, 2.75rem);
  line-height: 1.12;
}}
.sub {{ margin: 0; color: var(--muted); font-size: 0.96rem; }}
.panel {{
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 14px;
  padding: clamp(20px, 3vw, 30px);
  display: flex;
  flex-direction: column;
  gap: 16px;
}}
.meta {{
  display: flex;
  justify-content: space-between;
  font-family: var(--font-mono);
  font-size: 0.78rem;
  color: var(--muted);
}}
.prompt {{
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.22rem, 2.3vw, 1.55rem);
  line-height: 1.38;
}}
textarea {{
  width: 100%;
  min-height: 84px;
  padding: 12px 14px;
  border-radius: 10px;
  border: 1px solid var(--line);
  background: var(--bg);
  color: var(--ink);
  font-family: var(--font-sans);
  font-size: 0.96rem;
  resize: vertical;
}}
.row {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
button {{
  padding: 10px 18px;
  border-radius: 999px;
  border: 1px solid var(--line);
  background: transparent;
  color: var(--ink);
  font-family: var(--font-sans);
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: transform 140ms ease-out;
}}
button:hover {{ transform: translateY(-1px); }}
.primary {{ background: var(--accent); color: var(--btn-ink); border-color: var(--accent); }}
.good {{ background: var(--good); color: var(--btn-ink); border-color: var(--good); }}
.warn {{ background: var(--warn); color: var(--btn-ink); border-color: var(--warn); }}
button:focus-visible, textarea:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 2px; }}
.box {{
  padding: 14px 16px;
  border-radius: 10px;
  border: 1px solid var(--line);
  background: var(--bg);
  line-height: 1.55;
}}
.source {{ margin: 8px 0 0 0; font-family: var(--font-mono); font-size: 0.78rem; color: var(--muted); }}
.guide-list {{ display: flex; flex-direction: column; gap: 14px; }}
details {{
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 14px 18px;
}}
summary {{ font-weight: 600; cursor: pointer; }}
@media (prefers-reduced-motion: reduce) {{
  button {{ transition: none; }}
  button:hover {{ transform: none; }}
}}
</style>
</head>
<body>
<main class="wrap">
  <header>
    <p class="eyebrow">{mode_label}</p>
    <h1>{title_e}</h1>
    <p class="sub">{topic_e}</p>
  </header>
  <section id="app" aria-live="polite"></section>
</main>
<script id="pack-data" type="application/json">{safe_json}</script>
<script>
(() => {{
  const PACK = JSON.parse(document.getElementById('pack-data').textContent);
  const app = document.getElementById('app');

  function el(tag, cls, text) {{
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    return node;
  }}

  if (PACK.mode === 'guide') {{
    const list = el('div', 'guide-list');
    PACK.items.forEach((item, idx) => {{
      const d = el('details');
      const s = el('summary', '', (idx + 1) + '. ' + item.prompt);
      const ans = el('p', '', item.answer);
      d.append(s, ans);
      if (item.source) d.append(el('p', 'source', 'Source: ' + item.source));
      list.append(d);
    }});
    app.replaceChildren(list);
    return;
  }}

  let idx = 0;
  let independent = 0;
  let needsSupport = 0;

  function renderCard() {{
    if (idx >= PACK.items.length) {{
      const done = el('div', 'panel');
      done.append(
        el('p', 'eyebrow', 'SESSION COMPLETE'),
        el('p', 'prompt', 'Independent: ' + independent + ' | Needs support: ' + needsSupport + ' of ' + PACK.items.length),
      );
      const again = el('button', 'primary', 'Restart retrieval round');
      again.type = 'button';
      again.addEventListener('click', () => {{ idx = 0; independent = 0; needsSupport = 0; renderCard(); }});
      done.append(again);
      app.replaceChildren(done);
      return;
    }}

    const item = PACK.items[idx];
    const panel = el('div', 'panel');
    const meta = el('div', 'meta');
    meta.append(
      el('span', '', 'Item ' + (idx + 1) + ' of ' + PACK.items.length),
      el('span', '', 'Independent: ' + independent + ' | Review: ' + needsSupport),
    );
    const prompt = el('p', 'prompt', item.prompt);
    const input = el('textarea');
    input.placeholder = 'Commit your answer from memory before revealing...';
    input.setAttribute('aria-label', 'Your retrieval attempt');

    const hintBox = el('div', 'box');
    hintBox.hidden = true;
    const ansBox = el('div', 'box');
    ansBox.hidden = true;

    const actions = el('div', 'row');
    const revealBtn = el('button', 'primary', 'Check answer');
    revealBtn.type = 'button';

    if (item.hint) {{
      const hintBtn = el('button', '', 'Show hint');
      hintBtn.type = 'button';
      hintBtn.addEventListener('click', () => {{
        hintBox.textContent = 'Hint: ' + item.hint;
        hintBox.hidden = false;
      }});
      actions.append(hintBtn);
    }}

    const gradeRow = el('div', 'row');
    gradeRow.hidden = true;
    const okBtn = el('button', 'good', 'Got it independently');
    okBtn.type = 'button';
    okBtn.addEventListener('click', () => {{ independent += 1; idx += 1; renderCard(); }});
    const missBtn = el('button', 'warn', 'Needs another pass');
    missBtn.type = 'button';
    missBtn.addEventListener('click', () => {{ needsSupport += 1; idx += 1; renderCard(); }});
    gradeRow.append(okBtn, missBtn);

    revealBtn.addEventListener('click', () => {{
      ansBox.replaceChildren(el('p', '', item.answer));
      if (item.source) ansBox.append(el('p', 'source', 'Source: ' + item.source));
      ansBox.hidden = false;
      gradeRow.hidden = false;
    }});

    actions.prepend(revealBtn);
    panel.append(meta, prompt, input, actions, hintBox, ansBox, gradeRow);
    app.replaceChildren(panel);
  }}

  renderCard();
}})();
</script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build an answer-leak-free Aquinas interactive study pack HTML from JSON.")
    ap.add_argument("spec", help="Path to JSON study pack specification")
    ap.add_argument("output", help="Path to output HTML file")
    args = ap.parse_args(argv)

    spec_path = Path(args.spec)
    if not spec_path.is_file():
        fail(f"spec file not found: {spec_path}")
    try:
        raw = json.loads(spec_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        fail(f"could not parse spec JSON: {exc}")

    spec = validate_spec(raw)
    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_html(spec), encoding="utf-8")
    print(json.dumps({"ok": True, "output": str(out_path), "mode": spec["mode"], "items": len(spec["items"])}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
