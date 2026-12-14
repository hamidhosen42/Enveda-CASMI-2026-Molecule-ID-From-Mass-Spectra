# XGOLD: multi-evidence rank-1 challenge (12-14 ~11:40 local) — REJECTED

Command: `.venv/bin/python -I work/xgold/analyze_xgold.py > experiment/runs/XGOLD/analyze_xgold.txt` (rules, margins and acceptance bar frozen in the
docstring before the first run; the XT3 base was added after the first run, rules unchanged).
Pool = lists whose rank 1 neither rule i nor the base changed. Challenger rank 2-5, same formula. Votes: F (FIORA), I (ICE mean), S (ISDB rule-i
condition), N (>= 3/4 neural); E (FIO2 polarity/energy consistency) as a filter only. Bar: up > down on fiora-unseen, clean and conf, and 95% lower
bound of dMRR > 0.

| Base + XG-A (>= 3 of FISN, r2-5, cap 30) | up / down / neutral | dMRR [95% CI] | fiora-unseen | clean | conf | bar |
|---|---|---|---|---|---|---|
| XF3 | 13 / 5 / 12 | +0.0138 [+0.0060, +0.0231] | 3 / 2 | 3 / 1 | 7 / 2 | PASS, but the gain is the ICE rule of XT3 again (F+I+N at rank 2-3) |
| XT3 | 7 / 10 / 13 | +0.0049 [-0.0018, +0.0124] | 2 / 4 | 2 / 4 | 4 / 6 | FAIL |
| XTU | 7 / 7 / 16 | +0.0069 [+0.0007, +0.0144] | 3 / 3 | 3 / 2 | 3 / 3 | FAIL |

- Ranks 4-5 lose more often than they win on every base: XG-C (r4-5 only) XF3 5 up / 14 down, XT3 7 / 10, XTU 7 / 10 (rank 4 alone on XF3: 1 / 10).
  Same pattern as rule i (ranks 4-5: 1 up / 5 down, 12-12). Ranks 2-5 challenge: REJECT.
- ISDB-including rules are tiny: XG-B (all four) XF3 12 swaps 5 / 2, XT3 7 swaps 2 / 1, XTU 5 swaps 0 / 1; XG-D (F+I+S) XT3 9 swaps 3 / 1, XTU 7 swaps 1 / 1.
  Clean subset: 0 up on every base. Rule i already used the ISDB evidence on these lists.
- Energy / polarity filter (XG-E) does not fix it: XT3 base 7 / 9, XTU base 8 / 7.
- Scaffold-disjoint subset (137 molecules whose truth scaffold no other MSnLib train structure has): XT3 base XG-A 1 / 2, XTU base 2 / 3.
- Diagnostic fragments: not evaluable offline (cohort spectra and per-peak predictions are not local); base pipeline already has the c10 fragment check
  and the FR reranker. Not built: cannot be validated before the deadline.
- Conclusion: no evidence source we hold adds robust rank-1 corrections beyond XT3 / XTU. No XGOLD notebook built, no smoke run.

ICE provenance check (dataset file list via API, 12-14 11:35): hjyact/casmi26-timstof-iceberg ships ice_tree/kag/ice_ft.py (fine-tune script), ms-pred
source with train scripts (MIT), base checkpoint ice_ckpt/msg_all/gen (MassSpecGym ICEBERG) and tims_ft2 / tims_ft3. Host allows ICEBERG / GLACIER /
MassSpecGym; the open forum question (761105) whether MassSpecGym collision-energy labels were imputed with a NIST'20-trained ICEBERG applies to every
team using MassSpecGym weights. ice_ft.py itself not read (download needs the user's yes).
