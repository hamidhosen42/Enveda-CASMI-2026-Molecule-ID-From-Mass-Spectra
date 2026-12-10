# RK1: pick rank 1 from the pipeline's own ranks 1-3 (written 2026-12-10, BEFORE any RK1 score was computed)
Lists: experiment/runs/xn_x2 `submission_pre_apex_extlib.csv` (396 structures not in train; leader acc 0.465, top-3 0.692).
Known prior: IJ1 (2026-11-21) isomer judge that IGNORED the pipeline rank lost +18/-103 here. RK1 differs: pipeline rank is
the base, other evidence can only overrule it through a learned, regularised margin.
Model: regularised conditional logit over ranks 1-3. Features: rank, ranks in earlier pipeline stages, FPNet fold-0,
fragment explanation, IJ1 judge scores, popularity, formula agreement. No feature may use the label.
Estimate: 5-fold CV x 20 repeats, folds grouped by Murcko scaffold; L2 and swap margin chosen on inner folds only.
PASS needs ALL: (1) mean OOF net RR > 0 with molecule-bootstrap 95% CI low > 0; (2) >= 15 swaps that change a right/wrong
leader; (3) gains >= 2 x losses; (4) net RR >= 0 on the non-MULTIPLEX subset (the 396 are ~79% MULTIPLEX synthesis-library
amides, unlike the natural-product test); (5) trained on all XN and applied unchanged to npv_c2 (250 NP lists): net RR >= 0.
Otherwise FAIL -> no notebook, GPU or submission. Single features alone are diagnostics and cannot rescue a FAIL.

RESULT 2026-12-10: **FAIL** (criterion 4). (1) OOF net RR +9.95 [4.3, 15.9], scaffold-level CI also > 0: pass. (2)(3) gains 27.6 / losses 8.2: pass.
(4) non-MULTIPLEX n=82 net -0.77: FAIL. (5) npv_c2 +17/-4, net +7.0: pass, but its truths are train structures and far more
documented than rivals (pop 12.8 vs 5.7). Post hoc ablation: without popularity net +0.95 [-0.1, 2.3], C2 0.0 -> the whole gain is PubChem popularity,
which the live pipeline already uses (POP_W 0.10; LB probe ED6 POP_W 0.05 vs 0.10 = 0.480 vs 0.481, flat). No notebook, GPU or submission. GPT review agreed: stop rank-1 judges if RK1 fails.
