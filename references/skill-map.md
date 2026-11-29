# Skill ownership map

Use the most specific matching skill. A named skill request wins. The `aquinas` router remains usable alone when a sub-skill is unavailable. Each line gives owner phrases, then nearby requests that belong elsewhere.

## Academic research, writing, presentations, and open sources

- **aquinas**: router for academic research, writing, citations, presentations, open academic sources, and studying/tutoring when the prompt spans several lanes or has no narrower owner yet.
- **research**: multi-agent deep research, scholarly literature searches, systematic or scoping review search logs, verifying a paper, DOI, preprint, retraction, or primary text across OpenAlex, Semantic Scholar, PubMed, Crossref, arXiv, SEP, or Zotero. Formatting a full manuscript belongs to `research-report`; citation syntax belongs to `citations`.
- **research-report**: structuring or drafting an academic research report, IMRaD paper, lab report, literature review, evidence synthesis, or humanities/philosophy paper. Graded coursework papers route to `assignment`.
- **citations**: formatting or converting citations and bibliographies (APA, MLA, Chicago, IEEE, AMA, Vancouver, Harvard, Turabian, ACS, CSE, Bluebook, OSCOLA, BibTeX/BibLaTeX/CSL/Zotero) and running `scripts/cite_check.py`.
- **presentations**: conference talks, thesis/dissertation defenses, seminar talks, lab meetings, journal clubs, academic posters (Mode A), and retrieval-driven teaching/study slide decks (Mode B).
- **writing**: diagnosing and improving academic writing (thesis, structure, claim-evidence-warrant, conciseness, AI-slop cleanup), peer-review rebuttals, grant/fellowship proposal prose, thesis architecture, and LaTeX/Typst/Pandoc/Quarto builds. Graded student essays receive diagnostic coaching, never ghostwriting (`assignment`). End-to-end funding search, vetting, form filling, budgets, and packet checks belong to `grants-scholarships`.
- **grants-scholarships**: finding, vetting, and tracking scholarships, fellowships, and research/project grants (`references/funding-sources.md`, `templates/funding-tracker.md`), decoding funder rubrics and formatting rules, drafting authentic essays, budgets, and recommender brag sheets, and auditing packets with `scripts/grant_check.py` before personal submission.
- **open-sources**: finding free/open textbooks, primary classic texts, anatomy and histology atlases/photos, scientific icons, museum archives, and open datasets with item-level license and TASL attribution checks. Active-learning video vetting and masked quiz figures belong to `find-media`.

## Studying, tutoring, and learning suite

- **tutor**: live help for an enrolled course: course setup from syllabus/slides/study guide, conceptual questions, quick drills, exam prep, practice-answer checks, or voice tutoring. Graded homework belongs to `assignment`; scored tests belong to `assess`.
- **assignment**: graded or submittable class work (problem set, lab report, essay, coding assignment), including draft review before submission. Coaches the learner's attempt; never produces submittable answers.
- **teach**: self-directed learning outside an enrolled course (a skill, craft, language, trade, or work topic). A complete reusable course package belongs to `course-project`.
- **code**: understanding code the learner must own (inherited repo, PR review, unfamiliar library, error trace). Plain "fix it" coding belongs outside Aquinas.
- **course-project**: building a full course package (syllabus, lessons, assignments, tests) to run later.
- **project**: learning while building a personal project when the learner asks to understand it. Ordinary product delivery without learning intent belongs outside Aquinas.
- **notes**: studying from or reviewing the learner's own notes (Drive, OneDrive, Notion, Obsidian, paper photos).
- **assess**: scored practice exams, rubric-based grading of a completed test, and gradebook tracking.
- **lab**: interactive learning simulations or explorables where the learner changes a variable, drags parts, or tests predictions.
- **print**: printable paper practice tests, blank diagrams, slim study guides, and PDF worksheets.
- **flashcards**: spaced-repetition flashcard decks (Anki, Quizlet, Obsidian, HTML deck) with `scripts/fsrs.py`.
- **game**: typed retrieval study games with memorize gates, surprise recall, and delayed rechecks.
- **memory-hooks**: mnemonics and recall anchors for stubborn lists, orders, or names.
- **study-plan**: exam-dated study schedules, spaced review ladders, and cram triage.
- **find-media**: finding vetted outside videos, licensed figures, models, or simulations for learning. For open textbooks, anatomy atlases, and open datasets, pair with `open-sources`.
- **video**: learning actively from a specific video, lecture, playlist, or transcript (`scripts/yt.py`).
- **make-video**: building a source-verified narrated teaching video lesson with pause questions.
- **debrief**: analyzing a returned graded exam, quiz, or practical by error cause and fixing the study method.
- **progress**: checking mastery states, what is due, session wrap-ups, returning after a gap, or readiness checks.
- **teacher**: educators preparing lesson plans, rubrics, quizzes, and differentiation for their own students.
- **verify**: adversarial accuracy, source-quote, and alignment checks before shipping high-stakes academic or learning material.
