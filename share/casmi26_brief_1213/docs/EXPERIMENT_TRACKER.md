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
- K1V-AXV SCORED 0.511 (ref 59046255, 2026-11-28 16:14 UTC) = ties team best 0.511 (v35 kmax1), not above. AXV on lineage A adds nothing visible on the public LB (v80 alone is 0.511). Not adopted as an improvement.

### NE4: main neural ensemble with the VT scorers (2026-11-28)
- Finding: the main pipeline's neural score is 0.5 z(public kit) + 0.5 z(v80 "ours"), and no public >= 0.505 notebook (132 checked) puts x1full or v2 in the main ensemble (they are explicitly excluded from the swap).
- NE4 = K1V + neural_score = 0.25 z(public) + 0.25 z(v80) + 0.25 z(x1full) + 0.25 z(v2); x1full/v2 staged with the public model.py/features.py and their own config_used.json on top (as the VT runner loads them). Fail closed per molecule and on any error. Commit mode 'smoke' so the GPU commit exercises it ([ne4] audit line).
  - Local mock test: passes (per-molecule fallback, shuffled-row alignment, missing-model -> unchanged).
- Kaggle CPU check (hosen42/casmi26-ne4-check-cpu v3, 39 visible test molecules x up to 50 train candidates with the same adduct and precursor m/z +-0.01, the pipeline's own neural_scores.py on CPU):
  - All 4 bundles load, neural_ok 1.0, finite. x1full/v2 own configs differ from public only in training keys (epochs, patience, paths).
  - **public ~ v80: Spearman 1.000, top-1 agreement 1.000 -> the v80 "ours" scorer ranks exactly like the public kit model.** So the current main ensemble is effectively one model, and the "v80 0.15" VT scorer adds the public model again.
  - public~x1full Spearman 0.684 (top-1 0.54); public~v2 0.819 (0.56); x1full~v2 0.807 (0.62).
  - ens2 vs ens4: top-1 changed in 10/39, Spearman 0.94, top-5 overlap 4.0/5.
- Notebook experiment/NE4_u509_k1v_neural4.ipynb (988,613 bytes) + sources_NE4_u509_k1v_neural4.json (= K1V sources). NOT run on GPU yet: needs GPU + submit permission.
- NE4 v1 queued 16:35 -> cancelAcknowledged ~16:45 UTC (not by this session, never ran). User: 'submit again' -> re-pushed 16:47 UTC.

### E01: adduct-balanced VT neural aggregation (2026-11-28, from GPT audit)
- GPT audit triage: E00 (APEX NIST alignment) DROPPED: our logs never print 'dropped N NIST-derived rows' and Source A loads 200,724 rows, so the bug never fires. E02 (2-of-3 vote gate) deferred.
- E01 = K1V + embedded vt_runner: zq/pq mean within each adduct group, then over groups (one adduct -> unchanged). Visible test: 108/400 molecules multi-adduct, 70 with unequal counts per adduct.
- experiment/E01_u509_k1v_adductbal.ipynb (984,892 bytes). Kaggle CPU commit hosen42/casmi26-e01-u509 v1 pushed for validation; GPU + submit need permission.
- NE4 v2 smoke commit (GPU, 16:48-17:25 UTC): [ne4] models x1full+v2 (config_used.json), molecules_4 12 (all smoke molecules), molecules_2 388 (placeholders, expected in smoke), top1_changed 2, error null. The chain gate demanded molecules_2 0 (wrong for smoke) -> NOT SUBMITTED; resubmitted with the corrected gate -> SUBMITTED ref 59063421 (17:28 UTC). Score pending.

### NE4 result (2026-11-29 00:14 UTC)
- NE4 (K1V + x1full/v2 added to the main-pipeline neural ensemble, 0.5 ens2 + 0.25 x1full + 0.25 v2), ref 59063421: **public 0.506** (vs 0.511 K1V/v35). Main-pipeline neural ensemble change HURTS; keep main neural = public + v80 only.
- E01 / K1V-P2 chain was NOT launched (permission block); nothing pushed or submitted for them.

### Discussion scan (2026-11-29)
- alexchilton 77-arms (205 subs): on 0.510 code, kmax 2 = 0.510 and c1 1.25 = 0.510 (tie) -> K2V not worth a slot. Own scorer retrains vs public weights: -0.013..-0.024. Neural weight pushes: up to -0.047.
- Host (Marie Killian, 761952, 11-28): offline- or inference-time enumerated derivative tables are ALLOWED as retrieval DB (class-3 route OK).
- Tautomer trap (762746): metric key = stereo-strip + tautomer canon + IK block1; train inchikey14 skips tautomer step (1.82% differ). Check any dedup/match using raw inchikey14.
- Noise (762779): pure-noise +0.005 occurs ~45% on 125-mol public; treat <0.01 as undecided.
- Toshiko (755089): biosynthesis-like X+M->Y proposals beat MC graph generation; blaise (753400): 65 biotransformation rules, 2 steps, truth generated 46% but ranks poorly.
- Antriksh (749412): "insert alternative engine top-1 at rank 2, never rank 1" gave +0.002 on two bases -> supports K1V-P2 logic.
- No public notebook > 0.511 (12 notebooks at 0.511 on 11-29).

## R1 recall audit (CPU, hosen42/casmi26-r1-recall-audit v2, 2026-11-29)
Leave-out reachability of the true structure (its own key is never used as a parent). Window = ±5 ppm.
| set | n | vt1 (T45 one step, = VT tier) | EXT adds (not vt1) | two-step adds | none |
|---|---|---|---|---|---|
| NP (enveda-np-examples) | 251 | 0.880 | +0.024 | +0.008 | 0.088 |
| E180T (in pool) | 500 | 0.050 | +0.006 | +0.06 | 0.884 |
| E180X (outside pool) | 800 | 0.059 | +0.003 | +0.049 | 0.890 |
Window cost: VT ~1900–3200 candidates per molecule; EXT tier (~22.6M rows) adds ~180–355 per window.
Read: the VT tier already covers ~88% of NP-like leave-outs, and EXT/two-step add only ~3%. Recall beyond the VT tier has a low ceiling. Out-of-pool E180 structures are ~89% unreachable. R2 (does the truth rank once it is in the list?) is running.

## R2 rank simulation (CPU, hosen42/casmi26-r2-rank-sim v1, 2026-11-29, 7295 s)
The true structure of every probe was injected as a VT extra tier, so the truth is always in the window. Probe keys were masked in the pool. Probe spectra: 413 molecules, 1317 spectra. Run A = vt0 + truth. Run B = A + EXT background (289k rows, window median 2145 -> 2739).
| group (R1 class) | n | A top1 | A top8 | A in top-50 | A MRR | B top1 | B in top-50 | B MRR |
|---|---|---|---|---|---|---|---|---|
| NP/vt1 | 220 | 0.036 | 0.114 | 0.241 | 0.065 | 0.032 | 0.236 | 0.061 |
| NP/none | 22 | 0.227 | 0.636 | 0.818 | 0.407 | 0.227 | 0.727 | 0.394 |
| NP/ext1 | 6 | 0.167 | 0.5 | 0.667 | 0.288 | 0.167 | 0.667 | 0.286 |
| EX/none | 143 | 0.14 | 0.343 | 0.462 | 0.202 | same | same | same |
| EX/vt1 | 13 | 0.154 | 0.308 | 0.308 | 0.176 | same | same | same |
Read:
- The bottleneck is ranking, not recall. Even with the truth in the window, NP truths reach the VT top-50 list only 24% of the time (top1 3.6%).
- Adding the EXT background makes the existing truths slightly worse (MRR 0.065 -> 0.061, NP/none in-list 0.82 -> 0.73).
- Decision: do NOT build an EXT or two-step tier. Next lever: VT first-stage scoring (FPNet + lp) and rerank depth.

## R3 rank knobs (CPU, hosen42/casmi26-r3-rank-knobs v1, 2026-11-29, 6693 s) + R2 correction
Setup: one vt_runner run with K 300 and neural scores for all 300 candidates. 16 knob variants were re-scored offline: rerank depth 40–300, neural weight x1/x2/x4, neural only, W_LP 0/0.25/0.5/1, FPNet only.

**ARTIFACT, which also affects the R2 numbers.** The injected truth rows carry lp = vt0 median (-7.67), while window candidates have median lp around -2.6 to -4.3. So the truth is artificially penalised, and on all probes "lp0" looks like a huge win (NP top1 0.037 -> 0.225). This is NOT real. R2's "truth reaches the top 50 only 24%" is biased low for the same reason.

Unbiased subset: truths whose own vt0 copy, with its real lp, was kept (n 33: 25 NP + 8 EX).
| variant | top1 | top8 | in50 | MRR |
|---|---|---|---|---|
| base (W_LP 0.25, rerank 40, weights x1) | **0.152** | 0.303 | 0.424 | 0.204 |
| rerank 100/200/300 | 0.152 | 0.303 | 0.606 | 0.214 |
| neural x2 / x4 | 0.121 / 0.091 | 0.273 | 0.424 | 0.187 / 0.176 |
| neural only (300) | 0.061 | 0.242 | 0.727 | 0.141 |
| W_LP 0 / 0.5 / 1 | 0.061 / 0.121 / 0.091 | 0.273 / 0.273 / 0.242 | | 0.131 / 0.187 / 0.144 |
| FPNet only | 0.061 | 0.182 | 0.485 | 0.116 |
Real truths have high lp (EX/vt1 truth lp percentile 0.95 in the window), so the route prior genuinely helps. The current VT config is the best tested on top1 and top8. A deeper rerank only moves ranks 9–50, which fill [3,8] never uses. No submission candidate comes out of this.
Overall recall-study verdict:
- R1 is valid: VT already reaches 88% of NP leave-outs, and EXT/two-step add about 3%.
- R2/R3 rank levels are biased by the probe lp. On the unbiased subset, the VT knobs are already at their best.
- Recall expansion and VT knob tuning are both closed.

## K1V-P2 / E01 GPU attempts (2026-11-29): all cancelled, nothing submitted
- try1: K1V-P2 v1 ran 11:32–~13:12 UTC, then was cancelled. E01 v2 was cancelled right after its 13:12 push.
- try2: K1V-P2 v2 and E01 v3 were pushed at 14:48–14:50 after the pod-* kernels finished. Both sat queued and were cancelled at ~15:18.
- try3: K1V-P2 v3 (15:19) and E01 v4 (15:24) were again queued and then cancelled before 16:05.
- Most likely cause: the hosen42 weekly GPU quota is exhausted. This is unconfirmed, because the API does not show quota.
- No submission was used. Retry after the quota resets.

## K1V-P2 and E01 results (2026-11-30)
After several cancelled attempts, K1V-P2 v5 started running at 20:21 UTC on 11-29; E01 v5 was pushed at 20:22.
| Experiment | Change | Public LB |
|---|---|---|
| K1V-P2 (ref 59121346) | K1V + VT pmin 2 (VT never takes rank 1) | 0.511 (flat, ties best) |
| E01 (ref 59122649) | K1V + VT neural adduct-balanced spectrum aggregation | 0.509 (hurts) |
Read: P2 ties the best. So letting VT take rank 1 neither helps nor hurts on the public set. E01's aggregation change costs about 0.002.

## Public 0.512 notebooks (2026-11-30)
Three notebooks score 0.512:
- mizeroluckygall/casmi26-parent-spectrum-evidence-layer-by-layer
- dennis6886/casmi26-0-468-balanced-acquisition-evidence
- mathleteutd/casmi26-virtual-nps-neighbour-analogues

All three are alexchilton "board77" 0.511 (lineage B) with only ~6 lines changed in the VT cell:
1. **v80 scorer at 0.15** added to VT NEURAL.
2. **PS "parent-spectrum evidence"**, from the new dataset `ishankarnick/casmi26-vtpid` (vt_pid.npy = the parent pool pid of each tier row). How it works:
   - It applies to VT rows whose pool parent has train library spectra, matched by inchikey14 and adduct ([M+H]+ / [M-H]-).
   - For those rows it computes the greedy modified cosine between the query consensus spectrum and the parent consensus spectrum.
   - The shift is the precursor difference, tolerance 0.02. A minimum of 4 matched peaks is required.
   - The result times w 1.0 is added to the VT score s before the K=50 cut.
   - Config: `'PS': {'w': 1.0, 'minm': 4, 'gate': False}`.

Variants that make no difference: dennis's c1 1.68, and mathleteutd's extra neighbour-analogue candidates at rank 3. Both stay at 0.512.

+0.001 is about one molecule, so it is noise-level. It is still a genuinely new evidence source (analogue spectra) aimed at the VT ranking bottleneck.

## 2026-12-01 — PS (parent-spectrum evidence) port: 4 submissions (user-approved "ajke total 4 ta")
| run | change vs K1V (0.511) | ref | public |
|---|---|---|---|
| K1V-PS (casmi26-k1vps-u509 v1) | + mizero 0.512 VT cell: PS w1.0, gate False, v80 0.15 | 59168525 | **0.511** |
| K1VPS-G (casmi26-k1vpsg-u509 v1) | PS w1.0, gate True | 59168801 | 0.510 |
| K1VPS-W2 (casmi26-k1vpsw2-u509 v1) | PS w2.0 | 59169050 | 0.509 |
| P512 (casmi26-p512-copy v1) | exact copy of public 0.512 (mizeroluckygall), outputs stripped | 59169939 | **0.512** (new team best) |
Takeaways: PS on our K1V base = flat (0.511); gate on hurts (-0.001); w 2.0 hurts (-0.002). Exact copy of public 0.512 reproduces 0.512 -> its +0.001 comes from the board77 base + v80 + PS combo, not PS alone on K1V. Team best now 0.512 = hosen42/casmi26-p512-copy v1.

## 2026-12-01 — 0.513–0.515 public audit + P515 runs (user approved 3 submissions today)
Code audit (cell SHA): ozertuu 0.513 = dfenglei p514 0.514 = kozykappa 0.514 (identical code) -> 0.001 = noise.
exp355 (0.514) = our K1V (0.511) + NPF cell (ranks 2-25 only) + ICE/GL cell (wheel install failed in commit, 0 reorders; hardened h1n1 version: 11 reorders, 0 rank-1 swaps, same score). VT cell/files byte-identical to K1V. => +0.003 most likely from NPF (we never had NPF on K1V).
exp356 (0.514) = exp355 + NPX 0.38 + NLC (rank1 off). dennis 0.515 = exp356 + 'corroborated_challenger' documentation overlay (PubChem/LOTUS, scale 1.35) -> +0.001.
| run | change | slug | public |
|---|---|---|---|
| P515 | exact copy of dennis 0.515 | casmi26-p515-copy | NOT submitted (user already submitted the dennis copy 14:44 UTC) |
| P515-NPF50 | NPF lambda 0.35 -> 0.50 | casmi26-p515-npf050 | ref 59215865 | **0.496** |
| P515-OV2 | doc overlay scale 1.35 -> 2.0 | casmi26-p515-ov2 | ref 59216281 | **0.492** |
Gates: OURS BUNDLE READY, neural rerank 3 scorers, merge failures 0, VT kmax 1, [npf] gate_ok true, overlay corroborated_challenger. Builder: work/tools/build_p515.py.
RESULT 12-02: user-submitted exact copy of dennis notebook (current version v7, 'corroborated_challenger' overlay) = 0.497 (NOT 0.515). NPF50 0.496, OV2 0.492.
dennis kernel has 7 versions (12-01 02:37-04:18 UTC): v2/v3 no overlay; v4 'documentation', v5 'formula_consensus', v6 'source_agreement' (rank-1 locked) + NPX 0.38, v7 'corroborated_challenger' (can swap rank 1). bestPublicScore 0.515 belongs to one of v2-v6, not v7 (our copy of v7 = 0.497). Overlay on top of exp356 (0.514) costs ~-0.017; bigger scale (OV2) worse -> documentation overlay HURTS. Lesson: ListKernels scriptVersionId = latest version, not the best-scoring one -> always verify which version scored. Sources: external/public_nb_0512_0515/dennis_versions/v1-v7.ipynb.
| P515V5 | exact copy of dennis VERSION 5 (formula_consensus, NPX 0.35) — the real 0.515 version (v6 = 0.507 per Kaggle page) | casmi26-p515-v5 | ref 59239523 | **0.515** (new team best) |
| P516 | exact copy of public 0.516 shalukumari456 exp375 (v1 of 1) = P512 lineage (board77+VT v80+PS) + NLC + dennis formula_consensus overlay + ICE/GL v2 guarded after overlay; smoke commit | casmi26-p516-exp375-copy | pending |
