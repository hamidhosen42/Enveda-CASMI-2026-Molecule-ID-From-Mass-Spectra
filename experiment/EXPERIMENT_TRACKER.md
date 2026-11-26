# CASMI26 experiment tracker (from 2026-11-21)

Official public LB only in the "Public LB" column. Everything else is labelled as local / proxy / pending.
Best measured: **U509 = 0.509** (user-submitted public notebook "CASMI26 | LB 0.509 | 47.7M Virtual Natural Product", ref 58817669, 11-24; NIST filter present, see row); AQ9 = 0.506 (pablodiegoo starter fork, NIST-clean); AQ7 = 0.505 (`experiment/AQ7_nistclean_npx_e180x.ipynb`, ref 58755879, NIST-clean).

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
| U509 | public notebook "CASMI26 \| LB 0.509 \| 47.7M Virtual Natural Product" (submitted by user from editor) | – | **0.509** | +0.003 vs AQ9 | 1 user run + 1 sub | done (ref 58817669). NIST check 11-24 (code read, no run): extlib cell drops `source_library~NIST` rows (author: the 117 NIST-matched GNPS rows), same filter as AQ7; MassBank keeps `is_casmi_subset` exclusion; vt0/vtlp built from pool (train+COCONUT+LOTUS), x1full trained on train.parquet only. Open: bgunshui scorer-v2 training data undocumented (training kernel 403), weight 0.125 in VT rerank. Run log not available via API. Source in `experiment/runs/U509_public_0509/` |
| OZ515 | ozertuu "0.515+ Dual-Neural & Physical Isomer" v64 (public, 11-24 14:32): AQ9-style base (dual-neural v1+v80, dual-mode mass sync, ExtLib tier-2 hedge) + NPX 0.38 + LOTUS backfill + the U509 VT cell (same VT_CFG/VT_RULE) | U509 | 0.509 | 0 | 1 GPU run + 1 sub (user-approved 11-24) | done: ref 58837100, scored 11-24 22:20 UTC = ties U509; "0.515+" claim not reproduced. Log had `excluded_rows=117`. Code read 11-24: "0.515+" is the author's *target*, no measured score in the notebook; NIST filter present (rule 750330); extra datasets: LOTUS candidates (CC0, public), `quantum-sim-linalg-cache` (unrelated, only rglob-printed, unused); source in `experiment/runs/OZ515_public/` |
| VTC075 | U509 with VT merge margin for ranks 2-25 `c` 1.0 -> 0.75 (rank-1 margin `c1` 1.5 kept; COMMIT_MODE fast->smoke affects only the commit run) | U509 0.509 | 0.506 | −0.003 | 1 GPU run + 1 sub (user-approved 11-24) | REJECTED: ref 58848598 scored 0.506 (11-25 02:36 UTC); lower rank-2+ margin hurts, keep c = 1.0; pushed 17:07 UTC as hosen42/casmi26-vtc075-u509 v1; auto-submit once if log has `dropped 117 NIST-derived rows` and `VT OVERLAY` and CSV validates. Rationale: rank-2 insert costs ~0.167/molecule when wrong, gains 0.5 when right; rank 1 untouched (gate: ranks 2-25 first) |
| VA | U509 with VT_RULE `c` 1.0->1.25 (single change; COMMIT_MODE fast as author) | U509 0.509 | pending | – | 1 GPU run + 1 sub (user: 5 subs on 11-25) | queued in gpu_sequencer (one GPU session per account; DB1 first) |
| VB | U509 with VT_RULE `c1` 1.5->2.0 (single change; COMMIT_MODE fast as author) | U509 0.509 | pending | – | 1 GPU run + 1 sub (user: 5 subs on 11-25) | queued in gpu_sequencer (one GPU session per account; DB1 first) |
| VC | U509 with VT_RULE `kmax` 10->5 (single change; COMMIT_MODE fast as author) | U509 0.509 | pending | – | 1 GPU run + 1 sub (user: 5 subs on 11-25) | queued in gpu_sequencer (one GPU session per account; DB1 first) |
| VD | U509 with VT_RULE `fill` [3,8] removed (single change; COMMIT_MODE fast as author) | U509 0.509 | pending | – | 1 GPU run + 1 sub (user: 5 subs on 11-25) | queued in gpu_sequencer (one GPU session per account; DB1 first) |
| DB1 | DreaMS ssl (host-allowed) + own contrastive head; retrieval eval on 250 NP examples | – | n/a (offline) | – | 1 GPU run (internet) | v3 FAILED at 102 s (stub module returned a fake `__file__`; real `umap` -> torchvision -> `inspect` crash; IPython traceback crashed too, kernel hung to the 12 h limit, no outputs). v4 fix (dunder attrs raise, umap force-stubbed, 5.5 h watchdog) v4 FAILED at 85 s (py3.13 pathlib.PosixPath lives in pathlib._local, torch safe_globals name mismatch); fixed with (obj, name) allow-list entries, reproduced + verified locally; v5 FAILED at ~90 s (ckpt pickles msml.utils.* = old package name of dreams); pickle globals listed offline without unpickling (argparse, OrderedDict, msml.utils.data.SpectrumPreprocessor, msml.utils.dformats.DataFormatA, PosixPath, torch storages), msml.* mapped to dreams.* and tested locally; v6 pushed 11-25 14:24 UTC, sat in "queued" ~8 min, then cancelAcknowledged (not by this session; hosen42/s6e11-density-gru started 14:33) - never ran; v6 notebook unchanged, ready to re-push |
| DBX1 | U509 + DreaMS identity evidence on ranks 2–25 (`work/db/dbx_cell.py`, LAM 4, TAU 0.5), cell placed before the VT cell so VT stays last | U509 0.509 | – | – | 1 GPU run + 1 sub | notebook `experiment/DBX1_u509_dreams.ipynb` ready; runs only if DB1 gate passes; submit needs permission |

## Gates
- DB1: proceed to DBX only if head hit@1 on `np_examples` beats binned cosine clearly (≥ +3 pts) or cos+head beats cos.
- LB adoption: ≥ +0.004 (one rank-2→1 move on ~128 public molecules); a single 0.001–0.003 gain is unresolved.
- Rank-1 changes only after the ranks 2–25 version passes.

## Notes
- Offline benches (RP3, NP holdout, C2, NB4, NPV) predicted the wrong LB direction 15/17 times; leakage through public
  weights (see paper). DB1's retrieval eval is structure-disjoint for the head but the library itself is the target.
