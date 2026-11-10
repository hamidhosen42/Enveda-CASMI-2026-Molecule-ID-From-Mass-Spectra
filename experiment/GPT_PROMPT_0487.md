# Prompt for GPT — audit and improve the public 0.487 CASMI26 notebook

Attach `experiment/EE0_base.ipynb` (the unmodified public 0.487 notebook, ~820 KB, 32 cells) together with this prompt.

---

You are an expert in computational mass spectrometry (MS/MS structure elucidation, spectral library search, fragmentation
models, candidate reranking) and in Kaggle code competitions. Read the attached notebook **in full** (every code cell,
not just the markdown), then do the two jobs below. Be concrete: name cells, variables, line contents and exact edits.

## Competition facts

- Kaggle "Enveda CASMI 2026 – Molecule ID From Mass Spectra". For each test spectrum, submit up to 25 ranked candidate
  SMILES. Metric: **MRR@25**. The public LB uses ~125 molecules, so one molecule moving from rank 2 to rank 1 is worth
  about +0.004. A gain smaller than 0.001 is invisible (3-decimal display).
- Code competition: the notebook runs offline (no internet), 9 h limit, T4 GPU. Only attached Kaggle datasets can be used.
  The commit run uses `COMMIT_MODE = 'fast'` (≈3 min, dummy output); the full pipeline runs only in Kaggle's hidden
  scoring rerun (~4.5 h). So **nothing can be scored locally from a commit run**. Each LB test costs one of 5 daily
  submissions and ~4.5 h.
- Goal: **≥ 0.488 public LB** (current best 0.487 — hundreds of teams are tied there; top is 0.540; a 0.495 team
  uses private models).

## Pipeline in the notebook (cell numbers counted from 0)

- Cell 5: configuration — `VARIANT='CUSTOM'` (w_top 0.25, w_mid 0.75, rescue 0), `RRF_OFFSET 3`, `POP_W/SPEC_W/NP_W 0.12`,
  `LIB_HIT_GATE 0.75`, `NP_PROMO_MARGIN 0.048`, v8 mass prior (`MASS_CENTER -1.5, MASS_FREE 3, MASS_FULL 8, MASS_W 0.15`),
  mass rank-1 rule (`MASS_LEAD_OFF 5.0 ppm, MASS_LIB_TAU 0.9`), ExtLib (`EXTLIB_TAU 0.825, EXTLIB_LIB_TAU 0.825, EXTLIB_K 4`).
- Cells 12–18: pinned sources, stage machinery, baseline candidate generation + scoring, neural scoring
  (0.5·z(sanpier v1) + 0.5·z(bgunshui scorer-v2) ensemble), variant merge.
- Cells 20–21: v8 timsTOF mass-accuracy prior table and the final layer (documentation/popularity prior, spectral-library
  bonus, NP prior, InChIKey-14 dedup, outsider fill).
- Cell 23: mass rank-1 rule + learned isomer reranker (RR8 is OFF).
- Cell 24: "APEX" external spectral library rank-1 promotion (takumuhata extlib + MassBank harmonized).
- Cell 25: dual-mode neutral-mass synchronisation and formula guard.
- Cell 2 lists what the original authors tried that failed.

## What has already been tested on the LB (do not re-propose these as-is)

| change (single knob vs a scored base) | result |
|---|---|
| this notebook, our copy, + v7 neural triple (bgunshui scorer-v7, 0.4/0.3/0.3) | 0.479 |
| `EXTLIB_TAU` 0.825 → 0.80 | 0.483 |
| neural ensemble 0.5/0.5 → 0.65/0.35 toward public sanpier v1 | 0.476 |
| `MASS_LEAD_OFF` 5.0 → 4.0 ppm | 0.483 |
| (on a 0.481 sibling pipeline) `SPEC_W` 0.05→0.10 / `LIB_HIT_GATE` 0.87→0.78 / `POP_W` 0.10→0.05 | 0.481 / 0.481 / 0.480 |
| swapping the public neural model for our better-trained retrains (offline NP-holdout MRR 0.37–0.47 vs 0.22) | 0.470 / 0.451 — **offline gain, LB loss** |
| original authors: `w_mid` 0.50/0.875/1.00, rescue 3, RRF_OFFSET 1, GL_LAM 1.5, 7 retrained FPNets, network propagation, FIORA blend | all flat or worse |

Caveat: our unmodified copy has not been scored yet; two unrelated edits both gave exactly 0.483, so our copy may itself
score ~0.483 instead of 0.487 (dataset version drift or a version difference). Check for anything that could make a
rerun differ from the original 0.487 run (unpinned dataset versions, non-determinism, time guards that skip stages,
`TIME_GUARD_HOURS 7.5`, `RR8_LIMIT_SECONDS`, silent `try/except` fallbacks).

Key lesson: **offline metrics have been anti-concordant with the LB** for neural changes. Any validation you propose must
address this (e.g. validate on spectra that resemble the test distribution — timsTOF, natural products — and only trust
changes to rank-1 decisions that are explainable by chemistry/physics, not by better offline Tanimoto).

## Job 1 — Validation / audit

1. Find bugs, dead code, silently failing stages, stages that are skipped in the hidden rerun, and leakage or
   ordering mistakes (e.g. a later overlay undoing an earlier one, dedup removing the true answer, guards that never fire).
   For each: cell, evidence (quote the code), impact on MRR, fix.
2. Design an offline validation harness I can run on Kaggle (internet off) using the competition's labelled training
   data: which subset to hold out, how to run the full pipeline on it in `COMMIT_MODE='smoke'` or a custom mode, and how
   to compute MRR@25 and per-stage deltas (how many rank-1 changes each overlay makes and how many are correct).
   Give the code.

## Job 2 — Changes most likely to reach ≥ 0.488

Propose a **ranked list of 5–8 concrete changes**, each a single, testable edit (one change per submission). For each:
- exact code edit (old → new, or a new cell with full code that slots in after cell N);
- the mechanism (why it should move more true answers to rank 1 than it moves wrong ones);
- expected size of effect and risk; how to check it offline first;
- runtime cost (must fit the 9 h limit with the existing stages).

Consider advanced methods that fit the offline/no-new-data constraint, for example: calibrated score fusion
(learning-to-rank / LightGBM lambdarank on stage features trained on the labelled set), formula-level
consistency (isotope pattern, adduct/neutral-mass agreement, element constraints), fragment-tree / forward-fragmentation
scoring for top-k reranking, isomer-level reranking within the same formula, library-match consensus between the two
libraries, confidence-gated rank-1 swaps (only act when margin is large), and candidate-pool expansion for molecules
whose candidates all score poorly. Only propose ideas that use datasets already attached to the notebook or that can be
trained offline and uploaded as a private Kaggle dataset — say which.

Finish with: (a) the single change you would submit first and why, and (b) a list of edits that should be combined
only after each one is individually positive.
