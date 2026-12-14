# TICV: timsTOF fine-tuned ICEBERG on cohort C (12-14 01:00)

Model: dataset hjyact/casmi26-timstof-iceberg (MIT; ICEBERG / ms-pred by Goldman et al., MIT): ICEBERG generator msg_all + intensity
models fine-tuned on train.parquet timsTOF spectra (tims_ft3, tims_ft2), with the author's own scorer/fusion (ice_rerank.py, run unchanged).
Kernel `hosen42/casmi26-ticv` (T4, 3,046 s): 516 molecules, 4,933 candidates (XIW3 top 10), 6,779 query spectra (all supported adducts,
<= 8 per adduct, timsTOF first); all 4,933 candidates got a score. Analysis `work/ticv/analyze_ticv.py` -> `analyze_ticv.txt`.
Leak split: 'tims' = 177 molecules with timsTOF spectra in train (possibly in the fine-tune); 'no-tims' = 339 molecules (unseen by it).

- Pairwise accuracy (leader vs same-formula challenger at rank 2-5, one true): ICE 0.848 (no-tims 0.862, tims 0.823, np 0.810);
  FIORA 0.78, >=3/4 neural vote 0.79 on the same kind of pairs. No sign of leak inflation (unseen >= seen).
- Author's fusion, free mode (rank 1 may change), top 10: w 0.5 +0.0225 [+0.011, +0.034] (65 up / 54 down; no-tims +0.0185);
  w 1.0 +0.018; safe mode (rank 1 kept) w 1.0 -0.0025. Top 5 w 0.5 +0.017. One checkpoint (ft3) weaker (+0.014 top 10).
- T2 (rank <= 3, same formula, >= 3/4 neural, FIORA AND ICE prefer the challenger): 25 changed, 21 up / 4 down, +0.0197.
- **T3 = XF3 | T2: 35 changed, 29 up / 6 down, +0.0271 [+0.017, +0.039]; no-tims 19 up / 2 down (+0.0275); confirmation 16 / 0.**
  XF3 alone on the same molecules +0.0191.
- Runtime: the author's fusion on 400 x 10 candidates would take ~40 min GPU (risky inside the 9 h limit); T3 needs ICE only for
  leader + challengers of ~140 prefiltered lists (~5 min).

Built XT3 = XF3 + T2 block (`work/ticv/tice_block.py`, `work/ticv/build_xt.py`; block stored lzma+b85, notebook 998,979 bytes;
+ dataset hjyact/casmi26-timstof-iceberg). Local unit tests: XT 4/4, FIORA, XIW3 pass. GPU parity smoke `hosen42/casmi26-xt3-smoke` running.

## 12-14 04:40: XT3 cell on Kaggle T4 (smoke v1, hosen42/casmi26-xt3-smoke v1; log experiment/runs/XT3S_v1/log.txt)
- unit 8/8; FIORA rule parity 30/30 with fio_expected.json.
- ICE rule: cell skips the 30 FIORA-fired lists first, then caps 30 by ICE margin -> eligible 63, written 30. Offline T2 capped 40 over ALL lists, so
  11 cell fires were cut by the offline cap (not a scoring difference: ICE margins agree, e.g. CTRLABGOLIVAIY 0.103 both); 2 offline fires are
  FIORA ties at ~0 (fc <= fl in the cell). ICE scores of the reduced answer file (ICE_TOPN 3) equal the TICV top-10 scores.
- Exact outcomes of the cell's 30 ICE fires (cohort truth): 13 up / 3 down / 14 neutral, +0.0126 [+0.0055, +0.0203]; no-tims 9/1; conf 9/1.
  The 11 fires outside the offline cap: 4 up / 1 down.
- XT3 = XF3 + this cell: 60 lists changed, 33 up / 6 down, dMRR +0.0317 [+0.0200, +0.0433] (XF3 alone +0.0191); no-tims +0.0324, conf +0.0365.
- Variants (offline, same scores, after XF3): T2 cap40 +0.0323 (15/6), T2 uncapped +0.0381 [+0.024, +0.053] (64 fires 25/11),
  T2|T1 cap40 +0.0333; T1 adds nothing material. XT3N = uncapped variant built (experiment/XT3N.ipynb).
- Added for deployment: free-RAM guard (TI_MIN_FREE_GB 6, cgroup-aware; low RAM -> ICE skipped, list kept) and GPU cache release before
  the ICE subprocess; papermill cell metadata dropped from the notebooks (XT3 984,258 B, XTL 990,827 B; XFL 999,322 B was pushed fine).
- Only hjyact/casmi26-timstof-iceberg among the 24 mounted datasets has run_ice.py (API file lists), so the glob cannot pick another ICEBERG.
- 05:09 smoke v2 (with the RAM guard; hosen42/casmi26-xt3-smoke v2, log experiment/runs/XT3S/log.txt): unit 9/9, FIORA 30/30, ICE 30/30 identical
  to v1 (work/ticv/xt3_cell_fires.json), free_gb 28.28 -> XT SMOKE OK.
- XT2W = XF2W + the same ICE block (experiment/XT2W.ipynb, local tests pass). Cohort offline: XF2W 40 fires 27/3; + ICE cap30 (56 eligible,
  30 fired 9 up / 3 down) -> +0.0320 [+0.020, +0.044], about the same as XT3.

## 12-14 07:30: XTU = XFU (FIORA union: XF3 rule + XF2W rule on the remaining lists, fio_block FIO_W2=(0.0,40)) + ICE cap 30
- Public LB news: XF3 = 0.535 (new team best), XL = 0.532 (flat).
- GPU smoke hosen42/casmi26-xtu-smoke v1 (experiment/runs/XTUS/log.txt): unit 9/9; FIORA union parity 47/47; ICE 30 fired (eligible 49),
  vs offline: the 2 known FIORA-tie lists missing, 2 low-margin lists in their cap slots, 1 list with another challenger; free_gb 28.26.
- Exact outcomes of the cell's fires: FIORA part 47 fires 30 up / 5 down (+0.0268); ICE part 30 fires 10 up / 4 down (+0.0081);
  XTU total 49 changed, 40 up / 9 down, dMRR +0.0349 [+0.0220, +0.0484] (XT3 cell +0.0317 [+0.0203, +0.0436]).

## 12-14 11:30: audit before the last 2 slots (user's 8-point checklist; no submission without a new yes)
Command: `.venv/bin/python -I work/ticv/analyze_ice_extra.py > experiment/runs/TICV/analyze_ice_extra.txt` (selective rules frozen in its docstring before their outcomes were computed).
- Cap order (cell vs offline re-implementation of `_ti_select` + eligibility + sort): same sort key (-ICE margin, mid), ICE and FIORA margins agree to <= 6.2e-7
  on the 30 shared XT3 fires. NOT exactly identical: the eligibility test `fc <= f0` meets exact FIORA ties (|margin| ~1e-16, same predicted spectrum) and
  float noise decides them. XT3: 2 offline ties (HGJXAVROWQLCTP d -0.167, OHDQLTAYHMLRBA d 0) not fired by the cell -> offline positions shift by 1-2.
  XTU: the cell fired 2 ties (ZPGCWJYLDJUWDI, FSKPDOZBWMKQBY, both neutral) -> cap boundary differs by one list (cell #30 = offline #31). One more tie
  (NJPPRUHMLBFESA, d -0.5) sits beyond the cap. Fix for any new variant: FIORA must beat the leader by > 1e-9.
- Swaps beyond cap 30 (what XT3N / XTUN add), exact outcomes:
  XT3 pool 34: 12 up / 7 down / 15 neutral, +0.0068 [-0.0010, +0.0149]; FIORA-unseen 3/5 (-0.0016); clean (FIORA-unseen and no-tims) 3/5 (-0.0017);
  overlap (FIORA-seen or tims) 9/2 (+0.0121); np 7/2; conf 5/4. Without ties: 33, 12/6, +0.0078, clean 3/4 (+0.0008).
  XTU pool 20: 8 up / 3 down / 9 neutral, +0.0058 [0.0000, +0.0123]; FIORA-unseen 3/2; clean 3/2; overlap 5/1; conf 4/2. Without ties: 19, 8/2, +0.0068.
  Capped cell fires for reference: XT3 30 = 13/3 (+0.0126), clean 4/0; XTU 30 = 10/4 (+0.0081), clean 4/2.
- Disagreement on rank 1 (cells' own fires): XF3-XFU 17 lists (3.3%: XF3 right 2, XFU right 10); XF3-XT3 30 (5.8%: 0 vs 13); XF3-XTU 47 (9.1%: 4 vs 20);
  XFU-XT3 30 (5 vs 10); XFU-XTU 30 (2 vs 10); XT3-XTU 20 (3.9%: 5 vs 8). All four agree on 469 of 516.
- Selective ICE on the beyond-cap pool (frozen): PRIMARY SEL1 = ISDB cos >= 0.30 and +0.10 over leader: XT3 2 swaps (1 up / 0 down), XTU 0 -> no material
  effect (rule i already used the ISDB evidence on these lists). Secondary: SEL2 (both ICE checkpoints + 4/4 neural) XT3 7: 2/1, XTU 2: 0/0;
  SEL3 (FIO2 every polarity agrees) XT3 25: 7/6 (clean 3/5), XTU 15: 5/3; SEL4 (>= 2 of 3) XT3 6: 1/1, XTU 1: 0/0. None passes the bar.
- Reading: XT3's extra swaps help only on training-overlap molecules (clean 3 up / 5 down) -> possible leak inflation; XTU's extra swaps are small
  (+0.006 cohort, about +0.001 public after the observed cohort-to-public shrinkage of ~1/6). XTUN / XT3N are not "likely to beat best".

## 12-14 13:53 local: XT3 public score
- XT3 (59834538) = **0.530 public** vs XF3 0.535 (same notebook except the ICE cap-30 rule). The ICE rule LOST on public (about -0.005, i.e. roughly
  -0.65 reciprocal-rank units over ~130 public molecules, from the ~10 ICE swaps that fall in public). Cohort had said +0.0126 (13 up / 3 down).
- Reading: the cohort gain of the ICE rule does not transfer (cohort may be inflated by train-timsTOF overlap with the fine-tune). Together with the
  UNRESOLVED fine-tune-code provenance, XT3 is dropped as a final pick. XTU = XFU + the same ICE rule -> expect XTU <= XFU; decide after both scores.
- No hidden-label inference: public/private split unknown; nothing derived beyond the aggregate score.

## 12-14 15:35 local: XTU and XFU public scores
- XFU (59840077) = **0.535** (= XF3, XF2W, XFL). XTU (59840032) = **0.522** = XFU + the same ICE cap-30 rule -> ICE costs about -0.013 on public
  (cohort had said +0.0081, 10 up / 4 down). Two independent public tests (XT3 -0.005, XTU -0.013) both negative: the timsTOF-ICEBERG rule is rejected.
- Final-pick recommendation: XF3 + XFU (both 0.535, both VERIFIED in the provenance audit; XFU adds the XF2W rule on lists XF3 leaves alone,
  cohort +0.0268 vs +0.0191). Alternatives at 0.535: XF2W, XFL. XT3 / XTU / XTUN / XT3N / XGOLD out. The user selects picks in the Kaggle UI.
