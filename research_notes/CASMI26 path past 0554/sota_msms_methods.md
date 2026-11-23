# SOTA ML methods (2023-2026) for MS/MS small-molecule candidate retrieval / re-ranking — plug-in options for an offline Kaggle pipeline

Scope note: research done 2026-11-23 with ~15 web tool calls. Items marked **[recall, unverified]** come from prior knowledge and were NOT re-verified with a fetched source in this session. They are kept out of "Cited Findings" and should be checked before relying on them.

## Q1. Reported retrieval accuracy per method (MassSpecGym and others), adduct/negative-mode handling, formula need, runtime

### Takeaway
Headline MassSpecGym retrieval numbers from 2025-26 (SpecBridge 84.7% R@1, GLMR 68.5%, MIST "vDiffMS" 46%) are largely **inflated by artefacts**: SMILES-canonicalization shortcuts, PubChem-order bias, formula leakage, and a MIST batching bug. The 2026 audit "MassSpecGym in the Wild" shows that after correction, honest spectrum-based retrieval on the formula track is roughly **10-36% hit@1**. ICEBERG (forward model) scored 36.2% hit@1, best among the non-leaky methods it lists. A spectrum-blind PubChem-order ranking reaches 50% hit@1. MassSpecGym itself covers positive mode only, essentially [M+H]+ and [M+Na]+, so **no public benchmark numbers exist for negative mode** for any of these methods.

### Cited Findings
**Benchmark context**
- MassSpecGym (NeurIPS 2024 D&B, arXiv 2410.23326) has three challenges: de novo, retrieval and simulation. Each has a "bonus" chemical-formula variant. Code is MIT-licensed and data is on HF `roman-bushuiev/MassSpecGym`. Leaderboard: massspecgym.onrender.com (returned 503 when fetched). A 2025-10-27 note says ICEBERG now has MassSpecGym-compatible weights in ms-pred — [MassSpecGym GitHub](https://github.com/pluskal-lab/MassSpecGym)
- Best retrieval baseline in the original MassSpecGym paper: MIST, hit@1 ≈ 14.6% — [search summary of MassSpecGym paper / ResearchGate](https://www.researchgate.net/publication/386046539_MassSpecGym_A_benchmark_for_the_discovery_and_identification_of_molecules)
- MassSpecGym covers [M+H]+ and [M+Na]+ only. [M+Na]+ is 15.52% of the training samples — [MS-BART arXiv 2510.20615](https://arxiv.org/html/2510.20615v1)

**The 2026 audit, "MassSpecGym in the Wild" (arXiv 2606.19624)** — [paper](https://arxiv.org/html/2606.19624v1)
- *Canonicalization shortcut:* ground-truth SMILES kept their repository formatting, while decoys were RDKit-canonicalized.
  - A ChemBERTa SMILES-only classifier scored 99.66% hit@1.
  - DreaMS+ChemBERTa: 82.41% inflated, 6.70% corrected (hit@5 19.82, hit@20 40.62, MCES@1 13.13).
  - ChemFormer two-stage: 63.89% inflated, 7.60% corrected.
- *Spectrum-blind baselines:*
  - PubChem default candidate order: hit@1 49.98 / hit@5 54.13 / hit@20 61.04.
  - Ranking by number of chiral atoms: 4.88%.
- *Retrieval results, formula-known track (hit@1 / @5 / @20, MCES@1):*

  | Method | hit@1 | hit@5 | hit@20 | MCES@1 | Note |
  |---|---|---|---|---|---|
  | Random | 3.06 | 11.35 | 27.74 | 13.87 | |
  | MIST (vMassSpecGym) | 9.57 | 22.11 | 41.12 | 12.75 | |
  | JESTR | 11.82 | 33.48 | 61.46 | 11.71 | |
  | MVP | 13.96 | 36.88 | 68.12 | 10.36 | |
  | FLARE | 22.66 | 50.00 | 75.15 | 9.00 | |
  | DiffMS | 32.29 | 54.36 | 75.47 | 6.67 | |
  | MIST+MolForge | 39.09 | 49.25 | 61.60 | 8.73 | |
  | **ICEBERG** | **36.18** | **60.70** | **78.83** | **6.61** | about half the test spectra lacked collision energy, which was imputed |
  | FRIGID | 45.27 | 58.30 | 69.46 | 6.28 | |
  | MIST (vDiffMS) | 46.42 | 54.74 | 66.27 | 7.72 | |
  | MIST (vFRIGID) | 53.76 | 65.32 | 74.71 | 5.16 | |

- *ICEBERG-synthetic augmentation of MIST* (spec2fp Tanimoto / retrieval R@1):
  - Original MIST, no augmentation: 0.262 / 9.57%.
  - Leakage-free augmentation: 0.581 / 53.76%.
  - ICEBERG trained on train+test: 0.640 / 67.75%.
  - So **augmenting MIST with forward-model synthetic spectra is a large real gain** even when leakage-free.
- *Formula leakage* (MIST hit@1 by formula source):
  - Random candidates: 0.43%; random with ground-truth formula: 12.98%.
  - MIST with MIST-CF top-1 formula: 26.64%.
  - MIST with ground-truth formula: 51.45%.
  - Knowing the formula roughly doubles hit@1.
- *MIST-CF* formula top-1 / top-5: 50.5% / 73.2% when trained on train only.
- *MIST batching bug:* attention padding was offset instead of masked. It inflates retrieval top-1 from 10.73% to 28.50%. Fixed in MassSpecGym v1.5.
- *Recommended metrics:* 14-character InChIKey first block, 2048-bit ECFP4, MCES threshold 15, 20k-resample bootstrap confidence intervals.

**2025-26 SOTA claims (likely affected by the shortcut)** — [SpecBridge arXiv 2601.17204](https://arxiv.org/html/2601.17204v2)
- MassSpecGym R@1 / R@5 / R@20 / MRR:
  - Random 2.47 / 10.58 / 21.25 / 5.41
  - Fingerprint FFN 4.98 / 15.51 / 33.17 / 11.19
  - MIST 10.94 / 23.82 / 44.63 / 18.26
  - JESTR 11.77 / 33.26 / 61.01 / 22.83
  - MVP 13.96 / 36.88 / 68.12 / 26.26
  - GLMR 68.48 / 78.09 / 84.22 / 72.47
  - SpecBridge 84.70 / 92.31 / 96.85 / 88.15
- SpecBridge is a fine-tuned DreaMS encoder aligned to a frozen ChemBERTa space. Training takes about 1 h 20 min on an A100. Code: github.com/HassounLab/SpecBridge; the software licence is not stated.
- GLMR (arXiv 2511.06259) claims +46% and +56% R@1 over JESTR on the mass and formula tasks — [GLMR](https://arxiv.org/pdf/2511.06259)
- CAUTION: the SpecBridge and GLMR numbers sit on the same SMILES-string modality that the audit showed collapses from about 82% to 7% after canonicalization. Treat them as unproven until re-reported on MassSpecGym v1.5.

**De novo (structure generation) on MassSpecGym** — not useful for re-ranking a given candidate list
- DiffMS top-1 / top-10 exact: 2.30% / 4.25%. MADGEN: 1.31% / 1.54%. MS-BART: 1.07% / 1.11% — [MS-BART](https://arxiv.org/html/2510.20615v1)
- DiffMS MCES@1 is reported as 13.96 in the GEMS table vs 18.45 in its own paper. FOAM (DiffMS + PubChem) top-1 / top-10: 1.50 / 10.28 — [GEMS arXiv 2610.23617](https://arxiv.org/pdf/2610.23617)
- Audit-corrected de novo top-1: MIST+MolForge 10.73%, FRIGID 18.29%, DiffMS 2.30% — [audit](https://arxiv.org/html/2606.19624v1)

**Adduct / negative-mode support**
- ICEBERG trained on NIST'20 "supports a wide range of adducts, both positive and negative ionization modes". That is the NIST version, which is not allowed here — [FOAM arXiv 2602.07709](https://arxiv.org/html/2602.07709v1)
- MIST README describes only H+. Its changelog says it can encode multiple adduct types and that retraining for other adducts is "straightforward". Negative mode is not mentioned — [MIST GitHub](https://github.com/samgoldman97/mist)
- The ms-pred README does not document adducts or negative mode — [ms-pred](https://github.com/coleygroup/ms-pred)

**Runtime**
- ICEBERG 2.1 is about 3x faster than 2.0, and the demo runs in under 2 minutes on a desktop GPU. Training needs 2 GPUs with at least 24 GB each, but CPU inference is possible (`cuda_devices: None`) — [ms-pred](https://github.com/coleygroup/ms-pred)

### Inferences
- For a Kaggle re-ranker over a given candidate list, **forward models (ICEBERG-class) and data-augmented MIST** are the honest leaders. Pure SMILES-text contrastive models (SpecBridge, GLMR, ChemBERTa-style) are high-risk.
- **Check your own candidate lists for an ordering prior:** the PubChem-order shortcut (50% hit@1 spectrum-blind) suggests that any candidate-order or popularity prior in the competition's lists may carry a lot of signal.
- Our metric is InChIKey first block, which matches the audit's recommended 14-character metric, so the audit's corrected numbers are the right reference.
- None of these models has published negative-mode or [M+HCOO]-/[M+Cl]-/[M+NH4]+ retrieval numbers. For those spectra, expect degraded performance or a need to retrain.

### Gaps
- Per-method numbers **not fetched** for ESP, MassFormer, FraGNNet, SCARF, MS2Mol, MSNovelist, Spec2Mol, CFM-ID 4, MetFrag, COSMIC or CSI:FingerID on MassSpecGym. The FraGNNet paper (arXiv 2404.02360) claims SOTA on spectrum prediction and retrieval, but its numbers, licence and weights were not found.
- [recall, unverified] ESP (Chen et al. 2024) and JESTR (Kalia et al. 2024/25) are from the Hassoun lab. Reported gains on NPLIB1/NIST20 were modest, a few points of top-1.
- The MassSpecGym leaderboard site returned 503. Live v1.5 leaderboard numbers are missing.

## Q2. Weight availability, licence, NIST-training status

### Takeaway
MIT-licensed, non-NIST weights exist for:
- **DreaMS** (GeMS/MassIVE, Zenodo + HF)
- **ICEBERG / GLACIER trained on MassSpecGym** (ms-pred, Dropbox)
- **MIST on CANOPUS/NPLIB1** (public GNPS-derived)
- **MassSpecGym baselines**

NIST-trained ICEBERG/GLACIER weights are released only on proof of a NIST licence, so they are both unavailable and forbidden here. SIRIUS/CSI:FingerID needs a web service, so it is unusable offline at scoring.

### Cited Findings
- **ms-pred** (ICEBERG 2.1, GLACIER, MARASON, SCARF, plus baselines NEIMS, MassFormer, 3DMolMS, GrAFF-MS, CFM-ID run-only, MetFrag) — [ms-pred GitHub](https://github.com/coleygroup/ms-pred)
  - Licence: **MIT**.
  - NIST'20/'23/'26 weights are given only by email with proof of a NIST licence.
  - **Open MassSpecGym-trained ICEBERG (`msg_all`, `msg_simulation`) and GLACIER checkpoints are on Dropbox.**
  - NPLIB1 is supported only on the legacy `iceberg_1.0` branch.
- **MIST** — [MIST GitHub](https://github.com/samgoldman97/mist); Zenodo records [8316682](https://zenodo.org/records/8316682), [14721712](https://zenodo.org/records/14721712)
  - Licence: **MIT**.
  - Weights come from `quickstart/00_download_models.sh`.
  - Example training uses public `canopus_train` (GNPS-derived). The "CSI2022" dataset, which includes NIST, is described as partially proprietary.
  - **The NIST status of each downloadable checkpoint must be checked:** only use NPLIB1/canopus-trained ones.
- **DreaMS** — [DreaMS GitHub](https://github.com/pluskal-lab/DreaMS); paper Nat Biotech doi:10.1038/s41587-025-02663-3
  - Licence: **MIT**.
  - Weights: Zenodo 10997887 and HF `roman-bushuiev/DreaMS`.
  - Pretrained self-supervised on GeMS, mined from MassIVE/GNPS. No NIST is mentioned.
  - Gives 1024-d embeddings; Python 3.11.
- **MassSpecGym** code: MIT — [GitHub](https://github.com/pluskal-lab/MassSpecGym)
- **harrylau/msms-models** (HF) — [HF](https://huggingface.co/harrylau/msms-models)
  - Checkpoints for MIST (incl. `mist_msg_aug` = MassSpecGym train + GLACIER synthetic), MolForge, FRIGID, ICEBERG, GLACIER, Chemformer, DreaMS+ChemBERTa.
  - Licence is "mixed": MolForge is **CC BY-NC-SA 4.0** (non-commercial), and every other component keeps its original licence.
  - Inflated checkpoints are explicitly "not valid benchmark models". NIST is not mentioned.
- **SIRIUS / CSI:FingerID** — [SIRIUS GitHub](https://github.com/boecker-lab/sirius); [account & licence docs](https://boecker-lab.github.io/docs.sirius.github.io/account-and-license)
  - Software is **AGPL**.
  - Web services (CSI:FingerID) are for academic/education use. Since SIRIUS 5 they need an account and licence; commercial use goes through Bright Giant.
  - Fingerprint prediction runs via the web service, so it cannot work in an offline Kaggle notebook.
- Agilent says it contributed more than 10,000 spectra to CSI:FingerID training (vendor claim) — [Agilent flyer](https://www.agilent.com/cs/library/flyers/public/fl_mass-hunter-explorer-sirius-5994-8701-en-agilent.pdf)

### Inferences
- **Competition-safe candidates:** DreaMS (MIT, GeMS) and ICEBERG/GLACIER MassSpecGym weights (MIT; MassSpecGym is built from public libraries). Also MIST retrained or used on MassSpecGym/NPLIB1, plus MassSpecGym baselines.
- MassSpecGym-derived weights are only as clean as MassSpecGym's sources. [recall, unverified] MassSpecGym was assembled from MoNA/MassBank/GNPS plus in-house MSnLib-type data, not NIST. Confirm in the paper (arXiv 2410.23326).
- MassFormer, ESP, original ICEBERG/SCARF (NIST20) and CSI:FingerID-based tools (MSNovelist, COSMIC) should be treated as **NIST-tainted or not offline-usable** unless retrained on public data.

### Gaps
- Licences and NIST status not verified for:
  - JESTR, ESP, MassFormer published weights, FraGNNet, MS2Mol (Enveda, believed not released), Spec2Mol, MSNovelist, MADGEN, DiffMS, MS-BART.
  - CFM-ID 4 [recall, unverified: GPL-family licence; ESI models trained on METLIN-derived data] and MetFrag (LGPL, rule-based, no training data issue) [recall, unverified].
- Whether MIST's specific Zenodo checkpoints include NIST-trained models was not determined.

## Q3. Forward models for ranking by predicted-vs-observed similarity; combining with inverse models

### Takeaway
On the audited MassSpecGym formula track, the forward simulator **ICEBERG reached 36.2% hit@1 / 78.8% hit@20**. That is far above the corrected inverse/contrastive models (MIST 9.6%, JESTR 11.8%, MVP 14.0%). The strongest documented forward+inverse synergy is **training MIST on ICEBERG/GLACIER synthetic spectra**: R@1 9.57% → 53.76% when leakage-free.

### Cited Findings
- ICEBERG retrieval: hit@1 / 5 / 20 = 36.18 / 60.70 / 78.83, MCES@1 6.61. MIST vMassSpecGym: 9.57 / 22.11 / 41.12 — [audit](https://arxiv.org/html/2606.19624v1)
- Leakage-free ICEBERG-augmented MIST: spec2fp Tanimoto 0.581, R@1 53.76%, vs 0.262 / 9.57% without augmentation. The leakage-free synthetic pool has 2,333,510 spectrum-molecule pairs — [audit](https://arxiv.org/html/2606.19624v1)
- ms-pred includes GLACIER, ICEBERG 2.1, MARASON (fragment-level) and SCARF (formula-level), with NEIMS/MassFormer/3DMolMS/GrAFF-MS/CFM-ID baselines and a retrieval replication script — [ms-pred](https://github.com/coleygroup/ms-pred)
- FraGNNet claims SOTA in spectrum prediction and compound retrieval among forward models (2024) — [arXiv 2404.02360](https://arxiv.org/html/2404.02360v2)
- FOAM uses ICEBERG as an oracle to optimise DiffMS generations against PubChem — [FOAM](https://arxiv.org/html/2602.07709v1)

### Inferences
- For a fixed list of 25-200 candidates, adding an ICEBERG (MassSpecGym weights) cosine score as a feature or ensemble member is the most evidence-backed upgrade.
- ICEBERG needs collision energy. Timsux/timsTOF stepped CE may need imputation; the audit imputed CE for about half of MassSpecGym.
- Cost on 2×T4: roughly a few thousand to 200k candidate simulations. [recall, unverified] ICEBERG takes on the order of 0.1-1 s per molecule on GPU, so precompute or cap candidates.
- **Rank-fusion of forward cosine plus inverse fingerprint scores** is a standard approach. I did not find a published clean ablation of the late-fusion gain in this session.

### Gaps
- No fetched source gives quantitative gains from late score-ensembling (forward cosine + inverse fingerprint). [recall, unverified] ESP (Hassoun lab) reported a few-point top-1 improvement from ensembling MassFormer- and GNN-style forward predictors.
- No comparison of ICEBERG vs FraGNNet vs MassFormer vs CFM-ID under the same corrected protocol was found.

## Q4. Natural-product-specific evidence

### Takeaway
Little 2024-26 NP-specific benchmark evidence was found in this session. NPLIB1 (CANOPUS, GNPS NPs) is the classic NP set used for MIST/ICEBERG, but ms-pred dropped main-branch NPLIB1 support. DreaMS's GNPS/MassIVE pretraining is the most NP-rich public pretraining.

### Cited Findings
- NPLIB1 (CANOPUS) is supported only on ICEBERG's legacy `iceberg_1.0` branch — [ms-pred](https://github.com/coleygroup/ms-pred)
- MIST's example training data is `canopus_train`, public and GNPS-derived — [MIST](https://github.com/samgoldman97/mist)
- DreaMS was pretrained on GeMS (MassIVE GNPS experimental spectra). DreaMS Atlas has 201M annotated spectra — [DreaMS](https://github.com/pluskal-lab/DreaMS)
- CASMI 2022 (Fiehn lab) scored adduct, formula and structure annotations, but the results page excerpt did not show ranks — [CASMI 2022 results](https://fiehnlab.ucdavis.edu/casmi/casmi-2022-results)
- SIRIUS-based workflows put the correct structure in the top 10 for 74.8% of features in identification contests, per an Anal Chem 2023 study — [PMC10440795](https://pmc.ncbi.nlm.nih.gov/articles/PMC10440795)

### Inferences
- NP spectra (glycosides, many water losses, Na/NH4 adducts) are under-represented in MassSpecGym, where [M+Na]+ is 15.5% and there is no negative mode. Fine-tuning on public NP data such as MSnLib, GNPS NP libraries or the competition's training data is likely to matter more than architecture choice.

### Gaps
- Not found: MSnLib-based retrieval benchmarks, COCONUT/LOTUS-based evaluations, or NP-specific fine-tuning ablations for 2024-26 models. These need a dedicated search.

## Q5. CCS / RT predictors for timsTOF filtering

### Takeaway
Modern CCS predictors reach about 1-2% median relative error in-domain, but about 4% out of domain. Peer-reviewed evidence for identification gains is modest: a 3% CCS window removed about 28% of candidates, and fewer than half of features were narrowed. CCS is best used as a soft feature, not a hard filter.

### Cited Findings
**Reported CCS errors (each model's own paper; splits differ, so not directly comparable)**

| Model | Median relative error | Other figures | Source |
|---|---|---|---|
| SigmaCCS | 1.18% test; 1.82% / 1.42% on external sets | R² 0.9945 | [Commun Chem 2023](https://www.nature.com/articles/s42004-023-00939-w) |
| AllCCS2 | 0.31 / 0.72 / 1.64% (train / validation / test) | | [search summary of the AllCCS2 / SigmaCCS literature](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10319785/) |
| GraphCCS | 0.94% test | R² 0.994; claims to beat AllCCS2, CCSbase, SigmaCCS, DeepCCS on external sets | [SigmaCCS2-family paper per search](https://www.sciencedirect.com/author/56125415400/zhimin-zhang) |

- CCSbase vs AllCCS: both about 1.9% median relative error, and about 4% in a generalization test — [Anal Chem 2024 "Predicting the Predicted"](https://pubs.acs.org/doi/10.1021/acs.analchem.4c00630)
- GNN CCS models trained on CCSBase do not generalize to other chemical spaces (median relative error ≈1.55-1.57% in-domain) — [J Cheminform 2024](https://jcheminf.biomedcentral.com/articles/10.1186/s13321-024-00899-w)
- SIRIUS + experimental and ML-predicted CCS (Anal Chem 2023) — [PubMed 36595469](https://pubmed.ncbi.nlm.nih.gov/36595469/)
  - Only 37% of features had both MS/MS and CCS data.
  - A ±3% CCS cutoff removed about 28% of candidates on average.
  - Fewer than half of features were narrowed.
- Bruker CCS-Predict Pro (MetaboScape) ranks candidates by predicted vs measured timsCCS. It is commercial and has no independent benchmark — [Bruker](https://bruker.com/en/landingpages/bdal/ccs-predict-pro.html)
- Large predicted CCS + RT databases have been used to reduce false-positive annotations — [PMC9962007](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9962007/)

### Inferences
- Use CCS only if the competition data exposes measured CCS or 1/K0. With about 2-4% error on NP chemistry, use a Gaussian-likelihood soft score per adduct, not a hard cut.
- Per-adduct models matter: SigmaCCS and AllCCS cover [M+H]+, [M+Na]+ and [M-H]-, [recall, unverified]. Coverage of [M+HCOO]- and [M+Cl]- is uncertain.

### Gaps
- No per-adduct error breakdown was retrieved.
- No 2024-26 timsTOF NP study quantifying rank improvement was found.
- Licences and training data of the CCS models were not checked. METLIN-CCS has its own licence terms, [recall, unverified].
- Retention-time predictors were not researched in this session.
