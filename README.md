# Aquinas

An open-source academic research, scholarly writing, citation, presentation, open-source discovery, and Socratic learning skill suite for AI coding and chat assistants.


## 1-Minute Install & Default Tooling (LSS / LSB / LSC)

```sh
npx skills add Students-of-Local/aquinas
```

Model floor: `DeepSeek-V4.1-Flash-1214` through frontier models (`<=3B` local models live in [project-90-public](https://github.com/Students-of-Local/project-90-public)).
Default stack: **LSS** ([local-studio-search](https://github.com/Students-of-Local/local-studio-search)) for primary papers/open textbooks, **LSB / LSC** ([local-studio-use](https://github.com/Students-of-Local/local-studio-use)) for rendered slide/HTML verification.

### 6-Saint Cross-Hops
- **Creative media & documentaries** -> [Hildegard (Creative)](https://github.com/Students-of-Local/hildegard)
- **Software, web apps, AI/ML, perf & security** -> [Kolbe (Software & AI)](https://github.com/Students-of-Local/kolbe)
- **Physical engineering, CAD, PCBs & hardware** -> [Dunstan (Physical & Hardware)](https://github.com/Students-of-Local/dunstan)
- **Business, personal finance, tax & US state law** -> [Ivo (Business & Law)](https://github.com/Students-of-Local/ivo)
- **Frontier chemistry, biology & physics discovery** -> [Albertus (Science)](https://github.com/Students-of-Local/albertus)

Aquinas combines and supersedes [`Students-of-Local/myelinate`](https://github.com/Students-of-Local/myelinate), unifying the complete 21-skill Socratic study suite with 7 academic research, reporting, citation, presentation, writing, grants/scholarships, and open-source discovery skills (29 skills total including the `aquinas` router) plus deterministic Python checkers.

## What Aquinas covers

- **Academic and multi-agent deep research (`research`)**: parallel non-overlapping research tracks, OpenAlex, Semantic Scholar, PubMed/PMC, Crossref/DOI, arXiv/bioRxiv/medRxiv/SSRN preprint labeling, Retraction Watch verification, SEP/primary texts, systematic review logs, and prompt-injection defense.
- **Research reports and synthesis (`research-report`)**: IMRaD papers, lab reports, literature reviews, humanities/philosophy papers, evidence grading (association vs causation), tables with exact denominators, and explicit Limitations/Unresolved sections.
- **Citations and bibliography hygiene (`citations` + `scripts/cite_check.py`)**: exact formatting rules and examples for APA 7th, MLA 9th, Chicago 17th/18th (Notes-Bibliography and Author-Date), IEEE, AMA 11th, Vancouver/ICMJE, Harvard, Turabian, ACS, CSE, Bluebook, OSCOLA, and BibTeX/BibLaTeX/CSL/Zotero, backed by a stdlib Python auditor.
- **Academic presentations and teaching decks (`presentations`)**: conference talks, thesis/dissertation defenses, seminar talks, journal clubs, academic posters (assertion-evidence design, timing budgets, Q&A backup slides), and retrieval-driven HTML/PDF teaching decks.
- **Academic writing craft (`writing`)**: reverse outlining, claim-evidence-warrant audits, citation-passage checks, AI-slop cleanup, peer-review rebuttals, grant proposals, thesis architecture, and LaTeX/Typst/Pandoc/Quarto build hygiene, with strict non-ghostwriting integrity on graded work.
- **Grants, fellowships, and scholarships (`grants-scholarships` + `scripts/grant_check.py`)**: scam-filtered funding discovery (institutional, local, state, society, federal Grants.gov/NIH/NSF/NEH/DoD/DOE, major fellowships, private foundations), rubric and form-field decoding, authentic essay drafting, budget and F&A checks, recommender brag sheets, deterministic packet auditing, and a hard stop before personal submission.
- **Open academic sources (`open-sources`)**: license-explicit catalog of free textbooks, primary classics, anatomy and histology atlases (Michigan Histology, BlueLink, OpenStax A&P 2e, Wikimedia Commons, Servier Medical Art, BodyParts3D, Visible Human, Open-i, Radiopaedia, CDC PHIL), museums, scientific SVG libraries, and open research datasets.
- **Complete Socratic study suite (21 sub-skills)**: course tutoring, homework coaching (never writing submittable answers), self-directed teaching, code comprehension, interactive learning labs, printable practice tests, FSRS-lite flashcards, study games, mnemonics, exam study plans, media vetting, active video learning, narrated teaching videos, exam debriefs, progress tracking, teacher prep, and independent verification.

## Install in 30 seconds

### Claude Code
```bash
claude plugin marketplace add Students-of-Local/aquinas
claude plugin install aquinas@aquinas
```

### Antigravity (`agy`)
Clone the repository and link `skills/` into your Antigravity skills directory (or copy `skills/aquinas` and the sub-skills you want):
```bash
git clone https://github.com/Students-of-Local/aquinas.git
```

### Cursor
Install from your local clone or open the repository as a Cursor plugin (`.cursor-plugin/plugin.json` loads `./skills/` automatically).

### Codex
Load via `.codex-plugin/plugin.json` or `.agents/plugins/marketplace.json`, or point your skills directory at `./skills`.

### Plain chat (any LLM)
Paste the contents of [`SKILL.md`](SKILL.md) (and any sub-skill file you need from `skills/<name>/SKILL.md`) into your chat or project instructions.

## Sub-skill catalog

### Academic suite

| Skill | Purpose | Path |
| --- | --- | --- |
| `aquinas` | Unified router and shared core rules | `skills/aquinas/SKILL.md` |
| `research` | Multi-agent deep research and scholarly database verification | `skills/research/SKILL.md` |
| `research-report` | IMRaD papers, lab reports, literature reviews, and evidence synthesis | `skills/research-report/SKILL.md` |
| `citations` | Formatting across 12+ styles, BibTeX/Zotero, and `cite_check.py` audits | `skills/citations/SKILL.md` |
| `presentations` | Conference talks, defenses, posters, and retrieval teaching slide decks | `skills/presentations/SKILL.md` |
| `writing` | Academic draft diagnostics, peer-review rebuttals, grants, LaTeX/Typst | `skills/writing/SKILL.md` |
| `grants-scholarships` | Funding discovery, vetting, rubric decoding, essays, budgets, and `grant_check.py` audits | `skills/grants-scholarships/SKILL.md` |
| `open-sources` | Open textbooks, anatomy/histology atlases, museums, and open datasets | `skills/open-sources/SKILL.md` |

### Study and tutoring suite

| Skill | Purpose | Path |
| --- | --- | --- |
| `tutor` | Live tutoring for an enrolled course from syllabus/slides/study guide | `skills/tutor/SKILL.md` |
| `assignment` | Graded homework, lab, essay, and coding coaching without ghostwriting | `skills/assignment/SKILL.md` |
| `teach` | Self-directed learning outside a class (skills, crafts, languages, work) | `skills/teach/SKILL.md` |
| `code` | Understanding inherited repos, diffs, libraries, and errors | `skills/code/SKILL.md` |
| `course-project` | Building a complete reusable course package | `skills/course-project/SKILL.md` |
| `project` | Learning while building a personal project | `skills/project/SKILL.md` |
| `notes` | Studying from and auditing the learner's own notes | `skills/notes/SKILL.md` |
| `assess` | Scored practice exams, rubrics, and gradebooks | `skills/assess/SKILL.md` |
| `lab` | Interactive learning labs and simulations | `skills/lab/SKILL.md` |
| `print` | Printable practice tests, worksheets, and slim study guides | `skills/print/SKILL.md` |
| `flashcards` | Spaced-repetition decks (Anki, Quizlet, Obsidian, HTML, FSRS-lite) | `skills/flashcards/SKILL.md` |
| `game` | Typed retrieval games with memorize gate and delayed rechecks | `skills/game/SKILL.md` |
| `memory-hooks` | Mnemonics and anchors for lists, orders, and names | `skills/memory-hooks/SKILL.md` |
| `study-plan` | Exam-dated schedules, spaced review ladders, and cram triage | `skills/study-plan/SKILL.md` |
| `find-media` | Vetted learning videos, licensed figures, and masked quiz diagrams | `skills/find-media/SKILL.md` |
| `video` | Active learning from a lecture video, playlist, or transcript | `skills/video/SKILL.md` |
| `make-video` | Source-verified narrated teaching video lessons with pause questions | `skills/make-video/SKILL.md` |
| `debrief` | Post-exam error diagnosis and study-method revision | `skills/debrief/SKILL.md` |
| `progress` | Mastery states, due reviews, and readiness checks | `skills/progress/SKILL.md` |
| `teacher` | Educator prep: lesson plans, rubrics, quizzes, differentiation | `skills/teacher/SKILL.md` |
| `verify` | Independent accuracy, source-quote, and alignment checks | `skills/verify/SKILL.md` |

## Deterministic checks

All checks use the Python 3 standard library:

```bash
# Validate repository integrity, front matter, routed paths, manifests, and hygiene
python3 scripts/check.py

# Audit a BibTeX bibliography and Markdown/LaTeX manuscript
python3 scripts/cite_check.py --bib references.bib --manuscript paper.md

# Audit a scholarship, fellowship, or research grant application packet
python3 scripts/grant_check.py packet.json

# Resume a full report or a direct-cost proposal against local records (references/draft-check.md)
python3 -I scripts/draft_check.py path/job.json

# Run the unit test suite
python3 -m unittest discover -s tests
```

## License and attribution

Aquinas is released under the [MIT License](LICENSE).

It combines and supersedes [`Students-of-Local/myelinate`](https://github.com/Students-of-Local/myelinate) (MIT) and incorporates an adapted multi-agent deep-research workflow from [`google-gemini/demolab`](https://github.com/google-gemini/demolab) (`skills/deep-research/SKILL.md`, Apache-2.0). Full third-party notices live in [NOTICE.md](NOTICE.md).
