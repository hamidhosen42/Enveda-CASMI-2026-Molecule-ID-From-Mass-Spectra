# FIO2: FIORA per spectrum group, both polarities (12-14 00:46)

Kernel `hosen42/casmi26-fio2` (CPU, `work/fiora/build_fio2.py all 10`): 509 cohort molecules, 2,239 spectrum groups
(molecule x adduct x energy x instrument), 275 molecules with both [M+H]+ and [M-H]-. Analysis `work/fiora/analyze_fio2.py`
(rules written in its docstring before the scores existed), output `analyze_fio2.txt`. Exact reciprocal-rank outcomes.

| Rule | Fires | Up / down | dMRR [95% CI] | FIORA-unseen | Fires outside the submitted XF3 |
|---|---|---|---|---|---|
| P0 = XF3 rule on FIO2 means | 24 | 19 / 2 | +0.0183 [+0.0098, +0.0278] | 8: 7 / 1 | 1 |
| P1 = P0 + every present polarity agrees | 23 | 19 / 1 | +0.0187 [+0.0102, +0.0282] | 7: 7 / 0 | 1 |
| P2 = cross-polarity, >=3/4, margin 0.05 (GX5) | 22 | 10 / 3 | +0.0088 | 1: 1 / 0 | 8: 3 up / 1 down |
| E1 = 4/4 + challenger wins >= 2/3 of measured energies (GX2) | 39 | 20 / 6 | +0.0177 | 3: 3 / 0 | 16 |
| E2 = >=3/4 + challenger wins every group (>= 3 groups) | 28 | 15 / 2 | +0.0147 | 6: 4 / 0 | 13: 5 up / 1 down |
| U = P0 or P2 or E2 (cap 40) | 40 | 24 / 4 | +0.0229 [+0.0134, +0.0334] | 9: 8 / 1 | 13: 6 up / 1 down |

Reading: cross-polarity (GX5) and cross-energy (GX2) rules on their own are less precise than XF3; requiring polarity agreement on top
of XF3 removes one loss (P1). The union U adds 13 swaps outside XF3 (6 up, 1 down, 6 neutral): about +0.004 cohort MRR over XF3,
i.e. under half a public molecule. Candidate for a "wider FIORA" submission only if XF3 does well on the public LB.
