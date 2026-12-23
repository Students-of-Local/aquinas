---
name: presentations
description: >-
  Use when planning, building, reviewing, or exporting academic presentations,
  conference talks, thesis or dissertation defenses, seminar talks, lab
  meetings, journal clubs, academic posters, or teaching and study slide decks
  in HTML, PDF, Beamer, Quarto, Reveal.js, or PowerPoint, even if only a talk
  outline or slide review is wanted.
---

# Academic Presentations and Teaching Slide Decks

Build clear, evidence-backed talks and retrieval-driven teaching decks without bullet walls, answer leaks, or visual clutter.

Template: `templates/slides-deck.html`. Sample teaching deck: `examples/slides-sn1-sample.html`. PDF export: `scripts/make_slides_pdf.py` (wrapper over `scripts/make_pdf.py`). Design tokens: `assets/brand.md`. Paths live at the repository root (two levels up from `skills/presentations/SKILL.md`).

## 0. Choose the mode first

- **Mode A (Academic talk or poster):** conference presentation, thesis or dissertation defense, seminar talk, lab meeting, journal club, or research poster. Goal: defend a claim clearly to peers or a committee within a hard time budget.
- **Mode B (Teaching or study deck):** lecture slides or self-study slide deck viewed in a browser or printed to PDF. Goal: paced retrieval prompts with just enough exposition between them.
- **Business decision deck:** use the Ivo `presentations` skill instead.

## 1. Mode A: Academic Talks, Defenses, and Posters

### 1a. Plan structure and time budget
1. Budget roughly 1 content slide per 1 to 1.5 minutes of speaking time:
   - **5-minute lightning talk:** 4 to 6 slides (1 problem, 1 method, 2 results, 1 takeaway).
   - **12-minute conference talk:** 9 to 12 slides + 3 to 5 Q&A backup slides.
   - **45-minute seminar or thesis defense:** 28 to 38 slides + 8 to 12 backup slides covering methods, sensitivity analyses, and anticipated objections.
2. Follow **assertion-evidence design**: every slide headline is a complete sentence stating the claim ("Early retrieval raises 7-day recall by 18 percentage points"), never a topic label ("Results"). The body carries the visual proof (chart, diagram, equation, or primary quote), not six bullet lines.
3. **Done when** the outline pairs every slide with a sentence headline, one visual or data element, and a minute mark summing within the slot limit.

### 1b. Build slides or poster with exact evidence
1. **Data graphics:** every plot shows axis labels, units, exact denominators (`n = ...`), uncertainty intervals or error bars, and a short source citation at the bottom corner. Highlight the one comparison the headline states; mute background series.
   - When speaking, explain the axes of a figure before its result.
2. **Legibility from the back row:**
   - Projected slides: body text at least 18pt (24pt preferred), headings 28pt to 40pt, figure labels readable without squinting.
   - Academic posters (typically 36x48 in or A0): title 72pt+, section headings 36pt+, body 24pt+, figure labels 18pt+; 30 to 40% open whitespace; numbered reading flow (top-to-bottom columns) with a clear takeaway banner at top.
3. **Q&A backup slides:** place extra slides after a clean closing/thank-you or summary-of-claims slide (never end on a bare "Questions?" slide; leave your 3 core takeaways and contact/QR/DOI visible during Q&A). Put robustness checks, full tables, experimental apparatus, and alternative-explanation tests in the backup deck.
4. **Defense preparation:** list the 5 hardest skeptical questions a committee or reviewer will ask (confounders, sample size, alternative model, generalizability, negative results) and draft 30-second spoken answers tied to specific backup slides.
5. **Tooling path:** match the user's stack:
   - HTML + PDF: copy `templates/slides-deck.html` (omit `.recall` / `.key` blocks for pure talks) and export via `python3 scripts/make_slides_pdf.py deck.html deck.pdf --png-preview previews/`.
   - Quarto / Reveal.js: write `.qmd` with `format: revealjs` (or `beamer`) and verify `quarto render`.
   - LaTeX Beamer: clean `metropolis` or minimal theme, `\frametitle` as assertion sentence, no cluttered navigation bars (`\setbeamertemplate{navigation symbols}{}`).
   - PPTX: keep master slide tokens clean, embed vector SVG/high-DPI PNG charts, and export PDF to inspect rendered layout.
6. **Done when** every slide has a sentence headline, every figure carries denominators and units, backup slides cover anticipated objections, and exported pages are visually inspected.

## 2. Mode B: Teaching and Study Slide Decks

A teaching deck is a paced sequence of retrieval prompts with minimal exposition between them.

### 2a. Non-negotiable teaching deck rules
1. **One idea per slide.** Sentence headline ("SN2 inverts the stereocenter"), never a topic label ("SN2"). At most 3 bullets, or 1 figure, or 1 contrast table.
2. **Retrieval on at least 30 percent of slides.** Place a `.recall` block posing a prediction, explanation, or transfer question. Keep the answer inside `.answer[hidden]` until the learner presses `R` or clicks Reveal.
3. **Zero answer leaks before reveal.** Answer strings must never appear in visible text, `alt`, `title`, `aria-label`, `id`, class names, HTML comments, or filenames. Answers live only inside `.answer[hidden]` and the trailing `.key` slides.
4. **Commit, then inform.** Place the prediction slide before the explanation when the learner can reason from prior knowledge; otherwise teach the minimum first, then test.
5. **Course scope governs.** Pull objectives from the learner's syllabus or study guide. Keep copyrighted course figures private.
6. **No decoration.** No gradients, stock filler, mascots, auto-play, or looping motion. Use tokens from `assets/brand.md`. No em or en dashes; no filler headers ("Key takeaways", "Let's dive in").

### 2b. Build and export a teaching deck
1. Copy `templates/slides-deck.html` and replace everything between `SLIDES:START` and `SLIDES:END`, preserving `.slide`, `.kicker`, `.recall`, `.answer`, and `.key`.
2. Slide types: **title** (`h1`), **idea** (`h2` + max 3 bullets), **figure** (vector SVG with real `<text>` and neutral `alt`), **contrast** (table naming the deciding feature), **check** (`.recall`), **close** (a production task, never a passive recap).
3. For every `.recall` slide, add the matching answer on the trailing answer-key slides (`class="slide key"`, with `first` on the first key slide). Keep one lecture to 8 to 14 slides (split into two decks above 20).
4. **Layout and print checks:**
   - Stage is 16:9 on desktop and full-height on phone (`cqmin` scaling). Body >= 14px on screen and >= 16pt in print. Interactive controls >= 44px with visible focus rings. Grayscale-safe (never encode meaning in color alone).
   - Export PDF: `python3 scripts/make_slides_pdf.py deck.html deck.pdf --png-preview previews/` (requires Python Playwright + Chromium, or fallback `chromium --headless --print-to-pdf=deck.pdf --no-pdf-header-footer deck.html`).
   - Confirm via `pdfinfo deck.pdf` that page count equals slides plus key pages and page size is 792 x 612 pts (Letter landscape).
5. **Done when** answer strings appear only in `.answer` and `.key`, both `1280x720` and `390x844` views have zero clipping, and rendered PDF preview images have been inspected.

## 3. Verify and deliver

1. Check every number, formula, quote, and citation against its primary source (run `skills/verify/SKILL.md` for graded, clinical, or defense decks).
2. State exactly what was done: drafted, rendered to PDF, inspected at desktop and phone widths (or note "untested live at phone width" if no browser check ran).
3. For Mode B teaching decks, pair delivery with a first retrieval move: have the learner answer the first `.recall` prompt before revealing, then offer `skills/flashcards/SKILL.md` or `skills/print/SKILL.md`. For publication-grade editorial posters, interactive WebGL explainers, or motion graphics backed by Aquinas-verified claims, pair with [Hildegard](https://github.com/Students-of-Local/hildegard) (`hildegard-design`, `hildegard-motion`, `hildegard-3d`).
