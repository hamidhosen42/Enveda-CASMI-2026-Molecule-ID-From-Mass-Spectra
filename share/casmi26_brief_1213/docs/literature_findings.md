# Literature scan 2026-12-08: candidate reranking / isomer discrimination for CASMI26

Scope: papers, GitHub and Hugging Face, 2023-2026, deduped against `work/resources/*.json` (1014 known URLs).
Output: `work/research_1208/new_resources.json` holds **234 new entries**: 100 papers, 97 GitHub repos, 30 HF items, 3 leaderboards, 2 datasets and 2 tools. 79 of them are flagged `applicable_to_us=true`.
Each entry has an `evidence` field. `read` means the page was fetched. `search-snippet` means we saw only search or metadata text, so treat its numbers as unverified.
Nothing was run. No weights were downloaded.

## Context numbers (MassSpecGym retrieval, hit@1 %)

| Method | Mass pool | Formula pool | Source | Evidence |
|---|---|---|---|---|
| MIST | 14.64 | 9.57 | github.com/pluskal-lab/MassSpecGym results/retrieval.csv | read |
| ESP | 10.71 | 11.05 | same | read |
| JESTR | 15.13 | 11.85 | same | read |
| MVP (mol-cs view) | 35.99 | 13.96 | PMC12642559 | read |
| FLARE | 43.15 (hit@20 92.89) | 22.66 (hit@20 75.15) | PMC12873900 | read |
| ICEBERG (rerun in MS-AGG) | 46.15 | 35.94 | arXiv 2611.40614 | read |
| MS-AGG LambdaMART | ~54 | **46.98 ± 0.21** (abstract) | arXiv 2611.40614 | abstract read |
| Two-stage DreaMS + feature reranker (v1.5) | R@1 31.05 (+10.05 vs stage 1) | - | arXiv 2611.28096 | read |

Caveats:
- One reader reported formula-pool numbers of 46.31 / 47.33 from the paper body, against 46.98 in the abstract. The figure is about 47 either way.
- Per MS-AGG, fixed fusion rules are weak: global z-mean 30.68, rank product 27.65, RRF k=60 24.19, Borda 20.51. These are mass-pool numbers from the subagent's reading of the body and are not re-verified.
- "MassSpecGym in the Wild" (in the atlas; search snippet only) reports that PubChem candidate order alone gives about 50% hit@1 on the formula task. 2611.28096 reports that a training-mean spectrum gets 13.75% R@1. Both mean that **candidate priors carry much of the signal**, which matches our popularity-prior experience. Expect MassSpecGym gains to shrink on our LB.

CASMI 2022, from the official results page via the Wayback Machine:
- The SIRIUS + CSI:FingerID + COSMIC pipelines won 3 of 4 categories.
- 2D-structure top-1: Dührkop 26% (57/222), Rutz and Nothias (SIRIUS plus taxonomy/network context) 25%, Nikolic_KUCA 38% on a small 55-spectrum subset.
- The lesson is the same as ours: priors plus fingerprints plus context. No new trick.

## Ranked top 10 actionable ideas for OUR pipeline

### 1. Learned LambdaMART aggregator replacing hand-set fusion lams (MS-AGG)
- **Mechanism:** a LambdaMART (LightGBM `lambdarank`) model over per-candidate scores:
  - FPNet, popularity, neural reranker, library cosine, ICEBERG/GLACIER z, V9/V10/V11, CP;
  - plus per-query relative features: rank, gap to the best candidate, z within the formula group, and the size of the formula group.
- **Evidence (medium-strong, abstract read):** 46.98% vs 35.94% for the best single annotator and 40.38% for pointwise LR on MassSpecGym formula pools. Fixed rules (z-mean, RRF, Borda) trail by a lot.
  - Our own signal is weaker. FP1 showed that lam changes move hold by only +0.0045 to +0.037, and the LB is flat. Gains from a learned aggregator may come mostly from the interaction features, not the weights.
- **Cost:** CPU only, minutes. Train with group-k-fold on the FP1 panel (964 hold + 245 NP; `experiment/runs/FP1`). Inference is negligible in the notebook.
- **License/eligibility:** HassounLab/MS-AGG is MIT, and LightGBM is MIT. We train it ourselves on our own OOF features, so it is eligible.
- **Plug-in:** replace the linear same-formula fusion (6P lams) with `score = LGBM_lambdarank(features)` inside each formula group, keeping the library rank-1 lock and the neural swap as hard rules.
  - Gate: only change rank-1 when the hold OOF CI is > 0 on both hold and NP.
  - Risk: overfitting on about 1.2k queries. Use monotone constraints and shallow trees (depth 3, 100-300 iterations).

### 2. Peak-coverage and mass-feasibility features (two-stage audit, 2611.28096)
- **Mechanism:**
  - The fraction of observed intensity explained by fragments that are subformulas of each candidate, from ICEBERG/GLACIER predicted fragments or from a simple subformula enumeration.
  - Adduct/mass feasibility.
  - The count of unexplained high-intensity peaks.
- **Evidence (medium, read):** the reranker with these features adds +10.05 R@1 over stage 1 on MSG v1.5. The ablation shows a 9.0-point R@1 drop when the spectrum is swapped for another spectrum of the same mass, so the gain is spectrum-dependent.
  - Note: subformula coverage cannot tell apart isomers with identical formulas unless it is computed at the substructure level. Its value is highest through ICEBERG fragment SMILES, which give structure-specific explained intensity.
- **Cost:** CPU, about 1-3 h over ~400 x 25 to 100 candidates if built on the ICEBERG/GLACIER outputs we already cache.
- **Eligibility:** our own code.
- **Plug-in:** new features in #1, or an 8th z-scored term `explained_intensity_iceberg` in the same-formula fusion.

### 3. FLARE peak-node contrastive scorer as an extra fusion term
- **Mechanism:** fine-grained bidirectional alignment between spectrum peaks and graph nodes; candidates are scored by cosine.
- **Evidence (medium, paper read):** MSG hit@1 43.15 (mass) / 22.66 (formula), against JESTR 15.13 / 11.85 and MIST 14.64 / 9.57.
  - It does not beat ICEBERG on the formula pool (35.94), so it adds orthogonal signal rather than replacing anything.
- **Cost:** inference on a T4 in minutes. Retraining on our pos+neg data takes a few GPU hours and **needs user GPU approval**. The released checkpoint is trained on MSG [M+H]+/[M+Na]+ only, so negative-mode queries need fallback = 0 weight.
- **License:** MIT. Code and `flare.ckpt` are in the HF Space `HassounLab/FLARE`, so training code exists and it is eligible.
- **Plug-in:** a 7th z-scored term in same-formula fusion, positive mode only, or a feature in #1.

### 4. MVP multiview (consensus-spectrum view) scorer
- **Mechanism:** contrastive embedding of graph, fingerprint, single-spectrum and consensus-spectrum views.
- **Evidence (medium, PMC read):** 35.99 / 13.96 hit@1 (mass / formula, mol-cs view).
- **Cost:** T4 inference in minutes.
- **License:** **not stated** for the HF Space `HassounLab/MVP` checkpoints, so this is an eligibility risk until the license is confirmed. The paper is CC-BY.
- **Plug-in:** same as #3. Pick only one of FLARE or MVP; FLARE is stronger and MIT.

### 5. Nearest-neighbour fingerprint as a cheap extra fingerprint scorer
- **Mechanism:** predicted fingerprint = similarity-weighted mean of the fingerprints of the top-k library spectra (spectral entropy or cosine neighbours). Candidates are then scored by Tanimoto to it.
- **Evidence (weak-medium, abstract read, arXiv 2610.02249):** NN variants "match or beat" deep fingerprint predictors on NPLIB1/MassSpecGym depending on assumptions. No single number was recorded.
- **Cost:** CPU. We already have library search infrastructure.
- **Eligibility:** our own code and public libraries.
- **Plug-in:** an additional first-stage term next to FPNet (z-scored), and a feature in #1. This is most useful where the library cosine is between 0.6 and 0.825 (below the lock threshold).

### 6. Upgraded forward simulator: "Neural Spectral Prediction" (improved ICEBERG) / FERA-MS
- **Mechanism:**
  - Improved ICEBERG (bioRxiv 10.1101/2025.05.28.656653).
  - FERA-MS: formula- and collision-energy-aware fragment DAG (ChemRxiv 2026).
- **Evidence (weak, snippets only):**
  - The ICEBERG 2.0 63.95 and GLACIER 69.7 / 70.0 figures come only from search snippets, with the papers' own protocols. Not comparable.
  - Our existing ICEBERG/GLACIER cosine is already in fusion.
- **Cost:** CPU/GPU inference of 1-3 h on a T4 for 400 x 100 candidates.
- **License:** check `coleygroup/ms-pred` for the new weights. **Avoid NIST-trained checkpoints** (`tejasjokin/ms*-ms-pred-data` contain NIST-trained ones), because they are an eligibility risk.
- **Plug-in:** replace or add as a z-term.

### 7. SIMBA: predicted MCES / substructure distance for analog evidence
- **Mechanism:** a transformer predicts the MCES between two spectra's molecules. Library hits can then be weighted by predicted structural closeness instead of by raw cosine.
- **Evidence (weak-medium, snippet):** "retrieves structurally closer analogs than existing scores". About 10 s per query vs 100k spectra.
- **License:** Apache-2.0. A MassSpecGym-trained model and code are public, so it is eligible.
- **Cost:** about 400 x 10 s on CPU, roughly 1 h, or less on a T4.
- **Plug-in:** in the analog ranker (R4), add a feature: candidate Tanimoto to library neighbours, weighted by SIMBA-predicted MCES. It could also soften or extend the library rank-1 lock below 0.825 when the predicted MCES is about 0.

### 8. Spectrum-predicted class / functional-group consistency
- **Mechanism:**
  - Predict the NPClassifier pathway/superclass or functional-group presence from the spectrum.
  - Compute each candidate's NPClassifier labels (`earth-metabolome-initiative/npclassifier-rs`, MIT).
  - Score the agreement.
- **Evidence (weak):**
  - CANOPUS-style class priors are standard; CASMI 2022 class top-1 was 67-77%.
  - HassounLab/SpectraClassifiers (no license) and the Anal. Chem. 2026 functional-group predictor show gains but with no comparable numbers.
- **Cost:** CPU. A small classifier trained on public library spectra takes less than 1 GPU h, or runs on CPU.
- **Eligibility:** own training on public data is fine.
- **Plug-in:** a z-term or #1 feature. Useful mainly to break ties between isomers that sit in different classes.

### 9. Calibrated confidence gates (COSMIC-style score gaps, pseudo target-decoy)
- **Mechanism:** a Platt or isotonic model on (top-1 score gap, scorer agreement, library cosine, formula-group size) predicts P(rank-1 correct). This decides when to allow the neural rank-1 swap or the library lock, instead of a fixed 0.825 or an all-agree rule.
- **Evidence (weak-medium):**
  - COSMIC (Nat Biotech 2021, already in atlas) improves FDR control.
  - Pseudo target-decoy (bioRxiv 10.1101/2024.06.16.599235) is snippet only.
  - Our own gate knob tests (T80/T85, XG2) were flat on LB, so expect small gains.
- **Cost:** CPU, minutes.
- **Eligibility:** own code.
- **Plug-in:** replace the hard-coded swap/lock gates. Validate on hold OOF.

### 10. Test-set context reranking (network annotation propagation)
- **Mechanism:**
  - Build a similarity network among the ~400 test spectra (modified cosine plus neutral-loss).
  - Boost candidates structurally similar (Tanimoto/MCES) to the confident top-1s of neighbouring spectra.
  - Related methods: NAP, ChemWalker, ConCISE; Rutz/Nothias used this in CASMI 2022.
- **Evidence (weak, snippets):**
  - CASMI 2022 SIRIUS + network/taxonomy teams scored about the same as plain SIRIUS (25% vs 26%).
  - Gains depend on whether the test set contains related compounds. 400 NP spectra probably do contain series.
- **Cost:** CPU, under 30 min.
- **Eligibility:** own code.
- **Plug-in:** a feature in #1 (`max_tanimoto_to_neighbor_top1 * neighbor_conf`), or a small z-term inside formula groups.

## Honourable mentions
- **DreaMS fine-tuning:** `pluskal-lab/DreaMS_MIMB` notebooks, and `Jozefov/mol2DreaMS` (MIT) for a molecule-to-DreaMS-space cosine.
- **MSAlign** (2605.19752): frozen DreaMS + MolDeBERTa alignment, cheap to train, but no numbers in the abstract.
- **ranx** (MIT): sanity-check fusion; RRF is a feature only.
- **allRank** (Apache-2.0): a listwise neural alternative to #1.
- **FIDDLE/msfiddle** (Apache-2.0): a formula-consistency check.
- **CCS predictors** (IBM/GRACE, kruvelab conformal CCS): useful only if the competition exposes ion mobility or CCS.
- **Not usable:**
  - LSM-MS2 (+30% on hard isomers, but CC BY-NC-ND and no weights).
  - LLM agents (MSAgent etc.; need APIs).
  - CMSSP (no LICENSE file).
- **Enveda-180 on Zenodo** (record 20436851, CC-BY-4.0, 184k molecules, pos/neg, 3 CEs, RT and CCS; 349 MB, not downloaded): potential public training data for #3/#5/#8. It is the organiser's data, so check the competition rules on using it before relying on it.

## Suggested order
1. #1 and #2 (CPU only, uses the existing FP1 panel).
2. #5 and #10 (CPU).
3. #9.
4. Then ask the user for GPU approval for #3 (FLARE inference or retrain) and #6.

All LB submissions still require the joint review and explicit permission.
