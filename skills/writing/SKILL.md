---
name: writing
description: >-
  Use when checking, diagnosing, revising, or planning academic writing
  (essays, research papers, theses, dissertations, abstracts, peer-review
  rebuttals, grant or fellowship proposals, or LaTeX, Typst, Pandoc, and
  Quarto manuscripts), or when a writer asks why an academic draft feels weak,
  wordy, unfocused, or AI-sounding.
---

# Academic Writing Review and Craft

Diagnose structural, evidential, and stylistic flaws in academic manuscripts and guide concrete revisions while preserving authorship and academic integrity.

Diagnostic rubric: `references/academic-writing-checklist.md`. Typesetting and compilation pipelines: `references/latex-typst-guide.md`. Citation rules: `skills/citations/SKILL.md`. End-to-end scholarship, fellowship, and grant discovery, rubric decoding, form filling, budgeting, and packet checks: `skills/grants-scholarships/SKILL.md`. Paths live at the repository root (two levels up from `skills/writing/SKILL.md`).

## 0. Hard authorship and integrity rule

1. **Graded student work and personal prose:** when reviewing a graded class essay, thesis chapter, admissions essay, or personal academic prose, **never ghostwrite a submittable draft**. Follow `skills/assignment/SKILL.md`: diagnose exact problems line by line, explain why each weakens the argument or clarity, and offer concrete revision rules, structural outlines, or one short parallel example so the writer rewrites the text in their own voice.
2. **Collaborative research, technical documentation, and mechanical edits:** when the user explicitly requests copyediting, LaTeX/Typst formatting fixes, citation cleanup, or drafting non-graded research artifacts (such as grant boilerplate, response-letter templates, or technical documentation), make precise edits and list every substantive change for the author's sign-off.
3. **Never alter meaning silently.** Never strengthen a hedged empirical claim, drop a limitation, or invent a citation during an editing pass.

## 1. Run a structured diagnostic pass

Work from largest to smallest (argument before wording):

1. **Reverse outline:** extract the thesis/research question and write a one-line summary of what each paragraph actually claims (not what it is "about"). Flag orphan paragraphs, buried theses, duplicated points, and logical jumps.
2. **Claim-evidence-warrant audit:** for every major claim, check three parts:
   - Is the **claim** specific and falsifiable (or arguable in humanities)?
   - Does the **evidence** (data, quote, calculation, cited study) actually exist and support that exact claim?
   - Does the **warrant** explain *why* the evidence proves the claim rather than leaving a quote or table dangling?
3. **Citation-passage verification:** check that cited papers say what the draft attributes to them (common errors: citing a review as if it were primary data, citing an observational study for a causal claim, citing a paper that actually concluded the opposite). Flag any unchecked citations for verification via `skills/research/SKILL.md` and `scripts/cite_check.py`.
4. **Discipline conventions:** match the target field:
   - **STEM IMRaD:** past tense for methods and results you ran; present tense for established facts and table/figure pointers; explicit denominators and effect sizes; compact introduction moving quickly from gap to contribution.
   - **Humanities / Philosophy:** clear thesis early; close reading of primary texts with exact locators; steel-manned objections before replies; avoid anachronism and vague appeals to "scholars say."
   - **Social sciences:** transparent operationalization of constructs, identification strategy (correlation vs causal identification), sample generalizability limits.
5. **Conciseness, active voice, and AI-slop cleanup:** cut throat-clearing openings ("Since the dawn of...", "In today's rapidly evolving..."), nominalizations ("conducted an investigation of" -> "investigated"), empty hedges ("it is important to note that"), inflated adjectives ("groundbreaking", "delve", "tapestry", "crucial"), mechanical "not just X, but Y" triads, and unearned conclusions. Prefer concrete subjects and active verbs unless passive voice genuinely keeps the experimental focus clear.
6. **Done when** the writer receives a prioritized list of structural, evidential, citation, and line-level issues anchored to exact paragraphs or sentences (see `references/academic-writing-checklist.md`).

## 2. Specialized academic documents

### 2a. Peer-review responses and rebuttal letters
1. Open with a brief, factual summary of the major revisions completed.
2. Number every comment from every reviewer verbatim (`R1.1`, `R1.2`, `R2.1`) and reply point by point directly underneath.
3. For accepted edits: state what changed and quote the exact page/section/line locator (and revised text when helpful).
4. For respectful pushback: acknowledge the reviewer's concern, give empirical or methodological evidence (new sensitivity check, citation, or scope explanation), and keep the tone completely calm and non-defensive.
5. **Done when** every reviewer point has a numbered response paired with either an exact manuscript change or an evidence-backed justification.

### 2b. Grant and fellowship proposals
For end-to-end opportunity search, scam vetting, rubric decoding, form filling, budgets, recommender packets, and deterministic pre-submission checks, route through `skills/grants-scholarships/SKILL.md` (`references/funding-sources.md`, `scripts/grant_check.py`). For proposal prose craft:
1. Sharpen the **Specific Aims** (or 1-page executive pitch): knowledge gap, long-term goal, central hypothesis/objective, 2 to 3 independent aims (Aim 2 must not collapse if Aim 1 gives a null result), and expected payoff.
2. Check reviewer criteria explicitly: Significance, Innovation, Approach (preliminary data, sample-size/power justification, potential pitfalls and alternative strategies, timeline), and Broader Impacts / training plan where required.
3. Verify strict adherence to page limits, font/margin rules, and agency formatting rules.
4. **Done when** every aim states a measurable outcome, a potential pitfall, and an alternative strategy within the page cap.

### 2c. Theses and dissertations
1. Map chapter-level contribution: how each chapter answers one sub-question of the overarching thesis, and where transitions link chapters into a single argument rather than disconnected papers.
2. Audit front/back matter compliance against the graduate school template (abstract word cap, list of figures/tables, IRB/ethics statement, data/code availability, consistent citation style across all chapters).
3. **Done when** every chapter has a stated role in the overarching thesis and cross-chapter notation and citations are unified.

## 3. Typesetting and build hygiene (LaTeX, Typst, Pandoc, Quarto)

When the manuscript is authored in LaTeX, Typst, Pandoc, or Quarto, load `references/latex-typst-guide.md` and verify:
- Clean build with zero undefined references (`??`), zero missing citations, and zero overfull `\hbox` spills into margins.
- Vector figures (PDF/SVG) or >= 300 DPI raster images, `booktabs` tables (no vertical rules), and deterministic bibliography audit via `python3 scripts/cite_check.py`.
- **Done when** the manuscript compiles cleanly and `scripts/cite_check.py` passes with zero errors.
