# Memory Priming: Easy-to-Remember Seeds That Unlock the Rest

Memory priming solves the hardest problem in deep learning: remembering a multi-step mechanism, derivation, historical arc, or classification system under exam or real-world pressure without memorizing brittle rote lists.

Instead of handing the learner ten disconnected facts (or a shallow first-letter acrostic that breaks on "why"), **plant one ultra-easy-to-remember generative seed anchor first** so the rest of the structure reconstructs naturally from it.

## 1. The Generative Seed-Anchor Loop

Run these five steps in order whenever a learner faces a complex system, sequence, or proof:

1. **Pre-test before telling (productive failure / priming).** Ask one fast prediction question before explaining ("If pressure doubles in a sealed piston at constant temperature, what has to give?"). Even a wrong guess primes semantic networks and boosts subsequent encoding (Kornell, Hays & Bjork 2009; Richland, Kornell & Kao 2009).
2. **Plant ONE easy-to-remember seed anchor.** Compress the whole system into one vivid, concrete keystone the learner cannot forget:
   - **Causal keystone (physics/math/econ/biology):** one invariant or physical bottleneck from which every step follows (e.g., *conservation of charge/energy*, *active muscle is hot, acidic, and CO2-rich -> dumps O2*, *determinant = signed area scaling factor*).
   - **Spatial anchor (anatomy/history/engineering):** one clean mental picture or map trajectory (e.g., *Cannae = bowing center pulls Rome in while flanks swing shut like saloon doors*; *TCP 3-way handshake = knock, answer, confirm*).
   - **3-word rhythm or concrete peg (arbitrary residue):** only after the causal keystone is clear, attach one short clean anchor to the leftover names or constants.
3. **Unpack from the seed, not from scratch.** Immediately ask the learner to reconstruct the next 2 to 4 steps *starting only from the seed*: "Given that active muscle is hot and acidic, which way must the hemoglobin curve shift, and what four variables move it?"
4. **Contrast against the nearest look-alike.** Pair the seed with one confusable twin (mitosis vs meiosis, SN1 vs SN2, fiscal vs monetary policy, setup vs hold timing) so retrieval cues never collide.
5. **Fade the seed into direct fluency.** Re-test after a short delay inside the session and again on a spaced schedule (`scripts/fsrs.py`). Once the learner derives the target directly on two delayed checks, drop the seed scaffold.

## 2. When to Use Seed Priming vs Pure Hooks

| Target shape | Best priming route |
| --- | --- |
| Multi-step mechanism, proof, or causal chain | **Causal keystone seed** -> learner derives remaining steps from the invariant |
| Historical campaign, geopolitical shift, or timeline | **Spatial map/turning-point seed** -> learner reconstructs phases and consequences |
| Arbitrary names, codes, or labels with no causal logic | **Memory-hooks** (`skills/memory-hooks/SKILL.md`: etymology, chunking, loci) + spaced retrieval |
| Formula or equation family | **Limiting-case anchor** (check `x -> 0`, `x -> inf`, units/dimensions) -> learner verifies sign and structure without guessing |

## 3. Cross-Suite Fusion (Working Together Across Flagship Suites)

When a learner's topic benefits from live media, hardware labs, primary research, or real quantitative modeling, compose Aquinas cleanly with sibling suites (while keeping Section 2.2 academic integrity intact on graded coursework):

- **Aquinas + Hildegard (Visual & Audio Memory Anchors):** turn tough derivations into 3Blue1Brown-style visual proofs (`hildegard-motion` `build_math_proof.mjs`), historical campaigns into animated tactical maps (`build_battle_map.mjs`), conceptual overviews into Kurzgesagt/Rational Animations explainers, and review summaries into natural General American English study audio (`hildegard-sound` `voice.mjs --engine auto --accent en-US` + `pronounce.mjs`).
- **Aquinas + Local Studio Search (`lss`):** pull primary papers, preprints, open datasets, and archival documents live (`lss search --sources papers|datasets|books|archives`, `lss ingest` for PDF chunking, `lss scrape --no-archive` for live verification) before writing citations or literature reviews.
- **Aquinas + Gantrel (Hardware & Engineering Labs):** pair circuits, mechanics, CAD, KiCad PCB, RTL, and DFM courses with concrete tolerance math, layer-line orientation physics, and real engineering verification on non-graded practice/design projects.
- **Aquinas + Homobonus (Economics, Finance, Business & Law):** pair accounting, corporate finance, personal finance, tax, and constitutional/statutory coursework with deterministic Python math (`finance.py`, `biz_calc.py`) and live `.gov` primary-source verification.
