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
| VA | U509 with VT_RULE `c` 1.0->1.25 (single change; COMMIT_MODE fast as author) | U509 0.509 | pending | – | 1 GPU run + 1 sub (user 11-26: only VA, wait for GPU) | SUBMITTED 11-26 01:38 UTC ref 58920179 (v2 pushed 01:26, ran alongside rogii), score pending. NOT RUN on 11-25: GPU slot held by DB1, then by other hosen42 kernels (qcc 17:37, rogii-unet from 17:52 UTC); sequencer stopped when the session ended |
| VB | U509 with VT_RULE `c1` 1.5->2.0 (single change; COMMIT_MODE fast as author) | U509 0.509 | pending | – | 1 GPU run + 1 sub (user: 5 subs on 11-25) | NOT RUN on 11-25: GPU slot held by DB1, then by other hosen42 kernels (qcc 17:37, rogii-unet from 17:52 UTC); sequencer stopped when the session ended |
| VC | U509 with VT_RULE `kmax` 10->5 (single change; COMMIT_MODE fast as author) | U509 0.509 | pending | – | 1 GPU run + 1 sub (user: 5 subs on 11-25) | NOT RUN on 11-25: GPU slot held by DB1, then by other hosen42 kernels (qcc 17:37, rogii-unet from 17:52 UTC); sequencer stopped when the session ended |
| VD | U509 with VT_RULE `fill` [3,8] removed (single change; COMMIT_MODE fast as author) | U509 0.509 | pending | – | 1 GPU run + 1 sub (user: 5 subs on 11-25) | NOT RUN on 11-25: GPU slot held by DB1, then by other hosen42 kernels (qcc 17:37, rogii-unet from 17:52 UTC); sequencer stopped when the session ended |
| DB1 | DreaMS ssl (host-allowed) + own contrastive head; retrieval eval on 250 NP examples | – | n/a (offline) | – | 1 GPU run (internet) | v3 FAILED at 102 s (stub module returned a fake `__file__`; real `umap` -> torchvision -> `inspect` crash; IPython traceback crashed too, kernel hung to the 12 h limit, no outputs). v4 fix (dunder attrs raise, umap force-stubbed, 5.5 h watchdog) v4 FAILED at 85 s (py3.13 pathlib.PosixPath lives in pathlib._local, torch safe_globals name mismatch); fixed with (obj, name) allow-list entries, reproduced + verified locally; v5 FAILED at ~90 s (ckpt pickles msml.utils.* = old package name of dreams); pickle globals listed offline without unpickling (argparse, OrderedDict, msml.utils.data.SpectrumPreprocessor, msml.utils.dformats.DataFormatA, PosixPath, torch storages), msml.* mapped to dreams.* and tested locally; v6 pushed 11-25 14:24 UTC, sat in "queued" ~8 min, then cancelAcknowledged (not by this session; hosen42/s6e11-density-gru started 14:33) - never ran; v6 never ran. v7 (11-25 14:36 UTC): ckpt load OK, embedded 2,547,091 ref spectra at 137 spectra/s = 5.2 h (enveda-180 962k rows dominate), head trained 6000 steps (loss 3.55->0.68), then kernel died (~5.3 h, likely RAM in projection/eval); no db1_eval.json, torchscript export skipped ('not attached to a Trainer') so DBX cannot load the backbone. DB1/DBX PAUSED: too costly for a ranks 2-25 layer |
| DBX1 | U509 + DreaMS identity evidence on ranks 2–25 (`work/db/dbx_cell.py`, LAM 4, TAU 0.5), cell placed before the VT cell so VT stays last | U509 0.509 | – | – | 1 GPU run + 1 sub | notebook `experiment/DBX1_u509_dreams.ipynb` ready; runs only if DB1 gate passes; submit needs permission |

## Gates
- DB1: proceed to DBX only if head hit@1 on `np_examples` beats binned cosine clearly (≥ +3 pts) or cos+head beats cos.
- LB adoption: ≥ +0.004 (one rank-2→1 move on ~128 public molecules); a single 0.001–0.003 gain is unresolved.
- Rank-1 changes only after the ranks 2–25 version passes.

## Notes
- Offline benches (RP3, NP holdout, C2, NB4, NPV) predicted the wrong LB direction 15/17 times; leakage through public
  weights (see paper). DB1's retrieval eval is structure-disjoint for the head but the library itself is the target.

### DB1 Colab run (2026-11-26, L4)
- 1,934,395 spectra embedded at 276/s (2.0 h); head trained (loss 5.85 -> 0.91).
- EVAL np_examples (247 present): hit@1 cos 0.514 / ssl 0.810 / head 0.810 / cos+head 0.789. Gate (head >= cos + 3 pts) PASSES on paper.
  Caveat: cos is scored 0 when a window has >400 candidates, which biases cos down; head adds nothing over raw ssl at hit@1.
- EVAL holdout_train_libs: only 11 present; cos 0.455 > head 0.364 > ssl 0.273 (n too small).
- Outputs LOST: the Colab runtime disconnected for inactivity after DONE, and /content was local disk. A rerun must write to Drive.
- Eval JSON: experiment/runs/DB1_colab/db1_eval_colab_1126.json
- UPDATE 05:35 UTC: the VM survived the disconnect; outputs were packaged from Colab straight into the PRIVATE dataset hosen42/casmi26-db1-out
  (head, ref head256 + meta, ssl_model.ckpt, DreaMS_src, wheels; 69 files, ready). Drive mount failed (consent not given) and was not needed.
- DBX1 notebook updated: the DBX cell now rebuilds DreaMS from DreaMS_src + ssl_model.ckpt (no TorchScript); data source switched to hosen42/casmi26-db1-out.
  COMMIT_MODE smoke. NOT pushed: waiting for GPU + submit permission.
- DBX1 v1 (hosen42/casmi26-dbx1-u509-dreams, smoke commit 38 min): [dbx] applied, how=repo-class, refs 1,934,395, test spectra 1213,
  candidates_with_refs 125 of 300 (12 smoke molecules), changed 12, top1 changed 0, 47 s. P5TAIL smoke assertion is the same as in VTC075 (not new).
  SUBMITTED 2026-11-26 06:20 UTC with user permission, ref 58931001. Score pending.
- VA_c125 (VT c 1.0 -> 1.25) SCORED 0.508 (ref 58920179) -> REJECTED. VT margin c: 0.75 -> 0.506, 1.0 -> 0.509, 1.25 -> 0.508; c=1.0 stays.
- DBX1 SCORED 0.505 (ref 58931001, 2026-11-26 13:22 UTC) vs U509 0.509 -> REJECTED. DreaMS library evidence on ranks 2-25 (lam 4, tau 0.5) HURTS LB by 0.004
  even though np_examples hit@1 was 0.81 vs 0.51. Offline np_examples retrieval does not transfer to the LB (same pattern as rp3/NB4).

### SC1 / SCX1 (2026-11-27): more VT neural scorers (seed ensemble)
- Why: in the smoke log the VT neural rerank changes rank 1 in 6/12 molecules. It is the strongest lever we can still change. Lineages A and B agree on rank 1 for 10/12, so fusing A and B would add little.
- SC1 (work/sc/sc1_train.py, experiment/SC1_train_scorers.ipynb):
  - Public kit sanpier/casmi-spectrum-model-v1, competition train only.
  - Phase 1: 2 seeds x 60 epochs on the kit holdout; diagnostic MRR@25 single vs z-scored average.
  - Phase 2: 3 seeds full refit x 210 epochs (x1full recipe).
  - Local CPU smoke test on synthetic data passed end to end; outputs load with the VT loader.
- SCX1 (experiment/SCX1_u509_sc1.ipynb): U509 with VT NEURAL = v2 0.125, x1full 0.1875, sc1 s1/s2/s3 0.0625 each (total neural weight unchanged at 0.5).
- Status: built, NOT run. Needs GPU permission (SC1 about 6 h T4), then a private dataset hosen42/casmi26-sc1-scorers, then the SCX1 run and submit permission.

### Public top analysis (2026-11-28) -> experiment/ANALYSIS_public_top_20261128.md
- The public top is now 0.511 (koushikrudra v80; jiyuhao1213 v168). Five independent notebooks score >= 0.510, and all of them use VT kmax 10 -> 1.
- v80 = U509 + kmax 1 + the v80 scorer (OURS_BUNDLE) in VT NEURAL at 0.15. Only 6 lines differ from U509.
- v168 = lineage B + kmax 1 + NPF + AXV adduct gate on VT c1 + extlib2.
- c, c1, fill [3,12] and the x1full weight are flat. fill [2,10] hurts (0.506-0.508).
- Next candidates (not run): K1V (= v80 repro), K1V-AXV, K2V (kmax 2), K1V-P2 (pmin 2), K1V-SC1.
- 2026-11-28 BUILT:
  - experiment/K1V_u509_kmax1_v80.ipynb: U509 + kmax 1 + v80 scorer 0.15 in VT NEURAL. Code is identical to public koushikrudra v80 (0.511) except comments; same data sources.
  - experiment/K1V_AXV_u509_kmax1_v80_axv.ipynb: K1V + the v168 AXV gate.
    - APRIOR keeps (models, cfeats, seen) in _AXV_STATE.
    - The AXV cell sits verbatim before VT.
    - The VT merge goes through _axv_merge; when AXV is missing it falls back to vt_core.merge.
    - Unit test against the real vt_core.merge passed (the c1 gate moves rank 1 both ways; no adduct info keeps the base merge).
  - Kaggle CPU commit validation of K1V-AXV pushed (hosen42/casmi26-k1v-axv-u509 v1, enableGpu False; user allowed Kaggle CPU 11-28). No submission.
- K1V-AXV CPU commit v1 COMPLETE (Kaggle CPU, fast commit, dummy lists):
  - OURS v80 bundle ready.
  - VT neural rerank used 3 scorers.
  - APRIOR dry run ok -> [axv] gate scored 12/12, errors 0. No change on dummy lists, as expected.
  - VT OVERLAY kmax 1: merge failures 0.
  - Wiring verified. The real effect needs the GPU scoring run.

### K1V + K1V-AXV GPU runs (2026-11-28, user approved both GPU runs and both submissions)
- 06:59 UTC: K1V pushed as GPU kernel hosen42/casmi26-k1v-u509 v1. Chain: work/tools/chain_k1v.sh -> experiment/runs/chain_k1v_1128.log.
- Submit gates (REQUIRE_LOG on the commit log): OURS BUNDLE READY; neural rerank with 3 scorers; VT OVERLAY kmax 1 with merge failures 0; for AXV also `[axv] gate ... errors 0`.
- K1V-AXV is pushed as v2 of hosen42/casmi26-k1v-axv-u509 (GPU) only after K1V was submitted.
- Note: a separate account submission "casmi26 v35 kmax1" (hosen42/casmi26-v35-kmax1, 11-28 02:03 UTC, not from this session) was pending at 06:58 UTC. Its code is a different lineage (N1C, extlib, ...), so K1V does not duplicate it. Submissions used 11-28 before K1V: 1.
- K1V v1: queued 06:59 -> cancelAcknowledged 07:13 UTC without ever running (not cancelled by this session; at 07:13:12 the CPU kernel hosen42/santa-2026-verified-frontier-lb-126-895 started). Chain stopped fail-closed: NOT SUBMITTED, K1V-AXV not pushed. Logs in experiment/runs/K1V_GPU/v1_cancelled/.
- 07:17 UTC: user said re-push -> K1V v2 pushed (GPU), same chain (then K1V-AXV).
- 08:48 UTC: account submission "casmi26 v35 kmax1" (hosen42/casmi26-v35-kmax1, submitted 02:03 UTC, not from this session) SCORED 0.511 -> team public best is now 0.511.
  K1V v2 was still queued (90 min). The local auto-submit chain was stopped so K1V (expected ~0.511, same as the new best) is not submitted without a fresh decision; the Kaggle kernel itself was left queued.
- User decision (08:5x UTC): do NOT submit K1V; go straight to K1V-AXV. work/tools/chain_axv.sh waits for the K1V commit to leave queued/running, then pushes K1V-AXV (GPU) and submits it once if the log gates pass (log: experiment/runs/chain_axv_1128.log).
- 09:21 UTC: K1V still queued after 2 h, so K1V-AXV was pushed without waiting (SKIP_WAIT=1): hosen42/casmi26-k1v-axv-u509 v2 (GPU). K1V v2 stays queued and will not be submitted.
- 09:33 UTC: K1V-AXV v2 commit complete (9 min, GPU), all 4 log gates passed, submission.csv 400 rows OK -> SUBMITTED (user-approved), ref 59046255. Score pending (~7 h).
