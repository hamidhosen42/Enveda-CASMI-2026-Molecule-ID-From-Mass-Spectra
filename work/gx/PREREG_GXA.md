# GX-A replay on real pipeline lists (written 2026-12-10, before the analog scores for XN exist)
Lists: experiment/runs/xn_x2 `submission_pre_apex_extlib.csv` (0.495-era real pipeline; 396 structures not in train).
Primary: raw R4 score >= 2.0, direct < 0.80, analog top-1 in the top 25 but not rank 1 -> rank 1.
PASS: analog right > leader right AND net RR > 0 AND >= 15 swaps. FAIL: net RR <= 0 or analog right <= leader right.
Fewer than 15 swaps: INSUFFICIENT (not validation). Thresholds 1.0 / 1.5 are secondary and cannot rescue a FAIL.
GX-B (novel): not in the top 25, score >= 2.0 -> rank 1, with the truth kept (cost) and removed from the list (gain).

RESULT 2026-12-10 01:10: FAIL. 15 swaps, analog right 0, leader right 8, net RR -4.22 [-7.1, -1.7]. GX-A rejected; do not run GX1/GX2.ipynb.
