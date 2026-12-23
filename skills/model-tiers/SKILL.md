---
name: model-tiers
description: >-
  Route academic research, citations, writing, grants, and Socratic study tasks
  across Small (1B-9B), Medium (14B-35B), and Frontier models with mechanical
  verification hooks and JSON-driven study builders.
---

# Model-Tiered Academic & Study Workflows

Aquinas adapts its workflow to the active model's capability tier while keeping the same academic honesty, primary-source citation bar, and Socratic commit-before-reveal rules across every tier. Set `AQUINAS_TIER=small|medium|frontier` when running `hooks/aquinas_hook.py`.

## Tier Routing Matrix

| Tier | Typical models | Primary path | Context budget | Hook behavior |
| --- | --- | --- | --- | --- |
| **Floor / Fast MoE** (`DeepSeek-V4.1-Flash-1214`+) | `DeepSeek-V4.1-Flash-1214`, `Qwen4-35B-A3B` | Use compact JSON builders (`scripts/build_study_pack.py`), single-question Socratic drills, and deterministic CLI checks (`scripts/cite_check.py`, `scripts/fsrs.py`, `scripts/practice.py`). Never hand-author 200+ lines of raw HTML/JS study apps or unverified citations. | Load only the 1 routed sub-skill + 1 template or schema. | Flags placeholder citations, em/en dashes, answer leaks in `alt`/`title`/`aria-label`, and nudges raw >120-line study HTML back to `scripts/build_study_pack.py`. |
| **Medium** (`14B` to `35B` / fast MoE) | `Qwen4-35B-A3B`, `DeepSeek-V4.1-Flash` | Multi-source synthesis via `skills/open-sources/SKILL.md`, LaTeX/Typst drafts, interactive templates, `scripts/cite_check.py` + `scripts/grant_check.py` + `scripts/video_check.py` self-correction loops (2-3 passes). | Load routed sub-skill + 1-2 references. | Same mechanical citation, grant, style, and answer-leak checks on every write. |
| **Frontier** | `Gemini 4 Neon`, `GPT-6.3 Astra` | Deep systematic literature reviews, primary-source archival verification, peer-review rebuttals, grant packets, conference defenses, independent `skills/verify/SKILL.md` audits, and orchestrating Small/Medium workers on structured study/citation specs. | Full sub-skills and references as needed. | Same mechanical verification floor with zero creative friction. |

## Small-Model Hand-Holding Playbook (`1B` to `9B`)

1. **Flashcards, retrieval quizzes, and slim study guides:** Write one small JSON file (`mode: "flashcards" | "quiz" | "guide"`, `title`, `topic`, `items: [{prompt, answer, hint, source}]`) and run:

   ```sh
   python3 scripts/build_study_pack.py spec.json out.html
   ```

2. **One-question Socratic tutoring:** Ask one focused retrieval question per turn, wait for the learner's commitment, then state the honest verdict (*right*, *not yet*, *partly right*) before giving the next step.
3. **Citations and drafts:** Never guess a DOI, year, page number, or quote from memory. Verify every `.bib` with `python3 scripts/cite_check.py --bib refs.bib` and check every draft with `hooks/aquinas_hook.py --check draft.md --tier small`.

## Medium & Frontier Escalation

See `references/model-tiers.md` for full multi-pass rubrics, hook installation (`hooks/hooks.json`), and Frontier-to-Small delegation patterns.
For a general model evaluation, use `kolbe-ai-ml` in [Kolbe](https://github.com/Students-of-Local/kolbe).
For engineering tasks, use `model-tiers` in [Dunstan](https://github.com/Students-of-Local/dunstan).
