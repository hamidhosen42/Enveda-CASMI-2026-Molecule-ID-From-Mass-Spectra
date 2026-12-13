# ISDBR: in-silico candidate insertion, offline (12-13)

Kernel hosen42/casmi26-isdbr v1 (CPU, 780 s): each cohort-C query scored against every ISDB v5 (LOTUS + Wikidata) spectrum of the
same polarity within 0.01 Da (median 198 spectra, 153 structures per query). Eval: work/isdbw/eval_isdbr.py -> eval_isdbr.txt.
Rule extensions of XIW3 (work/isdb/explore_xi_ext.py -> ../ISDBW/explore_xi_ext.txt): all within +-0.001 of XIW3 = saturated.

- Truth among library isomers 63.7%; truth = top library hit 21.6%, top 3 35.2%.
- Simulated "truth outside the list, inside the library" (n=324): insert the best non-list hit at rank 3 if cos >= 0.4 and
  >= best in-list cos + 0.2 -> fires 55, hits 39, precision 0.71, +0.040 per such molecule.
- Real lists (cost side): same rule fires 18, dMRR -0.0000 (1 down). At rank 2: -0.0013 (5 down).
- Real truths outside the top 25 (20, ranks 26-332): 10 are in the library top-15 hits, 3 are the top hit, but none passes the
  strict gate, so on real cohort lists the gain side is 0.
- Test effect = (share of test truths in ISDB but outside XR5's top 25) x 0.040; that share is unknown. Cohort suggests small.

## XIW3I built + CPU smoke (12-13)
- Notebook experiment/XIW3I.ipynb (only cells 0 and 40 differ from XIW3; XIW3's C2 code byte-identical, insertion = separate
  guarded step after it). Builder work/isdbw/build_xiw3i.py, block work/isdbw/ins_block.py, sources experiment/sources_XIW3I.json
  (+ kernel hosen42/casmi26-isdbw-smi: key->SMILES table, 1,008,802 keys, sample 19,990/20,000 SMILES give the same key).
- Unit: work/isdbw/test_ins.py 8/8 + work/isdb/test_xi.py 4/4 (local and on Kaggle).
- Kaggle CPU smoke hosen42/casmi26-xiw3i-smoke v3: cohort parity 18/18 expected fires, same library keys, cos diff 0.0, in-list diff
  0.0, all 18 SMILES resolved and written at rank 3; insertion step 292 s on 516 lists (read 46 s, scoring 9 s, rest = RDKit keys).
- Not GPU-committed, not submitted.

## XIW3I GPU commit (12-13 10:58-10:59, user-approved, commit only)
`python3 work/tools/commit_then_submit.py experiment/XIW3I.ipynb hosen42/casmi26-xiw3i casmi26-xiw3i experiment/sources_XIW3I.json --commit-only experiment/runs/XIW3I_commit 8`
- try 1: version 1 pushed 10:58, run complete 10:59.
- verify: version, code cells identical, gpu on, internet off, datasets, kernels, competition: all True. COMMIT OK (not submitted), version 1.
- Commit log shows `[fastcommit] sample submission written; remaining cells skipped`, the same as the XIW3 commit. The insertion code runs only in the scoring rerun; the CPU smoke above (real library + SMILES table) is its runtime check.
- Not submitted.

## XIW3I submitted (12-13 11:23, explicit user yes via question dialog)
`python3 work/tools/run_validate_submit.py hosen42 casmi26-xiw3i 1 "XIW3I: ..." experiment/runs/XIW3I_submit`
- validate: rows 400, unique 400, 25 guesses each, OK. Submission ref 59789987. Public score pending (scoring rerun ~7-8 h).
- 12-13 19:59: public score **0.531** (XIW3 0.532, XR5 0.532). Insertion cost about -0.001 on public. Final picks unchanged: XR5 (59632576) + XIW3 (59765929).
