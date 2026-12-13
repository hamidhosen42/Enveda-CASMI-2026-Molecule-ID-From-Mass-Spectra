# CASMI26 12-08 research summary (base = X531, public LB 0.532)

## Resources reviewed
- Kaggle: 214 discussion topics / 537 comments, 1,616 public kernels (56 sources read) -> kaggle_findings.md, kernels_1208.csv
- Literature/GitHub/HF: atlas 1,014 + 234 new = ~1,250 entries -> literature_findings.md, new_resources.json
- Pipeline anatomy of X531 -> pipeline_anatomy.md

## Why the base stops improving
1. STRAT (cell 38) reverts every late reranker (fusion, AN2, overlay) on the weak group (all-positive, lib<0.825, APEX left rank 1) ~69% of lists.
2. On the other ~31%, the 6P fusion has KEEP1: it never moves rank 1, only re-sorts same-formula isomers inside ranks 2-25.
3. Lam scaling math: 2-isomer group z = +-0.707, swap only when (agree - disagree weight) > 1. x1 never swaps, x2 swaps at >75% agreement (+0.001), x4 at >62.5% (-0.005).
4. Cap/gate/lib_tau each act on a handful of hidden lists; public LB ~125-133 mols, one rank-1 flip ~0.0075, so they read flat.
5. Commit run only processes 12 visible (decoy) molecules; hidden-test volume of changes is invisible to us.
6. Public notebooks top out at 0.531 (25 forks, all C2 knob variants flat). LB leaders at 0.578 use non-public evidence.

## MergedLib (rishabh v11) tested: REJECTED (CPU smoke hosen42/casmi26-mlx1-smoke v2)
- Held-out np-examples: 250/250 still "covered" by another library in train -> validation is not a real hold-out for hidden
  test (whose truths are mostly NOT in train). Precision 0.84 is not transferable.
- Merged-CE matching is WORSE than single-spectrum: MRR 0.8665 vs 0.8879, top1 0.796 vs 0.828.
- Calibrated thresholds collapse to 0.30 (promote any library hit >= 0.3 onto weak lists) -> expected harmful.
- Decision: do not spend GPU on experiment/XML1_s531.ipynb.

## Final selection (eligibility)
- Host 12-07: must supply training code + allowed data for every intermediate artifact. analog_ranker3 (in our 0.532 base)
  is unresolved -> keep one final pick eligibility-safe (own R4 ranker variant) or get clarity.

## XR4 (eligibility-safe X531): built + CPU smoke PASSED (hosen42/casmi26-xr4-smoke v1, 764 s)
- experiment/XR4_s531.ipynb = X531 with analog_ranker3.txt replaced by our own R4 (work/analog_r4/train_r4.py) + calibration
  (work/xr4/build_xr4.py; cells 0/31/32 only). Data sources: experiment/sources_S531.json (same as X531).
- Smoke on 400 visible mols: 308 with analog candidates, no NaN, R4 features all present in sanpier's analog_core;
  top-analog agreement with ar3 51%; AN2 floor pass 15.4% (r4) vs 16.8% (ar3) -> same insert volume.
- Expected LB: ~0.53 (S3 on C1 was -0.001). Not submitted. GPU run by teammates; submission needs explicit user permission.
- Caveat: other public-lineage assets (fpnet_full1/v3, VT tiers, bgunshui, jnliang) remain eligibility-open.
