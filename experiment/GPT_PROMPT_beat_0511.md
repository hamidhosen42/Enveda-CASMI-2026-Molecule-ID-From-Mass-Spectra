# Prompt: beat the 0.511 public-notebook ceiling (Enveda CASMI 2026)

Attach `public_0511_notebooks_20261128.zip`. Then paste everything below the line.

---

You are a senior ML engineer and mass-spectrometry / cheminformatics expert. Help me get clearly above 0.511 on a Kaggle code competition. Be concrete, code-level and honest. Do not claim that any change will raise the leaderboard; only an official submission can show that. Rank ideas by expected value and state what each one costs.

## 1. Competition facts

- **Task:** Enveda CASMI 2026, "Molecule ID From Mass Spectra". For each test molecule we get one or more MS/MS spectra (precursor m/z, ionization mode, peaks). We submit up to 25 ranked SMILES per molecule.
- **Metric:** MRR@25.
- **Public leaderboard size:** about 125 molecules.
  - One molecule moving from rank 2 to rank 1 is worth about +0.004.
  - A molecule going from unranked (or ≥ 26) to rank 1 is worth about +0.008.
  - A single +0.001 to +0.002 is roughly one molecule, which is noise-level for the private LB.
- **Code competition:**
  - The notebook reruns offline on the hidden test set (400 molecules, 1213 spectra).
  - Kaggle T4 GPU, about 9 h wall time, no internet.
  - Every extra file must come from attached Kaggle datasets or notebook outputs.
  - 5 submissions per day. Deadline 2026-12-14.
- **Data:** `train.parquet` has about 2.4M spectra with SMILES/InChIKey. Its libraries are pluskal_ms2, enveda-180, riken, gnps, massbank, mona, spectraverse, msdial, drug_plus, and enveda-np-examples (250 natural-product spectra).
- **Hard rules for every idea:**
  - Spectra derived from NIST are banned. Drop external library rows whose `source_library` contains "NIST".
  - No hidden labels, no leakage, no leaderboard probing.
  - Public datasets and models are fine if attached as Kaggle datasets.
- **Standings (2026-11-28):**
  - Public #1 is 0.562, then 0.554, 0.551, 0.549 and 0.546.
  - 12 teams are at ≥ 0.532; the top 20 are all ≥ 0.52.
  - **Our best is 0.511**, and the best public notebook is also 0.511. The gap to the top 20 is about +0.01, which is 3–5 molecules moved to rank 1.

## 2. What is in the zip (all four notebooks score 0.511)

There are only two distinct codes. The other two notebooks are copies or add-ons that did not move the score.

| Notebook | Lineage | Content |
|---|---|---|
| `koushikrudra/lb-0-511-casmi-v80` | **A** (ishankarnick "47.7M Virtual Natural Product") | The 0.509 lineage A notebook with two changes: VT `kmax` 10 → 1, and a third VT neural scorer, v80 (`OURS_BUNDLE`, the pipeline's own v80 model from `popwenman/casmi26-scorer-train-v80`), at weight 0.15. About 6 lines differ from the 0.509 version. |
| `easonyanyan/casmi26-v65-kmax1v80` | A | Exact code copy of v80; 0 code lines differ. |
| `jiyuhao1213/casmi26-v167-kmax1` | **B** (pablodiegoo starter → ozertuu → rajrajak99 v2450) | `kmax` 1, the **AXV** adduct gate (below), `nakhun/casmi26-extlib2`, and the v80 scorer. |
| `jiyuhao1213/casmi26-v168-kmax1-npf` | B | v167 plus one NPF cell (a natural-product family prior, +188 lines). Same score, so NPF adds nothing. |

**AXV** (lineages B v167/v168) sets the VT rank-1 margin `c1` per molecule from APRIOR adduct log-likelihood evidence `x`, comparing the first new VT candidate with the current leader:
- `c1` = 1.25 if x ≥ 0.5;
- `c1` = 2.0 if x ≤ −1.5;
- otherwise the rule's `c1` (1.5).

Our own 0.511 notebook is private. It is a lineage B notebook with `kmax` 1 (N1C, extlib, dual-mode mass sync, APRIOR, UNIQ ...). Its code is about 650 lines from v168 and 838 from v167.

## 3. Lineage A pipeline stages and how much each one moves rank 1

These counts come from a commit smoke run on 12 visible test molecules.

| # | Stage | What it does | Effect on the 12 |
|---|---|---|---|
| 1 | Pinned public pipeline | Retrieval from 710,701 structures (train + COCONUT + LOTUS) plus `derive.py` transforms; fingerprint/neural scoring | Baseline |
| 2 | v8 mass rank-1 rule, isomer reranker, P5 tail, fr3to25 | Ranks 3–25 reshuffle | fr3to25 changed 12/12 lists |
| 3 | APRIOR | LightGBM adduct-pattern prior | No rank-1 change |
| 4 | UNIQ, NNET n035net, apex-extlib (library rank-1 promotion, TAU 0.8) | Library-based | No rank-1 change |
| 5 | NPX | Natural-product classifier prior, λ 0.35 | 1/12 rank-1 changes |
| 6 | E180X | Prior for membership in enveda-180 / NP tables | Strongest stage; 10/12 leaders are tier A |
| 7 | **VT overlay** | 47.7M one-step derivatives of the pool (`ishankarnick/casmi26-vt0`); score = fingerprint logits + route prior (weight 0.25) + neural scorers | Neural rerank changed rank 1 in 6/12; with `kmax` 10, VT inserts at rank 1 in 3/12 and at ranks 2–5 in 9/12 |

The VT neural scorers (z-normalised per model, summed into the score) are:
- `bgunshui/casmi26-scorer-v2-model`, weight 0.125;
- `ishankarnick/casmi-scorer-x1full`, weight 0.375;
- the v80 bundle, weight 0.15.

All three come from the public kit `sanpier/casmi-spectrum-model-v1`: a transformer over peaks with a fingerprint head, width 192, heads 6, layers 3, fp_bits 2048. They are trained on competition train data only.

**`vt_core.merge(mode='score')`:**
1. It walks the pipeline list from the top.
2. It inserts VT candidate j before pipeline answer i when `s_j > zn_i + c` (`c1` at rank 1), at most `kmax` times.
3. Then `fill [3,8]` places the first 8 new VT candidates from rank 3, so the pipeline's own ranks 1–2 stay above that block.

With `kmax` 10, several VT candidates push the pipeline's rank-2 answer down. With `kmax` 1, only the single best VT candidate can jump the queue. This is our explanation for 0.509 → 0.510–0.511.

## 4. Leaderboard evidence (official public scores)

### Public ablations

Only the VT setting differs; the rest of the pipeline is unchanged.

| VT change | Public LB |
|---|---|
| `kmax` 10 (55 notebooks) | 0.509 |
| `kmax` 1 (5 independent notebooks) | 0.510–0.511 |
| `kmax` 1 + v80 scorer 0.15 | 0.511 |
| `kmax` 1 + AXV + extlib2 (lineage B) | 0.511 |
| c1 1.25, fill [3,12], x1full weight 0.75, NPF, APRIOR keep1 off | flat (0.509 / 0.511) |
| fill [2,10] | 0.506–0.508 (hurts) |
| c 0.6 | 0.505–0.509 (hurts) |

### Our own submissions

| Experiment | Change | Public LB |
|---|---|---|
| v35 kmax1 (lineage B) | `kmax` 1 | **0.511** (our best) |
| U509 / OZ515 | public 0.509 notebooks | 0.509 |
| VC | `kmax` 10 → 5 | 0.509 |
| VB | c1 1.5 → 2.0 | 0.509 |
| VA | c 1.0 → 1.25 | 0.508 |
| VD | `fill [3,8]` removed | 0.507 |
| VTC075 | c 1.0 → 0.75 | 0.506 |
| DBX1 | DreaMS self-supervised embeddings + contrastive head as library-match evidence on ranks 2–25 | 0.505 |
| AQ7 / AQ9 / AQ6 / AQ1 | older stacks | 0.505 / 0.506 / 0.500 / 0.498 |
| K1V-AXV | v80 (lineage A) + the AXV gate | 0.511 (flat) |

**Lessons:**
- **Offline benchmarks have not transferred to the LB.** Examples:
  - rp3/NB4;
  - DreaMS np_examples hit@1 of 0.81 vs 0.51 for cosine, yet the LB fell to 0.505;
  - NPV calibration.
- **Lineages A and B agree on rank 1 for 10 of 12 smoke molecules**, with top-5 overlap of 4–5, so fusing them adds little diversity.
- **`kmax` is the only VT knob that has worked.**
- **Untested:** `kmax` 2, `kmax` 0, `pmin` 2 (VT may take rank 2 but never rank 1), and `c1` sweeps under `kmax` 1.

## 5. What I need from you

1. **Diff the two distinct 0.511 codes** (v80 and v167).
   - List every substantive difference, ignoring comments and paths.
   - Point out any component that exists in only one lineage and could be ported to the other, especially to lineage A.
2. **Explain the 0.511 ceiling.**
   - Where is rank 1 decided?
   - Which stages are saturated?
   - Why do so many different knobs land on exactly 0.509 or 0.511?
3. **Diagnose the gap to 0.53–0.56.** Rank these by likely contribution and say what evidence would distinguish them:
   - candidate-set recall (is the true structure in the list at all?);
   - the quality of the spectrum→structure scorer;
   - the natural-product prior;
   - adduct and formula handling;
   - multi-spectrum aggregation per molecule;
   - ensembling;
   - anything else.
4. **Propose 8–10 experiments, ranked by expected LB gain per submission.** For each one give:
   - the hypothesis and the mechanism;
   - exactly which cell of the v80 notebook (lineage A) or v167 (lineage B) it changes, and how;
   - the extra data or models needed (public Kaggle datasets only, never NIST);
   - the cost: GPU hours to train, notebook runtime, and whether it still fits in 9 h;
   - an offline sanity check that is NOT just an np_examples or library-retrieval benchmark, given the transfer failures above;
   - the risk and the most likely failure mode.

   Avoid single-knob tweaks of `c`, `c1`, `fill`, APRIOR, NPX λ or x1full weight; those are shown to be flat. You may comment on `kmax` 2 and `pmin` 2.
5. **Write code for the top 3** as drop-in cells or patches for the v80 notebook. The code must:
   - fail closed (keep the original submission bytes on any error);
   - respect a time budget (the full notebook must stay under 9 h on a T4);
   - print a one-line audit JSON;
   - avoid touching the 0.511 behaviour when disabled.
6. **Include these candidates in your evaluation:**
   - (a) **Scorer ensemble.** Train 2–4 more scorers with the public kit (new seeds, wider or longer), add them to VT `NEURAL`, and consider using them in the main ranking too, not only in VT. Adding the v80 scorer gave about +0.001.
   - (b) **Candidate recall.** Extend the virtual tier with a second derivation step or more transforms (glycosides, methylation, hydroxylation, sulfation, acylation), or use better adduct mass windows.
   - (c) **Multi-spectrum aggregation per molecule:** max vs mean vs adduct-aware.
   - (d) **A formula / isotope / adduct-consistency filter** on the top 25.
   - (e) **A stronger scorer** trained on train.parquet with harder negatives drawn from the VT tier itself (same-formula isomers).
   - (f) **Porting AXV, or another lineage B component, into lineage A**, or a rank-1 agreement rule between lineages A and B.

**Answer format:**
- Start with a short executive summary.
- Then give sections 1–6.
- Put code in fenced blocks.
- State uncertainty explicitly.
