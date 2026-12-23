---
name: grants-scholarships
description: >-
  Use when finding, vetting, tracking, preparing, or filling out academic
  scholarships, fellowships, or research and project grants (undergraduate,
  graduate, postdoctoral, faculty, student organization, or independent
  researcher), decoding funder rubrics and formatting rules, drafting authentic
  essays, budgets, or recommender brag sheets, auditing an application packet
  before submission, or planning a funding calendar, even if only a search plan
  or quick check is wanted.
---

# Grants, Fellowships, and Scholarships

Find vetted funding opportunities, decode official call rubrics, prepare authentic and compliant application packets, and run deterministic pre-submission audits across undergraduate, graduate, postdoctoral, faculty, student-organization, and independent research funding.

Vetted funding catalog and scam rules: `references/funding-sources.md`. Tracker, packet checklist, and recommender brag sheet: `templates/funding-tracker.md`. Deterministic packet checker: `scripts/grant_check.py`. Pair with `skills/writing/SKILL.md` for line-level craft and grant prose diagnostics, and `skills/citations/SKILL.md` for reference formatting. Paths live at the repository root (two levels up from `skills/grants-scholarships/SKILL.md`).
For a job application, use the Ivo `careers` skill.

## 0. Privacy, honesty, and submission guardrails

1. **Sensitive data boundary:** Never ask for, store, or enter Social Security numbers, FAFSA FSA IDs, bank account or routing numbers, credit card numbers, or raw tax returns. Capture only high-level eligibility bands (for example, Pell-eligible, state resident, US citizen or international student).
2. **Zero fabrication:** Never invent achievements, GPAs, publications, leadership roles, metrics, financial hardship, or eligibility status. Every concrete claim must trace back to the applicant's own dossier or supplied records.
3. **Human-owned submission:** Never click Submit, Sign, or Certify in any portal, never enter account credentials or government IDs, and never email recommenders or funders autonomously. Prepare and verify the packet; the applicant reviews, certifies, and submits personally.

For a full report or proposal, use `references/draft-check.md` and `python3 -I scripts/draft_check.py path/job.json` to resume one source check at a time. If enrolled, check context and ask once for missing instructor materials and permitted assistance. Send graded work to `skills/assignment/SKILL.md`. For authorized work, deliver the full draft with sources, independent review status and unresolved requirements.

## 1. Intake and Master Dossier

Gather the applicant's baseline facts once in a reusable Master Dossier (see `templates/funding-tracker.md`) before searching or drafting:

- **Applicant profile:** academic level (high school senior, undergraduate, master's, PhD, postdoc, faculty, student org, independent researcher), major or research field, institution, expected graduation or appointment dates, GPA and scale, academic standing.
- **Eligibility gates:** citizenship or visa category, state and county residency, institutional affiliation, membership in relevant professional or civic societies, and high-level financial-need eligibility (only if targeting need-based aid; never collect tax documents or SSNs).
- **Evidence pillars:** research projects, coursework highlights, publications or preprints, technical skills, leadership, teaching, mentoring, work experience, and community service, each with exact dates and real outcomes.
- **Funding goal:** target term, funding amount needed, allowable uses (tuition, stipend, lab supplies, travel, conference, equipment, community project), and realistic weekly hours available for applications.
- **Recommender bench:** 3 to 5 faculty, supervisors, or mentors with their title, exact relationship, courses or projects observed, and lead time needed.

**Done when** the Master Dossier records all eligibility gates, concrete activity pillars with dates, funding targets, and at least 2 candidate recommenders without collecting any restricted personal or banking identifiers.

## 2. Find and Vet Opportunities

Consult `references/funding-sources.md` and search from highest yield (smallest qualified pool) to broadest competition:

1. **Institutional and departmental funds:** campus financial aid office, departmental scholarships, honors college awards, UROP/SURF undergraduate research stipends, graduate travel/dissertation grants, student-org allocations.
2. **Local and community pools:** community foundations (via Council on Foundations locator), local civic organizations, credit unions, regional foundations, and employer tuition or dependent awards.
3. **State programs:** state higher-education grant agencies, state workforce/STEM scholarships, and state humanities or arts councils.
4. **Niche field and professional societies:** discipline societies (IEEE, ACM, ACS, ASME, AMA, ABA, APA, and sub-field chapters) plus specialized conference travel awards.
5. **National fellowships and federal research grants:** Grants.gov, NIH, NSF, NEH, NEA, USDA NIFA, DoD, DOE, Fulbright, private foundations, and flagship fellowships.

Screen every candidate opportunity against four verification checks before adding it to the tracker:

- **Zero-fee rule:** Reject any scholarship charging an application fee, processing fee, or membership paywall disguised as a scholarship, and reject any service promising "guaranteed" awards. (Institutional university admission fees and free government registrations such as SAM.gov/Grants.gov are distinct from pay-to-apply scholarship scams.)
- **Official domain check:** Navigate directly to the `.gov`, `.edu`, or official foundation/society domain. Treat third-party scholarship aggregators as discovery leads only, never as authoritative eligibility or deadline sources.
- **Live deadline and cycle check:** Confirm the current cycle is open, record the exact deadline with time zone, and note any internal campus nomination or Sponsored Programs Office (OSP) deadline (often 1 to 6 weeks earlier than the funder deadline).
- **Portal hygiene:** Never enter sensitive IDs or create unnecessary accounts on unvetted data-broker aggregator portals.

Triage vetted opportunities by return on effort (award amount, eligibility fit, competition tier, estimated hours) and log them in `templates/funding-tracker.md` with all columns populated (award, funder, official URL, deadline, amount, hard eligibility gates, essays/recs needed, estimated hours, priority tier, status).
Convert each deadline to the applicant's time zone and plan to finish two days early.

**Done when** every tracked opportunity has a verified official URL, confirmed live deadline with time zone, passed scam screen, and assigned priority tier in the funding tracker.

## 3. Decode the Rubric and Map Every Form Field

Read the official funding announcement (FOA, RFA, PAPPG, or portal form) verbatim before writing any prose. Build a packet specification capturing:

1. **Form fields and prompts:** copy every question prompt verbatim, note whether it is required, and record exact word or character caps (verify whether spaces count).
2. **Formatting and attachment specs:** record page limits, approved fonts, minimum font size, margins, line spacing, header/footer rules, PDF/A or bookmark requirements, blind-review anonymization rules, and exact attachment filename rules:
   - **NIH baseline (verify current SF424/FOA):** 11pt Arial, Helvetica, Palatino Linotype, or Georgia; at least 0.5-inch margins; single-spaced with no more than 6 lines per vertical inch.
   - **NSF PAPPG baseline (verify current PAPPG/solicitation):** 10pt or 11pt depending on approved font (Arial, Courier New, Palatino Linotype at 10pt+; Times New Roman or Computer Modern at 11pt+); at least 1-inch margins; no more than 6 lines per vertical inch.
   - **Scholarships and private foundations:** follow the portal's exact document template and file-size cap.
3. **Evaluation rubric:** list the funder's explicit review criteria and weights (for example, NSF Intellectual Merit and Broader Impacts; NIH Significance, Investigators, Innovation, Approach, Environment; scholarship mission fit, leadership, need, and academic trajectory).
4. **Budget rules:** list allowable and unallowable costs, maximum request, indirect/F&A rate cap (many fellowships and private foundations cap F&A at 0% to 15%), cost-sharing rules, and institutional OSP routing requirements.

**Done when** every prompt, limit, formatting specification, rubric criterion, and budget rule from the official call is written into the packet spec before drafting begins.

## 4. Fill Out Applications and Draft Authentic Materials

### 4a. Form-filling discipline
- Reconcile every date, role title, GPA (and scale), credit count, degree title, and institution name so portal form fields, CV/resume, and unofficial transcripts match with zero discrepancies.
- Stay strictly within word and character caps (aim for 90% to 100% of substantive essay caps unless a short answer suffices; never exceed by even one word or character).
- Leave zero placeholder strings (`TODO`, `TBD`, `[INSERT]`, `XXX`, `LOREM IPSUM`) anywhere in form fields, essays, or filenames.

### 4b. Essays and statements
Cover the exact document type required: Personal Statement, Statement of Purpose, Research Plan, Specific Aims, Broader Impacts, Leadership or Service Essay, or Financial Need Statement.
- Pull concrete specifics from the applicant's Master Dossier: real projects, methods, measurable results, obstacles navigated, mentors, and next-step plans.
- Map each paragraph explicitly to a rubric criterion and the funder's stated mission; avoid generic praise of the funder.
- Preserve the applicant's authentic voice and direct style. Cut cliches ("ever since I was young", "passionate about making a difference"), throat-clearing openings, and AI-slop phrasing; run a diagnostic pass via `skills/writing/SKILL.md` and format research references via `skills/citations/SKILL.md`.
- Keep authorship honest: draft and revise collaboratively from the applicant's facts and outline so the applicant reviews, edits into their own words, and stands behind every sentence.

### 4c. Research grant budgets and justifications
- Itemize direct costs cleanly: personnel/stipends and fringe benefits, equipment (note institutional capitalization threshold), supplies and materials, domestic or foreign travel, participant support costs, subawards or consultants, and publication/computing costs.
- Check indirect (F&A) rate against the funder's stated cap and verify which direct cost categories (such as tuition, capital equipment, or participant support) are excluded from the modified total direct cost (MTDC) base.
- Pair every line item with a concise narrative justification showing how the cost was calculated (quantity x unit cost, quotes, or institutional rates) and why it is necessary for a specific aim.
- Verify all subtotals, F&A calculations, and grand totals deterministically (never rely on mental arithmetic).

### 4d. Recommendation letter packets
- Ask recommenders 4 to 6 weeks before the earliest deadline (internal or external).
- Assemble a compact recommender packet from `templates/funding-tracker.md`: clear polite ask, exact deadline and time zone, portal upload instructions, current CV/resume, draft statement or project abstract, and a 1-page brag sheet linking 3 to 5 specific observed examples to the award's selection criteria.
- Schedule polite reminders (2 weeks out and 3 to 5 days out) and a post-submission thank-you note. The applicant sends every email directly.

**Done when** every form field, essay, budget table and justification, and recommender packet is complete, internally consistent across CV and transcripts, free of placeholders, and reviewed against the rubric.

## 5. Deterministic Pre-Submission Check and Hard Stop

1. **Run the deterministic packet audit:**
   ```bash
   python3 scripts/grant_check.py packet.json
   ```
   (Or split mode with external draft files: `python3 scripts/grant_check.py --spec spec.json --responses-dir drafts/`.) Confirm exit code `0` with zero errors on required fields, word/character limits, placeholder strings, budget math and cap, deadline status, and em/en dashes.
2. **Run citation and attachment checks:** If the proposal cites literature, run `python3 scripts/cite_check.py` on the bibliography and manuscript. Visually inspect rendered PDFs for margins, fonts, page counts, legible figures, and exact filenames.
3. **Hard stop before submission:** NEVER click Submit, Sign, or Certify; NEVER enter SSNs, FAFSA FSA IDs, bank numbers, or tax returns; NEVER send emails to recommenders or funders. Hand the checked packet, `grant_check.py` output, and final portal checklist to the applicant to inspect, certify, and submit themselves.

**Done when** `scripts/grant_check.py` passes with exit code `0`, all attachments match official formatting rules, and the verified packet is handed over to the applicant for personal submission.
