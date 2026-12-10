# XNICE: ICE/GL fusion and leader gate on REAL pipeline lists (written 2026-12-10, before any ICE/GL score exists for these lists)
Why: FP1 judged the fusion against a bare FPNet leader and liked lam x4, which lost 0.005 on LB. Here the leader is the real (0.495-era) pipeline.
Lists: xn_x2 `submission_pre_apex_extlib` (396, primary), npv_c2 same file (250 timsTOF NPs; leaky leader, harm check only).
Kaggle CPU; ICEBERG + GLACIER on same-formula members of the top 25; [M+H]+/[M+Na]+ positive only (as live).
H1 lam (KEEP1, ICE=GL): 0.50 vs 0.25 (= our x2 vs the public 0.531). SUPPORTED if XN net RR > 0 and C2 net >= 0; REFUTED if XN net < 0.
   Diagnostic: 1.0 vs 0.5.
H2 leader gate (XG2 d=0.2, XG3 d=0.3: both ICE and GL raw score beat the leader by d, same formula) vs KEEP1 at 0.50.
   PASS if XN net RR CI low > 0, gains >= 2 x losses, non-MULTIPLEX net >= 0, C2 net >= 0. Otherwise no gate in a final pick.
Use: choose the second final pick and say how safe x2 is. No new submission follows from this test by itself.

RESULT 2026-12-10 16:17 (experiment/runs/xnice/eval.txt, sanity.py): H1 **REFUTED** (XN net -1.40 [-2.36,-0.43], up 10 / down 34, all from MULTIPLEX; XN other n=66: 0.00; C2 NP n=202: -0.01 [-0.74,0.76]).
x4 vs x2: XN -4.46, C2 -0.61, both CIs < 0 (agrees with LB 0.527). H2 **FAIL**: a rival beats the leader by 0.2 in both scorers on only 5 of 506 lists and no truth moved.
Scorers are sane (truth beats same-formula rivals 73-84% pairwise). Not tested: the four neural scorers, XR4 lists.
