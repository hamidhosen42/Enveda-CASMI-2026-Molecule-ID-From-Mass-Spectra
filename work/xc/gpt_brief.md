# Review request: leak-free validation of a neural-only rank-1 swap rule (XC), and the 12-12 submission plan

You reviewed our gold plan earlier today and ranked "R-A: validated arm b" first. This is the result of R-A. Please check the
reasoning, tell us where it could be wrong, and say which variants deserve tomorrow's 5 submission slots. Be critical: we would
rather hear "this will not transfer" now than after spending the slots.

## Situation (unchanged)
- Kaggle "Enveda CASMI 2026": 400 test molecules, metric MRR@25 on tautomer-canonical InChIKey-14. Public LB = about 130 molecules.
  One rank 2 -> 1 fix on a public molecule = +0.0038; one break = -0.0038.
- Our best: XR5 = 0.532 (rank 345; 707 teams tied). Gold line 0.549. Deadline 2026-12-14 23:59 UTC. 5 submissions per day.
- In XR5 the rank-1 molecule of a list is decided before the neural fusion (the fusion is leader-locked, "KEEP1"); the only rule
  that lets the four neural scorers (jnliang V10, V9, CrossPhys, V11) change rank 1 is "arm a": ICE-blind lists only, all four
  scorers must score a same-formula challenger above the leader, top 15 lists by agreed margin. Arm a is worth about +0.004 on the LB.
- Pending tonight (scores about 03:00 local): XB1-XB4 = XR5 + the same idea on ICE-covered lists ("arm b"), cap 15, ranked by a
  fused margin that includes ICEBERG/GLACIER. XB1 fused, XB2 strict (ICE/GL must agree too), XB3 strict weak lists, XB4 strict non-weak.

## What we built (R-A)
- jnliang published the training code and, for every scorer, a Stage-1 CV checkpoint plus the list of 7,718 train molecules that
  those checkpoints never saw (TimNP-CV-500, val1000, and every train molecule sharing a Murcko scaffold with them, "quarantined").
  The scorers are trained on the competition train.parquet only (no external spectra).
- Cohort = molecules that are in that unseen list AND in the held-out fold of our fingerprint model (FPNet fold 0). 516 molecules.
- Candidate list per molecule = FPNet top 25 from a 10 ppm candidate window (no truth insertion). Neural scores = the pipeline's own
  scoring code (the e160 fusion cell, unchanged) run with the Stage-1 CV checkpoints. No ICEBERG/GLACIER in this evaluation.
- Why no ICE/GL: every cohort molecule has public-library spectra, so the MassSpecGym-trained ICEBERG/GLACIER may have seen them.
  On the first 251 molecules the ICE/GL-assisted strict rule looked superb (precision 0.97) but we treat that as leak-inflated and
  do not use it. ICE/GL-assisted rules are judged only by the XB leaderboard scores.
- Protocol: thresholds were chosen on the first 251 molecules (development), written to a file, and then the other 265 molecules
  (confirmation, never looked at) were scored once. z = z-score of a scorer over the list's top 25; dz_k = z_k(challenger) -
  z_k(leader); challenger = same-formula candidate with a different metric key; weights 0.48 V10, 0.22 V9, 0.16 CP, 0.14 V11.
  - N1: best challenger by weighted mean dz; all four dz > 0 and weighted mean >= 1.0
  - N2: the arm-a rule (all four above the leader), agreed margin min_k dz >= 0.5
  - N3: best challenger by weighted mean dz; at least three dz > 0 and weighted mean >= 1.5

## Results (swap = challenger to rank 1, leader to rank 2)
| set | n | base top-1 | rule | fired | fix | break | dMRR [95 % bootstrap CI] |
|---|---|---|---|---|---|---|---|
| development | 251 | 0.390 | N1 | 47 | 23 | 0 | +0.057 [+0.034, +0.084] |
| development | 251 | 0.390 | N2 | 42 | 15 | 0 | +0.034 [+0.014, +0.056] |
| development | 251 | 0.390 | N3 | 44 | 20 | 0 | +0.049 [+0.027, +0.073] |
| confirmation | 265 | 0.547 | N1 | 39 | 21 | 1 | +0.051 [+0.028, +0.075] |
| confirmation | 265 | 0.547 | N2 | 31 | 14 | 1 | +0.030 [+0.013, +0.049] |
| confirmation | 265 | 0.547 | N3 | 40 | 21 | 0 | +0.051 [+0.028, +0.075] |
| confirmation, quarantined only (cleanest) | 193 | 0.534 | N1 | 27 | 12 | 1 | +0.037 [+0.015, +0.061] |
| confirmation, quarantined only | 193 | 0.534 | N3 | 29 | 13 | 0 | +0.041 [+0.019, +0.068] |

All 516 together, N1: the rule fires on 78 of 253 lists whose truth is at ranks 2-25 (31 %; 44 of them are fixes, the other 34
move a wrong candidate up and cost a little), on 1 of 243 lists whose leader is correct (0.4 %), and on 7 of 20 lists without the
truth (metric-neutral). By the challenger's base rank: rank 2: 22 fired, 18 fix; ranks 3-5: 21 fired, 14 fix; ranks 6-25: 43 fired,
12 fix, 1 break. By FPNet confidence (gap between rank 1 and 2): confident third (leader right 86 %): 8 fired, 4 fix, 0 break.
The arm-a rule with no threshold (what the pipeline ranks by) is much worse: 103 fired, 29 fix, 13 break on the 251.
A learned gate (5-fold logistic on the margins) was worse than the fixed rules (more breaks), so we dropped it.

Re-weighting to a pipeline-like mix (leader right 45 %, truth at ranks 2-25 15-20 %, truth absent 35-40 %) gives dMRR about +0.012
to +0.022 for N1/N3 if the per-class behaviour transferred unchanged. We do not believe it transfers unchanged (see below).

## Why it may not transfer (our own doubts)
1. The offline leader is FPNet alone. The real leader comes from a much stronger stack (library, analog ranker, virtual-NP, APEX), so
   the lists the pipeline still gets wrong are a harder, selected subset; the neural scorers may be wrong on exactly those.
2. LB history: removing the leader lock (letting the weighted fusion pick rank 1 at any margin) lost on the LB although it gained
   offline on a similar panel. The new rules differ (unanimity or 3-of-4, a z-margin threshold, same formula only) but the warning stands.
3. Arm a with cap 40 instead of 15 scored 0.527 vs 0.531 for another team (ranked by agreed margin, no threshold; margins unknown).
4. Cohort molecules are library compounds measured on other instruments; the test set is Enveda's own natural products.
5. In the pipeline the neural fusion has already reordered ranks 2-25, so a challenger is usually at rank 2: a fix is worth +0.5, a
   break -0.5; offline many fixes came from deeper ranks.
6. Stage-1 checkpoints were early-stopped on val1000/TimNP; the quarantined subset (no role in training at all) still confirms.

## Implementation (ready, not run on GPU yet)
XC = XR5 with only the C2 cell changed: arm a exactly as now (ICE-blind lists, cap 15), plus the frozen rule on other lists.
Options: rule N1/N2/N3, scope "covered" (ICE-covered lists only) or "all" (also ICE-blind lists arm a left), optional cap.
Library guard as in arm a (library_max >= 0.825 never touched). Any error in the new rule -> arm a alone (= XR5).
Checked: the cell's rule fires on exactly the lists and challengers of the offline evaluation (48/43/45 identical on the 251);
14 unit tests locally and on Kaggle CPU (rerun, commit dry run, missing helper, injected error); only cells 0 and 40 differ from XR5.
The pipeline uses the final full-data checkpoints; thresholds are on z-margins so they carry over only approximately.

## Questions
1. Is the validation sound? Any leak or selection effect we missed (apart from the six doubts above)?
2. Tomorrow we have 5 slots and the four XB scores will be known first. Proposed slots: (a) N3 covered, no cap; (b) N1 covered, no cap;
   (c) N3 all lists; (d) N1 covered with threshold 1.5 (stricter); (e) reserved for the best XB arm combined with N3, or unused.
   Is this the right use? Would you drop or change any, e.g. add a cap, restrict to weak or non-weak lists, or require the challenger
   at rank 2-5 only (offline precision there is 32 of 43 vs 12 of 43 at ranks 6-25, breaks 0 vs 1)?
3. How should the XB outcomes change the plan? (e.g. all XB <= 0.531; XB2 strict >= 0.536; weak-only better than non-weak)
4. With N1/N3 validated offline, is the hard-negative rank-1 scorer (your R-C-Lite, 10-18 GPU-h) still the next best use of the
   45 GPU-h that reset at 06:00 local, or is something cheaper now better (e.g. a second seed of V10 to sharpen the same rule)?
5. Final-pick logic: if an XC variant scores well on the public LB (130 molecules), what public score together with this offline
   evidence would justify replacing XR5 as a final pick (the other pick stays S3C = 0.521, the eligibility hedge)?
Please separate facts we gave you from your own assumptions and guesses.
