# XI2 / XI3 / XIW2 / XIW3 review brief (for Codex)

Read-only review. Do not push, submit or run Kaggle jobs. Verdict requested for each of XI2, XI3, XIW2 and XIW3: AGREE / AGREE WITH
CONDITIONS / DISAGREE on submitting it as one exploratory slot, with reasons; and which one you would keep as final pick 2 next to
XR5 (Kaggle scores the better of the two picks on private). Background on rule i: `work/isdb/codex_brief_xi1.md`.

## What changed since XI1
XI2 and XI3 are XI1 with one extra condition: the challenger must already be at rank ≤ 2 (XI2) or ≤ 3 (XI3) of the final list
(`C2_I_MAXRANK`). Everything else is XI1's rule i: cosine ≥ 0.30 to the candidate's CFM-ID 4 spectrum (ISDB-LOTUS), the leader has no
spectrum or one lower by ≥ 0.10, same formula and other metric key, all four neural scorers above the leader, no library-guarded
list, never a list arm a changed, at most 30 lists, any error → XR5's output.

Files: `experiment/XI2.ipynb`, `experiment/XI3.ipynb` (only cells 0 and 40 differ from `experiment/XR5.ipynb`),
`work/isdb/cell40_XI2.py`, `work/isdb/cell40_XI3.py`, builder `work/isdb/build_xi.py` (`maxrank:K`).

## Evidence (cohort C, 516 train molecules unseen by the neural checkpoints and FPNet fold 0)
Reproduce: `.venv/bin/python work/isdb/eval_xi_variants.py` (lists = 4-neural KEEP1-fused FPNet top 25; cosines from Kaggle kernel
`hosen42/casmi26-isdb2`).

| Rule | Fires | dMRR all [95% CI] | Up / down | NP dev | Confirmation (265) | Truth's spectrum masked |
|---|---|---|---|---|---|---|
| XI1 (any rank) | 40 | +0.0201 [+0.0108, +0.0305] | 22 / 12 | +0.0325 (15/8) | +0.0146 (7/3) | −0.0039 (0/15) |
| XI3 (rank ≤ 3) | 26 | +0.0210 [+0.0123, +0.0307] | 21 / 2 | +0.0340 (14/1) | +0.0151 (7/1) | −0.0010 (0/3) |
| XI2 (rank ≤ 2) | 18 | +0.0165 [+0.0097, +0.0242] | 17 / 0 | +0.0348 (14/0) | +0.0057 (3/0) | 0.0000 (0/0) |

Split by whether the truth has an in-silico spectrum: XI3 +0.0481 on the 225 covered, 0.0000 on the 291 not covered; XI2 +0.0378 / 0.0000.

**Selection caveat:** the rank limits were chosen after looking at XI1's fires by challenger rank on these same 516 molecules
(rank 2: 17 up / 0 down; rank 3: 4/2; ranks 4-5: 1/5; ranks 6-25: 0/5). The cosine / margin / 4-of-4 thresholds were fixed before.
So the XI2/XI3 rows are optimistic; XI1's row is the pre-registered one.

## Kaggle checks
- CPU smoke with the real ISDB library and the cohort lists in the fused order (`work/isdb/build_xi_smoke.py`):
  XI2 (`hosen42/casmi26-xi-smoke` v4, log `experiment/runs/XIS4/log.txt`): 18 expected fires, 18 cell fires, missing [], extra [],
  other challenger [], max cosine difference 0.0; XI3 (`hosen42/casmi26-xi-smoke3` v1, `experiment/runs/XIS3s/log.txt`): 26 / 26, same.
  Both: 6/6 synthetic unit cases (rerun, commit dry run, injected error, library missing → arm a only). The smoke cells differ from the
  shipped cells only in `C2_I_CAP` (none vs 30).
- GPU fast commits: `hosen42/casmi26-xi2` v1 complete, pulled source identical to `experiment/XI2.ipynb`; `hosen42/casmi26-xi3` (see log).

## XIW2 / XIW3: the same rules with a larger in-silico library
XIW2 / XIW3 = XI2 / XI3 with the LOTUS parquet replaced by ISDB v5 LOTUS + Wikidata (Zenodo 14887271, CC BY 4.0; Kaggle packaging
`n10705013/casmi26-isdb-predicted-spectra`, CC0): 2,260,984 CFM-ID 4.4.7 energy-summed spectra of 1,003,756 structures (LOTUS's
150,410 all included). Parsed on Kaggle CPU into npy arrays by `work/isdbw/build_isdbw.py` (kernel `hosen42/casmi26-isdbw`; the
notebooks read its output as a kernel data source). Library keys are standard InChIKey-14, so a candidate matches by its metric key
or its standard key; spectra without a fragment peak count as no spectrum. Thresholds unchanged.

Consistency: on the 5,888 candidates both builds cover, 5,863 cosines are identical; 25 differ and 17 are lost because the
MGFs carry only the standard key (the old parquet also had a tautomer-canonical key) and precursor-only spectra are skipped.

Reproduce: `ISDB_COHORT=experiment/runs/ISDBW/isdbw_cohort.json .venv/bin/python work/isdb/eval_xi_variants.py`

| Rule | Truth covered | Fires | dMRR all [95% CI] | Up / down | Confirmation | Masked |
|---|---|---|---|---|---|---|
| XIW3 (rank ≤ 3) | 64.9% (LOTUS: 43.6%) | 30 | +0.0233 [+0.0139, +0.0333] | 23 / 2 | +0.0195 (9/1) | −0.0010 (0/3) |
| XIW2 (rank ≤ 2) | 64.9% | 20 | +0.0174 [+0.0097, +0.0252] | 18 / 0 | +0.0075 (4/0) | 0.0000 |

Code: `work/isdb/build_xi.py ... lib:isdbw` (diff against XI3's cell: library loader, standard-key helper, wanted keys,
candidate loop), cells `work/isdb/cell40_XIW{2,3}.py`, notebooks `experiment/XIW{2,3}.ipynb` (only cells 0 and 40 differ from XR5).
Unit cases `work/isdb/test_xi.py` now also write the mock library as npy arrays; 20/20 local cases pass for XIT1, XIT3, XIWT3, XIWT2.
Kaggle CPU smokes with the real npy library (2,260,984 spectra mounted from the kernel output) and cohort parity:
`hosen42/casmi26-xiw-smoke3` 30 expected / 30 cell fires, `hosen42/casmi26-xiw-smoke2` 20 / 20; missing [], extra [],
other challenger [], max cosine difference 0.0; 6/6 unit cases each (logs `experiment/runs/XIWS3`, `XIWS2`).

## Known risks
1. Truth coverage on the hidden test is unknown. When the truth is not in the list at all (Class 3), a swap cannot change the score.
   The harmful case is a listed truth without an in-silico spectrum (e.g. a COCONUT compound outside LOTUS); the masked column measures it.
2. Offline lists are FPNet-only; XR5's final lists come from many more stages, so the leader is right more often there.
3. CFM-ID 4 may have seen some cohort molecules in its own training data (METLIN/NIST-like); no direct leak found.
4. One public molecule moving from rank 2 to rank 1 ≈ +0.004 on public; 0.532 or 0.536 are the likely public outcomes.
5. XIW only: the library is a kernel output (about 1.8 GB, memory-mapped; only matching rows are read). If it is not mounted in
   the scoring run, rule i raises and the output is XR5's (unit case `--nolib`).

## Claims to check
1. Only cells 0 and 40 differ from XR5; cell 40 equals `work/isdb/cell40_XI{2,3}.py`.
2. `C2_I_MAXRANK` is applied before the neural check and uses the final-list position (`j + 1`), the same as `eval_xi_variants.py`.
3. When rule i raises, the output is XR5's (arm a only); rule i never touches an arm-a list or a library-guarded list.
4. The table above reproduces with the command given.
