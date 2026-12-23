---
name: citations
description: >-
  Use when formatting academic citations or bibliographies, converting between
  APA, MLA, Chicago, IEEE, AMA, Vancouver, Harvard, Turabian, ACS, CSE,
  Bluebook, OSCOLA, BibTeX, BibLaTeX, CSL, or Zotero, auditing a manuscript or
  .bib file for missing keys, malformed DOIs, or uncited entries, or checking
  how to cite an unusual source.
---

# Citations and Bibliography Hygiene

Format references accurately in the requested style, verify every metadata field against authoritative records, and audit manuscripts deterministically before submission.

Style rules and exact examples: `references/citation-formats.md`. Automated checker: `scripts/cite_check.py`. Paths live at the repository root (two levels up from `skills/citations/SKILL.md`).
Finding new sources: `skills/research/SKILL.md`.
Checking whether a claim is true: `skills/verify/SKILL.md`.

## 0. Rules that override everything else

1. **Never fabricate metadata.** Never invent a DOI, volume, issue, page range, publisher, access date, or author initial. If a field is missing from the user's source and cannot be verified via Crossref, PubMed, or the publisher page, flag it explicitly as `[VERIFY: <field>]`.
2. **Verify against the version of record.** Confirm title, author spelling, publication year, venue, and DOI against Crossref (`https://api.crossref.org/works/<doi>`), PubMed, or the publisher page. Label preprints explicitly as preprints rather than disguising them as journal articles.
3. **Preserve course or journal overrides.** If an instructor rubric or journal style sheet specifies a local variant (for example, omitting issue numbers or using full journal titles in AMA), follow that override and note it.
4. **Check in this order.** The work exists, its details match, the passage supports the sentence.

## 1. Identify style and source types

1. Confirm the exact citation style and edition (default to the current edition when unspecified: APA 7th, MLA 9th, Chicago 18th/17th Notes-Bibliography or Author-Date, IEEE, AMA 11th, Vancouver/ICMJE, Harvard, Turabian 9th, ACS, CSE, Bluebook 21st, OSCOLA 4th, or BibTeX/BibLaTeX).
2. Classify each source (journal article, book, edited book chapter, webpage, preprint, dataset, primary classic/ancient text, legal or government document, thesis, conference paper).
3. Load the exact formatting rules and templates from `references/citation-formats.md`.
4. **Done when** the target style, edition, and source type for every item are confirmed.

## 2. Verify metadata and format entries

1. Verify every DOI resolves (`10.\d{4,9}/...`) and matches the cited title and authors. Format DOIs as full `https://doi.org/...` URLs for APA 7th, Chicago, MLA 9th, and Harvard, and follow style-specific DOI formatting for IEEE, AMA, and Vancouver (`references/citation-formats.md`).
2. Check punctuation, italicization, capitalization (sentence case vs title case), author inversion, and `et al.` thresholds against `references/citation-formats.md`.
3. Pair every reference list entry with its matching in-text citation format (parenthetical, narrative, numbered bracket, superscript, or footnote).
4. For BibTeX / BibLaTeX / Zotero workflows:
   - Use stable, readable keys (`authorYearKeyword`, e.g., `vaswani2017attention`).
   - Protect proper nouns, acronyms, and chemical formulas in titles with `{...}` (for example, `{DNA}`, `{Bayesian}`, `{CRISPR-Cas9}`).
   - Include `doi` and `url` fields where available; prefer `@article`, `@book`, `@incollection`, `@inproceedings`, `@misc` (with `eprint`/`archivePrefix` for preprints), or `@dataset` (BibLaTeX).
   - Export CSL JSON or `.bib` via Better BibTeX when syncing with Zotero, and inspect imported records for missing initials, garbled UTF-8, or wrong entry types.
5. **Done when** every in-text citation and reference entry follows the target style with verified metadata and zero guessed fields.

## 3. Run deterministic audit (`scripts/cite_check.py`)

When working with files on disk (`.bib`, `.md`, `.qmd`, or `.tex`):

1. Run:
   ```bash
   python3 scripts/cite_check.py --bib references.bib --manuscript paper.md
   ```
   (Use `--json` for structured output, or pass `--bib` or `--manuscript` alone when only one exists.)
2. Fix every reported error:
   - Unbalanced BibTeX braces or syntax errors
   - Duplicate BibTeX keys
   - Missing required fields for the entry type (`author`, `title`, `year`, `journal`/`booktitle`/`publisher`)
   - Citation keys used in `\cite{...}` / `\parencite{...}` / `\textcite{...}` / `[@key]` that are missing from `.bib`
   - Malformed DOIs
   - Leftover placeholders (`CITATION NEEDED`, `TODO`, `TBD`, `et al., YYYY`, `[CITE]`)
3. Review uncited `.bib` entries (reported as warnings) and either cite them or prune unused entries if the venue forbids uncited bibliography items.
4. **Done when** `scripts/cite_check.py` exits `0` and all warnings have been triaged.
