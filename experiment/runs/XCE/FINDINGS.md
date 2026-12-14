# XCE / XRATIO / XFRAG (12-14 16:10 local): energy-, ratio- and fragment-level FIORA evidence

Data: kernel `hosen42/casmi26-fio3` (CPU, `work/fiora/build_fio3.py all 4`): 516 cohort-C molecules, 13,262 raw FIORA OS v1.0.0
predictions (top-4 candidates x every measured energy x adduct), 0 errors, 762 s. Analysis `work/xce/analyze_xce.py` (rules, gates and
bar frozen in its docstring before FIO3 existed), output `analyze_xce.txt`. Exact reciprocal-rank outcomes.
Coverage: 331 of 516 cohort molecules (test: 310 of 400) have >= 2 measured energies in one adduct/instrument block.

Pairwise accuracy, truth vs same-formula wrong candidate in the top 4 (1,007 pairs, 368 molecules; ties dropped):

| Score | all | clean | fiora-unseen | tims | scaf-disjoint | pairs where whole-spectrum FIORA (MATCH) is wrong |
|---|---|---|---|---|---|---|
| MATCH (FIORA matched-energy entropy, precursor removed) | 0.744 (714) | 0.703 | 0.672 | 0.687 | 0.745 | 0.000 by definition (183) |
| ES energy specificity (diag - off-diag) | 0.629 (623) | 0.687 | 0.663 | 0.594 | 0.640 | 0.418 (153) |
| TRJ fragment trajectory correlation | 0.474 (456) | 0.426 | 0.400 | 0.447 | 0.488 | 0.458 |
| RAT shared-fragment log-ratio votes | 0.385 (322) | 0.318 | 0.254 | 0.374 | 0.338 | 0.257 |
| DF unique-fragment support | 0.820 (401) | 0.792 | 0.780 | 0.781 | 0.835 | 0.088 (57) |

- FIORA is energy-sensitive: ES(truth) mean +0.0111 [+0.0092, +0.0130], 83 % > 0 (gate G1 PASS).
- But neither ES nor DF adds information beyond whole-spectrum FIORA: on the pairs where MATCH prefers the wrong candidate they are right
  only 42 % / 9 % of the time. TRJ has no signal; RAT is below chance (post-hoc reversal would be data dredging; not pursued).

Frozen rules (pool = lists rank 1 unchanged by rule i and base; rank 2-3 same formula; >= 3/4 neural; cap 20):

| Base | Rule | Swaps | Up / down | dMRR [95% CI] | fiora-unseen | clean | Verdict |
|---|---|---|---|---|---|---|---|
| XF3 | XCE-A (PRIMARY) | 7 | 1 / 1 | +0.0006 [-0.0010, +0.0029] | 0/0 | 0/0 | REJECT |
| XF3 | XRAT-A (PRIMARY) | 13 | 6 / 4 | +0.0036 [-0.0019, +0.0097] | 0/2 | 0/1 | REJECT (gate) |
| XF3 | XFRAG-A (PRIMARY) | 1 | 1 / 0 | +0.0010 | - | - | REJECT |
| XF3 | XCOMB (secondary) | 20 | 11 / 3 | +0.0097 [+0.0032, +0.0171] | 0/0 (1 neutral) | 0/0 | REJECT: 19 of 20 swaps on FIORA-seen molecules |
| XFU | XCE-A | 5 | 0 / 1 | -0.0003 | 0/0 | 0/0 | REJECT |
| XFU | XRAT-A | 10 | 4 / 3 | +0.0019 | 0/1 | 0/1 | REJECT |
| XFU | XFRAG-A | 0 | - | - | - | - | REJECT |
| XFU | XCOMB | 16 | 7 / 3 | +0.0058 [+0.0003, +0.0120] | 0/0 | 0/0 | REJECT |

XRES (residual pairwise ranker): REJECT before running: base-pipeline features exist only for the 516 cohort molecules; out-of-fold
base predictions for more train molecules would need the in-sample neural scorers (leak).
Conclusion: no architecture gives credible incremental evidence -> no notebook built, no GPU smoke; preserve XF3 + XFU.

## Audit of the DF numbers (12-14, user's 10-point audit; `work/xce/audit_xfrag.py` -> `audit_xfrag.txt`)
- The apparent inconsistency (MATCH 0.744, DF 0.820, DF given MATCH wrong 0.088) comes from three different denominators, which the
  first table did not show: MATCH 531/714, DF 329/401, DF given MATCH wrong 5/57. Missing / tie counts over the 1,007 pairs:
  MATCH 256 / 37, DF 554 / 52 (DF needs non-empty unique-fragment sets for both candidates in some group).
- Identical paired set (both scored, neither tied, n = 401): MATCH right / DF right 324, MATCH right / DF wrong 20, MATCH wrong / DF right 5,
  MATCH wrong / DF wrong 52 -> MATCH 0.858, DF 0.820, agreement 0.938; user's bound 0.858 + 0.142 x 0.088 = 0.870 >= 0.820 (consistent).
  DF is scored on easier pairs: MATCH is right on 344/401 of them vs 187/313 elsewhere. Per-molecule weighting changes little (DF 0.807).
- Subsets, discordant MATCH-only / DF-only right: clean 6/1, fiora-unseen 8/1, scaf-disjoint 3/2, np 8/3, tims 5/3 -> DF never beats MATCH.
- Incremental test (453 pairs, grouped 5-fold by molecule, symmetric logistic): MATCH only 0.812 accuracy, log-loss 0.4448; MATCH + DF
  0.801, 0.4373 (same at ridge 1 and 10); corr(dMATCH, dDF) = 0.805. No incremental discrimination.
- Funnel XF3 (frozen XFRAG-A): pool 456 lists -> 386 with a rank 2-3 same-formula challenger (733 pairs) -> DF present 291 ->
  dDF > 0 65 (challenger right 18, leader right 16, neither 31) -> dDF > tDF 0.820: 6 -> >= 3/4 neural: 2 pairs in 1 list.
  The 82 % comes from DF agreeing with correct leaders, not from finding wrong ones.
- Information only (post-hoc, not a rule): dDF > 0 with >= 3/4 neural and no threshold = 33 pairs (15 challenger right, 0 leader right,
  18 neither), but 29 of 33 are FIORA-seen and MATCH already prefers the challenger in 30 of 33 -> the same region as the rejected XCOMB.
- Verdict: inconsistency explained; no independent gain; XFRAG stays REJECTED. XRATIO not inverted.
