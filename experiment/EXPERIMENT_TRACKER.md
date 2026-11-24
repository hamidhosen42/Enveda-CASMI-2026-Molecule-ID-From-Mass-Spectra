# CASMI26 experiment tracker (from 2026-11-21)

Official public LB only in the "Public LB" column. Everything else is labelled as local / proxy / pending.
Best measured: **U509 = 0.509** (user-submitted public notebook "CASMI26 | LB 0.509 | 47.7M Virtual Natural Product", ref 58817669, 11-24; NIST compliance not yet checked); AQ9 = 0.506 (pablodiegoo starter fork, NIST-clean); AQ7 = 0.505 (`experiment/AQ7_nistclean_npx_e180x.ipynb`, ref 58755879, NIST-clean).

| ID | Method (one change vs base) | Base | Public LB | Δ | Compute | Status |
|---|---|---|---|---|---|---|
| AQ1 | goodpjw2008 APRIOR + UNIQ fork | 0.495 | 0.498 | +0.003 | 1 GPU run | done |
| AQ2 | AQ1 − UNIQ | 0.498 | 0.498 | 0 | 1 GPU run | done |
| AQ3 | AQ2, NNET over all 10 adducts | 0.498 | 0.498 | 0 | 1 GPU run | done |
| AQ4 | AQ1, FR after P5 (omerfarukmerey) | 0.498 | 0.500 | +0.002 | 1 GPU run | done |
| AQ6 | AQ4 − NIST rows in APEX extlib | 0.500 | 0.500 | 0 | 1 GPU run | done (compliance) |
| AQ7 | AQ6 + NPX + E180X (kozykappa) | 0.500 | **0.505** | +0.005 | 1 GPU run | **best** |
| AQ8 | heliosli 0.508 verbatim, demo weights | – | not submitted | – | 1 GPU run | commit ok; not reproducible (private weights) |
| AQ9 | pablodiegoo starter (0.506): dual-neural v1+v80, dual-mode mass sync | 0.505 | **0.506** | +0.001 | 1 GPU run, 2 subs | done (ref 58801605; duplicate sub 58801620 from a second live chain) - top public number, below +0.004 gate |
| U509 | public notebook "CASMI26 \| LB 0.509 \| 47.7M Virtual Natural Product" (submitted by user from editor) | – | **0.509** | +0.003 vs AQ9 | 1 user run + 1 sub | done (ref 58817669); code not yet reviewed here (NIST-row exclusion unknown) |
| DB1 | DreaMS ssl (host-allowed) + own contrastive head; retrieval eval on 250 NP examples | – | n/a (offline) | – | 1 GPU run (internet) | v3 FAILED at 102 s (stub module returned a fake `__file__`; real `umap` -> torchvision -> `inspect` crash; IPython traceback crashed too, kernel hung to the 12 h limit, no outputs). v4 fix ready (dunder attrs raise, umap force-stubbed, 5.5 h watchdog); needs GPU permission |
| DBX | AQ7/AQ9 + DreaMS identity evidence on ranks 2–25 (`work/db/dbx_cell.py`, LAM 4, TAU 0.5) | best | – | – | 1 GPU run + 1 sub | code ready, waits DB1 |

## Gates
- DB1: proceed to DBX only if head hit@1 on `np_examples` beats binned cosine clearly (≥ +3 pts) or cos+head beats cos.
- LB adoption: ≥ +0.004 (one rank-2→1 move on ~128 public molecules); a single 0.001–0.003 gain is unresolved.
- Rank-1 changes only after the ranks 2–25 version passes.

## Notes
- Offline benches (RP3, NP holdout, C2, NB4, NPV) predicted the wrong LB direction 15/17 times; leakage through public
  weights (see paper). DB1's retrieval eval is structure-disjoint for the head but the library itself is the target.
