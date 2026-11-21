# RGEA pre-registration — addendum 1 (2026-11-21)

Refers to `PREREG.md` (SHA-256 7d3adfcf21dae675a5bd44c60b66d71172862ae0fd622e69d9513f069041161d, hashed
2026-11-20T19:20:14Z, committed in acefea0 at 2026-11-21T04:20:52Z).

State when this addendum was written: phase 1 (RG1 candidate windows and the B0 fold-0 fingerprint baseline) is done;
no RGEA model, router, ranker, or expert B2-B5 result has been computed.

The primary metric, the test sets, the candidate rule, the baselines, and the claim rule of PREREG.md are unchanged.
Added secondary analyses, reported separately from the primary result:

1. Molecule-level score: the candidate scores of the polarity queries of one structure are averaged after within-list
   standardization over their common candidates (the competition scores one list per molecule; 130 of 250 T1 and 46 of
   396 T2 structures have two polarity queries).
2. Structure-level bootstrap: confidence intervals resample structures instead of queries.
3. Router controls: an oracle router that uses the true simulated regime (upper bound, not deployable) and a shuffled
   router whose weights are permuted across queries.
4. Documentation-matching fraction rho in {0, 0.25, 0.5, 0.75, 1}, reported on the fold-0 validation part only.
5. Router calibration on held-out fold-0 queries: AUROC, Brier score, expected calibration error; rank-transition
   table of RGEA against baseline B2.
