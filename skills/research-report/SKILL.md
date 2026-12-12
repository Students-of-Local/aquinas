---
name: research-report
description: >-
  Use when structuring, drafting, or planning an academic research report,
  IMRaD paper, lab report, literature review, evidence synthesis, technical
  research brief, or humanities or philosophy paper, including choosing a
  report structure or grading study evidence.
---

# Academic Research Reports

Turn verified research into a disciplined, reproducible academic report where every claim matches the strength of its underlying evidence.

Paths like `references/...` and `scripts/...` live at the repository root (two levels up from `skills/research-report/SKILL.md`).

## 0. Rules that override everything else

1. **Graded coursework boundary.** If this report is a graded assignment for an enrolled course (class lab report, seminar paper, term paper), route to `skills/assignment/SKILL.md`: help the student design the outline, evidence table, and methodology check, and critique their draft line by line without ghostwriting a submittable paper.
2. **Zero fabricated facts, numbers, quotes, or citations.** Every statistic, p-value, sample size, date, quote, and reference must come from a verified primary record (`skills/research/SKILL.md`) or user-supplied data. Mark missing data explicitly as `[MISSING]` or list it in **Unresolved** rather than guessing.
3. **Claim strength matches evidence strength.** Never write causal language ("causes", "proves", "prevents") when the source is observational, correlational, or cross-sectional. Report null and negative results alongside positive findings.

For a full report or proposal, use `references/draft-check.md` and `python3 -I scripts/draft_check.py path/job.json` to resume one source check at a time. If enrolled, check context and ask once for missing instructor materials and permitted assistance. Send graded work to `skills/assignment/SKILL.md`. For authorized work, deliver the full draft with sources, independent review status and unresolved requirements.

## 1. Choose the report format

Pick the structure that fits the discipline and deliverable before drafting:

| Format | Core sections | Use when |
| --- | --- | --- |
| **IMRaD paper** | Abstract, Introduction (gap + research question), Methods, Results, Discussion, Limitations, References | Empirical STEM, biomedical, psychology, or quantitative social science |
| **Lab report** | Objective/Hypothesis, Apparatus and Materials, Procedure, Raw and Processed Data (with uncertainty), Analysis/Error Sources, Conclusion | Experimental bench, physics, chemistry, biology, or engineering labs |
| **Literature review / Evidence synthesis** | Scope and Research Question, Search Strategy and Selection Criteria, Thematic or Methodological Synthesis, Evidence Quality Table, Disagreements and Gaps, Unresolved | Narrative, scoping, or systematic review across multiple studies |
| **Humanities / Philosophy paper** | Question and Thesis, Textual and Historical Grounding, Main Argument, Strongest Objections (steel-manned), Replies, Conclusion | Philosophy, theology, history, literature, or law |
| **Technical / Policy research brief** | 2-sentence Top-Line Verdict, Context and Scope, Findings by Sub-Question, Evidence Table, Limitations and Unresolved, References | Decision-ready academic or technical synthesis |

**Done when** the format, target audience, citation style (`skills/citations/SKILL.md`), and length target are confirmed.

## 2. Build the evidence matrix before writing prose

1. Extract every study, primary text, or dataset into a structured table before drafting paragraphs:
   - Source (author, year, publication type, peer-reviewed vs preprint, DOI/URL)
   - Design and controls (RCT, cohort, case-control, cross-sectional, meta-analysis, simulation, qualitative, or primary text)
   - Sample / population / scope (exact N, setting, dates, inclusion limits)
   - Key quantitative or textual finding (exact effect size, confidence interval, denominator, units, or exact short quote with page/section locator)
   - Limitations, conflicts of interest, and replication status
2. Group sources by finding or mechanism rather than writing one disconnected summary paragraph per paper ("Author A found X. Author B found Y.").
3. **Done when** every claim planned for the report maps to at least one verified row in the evidence matrix.

## 3. Write with methodological rigor

1. **Thesis and question upfront.** State the exact research question, hypothesis, or thesis in the opening section so every later paragraph earns its place against it.
2. **Reproducible methods.** Specify data sources, search strings and dates (for reviews), instruments, statistical tests, software versions, inclusion/exclusion rules, and how missing data or outliers were handled.
3. **Exact tables and figures.** Every table and figure carries a descriptive title, explicit units, exact denominators (`n/N`), uncertainty bounds (SD, IQR, 95% CI, or error bars), and a source note. Refer to every table and figure in the text by number.
4. **Honest evidence grading.**
   - Distinguish statistical significance from practical or clinical magnitude. Report effect sizes and intervals alongside p-values.
   - Separate primary outcomes from exploratory subgroup analyses.
   - Give proportional space to dissenting studies, replications that failed, and boundary conditions.
5. **Explicit Limitations and Unresolved sections.** State methodological biases, sample generalizability limits, paywalled full texts (label abstract-only sources), and open empirical or textual disagreements.
6. **Done when** every section is drafted with inline citations, zero ungrounded numbers, and explicit Limitations and Unresolved sections.

## 4. Verify before delivery

1. Audit every citation and bibliography entry with `skills/citations/SKILL.md` and run `python3 scripts/cite_check.py` if a `.bib`, `.md`, or `.tex` manuscript is on disk.
2. Spot-check every headline number, denominator, unit, and direct quote against the primary source.
3. Run a clarity and argument pass with `skills/writing/SKILL.md` and `references/academic-writing-checklist.md`. For high-stakes or clinical reports, run `skills/verify/SKILL.md`.
4. Report real status plainly: which claims were checked against full texts, which relied on abstracts only, and which checks ran.
5. **Done when** `cite_check.py` passes (if applicable), every key claim is traced to a primary source, and no placeholder markers remain.
