# XI1 review brief (for Codex)

Read-only review. Do not push, submit or run Kaggle jobs. Verdict requested: AGREE / AGREE WITH CONDITIONS / DISAGREE on submitting XI1 as one exploratory slot, with reasons.

## What XI1 is
XI1 = XR5 (team best, public 0.532) with one change in cell 40 (the C2 rank-1 swap cell): a new rule "i" written next to the existing arm a.
Only cells 0 (title) and 40 differ from `experiment/XR5.ipynb`. Data sources = XR5's + `hemantkumarbk/isdb-np-insilico-msms-library`
(ISDB-LOTUS: CFM-ID 4 in-silico MS/MS of ~149k LOTUS natural products, CC BY 4.0; the host said in thread 743774 that CFM-ID 4 is fine).

Rule i, on every list that arm a did not change and that is not library-matched (`library_max >= 0.825` skipped, same guard as arm a):
1. Query = the molecule's test spectra of its most frequent adduct among [M+H]+ / [M-H]- (up to 8, merged on a 0.005 Da grid, sqrt intensities, peaks below precursor − 1.5 Da).
2. For each candidate of the final top 25: best cosine (0.01 Da) to its in-silico spectra of that polarity (matched by canonical or file InChIKey-14).
3. Challenger = the candidate with the highest cosine. Swap (challenger to rank 1, leader to rank 2) only if:
   cosine ≥ 0.30; the leader has no in-silico spectrum or a cosine lower by ≥ 0.10; same formula as the leader, different metric key;
   all four neural scorers (V10, V9, CP, V11) score it above the leader (z over the list).
4. At most 30 lists (by cosine). Any exception or the session time guard → rule i writes nothing, arm a alone (= XR5 output).

Code: `work/isdb/build_xi.py` (builder), `work/isdb/cell40_XI1.py` (the cell as shipped).

## Evidence
- Offline, leak-free cohort C (516 train molecules unseen by the jnliang Stage-1 CV checkpoints and by FPNet fold 0; FPNet top-25 lists;
  base = 4-neural ranks 2-25 fusion with the leader locked), script `work/isdb/eval_isdb2.py`, in-silico cosines from Kaggle CPU kernel
  `hosen42/casmi26-isdb2` (`experiment/runs/ISDB2/isdb2_cohort.json`):
  - rule as frozen (cos ≥ 0.3, 4/4 neural): all 516: 40 fired, 22 better / 12 worse, dMRR +0.0201 [95% CI +0.0106, +0.0305];
    NP dev (201) +0.0325; confirmation (265) +0.0146 [+0.0040, +0.0269].
  - truth's in-silico spectrum masked (what happens when the correct structure is not in LOTUS, e.g. Class 3): 22 fired, 0 better / 15 worse, −0.0039.
  - net at an assumed truth coverage of 50 / 35 / 20 %: +0.0081 / +0.0045 / +0.0009 (cohort-level, FPNet-only lists).
- Kaggle CPU smoke `hosen42/casmi26-xi-smoke` v3 (`work/isdb/build_xi_smoke.py`, log `experiment/runs/XIS3/log.txt`): 6/6 unit cases
  (rerun, commit dry run, injected error, library missing) and parity on the 516 cohort molecules with the real library and train spectra:
  the shipped cell fires on exactly the 40 lists and challengers the offline script fires on (max cosine difference 0.0), 218 s.
- GPU fast commit `hosen42/casmi26-xi1` v1 (fast commit writes only the sample file; cell 40 does not run there).

## Known risks
1. Truth coverage on the hidden test is unknown. ISDB holds LOTUS natural products only; if the hidden test is ~50 % Class 3 (not in PubChem),
   those truths are never in ISDB and the rule can only fire wrongly there (masked line above). Break-even coverage ≈ 20 %.
2. Offline base lists are FPNet-only; XR5's real lists have many more stages, so leaders are right more often and the up/down ratio may be worse.
3. The cohort's in-silico match is partly leaky in a different way: cohort molecules come from public libraries (GNPS, MassBank, ...), and CFM-ID 4 was
   trained on METLIN/NIST-like data, not on these exact spectra; we found no direct leak, but CFM-ID may have seen some of these molecules.
4. Public LB resolution: one public molecule ≈ 0.008; a flat 0.532 is the most likely public outcome.

## Claims to check
1. `experiment/XI1.ipynb` differs from `experiment/XR5.ipynb` only in cells 0 and 40.
2. `work/isdb/cell40_XI1.py` cannot change any list when rule i raises (see the `except Exception` branch) — the output is then XR5's.
3. The rule never touches a list arm a fired on, never a library-guarded list, and only swaps rank 1 and the challenger (multiset check in `_c2_run`).
4. The offline numbers above reproduce: `.venv/bin/python work/isdb/eval_isdb2.py`.
