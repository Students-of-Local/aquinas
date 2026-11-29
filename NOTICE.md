# Credits and Third-Party License Notices

Aquinas combines and adapts open-source work from the following projects.

## 1. Students-of-Local/myelinate (MIT)

Aquinas incorporates and supersedes the complete Socratic learning, tutoring, lab, flashcard, print, video, and verification suite from `Students-of-Local/myelinate` (v3.3.1, MIT License).

Copyright (c) 2026 Students of Local. Licensed under the MIT License (see `LICENSE`).

Visual teaching patterns within the study suite were originally inspired by `nicobailon/visual-explainer` (MIT License, Copyright (c) 2025 Nico Bailon; patterns reimplemented independently).

## 2. google-gemini/demolab deep-research (Apache-2.0)

The multi-agent parallel deep-research workflow in `skills/research/SKILL.md` is adapted and extended with scholarly database verification, retraction checking, and systematic-review protocols from:

- Source: `google-gemini/demolab` `skills/deep-research/SKILL.md` @ `6a5e364114af46a31afd64f833a41e3d83271da6`
- License: Apache License, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0)

Modifications made in Aquinas (`skills/research/SKILL.md`):
- Rewritten for Aquinas's repository layout and plain technical style.
- Extended with scholarly index and database strategy (OpenAlex, Semantic Scholar, PubMed/PMC, Crossref/DOI, arXiv/bioRxiv/medRxiv/SSRN preprint labeling, Retraction Watch checks, SEP/IEP primary-text rules, Zotero/BibTeX verification, and PRISMA/JBI systematic-review logging).
- Added source-weighing rules (retracted, superseded, conflicted, same-origin echoing, abstract-only disclosure) and explicit untrusted-content prompt-injection boundaries.

Licensed under the Apache License, Version 2.0 (the "License"); you may not use the adapted portion except in compliance with the License. Unless required by applicable law or agreed to in writing, software distributed under the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the License for the specific language governing permissions and limitations under the License.
