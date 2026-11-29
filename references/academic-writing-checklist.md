# Academic Writing Diagnostic Checklist

Use this checklist when auditing an essay, paper, thesis chapter, grant proposal, or peer-review response. Fix higher-level sections (1 to 3) before spending time on word-level polish (4 to 5).

## 1. Thesis and Global Structure

- [ ] **Exact claim early:** The research question, hypothesis, or thesis appears in the opening section in one or two clear sentences.
- [ ] **Reverse outline holds:** Reading only the first sentence of each paragraph reveals a logical progression without detours or repetition.
- [ ] **Every section earns its space:** Background material only covers what the reader needs to evaluate the argument or method.
- [ ] **Proportional endings:** The conclusion states what the evidence actually established, its boundary conditions, and what remains open. No new unargued claims appear in the final paragraph.

## 2. Argument, Evidence, and Rigor

- [ ] **Claim-evidence-warrant complete:** Every empirical or textual claim is backed by specific data, a cited study, or a primary-text quote, followed by an explanation connecting evidence to claim.
- [ ] **Claim strength fits design:** Causal verbs ("causes", "reduces", "prevents") appear only when backed by randomized, experimental, or credible causal-identification designs. Observational studies use associational wording ("associated with", "correlated with", "linked to").
- [ ] **Steel-manned counterarguments:** Alternative explanations, confounders, null results, and strongest scholarly objections are stated fairly and answered with evidence.
- [ ] **Exact quantities:** Numbers carry units, denominators (`n/N`), time windows, and uncertainty bounds (SD, IQR, 95% CI). Avoid vague quantifiers ("many", "significant increase", "vast majority") when exact figures exist.
- [ ] **Limitations named:** Sample bounds, measurement error, missing full texts, or scope limits are stated plainly rather than hidden.

## 3. Citation and Attribution Hygiene

- [ ] **Passage match:** Every cited source was checked to verify it actually supports the specific claim attributed to it.
- [ ] **Primary over secondary:** Quotes and key data are cited from the original work rather than through a secondary summary (or explicitly marked "as cited in" when the original is genuinely inaccessible).
- [ ] **Preprints labeled:** Working papers and arXiv/bioRxiv/medRxiv/SSRN preprints are clearly marked as preprints unless verified as published.
- [ ] **Zero placeholder markers:** No leftover `TODO`, `TBD`, `[CITE]`, `CITATION NEEDED`, or `(Author, YYYY)`.
- [ ] **Consistent style:** In-text citations and reference list strictly follow one style (`references/citation-formats.md`) and pass `scripts/cite_check.py`.

## 4. Paragraph and Sentence Craft

- [ ] **One idea per paragraph:** Split paragraphs that try to introduce two separate claims or switch time periods/methods mid-block.
- [ ] **Known-to-new flow:** Sentences open with familiar context from the previous sentence and place new information in the stress position at the end.
- [ ] **Concrete subjects and active verbs:** Replace nominalizations ("performed an analysis of", "made a determination regarding") with direct verbs ("analyzed", "determined"). Keep passive voice only when the object or experimental step is the true topic.
- [ ] **No dangling demonstratives:** Replace bare "This shows..." or "It demonstrates..." with "This drop in variance shows..." so the referent is unmistakable.
- [ ] **Word economy:** Cut redundant pairs ("first and foremost", "each and every"), throat-clearing ("it is important to note that", "it should be mentioned that"), and filler prepositional chains ("in order to" -> "to", "due to the fact that" -> "because").

## 5. AI-Slop Red Flags to Cut

Remove or rewrite any passage showing these stock patterns:
- **Grandiose openers:** "Since the dawn of history...", "In today's rapidly evolving landscape...", "In recent years, X has garnered significant attention..."
- **Stock filler vocabulary:** "delve", "tapestry", "underscore", "testament to", "pivotal", "multifaceted", "nuanced interplay", "paramount", "landscape" (when not geographic), "foster", "leverage" (outside finance/mechanics).
- **Mechanical contrast templates:** Repeated "It is not just X; it is Y" or "While X..., it is equally important to..."
- **Rule-of-three padding:** Three near-synonym adjectives or nouns stacked where one precise word works better.
- **Hollow summary sign-offs:** "In conclusion, understanding X is crucial for shaping a brighter future."
- **Em or en dash overuse:** Replace parenthetical dash clusters with clean commas, colons, parentheses, or two crisp sentences.
