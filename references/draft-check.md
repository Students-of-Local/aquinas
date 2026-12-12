# Write a complete research report or grant proposal

Start here after the authorship check. If the writer is enrolled, look for the assignment and teaching materials first. Ask once for the missing prompt, rubric, slides, required readings and collaboration rules. Offer a provisional outline or unrelated example meanwhile. Route assessed work to `skills/assignment/SKILL.md`. Keep personal statements and attestations with their author. Check the journal or funder's policy on assisted writing and disclosure before drafting.

## Get the argument right

1. Write down who decides what after reading. Save the actual dated brief or official call, amendments and scoring rules. Copy every requirement into a checklist with location, limit, evidence needed and owner. Include eligibility, timezone, internal deadlines, attachments and approvals. Resolve conflicts with the issuer. A missing call leaves fit unknown.
2. For each material factual sentence, save the primary record, version, locator, short exact excerpt, denominator and scope. Check the surrounding text. Search deliberately for a competing explanation, failed replication or null result. State which explanation survives and why. If none surfaced, report where you looked and document a real limitation. Never invent dissent.
3. Draft in the order below. For each section, read only its requirement, relevant rows, adjoining conclusions and unresolved questions. Give the answer, the observation and the reasoning that connects them. Cut any paragraph whose removal changes neither the argument nor compliance. Leave the introduction and abstract until the body supports them.

### Research report

Start with a results table that another reader can recompute. Include units, missing observations and uncertainty. Describe the question, selection rules, procedure, analysis and exclusions in enough detail to repeat them. In an interpretive report, show the reading, the strongest rival reading and the passage that separates them. Explain how the strongest contrary evidence changes the conclusion. Name the population or conditions that remain untested. Finish the title, abstract, opening, figure captions, references, disclosures and reproducibility appendix. Cross-check the same numbers in each.

A useful revision changes “The method works” to “Six of nine samples passed in one batch. We did not test another batch.” Use this fictional example only to see how much narrower the finding became.

### Grant proposal

Put the funder's question first. Tie each aim to a gap, a method, an accountable role, a date, a cost and an observable decision. Explain why this team can do the work from records. Show how a null result or missing resource changes the plan. Mark targets as future work. Never turn a pilot into a promised outcome.

Assemble the summary, aims, approach, evaluation, milestones, risks, team, access, dissemination, budget and justification in the call's order. Connect each cost to an aim and a dated rate or quote. Reconcile every total across narrative, forms and attachments. Track permission letters, ethics, data management, matching funds, indirect costs and other required records separately. Unknown authorization stays open. Never sign, certify, submit or contact anyone on the applicant's behalf.

## Resume one check at a time

Use trusted sibling UTF-8 files. Keep original source records and page or table locators alongside local line extracts. A minimal **fictional** report job follows.

```json
{
  "kind": "report", "brief": "brief.txt", "draft": "draft.md",
  "sections": {"Findings": "State the result.", "Limits": "Address uncertainty."},
  "evidence": [
    {"section":"Findings", "claim":"Six of nine items passed.", "role":"support",
     "source":"ledger.txt", "line":1, "quote":"6 survived review"},
    {"section":"Limits", "claim":"One batch is too few to generalize.", "role":"limit",
     "source":"ledger.txt", "line":2, "quote":"Only one batch was observed."}
  ]
}
```

Each section key names an exact `## Heading` on its own line. The value is a literal excerpt from the brief. Keep the job, brief, draft and packet in separate files. Use plain headings at column one with a single space after the hashes. Leave heading ends bare, without spaces or closing hashes. Use standard newlines. Avoid underlined headings, separator lines, blockquotes, code blocks, indentation and HTML comments. Give every required heading a unique name. Add rows for every claim that needs evidence. Use a verbatim span from the named section and a quote from one numbered source line, starting at 1. Include support plus at least one counter or limit row. These are working notes. Retain citations in the final document.

For a simple direct-cost grant, change kind to `grant` and add `"packet":"packet.json"` and `"approvals":{"department":false}` to the job. Name the actual signoffs and record true only with confirmation. Put exactly one line like `Requested total: 3.00` in the draft. Use the grant checker format with inline responses and this budget shape.

```json
{"budget":{"items":[{"name":"Cards","quantity":3,"unit_cost":"1.00","amount":"3.00"}],
           "claimed_total":"3.00","max_budget":"4.00"}}
```

Use positive whole quantities and nonnegative decimal strings with two places. Keep the call's currency throughout. For indirect costs or other unsupported structures, leave this check unresolved. Run `scripts/grant_check.py` separately, reconcile each cost and rate against the allowable base and obtain the institution's review. Never drop a cost to make software pass.

```sh
python3 -I scripts/draft_check.py path/job.json
python3 -I scripts/draft_check.py path/job.json --expect REVIEWED_SHA256
```

After a restart, rerun the first command. The card fits in 768 bytes. Exit 2 names the first blocker. Read just that row or section, fix it against the source and rerun. If blocked on outside evidence, finish independent sections and list missing records. Stop at the agreed time or revision limit with the best supported draft and remaining gaps.

Exit 0 sends the files to review. The script checks literal matches and direct-cost math. It cannot verify truth, completeness, authentic approvals, current eligibility or whether a source supports a claim. Inspect packet warnings separately. Save the digest with the review. Use the second command with that digest before handoff. Any edit requires fresh review.

## Read the document as a skeptic

Give a fresh reader the brief and draft without the writer's rationale. Have them state the result or ask, identify the weakest inference, score each criterion and mark the line that lost credit. A second reader can trace sources and recompute costs independently. For solo work, label the second pass as self-review. Keep each revision only when it fixes the named defect without weakening evidence or losing a requirement. Recheck the entire rendered file for citations, captions, pagination, limits, consistency and readability. Deliver the full authorized draft, source map, review record and unresolved items. The applicant controls submission.
