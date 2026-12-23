---
name: open-sources
description: >-
  Use when looking for free or openly licensed textbooks, scholarly reference
  books, primary classic texts, anatomy or histology photos and atlases,
  scientific diagrams, museum images, or open research datasets, or when
  checking license terms and required attribution strings for academic media.
---

# Open Academic Sources, Textbooks, and Media

Locate verified, openly licensed textbooks, primary texts, anatomy and histology atlases, scientific illustrations, museum collections, and research datasets, and enforce license compliance before reuse.

Complete source catalog with URLs and license caveats: `references/open-academic-sources.md`. For finding active-learning videos and building masked quiz diagrams, pair with `skills/find-media/SKILL.md` and `references/media-sources.md`. Paths live at the repository root (two levels up from `skills/open-sources/SKILL.md`).

## 0. Rules that override everything else

1. **Read the item-level license, never assume from the site.** Repositories like Wikimedia Commons, Openverse, LibreTexts, and OpenStax host mixed licenses or third-party copyrighted figures embedded inside open chapters. Check the exact license on the item's own page.
2. **Never copy proprietary or link-only assets into public artifacts.** Sites such as Kenhub, TeachMeAnatomy, U. Utah WebPath, PathologyOutlines, and BioRender free tier are link-only or restricted; link to them for private study and never redistribute their images.
3. **Verify URLs before citing.** Never invent a textbook chapter link, image URL, or license tag from memory. Confirm the exact item exists and record the retrieval date.

## 1. Match the academic need to verified open repositories

Consult `references/open-academic-sources.md` and route by material type:

- **Anatomy, histology, pathology, and medical atlases:** University of Michigan Histology & Virtual Microscopy (CC BY-NC-SA 4.0), BlueLink Anatomy (UMich), OpenStax *Anatomy and Physiology 2e* (CC BY 4.0), Wikimedia Commons Anatomy (Gray's Anatomy 1918 PD, Blausen Medical CC BY 3.0, Servier Medical Art CC BY 4.0), AnatomyTOOL, BodyParts3D / Anatomography (DBCLS CC BY-SA 2.1 JP), NIH/NLM Visible Human Project & Open-i biomedical image search, Radiopaedia (CC BY-NC-SA 3.0), CDC PHIL (PD where noted), plus link-only study references (WebPath, PathologyOutlines, TeachMeAnatomy, Kenhub).
- **Open textbooks and primary scholarly books:** OpenStax, LibreTexts, Open Textbook Library (UMN), Directory of Open Access Books (DOAB), OAPEN, NCBI Bookshelf, Project Gutenberg, Standard Ebooks, Internet Archive / Open Library, MIT OpenCourseWare, Open Yale Courses, Perseus Digital Library, Stanford Encyclopedia of Philosophy (SEP), Internet Encyclopedia of Philosophy (IEP), Corpus Thomisticum / New Advent / CCEL, Folger Shakespeare Library, JSTOR Open Content.
- **Scientific icons, museums, charts, and open datasets:** Wellcome Collection (CC BY / PD), Smithsonian Open Access (CC0), BioIcons / SciDraw / PhyloPic, RCSB PDB / PDB-101, HHMI BioInteractive, NASA / NOAA / USGS (PD), Met Museum Open Access & Rijksmuseum (CC0), Our World in Data (CC BY 4.0), Zenodo, Dryad, OSF, Harvard Dataverse, ICPSR, UCI Machine Learning Repository.
- **Fast local primary-source discovery (`lss`):** When [Local Studio Search](https://github.com/Students-of-Local/local-studio-search) (`lss`) is installed, run `lss --json search "<topic>" --sources papers,books,archives --limit 8` for arXiv, Archive.org, and primary books, or `lss --json search "<specimen or diagram>" --sources images --limit 8` for tracking-free Wikimedia Commons and Openverse items with normalized CC license metadata. Always open the item page to confirm the final TASL string.

**Done when** you have selected 1 to 3 matching repositories and verified the exact candidate URLs.

## 2. Run the license-checking checklist

Before embedding, adapting, or publishing any resource, verify all six items:

1. **Exact license tag on the item page:**
   - **CC0 / Public Domain (PD):** free to reuse and adapt; attribution is still good scholarly practice.
   - **CC BY (e.g., CC BY 4.0):** reuse and adapt (commercial or non-commercial) with required TASL attribution and indication of any changes.
   - **CC BY-SA (ShareAlike):** derivatives must be released under the same compatible ShareAlike license.
   - **CC BY-NC / CC BY-NC-SA:** non-commercial use only (plus ShareAlike if `-SA`); check extra terms (for example, Michigan Histology explicitly bars commercial AI training).
   - **Proprietary / Link-only / "Reprinted with permission":** link to the source page; do not copy, mirror, or redistribute the file.
   - **No license stated:** assume all rights are reserved; ask or choose another item.
2. **Third-party figure check inside open books:** an open textbook (OpenStax, NCBI Bookshelf, LibreTexts) can contain individual photos or diagrams marked "used with permission" or carrying a stricter license than the book itself. Check the caption/credit line of every specific figure.
3. **Modification disclosure:** if you crop, recolor, translate, or mask labels for a quiz, note "Adapted from..." or "Labels masked by..." in the credit line (and verify the license is not `-ND`, NoDerivatives).
4. **Build the exact TASL attribution string:**
   `*Title*, by *Author/Creator*, *Source URL*, licensed under *License Name and Version* (link to license deed). [Note any modifications.]`
5. **Local storage over hotlinking:** for standalone HTML decks, labs, or papers, download openly licensed images locally beside the file rather than hotlinking remote URLs that may break or change.
6. **Done when** every selected book, image, or dataset has a verified URL, item-level license verdict, and complete TASL attribution string (or explicit "link-only, do not redistribute" tag).
