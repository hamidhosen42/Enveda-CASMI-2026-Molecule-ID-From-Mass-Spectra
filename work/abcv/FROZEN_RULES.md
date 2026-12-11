# Rank-1 swap rules frozen before seeing the ABCV2 confirmation molecules (2026-12-11 20:36 local)
Development set: the 251 ABCV molecules (FP1 panel ∩ jnliang cv_excluded). Neural scores = Stage-1 CV checkpoints, lists = fpnet_fold0 top 25.
z = z-score of a scorer over the list's top 25 (the C2 cell's `_c2_z`); dz_k = z_k(challenger) - z_k(leader); challenger = same-formula
candidate with another key; weighted mean = 0.48 V10 + 0.22 V9 + 0.16 CP + 0.14 V11 (the e160 neg_lams shares, `_C2_LAMS_A`).
- N1: all four dz > 0 and weighted mean dz >= 1.0 (dev: fired 48, fix 23, break 0)
- N2: the pipeline's arm-a rule (all four raw scores above the leader) with agreed margin min_k dz >= 0.5 (dev: fired 43, fix 15, break 0)
- N3: at least three dz > 0 and weighted mean dz >= 1.5 (dev: fired 45, fix 20, break 0)
Confirmation set: ABCV2 molecules that are NOT among the 251. No threshold may be changed after looking at it.
ICE/GL-assisted rules (arm b fused / strict) are NOT judged offline: all 251 molecules have public-library spectra, so the MassSpecGym-trained
ICEBERG/GLACIER may have seen them (strict precision 0.97 is not trustworthy). They are judged by the XB1-XB4 leaderboard scores only.
