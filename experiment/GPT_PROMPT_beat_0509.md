# Prompt: beat the 0.509 public-notebook plateau (Enveda CASMI 2026)

Attach `public_0509_notebooks_20261127.zip` (or part1 + part2). Then paste everything below.

---

You are a senior ML engineer and mass-spectrometry / cheminformatics expert. Help me get above the 0.509 public plateau on a Kaggle code competition. Be concrete, code-level and honest. Do not claim that any change will raise the leaderboard. Only an official submission can show that. Rank ideas by expected value, and say what each one costs.

## 1. Competition facts

- **Task:** Enveda CASMI 2026, "Molecule ID From Mass Spectra". For each test molecule we get one or more MS/MS spectra (precursor m/z, ionization mode, peaks). We submit up to 25 ranked SMILES per molecule.
- **Metric:** MRR@25.
- **Public leaderboard size:** about 125 molecules. One molecule moving from rank 2 to rank 1 is worth about +0.004. A change from rank 0 or ≥26 to rank 1 is worth about +0.008.
- **Code competition:**
  - The notebook reruns offline on the hidden test set.
  - Kaggle T4 GPU, about 9 h wall time, no internet.
  - All extra files must come from attached Kaggle datasets.
  - 5 submissions per day. Deadline 2026-12-14.
- **Data:**
  - `train.parquet`: about 2.4M spectra with SMILES/InChIKey. Its libraries are pluskal_ms2, enveda-180, riken, gnps, massbank, mona, spectraverse, msdial, drug_plus and enveda-np-examples, which has 250 natural-product spectra.
  - `test.parquet`: 400 molecules, 1213 spectra.
- **Hard rules for any idea:**
  - Spectra derived from NIST are banned (host rule). Drop external library rows whose `source_library` contains "NIST".
  - No hidden labels, no leakage, no leaderboard probing or manipulation.
  - Public datasets and models are fine if they are attached as Kaggle datasets.
- **Standings:** public top is 0.562 (#1), 0.554, 0.551, 0.546. Top 10 are all ≥ 0.527. Our best is 0.509, and no public notebook is above 0.509.

## 2. What is in the zip

The zip holds 45 public notebooks, all scoring exactly 0.509. `index_0509.csv` gives the score, owner/slug, version, title and date for each.

My fingerprinting says there are only two code lineages:

- **Lineage A (24 code cells):** ishankarnick "47.7M Virtual Natural Product" notebook and forks.
  - Examples: `ishankarnick__casmi26-lb-0-509-47-7m-virtual-natural-product`, `xinghe0124__casmi26-vt509-repro`, `jnliang__casmi-e075-follow-0509`.
- **Lineage B (30 code cells):** pablodiegoo starter / ozertuu forks.
  - Examples: `pablodiegoo__enveda-casmi26-starter-notebook`, `ozertuu__0-509-casmi26-dual-neural-physical-isomer`, `wangmingye0829__v111-ozr512`.
- **Same in both lineages:** `VT_RULE = {'mode':'score','c':1.0,'c1':1.5,'pmin':1,'kmax':10,'strat':'notrestpos','fill':[3,8],'cmp1':True}`.
- **Variants that still score 0.509, so these knobs are flat on the public LB:**
  - c1 1.25 instead of 1.5;
  - fill [3,12];
  - APRIOR keep1 off;
  - an extra NPF cell;
  - adduct-gated rank 1.
- Titles that say "0.510", "0.511", "0.512", "0.515" or "0.516" are wishful. Their real score is 0.506–0.509.

## 3. Pipeline stages (lineage A) and how much each one moves rank 1

These counts come from a smoke run on 12 visible test molecules, where only those 12 are scored.

| # | Stage | What it does | Effect on the 12 molecules |
|---|---|---|---|
| 1 | Pinned public pipeline ("Public 0.465 pipeline") | Candidate retrieval from a pool of 710,701 structures (train + COCONUT + LOTUS) plus `derive.py` transforms; fingerprint/neural scoring | Produces the baseline |
| 2 | v8 mass rank-1 rule + learned isomer reranker (romanrozen), P5 tail, Arsokan fr3to25 | Ranks 3–25 reshuffle | fr3to25 changed 12/12 lists, rank 3 changed in 7 |
| 3 | APRIOR (LightGBM adduct-pattern prior) | Adduct prior | No rank-1 change |
| 4 | UNIQ, NNET n035net (library neighbours), apex-extlib (spectral library rank-1 promotion, TAU 0.8) | Library-based adjustments | No rank-1 change here |
| 5 | NPX (natural-product classifier, λ 0.35, rank 1 allowed) | NP prior | 1/12 rank-1 changes |
| 6 | E180X (prior for membership in the enveda-180 / natural-product tables, tiers A/B) | Moves enveda-180 structures up | Strongest stage: 10/12 leaders are in tier A |
| 7 | VT overlay: virtual natural-product tier, 47.7M one-step derivatives of the pool (dataset `ishankarnick/casmi26-vt0`) | Scored by fingerprint logits + learned route prior (`vt_lp_e1.npy`, weight 0.25) + two neural spectrum→structure scorers. Candidates enter by `merge()` when score > z_i + c (c1 at rank 1) | Neural rerank changed rank 1 in 6/12; VT inserts at rank 1 in 3/12 and at ranks 2–5 in 9/12 |

The two neural scorers in stage 7 are:
- `bgunshui/casmi26-scorer-v2-model` (weight 0.125);
- `ishankarnick/casmi-scorer-x1full` (weight 0.375).

Both use the same architecture from the public training kit `sanpier/casmi-spectrum-model-v1` / `bgunshui/casmi26-scorer-train-public`: a transformer over peaks with a fingerprint head. Config: width 192, heads 6, layers 3, fp_bits 2048, temperature 0.1, hard negatives 16. x1full was refit for 210 epochs × 500 steps on all train identities, from train data only. v2 had a self-built diagnostic MRR@25 of 0.660 against a 0.484 baseline.

## 4. What we already tried (official public LB scores)

| Experiment | Change | Public LB |
|---|---|---|
| U509 (= ishankarnick notebook) | none | **0.509** |
| OZ515 (ozertuu v64 fork) | none | 0.509 |
| VTC075 | VT c 1.0 → 0.75 | 0.506 |
| VA | VT c 1.0 → 1.25 | 0.508 |
| DBX1 | DreaMS self-supervised embeddings + our contrastive head, used as library-match evidence to reorder ranks 2–25 (rank 1 fixed) | 0.505 |
| AQ7 | NIST-clean AQ6 + NPX + E180X | 0.505 |
| AQ9 | pablodiegoo fork | 0.506 |
| AQ6 / AQ1 | older stacks | 0.500 / 0.498 |
| LGA / LGB / LGC | older ideas | 0.489 / 0.490 / 0.494 |
| NL1 / NF1 | older ideas | 0.494 / 0.487 |

Lessons:
- **Offline benchmarks do not transfer to the LB.** Examples: rp3/NB4, and np_examples retrieval. For DBX, the DreaMS hit@1 on np_examples was 0.81 against 0.51 for peak cosine, yet the LB went down.
- **Calibration attempts failed.** NPV calibration did not hold up (C1 0.942; C2 0.918 → 0.851).
- **The two lineages agree on rank 1 for 10 of 12 smoke molecules**, and their top-5 overlap is 4–5. Fusing A and B therefore offers little diversity.

## 5. What I need from you

1. **Diff the 45 notebooks.**
   - List every substantive code difference between them, grouped by lineage, ignoring comments and paths.
   - Name the components and parameters that appear in only a few notebooks.
   - Point out any 0.509 notebook that contains something genuinely different, such as a new data source, model, tier or rule.
2. **Explain the plateau.** Why does everything sit at 0.509? Base your reasoning on the stage table: which stages saturate, and where is rank 1 decided?
3. **Diagnose the gap to 0.53–0.56.** What are the likely sources of the top teams' extra gain? Consider:
   - candidate-set recall (is the true structure in the list at all?);
   - the quality of the spectrum→structure scorer;
   - the natural-product prior;
   - adduct and formula handling;
   - ensembling;
   - test-time handling of multiple spectra per molecule;
   - anything else.
4. **Propose 8–10 experiments, ranked by expected LB gain per submission.** For each one give:
   - the hypothesis and the mechanism;
   - exactly which stage or cell of lineage A it changes, and how;
   - the extra data or models needed (public Kaggle datasets only, never NIST);
   - the cost (GPU hours to train, notebook runtime, and whether it fits in 9 h);
   - an offline sanity check that is NOT just an np_examples benchmark, given the transfer failures above;
   - its risk and the most likely failure mode.

   Avoid single-knob tweaks of VT_RULE, APRIOR or NPX λ. Those are shown to be flat.
5. **Write code for the top 3** as drop-in cells or patches for the lineage A notebook (U509). The code must:
   - fail closed (keep the original submission bytes on any error);
   - respect a time budget;
   - print a one-line audit JSON.
6. **Include these candidates in your evaluation:**
   - (a) A neural scorer ensemble: train 2–4 more scorers with the public kit (new seeds, wider or longer), add them to the VT `NEURAL` list, and also use them in the main ranking, not only in VT.
   - (b) Candidate recall: extend the virtual tier with a second derivation step, more transforms (glycosides, methylation, hydroxylation, sulfation, acyl), or better mass windows for adducts.
   - (c) Multi-spectrum aggregation per molecule: max vs mean vs adduct-aware.
   - (d) A formula / isotope / adduct-consistency filter on the top 25.
   - (e) Training a stronger scorer on train.parquet with harder negatives drawn from the VT tier itself (isomers with the same formula).

Answer format: start with a short executive summary, then sections 1–6. Put code in fenced blocks. State uncertainty explicitly.
