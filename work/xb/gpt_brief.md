# Review request: XB1-XB4 (C2 arm b on top of XR5), Enveda CASMI 2026, 2026-12-11

Please review this plan and answer AGREE / CHANGE / REJECT per item, with reasons. Reply in English; keep it short.

## Context
- Our best: **XR5 = 0.532** public (sanpier 0.531 stack + fusion lams x2 + our own R4 analog ranker, minus bgunshui scorer-v2). S3C (jnliang-free hedge) = 0.521. Finals plan: XR5 + S3C.
- Public LB ~130 molecules: one rank 2->1 move = ~+0.004, one correct leader pushed to rank 2 = ~-0.004.
- Rank 345/7268 at 0.532; 328 teams above, 707 tied at 0.532. No public notebook scores above 0.532 (scan 12-11 19:00). Forum (12-11): no new host ruling, no new method. banany338 knob tests on the 0.531 code: C2 cap 20, lib guard 0.70, agree 3-of-4 all flat (0.531); cap 40 + 3-of-4 = 0.527.
- User asked: use today's 4 remaining submissions on new experiments, GPU allowed if each commit < 1 h.

## Where the lever is (from our cell-by-cell anatomy)
- STRAT reverts the whole fusion cell on **weak lists** (all-positive, library < 0.825, APEX left rank 1): ~270 of 400 lists. On weak lists rank 1 comes from the 0.50x stack only.
- The C2 neural rank-1 swap (sanpier, +0.004 on its base) has the last word, but **arm a** only touches ICE-blind lists (~27 of 400, mostly negative-only). So on ~270 weak lists and on ICE-covered non-weak lists, nothing re-checks rank 1 with the 4 jnliang scorers + ICEBERG + GLACIER.
- The C2 cell already contains **arm b** (ICE-covered lists, same 4-neural agreement rule, lists ranked by the e160 fused margin with ICE/GL weights, fused > 0, cap 15, lib guard 0.825). It runs in every submission for the audit only; it has never been written to a submission by us. Not in our "already tried" table (closest: XG2/XG3 gated release inside the KEEP1 fusion, which only survived on non-weak lists and had an almost empty domain; flat).
- Warning sign: in the commit run (12 visible, train-derived, library-matched molecules, lib guard open in commit) arm b was eligible on 5 of 11 ICE-covered lists. In the rerun the 0.825 guard removes library-matched lists, but it shows arm b fires often.

## The four variants (each = XR5 with only the C2 cell changed; arm a unchanged)
| ID | arm b rule | scope | cap |
|---|---|---|---|
| XB1 | as coded: V10, V9, CP, V11 all score the challenger above the leader, fused margin > 0 | all ICE-covered lists | 15 |
| XB2 | strict: XB1 + the list's ICE and/or GL raw score also above the leader | all ICE-covered lists | 15 |
| XB3 | strict | weak lists only | 15 |
| XB4 | strict | non-weak lists only | 15 |

Swap = the challenger takes rank 1, the old leader goes to rank 2 (same as arm a). Challenger must be a same-formula candidate in the final top 25 with a different InChIKey-14. Max total changes per notebook: 15 (a) + 15 (b) of 400.

## Code and tests
Patch (4 exact edits, builder asserts each matches once; all other cells byte-identical to XR5):
1. constants `C2_B_MODE`, `C2_B_SCOPE`, `C2_B_CAP = 15`;
2. strict filter in `_c2_neural` for arm b: `[(f(d[c]), f(d[lead])) for d in ICE/GL present]` all finite and c > lead;
3. arm b's fire list is kept whole (cut after the scope filter);
4. `sel = fires['a'] + scope_filter(fires['b'])[:15]`; scope uses `_weak_group(work)`; if that helper is unavailable, arm b writes nothing.
Fail-closed paths unchanged: an arm-b exception in the rerun is caught per arm -> arm a only (= XR5 behaviour).

Local CPU unit test on a synthetic e160 state (7 lists: ICE-blind, weak/non-weak, ICE-only/GL-only, lib-guarded, split neural): XR5 cell fires {m1}; XB1 {m1,m2,m3,m4,m7}; XB2 {m1,m2,m4,m7}; XB3 {m1,m2}; XB4 {m1,m4,m7}; commit mode leaves submission.csv unchanged (dry-run file only); missing weak helper -> XB3/XB4 = arm a only; injected arm-b error -> arm a only. 12/12 PASS locally; Kaggle CPU smoke (Python 3.13 + the pipeline's rdkit 2026.3.3 wheel) running.

Runs: fast commit (~4 min GPU each, < 1 h), the full pipeline runs only in Kaggle's scoring rerun (as for XR5).

## Questions
1. Is arm b worth 4 slots today, or should some slots go elsewhere? If elsewhere, name one concrete alternative that is not in our tried list.
2. Is the 2x2 design (fused vs strict; weak vs non-weak) the right use, or would you change caps (e.g. strict cap 8 vs 30)?
3. Any bug or rule risk you see in the patch description?
4. Decision bands for each result vs XR5 0.532 (finals stay XR5 + S3C unless a variant clearly wins)?
