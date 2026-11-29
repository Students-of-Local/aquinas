# Funding Tracker, Application Checklist, and Recommender Packet

Use this workspace to manage scholarship, fellowship, and grant applications cleanly. Never store Social Security numbers, FAFSA FSA IDs, bank account or routing numbers, or raw tax returns in this file.

---

## 1. Applicant Master Dossier

- **Academic level:** <High school senior / Undergrad (year) / Master's / PhD (year) / Postdoc / Faculty / Student org / Independent>
- **Institution and department:** <Institution name, major or field>
- **Expected graduation or appointment dates:** <Month Year>
- **GPA and standing:** <e.g., 3.85 / 4.00, Dean's List, thesis honors>
- **Citizenship / residency gates:** <Citizenship or visa class; state and county of residence>
- **Financial-need band (optional, high-level only):** <e.g., Pell-eligible / FAFSA filed / Not targeting need-based aid>
- **Target funding goal:** <Term, target amount, allowable uses: tuition / stipend / supplies / travel / equipment>
- **Weekly hours available for applications:** <Hours per week>

### Activity and Evidence Pillars (Real Facts Only)
1. **Research / technical projects:** <Project title, dates, role, concrete methods, measurable outcome or output>
2. **Leadership / teaching / mentoring:** <Role, organization, dates, scope, concrete result>
3. **Service / community impact:** <Activity, dates, hours or reach, tangible outcome>
4. **Honors / awards / publications:** <Exact title, venue or issuer, date>

### Recommender Bench
| Name and Title | Relationship | Specific Work Observed | Earliest Lead Time |
| --- | --- | --- | --- |
| | | | |
| | | | |
| | | | |

---

## 2. Funding Tracker

Priority tiers: **T1** (high ROI, strong fit, smaller pool), **T2** (strong fit, moderate competition), **T3** (reach / national competitive).
Status values: `Vetting` | `Queued` | `Spec Decoded` | `Drafting` | `Recs Requested` | `Checked` | `Submitted` | `Awarded` | `Declined`.

| Award | Funder | Official URL | Deadline (with TZ) | Amount | Hard Eligibility Gates | Essays / Recs Needed | Est. Hours | Priority Tier | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | | |
| | | | | | | | | | |
| | | | | | | | | | |

---

## 3. Per-Application Packet Checklist

Copy this block for each active application:

- **Award / Funder:** <Name>
- **Official Call URL:** <Verified primary URL>
- **Internal / OSP Deadline:** <YYYY-MM-DD TZ or N/A>
- **External Deadline:** <YYYY-MM-DD TZ>
- **Submission Portal:** <URL and login note, no passwords>

### Rubric and Formatting Spec
- [ ] Official call read verbatim; evaluation criteria and weights listed
- [ ] Every form field and prompt copied verbatim with exact word/char caps (spaces counted? Y/N)
- [ ] Typography/layout rules recorded (font, size, margins, spacing, page cap, blind-review rule, filename format)
- [ ] Budget rules recorded (max request, allowable costs, F&A/indirect rate cap, cost-share rules)

### Drafting and Reconciliation
- [ ] Dates, titles, GPA, and institution names match across portal fields, CV/resume, and transcripts
- [ ] Every essay maps directly to rubric criteria using real dossier evidence in the applicant's authentic voice
- [ ] Budget line items justified and arithmetic verified deterministically
- [ ] Recommender packets sent by applicant (4 to 6 weeks prior) and upload confirmations tracked

### Deterministic Audit and Personal Submission
- [ ] `python3 scripts/grant_check.py <packet.json>` passed with exit code `0` (0 errors)
- [ ] `python3 scripts/cite_check.py` passed (if references/bibliography included)
- [ ] Rendered PDFs visually inspected (margins, fonts, page count, legible figures, exact filenames)
- [ ] Applicant personally reviewed, certified, and clicked Submit (confirmation receipt saved)

---

## 4. Recommender Brag Sheet (1 Page)

Send this sheet (along with your CV/resume and draft statement or abstract) 4 to 6 weeks before the deadline.

- **Applicant:** <Full name, degree/major, expected graduation>
- **Award and Funder:** <Award name, funder, official URL>
- **Deadline (with time zone):** <YYYY-MM-DD, HH:MM TZ>
- **How to submit:** <Portal link, email invitation sender, or upload format/letterhead rule>
- **What the committee evaluates (from official rubric):**
  1. <Criterion 1>
  2. <Criterion 2>
  3. <Criterion 3>

### Concrete Examples You Observed (3 to 5 Bullets)
- **<Course / Lab / Project, Dates>:** <Specific contribution, problem solved, or quantitative outcome>
- **<Course / Lab / Project, Dates>:** <Specific contribution, skill demonstrated, or independent initiative>
- **<Mentoring / Leadership / Character example, Dates>:** <Specific observation relevant to the award's mission>

### Applicant's Next-Step Goal
<2 to 3 plain sentences explaining how this award supports the applicant's next academic or research step.>

### Follow-Up Log (Applicant Sends All Emails)
- [ ] Initial request sent: <YYYY-MM-DD>
- [ ] Brag sheet + CV + draft sent: <YYYY-MM-DD>
- [ ] 2-week reminder sent: <YYYY-MM-DD>
- [ ] Final 3-to-5-day check-in (if not yet uploaded): <YYYY-MM-DD>
- [ ] Thank-you note sent (and outcome shared later): <YYYY-MM-DD>
