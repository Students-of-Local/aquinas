# Model-Tiered Playbooks and Hook Wiring

Aquinas pairs three capability tiers with mechanical verification hooks (`hooks/hooks.json` and `hooks/aquinas_hook.py`) so small local models stay reliable and frontier models keep hard citation and Socratic invariants enforced automatically.

## 1. Small Models (`1B` to `9B`)

- **Do not hand-code interactive HTML/JS apps:** Emit a 10 to 25 line JSON spec into `scripts/build_study_pack.py` (`mode: "flashcards" | "quiz" | "guide"`). It guarantees keyboard focus, zero external CDNs, commit-before-reveal UX, and zero answer leaks in accessibility attributes.
- **Keep prompts compact:** Load only one routed `skills/<name>/SKILL.md` at a time.
- **Always run deterministic checkers:** Run `scripts/cite_check.py` on bibliographies, `scripts/grant_check.py` on grant packets, `scripts/fsrs.py` for spaced-repetition scheduling, and `hooks/aquinas_hook.py --check <file> --tier small`.

## 2. Medium Models (`14B` to `35B` / Fast MoE)

- Combine `scripts/build_study_pack.py` and existing `templates/*.html` with structured research notes (`skills/research/SKILL.md` + `skills/open-sources/SKILL.md`).
- Run 2 to 3 check-and-fix passes (`cite_check.py`, `draft_check.py`, `grant_check.py`, `video_check.py`) before delivering.
- Check rendered slide decks and printables visually after `scripts/make_slides_pdf.py` or `scripts/make_pdf.py`.

## 3. Frontier Models

- Lead systematic reviews, primary-source archival verification, peer-review rebuttals, LaTeX/Typst papers, and full grant packets.
- Run independent adversarial verification via `skills/verify/SKILL.md` before final handoff.
- Delegate bounded study-card generation, quiz drafting, and citation formatting batches to Small or Medium workers via `scripts/build_study_pack.py` JSON schemas, then gate every artifact mechanically with `hooks/aquinas_hook.py`.

## 4. Wiring `hooks/aquinas_hook.py`

Register `hooks/hooks.json` (`PostToolUse` on `Write|Edit`) in your agent harness, or run standalone:

```sh
AQUINAS_TIER=small python3 hooks/aquinas_hook.py --check study.html
python3 hooks/aquinas_hook.py --check paper.md
python3 hooks/aquinas_hook.py --check refs.bib
```
