# X531 pipeline anatomy: where each hidden molecule's final order is decided

Notebook: `experiment/X531_s531.ipynb` (= `external/nb_0531/sanpier531.ipynb` public 0.531 with the 6P fusion lams x2; public LB 0.532).
Run logs: `experiment/runs/X531_submit/log.txt`, `XG2_submit/log.txt`, `X4_submit/log.txt`. This is a read-only analysis: nothing was run.

**Line references.** `cNN:L` means *decoded* cell NN, line L. Packed cells (lzma/b85 `V66AG`, zlib/b64 `_E160_CELL35_Z`, `_VT_FILES`,
`MODULES`/`FROZEN_B64`) were decoded with the snippet in the Appendix. Decoded copies from this session are in
`/private/tmp/claude-501/s/755875206587/scratchpad/x531/` (`cNN.py`, `mods/*`), but that folder is temporary, so regenerate them with the snippet.
Module files: `mods/parallax_physical.py`, `mods/consensus.py`, `mods/vt_core.py`. `gl_fuse.rerank_multi` is at
`external/datasets/v4g_icegl_docs/casmi26-glacier__gl_fuse.py:94-139`.

---

## 0. Executive summary

1. **The rank-1 order is decided in three places**, depending on the molecule's group:
   - **Weak group** = all spectra positive, `library_max < 0.825`, and ExtLib left rank 1 alone (`c37:20`). The **STRAT** cell (`c38`)
     replaces these lists with the `submission_pre_overlay.csv` snapshot (`c35`). That snapshot is taken *before* the e160 cell, so FC,
     AN2 and the 6P fusion are **all undone** for this group. VT and the VT-x-analog agreement step act only on non-weak lists
     (`VT_RULE strat='notrestpos'`, `c33:7,118-120`). For weak lists, the final order is therefore the output of the 0.50x stack:
     frozen pipeline → consensus → merge/V8 → N1C → … → E180X (`c14`–`c24`).
   - **Non-weak group** (any negative spectrum, OR `library_max ≥ 0.825`, OR ExtLib moved rank 1). The last movers of rank 1 are
     e160 **formula consensus** (FC; a rank 2–4 candidate can take rank 1, `c36:63-66,736`) and then the **C2 arm-a neural swap** (`c39`).
   - **C2 arm a has the last word on rank 1 for every list.** It runs after STRAT and acts only on lists with no ICE or GL score
     ("ICE-blind" lists) where `library_max < 0.825`. It fires on at most 15 lists (`c39:20,125,128,244`).
2. **The 6P isomer fusion can never change rank 1.** KEEP1 is unconditional (`c36:818-823`). The fusion permutes candidates only
   inside same-formula groups and puts them back into the same slots (`gl_fuse.py:115-138`). It acts only on non-weak lists, because STRAT
   undoes it on weak ones. Its ICE/GL lams matter only where ICE or GL scored, and ICE/GL cover only positive `[M+H]+`/`[M+Na]+` spectra
   (`iceberg__fuse.py:54`, `c36:117-134`).
3. **Why lam x2 helped and x4 hurt (arithmetic).** In a two-member same-formula group, every z-score is ±0.707. The lower candidate
   overtakes the upper one only if (weight agreeing) − (weight disagreeing) > 1. With x1 lams (Σλ = 1.0), even a unanimous vote only
   *ties*, and the tie keeps the current order (`gl_fuse.py:134-136`). **At x1 the fusion therefore never swaps a pair.** At x2
   (Σλ = 2) a swap needs more than 75% of the weight to agree. At x4 (Σλ = 4) it needs only 62.5%. The LB pattern (+0.001, then
   −0.005) says the pair swaps backed by 62.5–75% of the weight are net wrong.
4. The 12 visible molecules in the commit run tell us almost nothing about the hidden run. All 12 are library-protected
   (`n_lib_protected 12`). E180X moved rank 1 on 10 of them because their leaders were in the e180 synthetic library, so the visible set
   is probably synthetic. AN2 is commit-disabled. C2 is a dry run with its guard open.
5. **All the "flat" tweaks have a tiny effective domain**: the gate, cap 25 and lib_tau each act on a few hidden molecules. The public LB
   has about 125 molecules, and memory records that the public LB is about 125 molecules and that pure noise gives +0.005 in 45% of
   resamples. A Δ of 0.001 is about **one molecule moving from rank 3 to rank 2** on the public split.

---

## 1. Ordered stage list

Abbreviations: **CS** = can change the candidate set; **R1** = can change rank 1; **R2+** = can reorder ranks 2–25. The "lib" column gives
the library guard on rank 1: `library_max ≥ τ` freezes rank 1 in that stage. Session limits are measured from `NB_T0`; Kaggle's hard limit
is 9 h.

| # | cell | stage | reads → writes | CS | R1 | R2+ | gates / budget |
|---|---|---|---|---|---|---|---|
| 0 | c01 | Config | – | | | | `VARIANT=CUSTOM (w_top .25, w_mid .75)`, `LIB_HIT_GATE .78`, `MASS_*`, `EXTLIB_TAU .80 / TIER2 .72 / LIB_TAU .90`, `N1C_*`, `P5/FR/APRIOR/UNIQ/NPX/E180X` session guards 8.0–8.8 h, `TIME_GUARD_HOURS 7.5` (outsiders) |
| 1 | c02, c06, c07 | Session, pinned sources, stage machinery | writes `p2s_code/*.py`, `frozen_0465.ipynb` (SHA-pinned) | | | | IS_RERUN = test signature ≠ visible one (`c02:120`) |
| 2 | c09 → runner.py | **Stage 1: frozen public 0.465 pipeline** (dmitriigluzdov/canqiang E006): Engine 2 (two rankers), PubChem channel + popularity prior, Engine 1 (v4n FPNet + LightGBM rankers), GLACIER+ICEBERG, gated PubChem merge, two-engine RRF fusion (α .6, k 3), metric audit + safe tail, metric-identity fusion, fragment gap, window-40 overlay, Engine 2 rank-2 placement | test.parquet, train.parquet, datasets → `submission_baseline0465.csv`, `frozen_candidate_evidence.parquet` (library_max, main/engine2/pubchem ranks, ice/gl), `e004_candidate_inputs.json` | **yes (main source)** | yes | yes | Commit: 12 smoke molecules (`frozen f29-f30`). No explicit budget (20.4 min for 12 molecules in commit). |
| 3 | c09 + neural_scores.py | Neural scorer ×2: public `casmi-spectrum-model-v1` + "ours" v80; z-scored 50/50 ensemble (`c09:63-80`) | evidence → `neural_candidate_features.parquet` | | | | refuses to fall back to the 0.465 output (`c09:61`) |
| 4 | c09 + outsiders.py | Outsider collection (20 per molecule) and neural scoring | → `outsider_neural_features.parquet` | (feeds 6, 8) | | | skipped past 7.5 h |
| 5 | c09 + consensus.py | **Consensus variants**: rank 1 = leader of `1/(k+b)+0.25/(k+n)`; ranks 2+ by `1/(k+b)+0.75/(k+n)` (CUSTOM) | → `variants/submission_{V0..V4,CUSTOM}.csv`, `submission.csv`=CUSTOM | | yes | yes | Asserts that V1 equals the public 0.466 file. `rescue=0`, so the set is unchanged. |
| 6 | c10 + parallax_physical.py | **Parallax / physical**: fragment + neural consensus on the **V2** file. Rank-1 swap from ranks 2–6 (same formula, frag margin ≥.095, energy votes ≥.70, neural ≥ .23 sd, …), ≤2 adjacent swaps in ranks 2–11, tail slot 25 from outsiders | V2 → `submission.csv` (physical-on-V2), `spectral_parallax_report.json` | slot 25 only | yes | yes | `library_max < .87` for the rank-1 move (`parallax_physical.py:107`); `min(1500 s, 8.55 h − elapsed)` |
| 7 | c11/c12 | Provenance reranker | – | | | | **disabled** (`PROVENANCE=False`) |
| 8 | c13 | **Merge ("variant M") + DocPrior + K14 dedup + V8 mass** | physical-V2, V2, CUSTOM → `submission.csv`, `merge_report.json`, `v8_report.json` | dedup refill from CUSTOM/V2/outsiders/LOTUS | yes: keeps parallax's rank-1 move only where the V2 and CUSTOM leaders agree (`c13:81-96`); old leader pinned to rank 2. **V8 mass lead** (`c13:451`): leader > 5 ppm off and lib < .90 → first of ranks 2–3 within 3 ppm becomes rank 1 | yes: `1/(3+b)+.75/(3+n)+.12·pop/20+.12·spec(lib-hit)+.12·NP + mass penalty` (`c13:104-122`) | `NP_PROMO_MARGIN=None` → no NP promotion |
| 9 | c14 | **N-1c omni-adduct molecular network** (within-test modified cosine ≥.60, ≥6 peaks) | → `submission.csv` (`submission_pre_n1c.csv`) | | yes if lib < .90 (+ mass guard) | yes | `lib_shield .90` (`c14:137`); no budget |
| 10 | c15 | **N-1c D-L1** (train.parquet anchors, 2-step) | → `n1c_dl1_audit.json` | | **no** (`_dl1_lock_rank1`) | yes | 1800 s budget. **The session guard is dead**: `SESSION_START` is never defined, so elapsed is always 0 (`c15:421`). |
| 11 | c16 | Dual-mode ([M+H]+/[M−H]−) mass sync | | | no | yes (demote) | 3 ppm |
| 12 | c17 | **APEX ExtLib** (GNPS-full + MassBank, NIST rows dropped) | writes `submission_pre_apex_extlib.csv` | **yes** (inserts the library SMILES) | **yes**: cos ≥ .80, k ≥ 4, ≤15 ppm → the match takes rank 1 | yes: tier-2 [.72,.80) → rank 2 | skips lists with lib ≥ .90 (`c17:431`). **This rank-1 change also defines the weak group.** |
| 13 | c18 | **P5 tail** (Engine 1 rerun, "transformable-first" recall) | | **yes** (ranks 3–25) | no (ranks 1–2 locked) | yes | 5400 s, session 8.0 h |
| 14 | c19 | **FR 3-25** FRNet fragment reranker (w 3.0) | | | no (keep 2) | ranks 3–25 | 2400 s, session 8.2 h |
| 15 | c20 | **APRIOR** adduct-pattern prior (LightGBM, trained in-notebook) | | | no (KEEP1) | yes | 1500 s, 8.65 h |
| 16 | c21 | **UNIQ** test-set uniqueness (duplicate rank-1 claimants) | writes `submission_pre_uniq.csv` | | yes (demote/sink rank 1) | yes | 1800+1200 s, 8.75 h |
| 17 | c22 | **NPX** NP-likeness (LightGBM) | | | yes: leader p < .02 and not in table → first alternative in ranks 2–5 with p > .60 (`c22:205`) | yes | 1200 s, 8.72 h |
| 18 | c23 | **NPF** NP family prior | | | no | yes | – |
| 19 | c24 | **E180X** synthetic-library demotion | | | **yes**: a tier-A leader sinks (`c24:79`) | yes | 900 s, 8.80 h |
| 20 | c31/c32 | **Analog channel** (V66AG analog_ranker3, `ANALOG_MODE='dump'`) | → `analog_cands.json` only | no (dump) | no | no | skipped past 6.5 h; loop cap 2700 s; stops at 7.25 h. Runs on **all** test molecules, even in commit. |
| 21 | c33 | **VT virtual NP tier** (single-step derivatives; FPNet fold0 + 3 neural scorers + route prior + parent spectra) | writes `submission_before_vt.csv`, `vt_lists.json` | **yes** | **yes** (one insert, c1 = 1.5 for rank 1) | fill: 8 new candidates at ranks 3–10 | **only on non-weak (`notrestpos`) lists**; budget `min(6000, 8.75 h − elapsed − 900)`; skipped if < 600 s are left |
| 22 | c34 | **VT × analog agreement** (re-merge with a bonus) | writes `submission_before_agree.csv` | yes | yes | yes | only where VT acted; analog direct < .80 |
| 23 | c35 | Snapshot | → `submission_pre_overlay.csv` | | | | **STRAT's restore point** |
| 24 | c36 | **e160 (4) FC**: vanilla formula consensus (`w_spec=0`) | → `submission_pre_e160.csv` | | **yes**: rank 2–4 → rank 1 (`c36:63-66`) | yes | **no lib guard on the order** (`_lib_protected_mids` is only counted, `c36:286-296`) |
| 25 | c36 | **e160 (4.5) AN2**: top analog inserted at **rank 2** | | **yes** | no | yes | **rerun only** (`c36:311,328,763`): direct < .80, pred ≥ −.5, top 50% by pred |
| 26 | c36 | **e160 (5) ICEBERG + GLACIER** on same-formula groups (H1N1: GL uses real `[M+H]+` or an NH4/H2O proxy) | `ice_work/`, `gl_work/` | | | | budget `min(1500, max(120, (left−360)·.45))` per model in rerun, 240 s in commit (`c36:778`) |
| 27 | c36 | **e160 (6) 6P fusion, KEEP1** | → `submission.csv`, `_C2_E160_STATE` | | **no** | **same-formula groups only, same slots** | lams ×2: ICE+GL `.50,.50,.44,.20,.20,.16`; one of the two `.68,.52,.28,.28,.24`; neither `.96,.44,.32,.28` (`c36:809-816`). Skipped if < 240 s are left (`c36:212`) |
| 28 | c37/c38 | **STRAT** | weak lists ← `submission_pre_overlay.csv` → `submission_pre_strat.csv` | (undo) | (undo) | (undo) | weak = lib < .825 ∧ APEX left rank 1 alone ∧ all spectra positive (`c37:20`) |
| 29 | c39 | **C2 arm a neural rank-1 swap** | `_C2_E160_STATE` + final lists → `c2a_real_audit.json` | | **yes (last word)** | the old leader goes to rank 2 | ICE-blind lists only (`c39:125`), lib < .825 (`c39:128`; open in commit, `c39:244`), a same-formula challenger that **all four** of V10/V9/CP/V11 score above the leader, ranked by the agreed min-z margin, **cap 15** (`c39:20`), start ≤ 8.80 h, abort 8.90 h |
| 30 | c40 | V66AG proof | → `000-v66ag-proof.json` | | | | asserts that analog_cands exists |

Figure and report cells (c03–c05, c25–c30) only read files.

---

## 2. External weights and datasets per stage (sources_S531.json) and eligibility

Eligibility status comes from team memory (host rulings 11-06 and 11-28): third-party weights count only if the training code is public
and the training data is permitted. "?" means not verified here.

| stage | dataset slug(s) | assets | training code public? |
|---|---|---|---|
| Stage 1 frozen pipeline | dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets; dmitriigluzdov/casmi26-pubchem-popularity-prior; …/casmi26-natural-product-knowledge-table; …/casmi26-natural-product-panel-benchmark; ahmedberatozer/casmi26-iceberg, casmi26-glacier; metric/rdkit-2026-3-3-wheel | v4n engine (fpnet_full1, v4b LightGBM rankers, v3 models, v2 pool), Engine 2 rows, PubChem store, ICE/GL | **No for fpnet_full1, v3 weights and the prvsiyan/megayak Engine 2 rows** (named not-eligible by the hosts on 11-06). ICE/GL msg_all and the popularity prior: yes. |
| Neural ×2 | sanpier/casmi-spectrum-model-v1; kernel popwenman/casmi26-scorer-train-v80 | final_model.pt ×2 | v1: listed as eligible in memory. v80: the kernel output is the training notebook, so yes. |
| Parallax / merge / V8 / N1C / DL1 / dual-sync | competition train.parquet, pubchem-popularity-prior (pool_popularity.csv), LOTUS file if present | untrained heuristics | n/a (no weights) |
| APEX ExtLib | taeyangg4/casmi26-extlib-gnps-full; samartalwar/casmi-2026-spectral-library-massbankharmonized | reference spectra | Data provenance question is open (117 NIST rows are filtered by `EXTLIB_NIST_CLEAN`). |
| P5 tail | attributed-v4g (Engine 1) | as Stage 1 | same risk as Stage 1 |
| FR 3-25 | taeyangg4/casmi26-fr3to25-clean | fr_model.pt | ? (the "clean" variant; check for a training notebook) |
| APRIOR, NPX | train.parquet, np-knowledge-table, np-panel | LightGBM trained **in-notebook** | yes (trained at runtime) |
| UNIQ | train.parquet + FPNet runner (3 models from attributed-v4g) | | FPNet risk |
| NPF, E180X | np-knowledge-table, pool_meta | tables | n/a |
| Analog (dump) | embedded `analog_ranker3.txt` (V66AG, c31); dmitriigluzdov/casmi26-fold-safe-fpnet (fpnet_fold0); casmi26-v3-models fpnet A/B | LightGBM ranker, FPNets | **No for analog_ranker3** (no training code; memory 12-03). fold-safe fpnet: yes. v3 FPNets: no. |
| VT | ishankarnick/casmi26-vt0, casmi26-vtlp, casmi26-vtpid; bgunshui/casmi26-scorer-v2-model (w .125); ishankarnick/casmi-scorer-x1full (w .375); v80 (w .15); fpnet_fold0; v3 models | tier tables, route prior, scorers | **Open questions**: vt0/vtlp have no generator code; bgunshui's licence is unknown; x1full ?; v3 models: no. |
| e160 fusion | jnliang/casmi26-scorer-v10-fwdfrag, v9-fwdfrag, v7-crossphys, v7-xinst, v11-isomercross; ahmedberatozer/casmi26-iceberg, casmi26-glacier; pubchem-popularity-prior (FC catalogue); attributed-v4g (chem.py, pool_meta) | 5 jnliang checkpoints, ICE, GL | jnliang training code: **? (open caveat in memory 12-07)**. ICE/GL: yes. |
| C2 swap | none (reuses e160 member scores) | – | inherits jnliang's status |
| sanpier/catalogue-experiment-saner | not referenced by name in any decoded cell; probably found only by glob as a mirror of the `casmi26-v3-models`/pool layout | ? | ? |

Practical reading: every rank-1 mover after Stage 1, except APRIOR, NPX and the heuristics, depends on at least one asset with an open or
negative eligibility status.

---

## 3. Control points (where a new scorer can be plugged in) and who has the last word

### 3.1 Last word on rank 1, by group

```
weak (all-positive ∧ lib<.825 ∧ ExtLib left rank 1):
   ... E180X (c24) -> [VT/agree skip] -> snapshot c35 -> (e160 runs, then is undone by STRAT c38) -> C2 arm a (c39)
   last effective movers: NPX (c22), UNIQ (c21), E180X (c24), then C2a only if the list is ICE-blind with an isomer
non-weak:
   ... E180X -> VT insert (c33) -> agree (c34) -> e160 FC (c36:736) -> [AN2 rank 2] -> 6P KEEP1 (rank 1 locked) -> STRAT keeps -> C2 arm a (ICE-blind only)
   last effective movers: FC (rank 2-4 -> rank 1), then C2a for ICE-blind non-lib lists (mostly negative-only spectra)
```

**Stages after the fusion that can overwrite fusion changes:** (1) **STRAT**, which reverts the whole fusion cell on every weak list.
(2) **C2 arm a**, which moves one candidate to rank 1 and shifts the old leader to rank 2, so it can undo a fusion reorder of rank 2 on
ICE-blind lists. Arm a, however, only selects ICE-blind lists, and those were fused by the four-model `neg_lams` branch rather than the
ICE/GL branch. Nothing else runs after c36. c40 only checks files.

### 3.2 Plug-in points ranked by leverage

| plug-in point | scope | can move rank 1? | notes |
|---|---|---|---|
| **A. New arm in c39, or a cell after c39** | every list | yes | This is the only place that is guaranteed not to be overwritten. Copy C2's pattern: dry run in commit, byte-identical fallback, cap. Use the `_C2_E160_STATE` member scores. |
| **B. Inside STRAT (c38)**: choose per molecule between the snapshot and the post-fusion list (or a third list) | weak ↔ non-weak | yes | A group-level switch. lib_tau tests (T80/T85) only nudged its boundary. |
| C. e160 step 6 (KEEP1 branch, `c36:818-823`) | non-weak lists with an isomer group | only via an explicit gated release (as XG2) | Survives only on non-weak lists. Same slots, same formula. |
| D. e160 step 4 FC (`c36:736`) | all lists ≥ 2 (survives only on non-weak) | yes, ranks 2–4 | No lib guard. |
| E. e160 step 4.5 AN2 | non-weak, rerun only | rank 2 | |
| F. VT rule / agreement (c33/c34) | non-weak | yes | `kmax 1`, `c1 1.5`, `fill [3,8]` |
| G. 0.50x stack (c13–c24): NPX gate, UNIQ, E180X, APEX, N1C | all lists | yes | Changes here are **the only ones that reach weak lists**, apart from C2. |
| H. Consensus weights (c01 `CUSTOM`), Stage-1 internals | all | yes | far upstream; everything downstream interacts |

---

## 4. Audit counters from the logs (commit run, 12 visible molecules)

| counter (X531 log) | value | meaning |
|---|---|---|
| frozen merge stats | untouched 12, promoted 0 | 12 smoke molecules; the other 388 rows are the `CCO` placeholder (388 single-SMILES lists in `submission.csv`) |
| PARALLAX | changed_rows 2, top1_changed 0, adjacent_swaps 3 | |
| MERGE | leader_moves 0, ranks_reordered 12, lib_hit_molecules 12 (gate .78) | **all 12 visible molecules have a library hit** |
| V8 mass | penalised 447, lists_touched 394; mass lead moves 0 | 394 includes the placeholder lists |
| n1c-omni | connected 114 of 400 spectra, edges 110, changed 2, top1 0 | the network is built on all 400 *visible* spectra; 114/400 = **28.5% connected** |
| n1c-dl1 | with_neighbours 114, library anchors 389, changed 12, top1 0 | |
| apex-extlib | 0 hits, 0 promotions | visible lists are lib ≥ .90 (skipped) |
| p5tail | molecules_changed 10, inserted 55 (rank 3: 2, ranks 4–10: 14, ranks 11–25: 39), max 11 | about 5.5 new candidates per list |
| fr3to25 | changed 12, moved 198, rank3_changed 7 | |
| aprior | changed 12, top1 0 (KEEP1) | |
| uniq | demoted 0, sunk 0 | |
| npx | changed 9, **top1_changed 1** | |
| npf | changed 3 | |
| e180x | **top1_changed 10**, lead_a 10 | the leaders of the visible molecules are in the e180 synthetic library, so the **visible set is not natural-product-like** |
| analog | dumped 308 of 400 molecules (429 s) | runs on all visible molecules |
| VT | stratum notrestpos 130 of 400; scored 12; changed 12; first insert at rank 1: 3, ranks 2–5: 9 | 130 = 124 any-negative + 6 lib-hit all-positive |
| agree | no_overlap 6 | |
| ICE / GL | 11 of 12 molecules scored, 271 of 293 candidates | |
| e160 | n_lib_protected 12, fc_changed 10, **fc_r1_moved 1**, n_5p_reranked 12, **n_5p_r1_moved 0**, n_pos_fused 11, n_neg_fused 1, AN2 eligible 53 / chosen 26 / inserted 0 (`live: false`) | the lam knobs only touched ranks 2–25 of 12 library-hit lists |
| strat | weak 270, picked 270, changed 0 | 270 = 276 all-positive − 6 lib-hit; the 258 placeholder lists are identical in the snapshot |
| c2a (dry, guard open) | arm a: lists 1, no_isomer 1, eligible 0, **fired 0**; arm b: lists 11, with_isomer 10, eligible 5 | X531 = XG2 = X4: identical counts. XG2's `n_gate_r1` is absent, so the gate never fired on the visible molecules. |

**Commit counters are useless for judging the lam, gate, cap or tau knobs.** All 12 processed molecules are library-protected and
apparently synthetic, AN2 is off in commit, and C2 runs with its guard open.

### 4.1 Hidden-test volume (EXTRAPOLATION)

Assumption: the hidden 400 have the same polarity and adduct mix as the visible `test.parquet`. That gives 276 all-positive, 97 mixed,
27 negative-only; 366 have `[M+H]+`. Public LB ≈ 125–133 molecules (about one third).

- **Non-weak ≥ 124/400 (31%)** from polarity alone, plus all-positive lists with lib ≥ .825, plus lists where APEX moved rank 1. Only these
  lists keep the e160 output (FC, AN2, 6P) and the VT overlay.
- **Where the ICE/GL lams can matter** = non-weak lists with ICE/GL coverage. That is roughly the 97 mixed-polarity lists plus lib-hit
  all-positive lists, where the answer is mostly already at rank 1. Of these, only lists whose answer sits at ranks 2–25 *inside a
  same-formula group* can move. Rough estimate: **about 20–35 hidden molecules, or about 7–12 on the public split.**
- **C2 arm a domain** = ICE-blind (≈ the 27 negative-only lists, plus positive lists whose ICE/GL failed or ran out of budget) ∧ lib < .825 ∧
  isomer present ∧ all 4 models agree. In commit, arm b passed the agreement test on 5 of 10 lists. Estimate: **about 8–14 eligible in the
  hidden set, which is below cap 15.**
- **N1C** reaches about 28% of molecules (from the visible network).
- **P5** inserts about 5 new candidates per list, mostly at ranks 11–25. **VT** places 8 channel candidates at ranks 3–10 on non-weak lists.

---

## 5. Why the tweaks barely move the LB: hypotheses with code evidence

| tweak | result | hypothesis | evidence |
|---|---|---|---|
| **lam ×2 (X531)** | +0.001 | **H1: at ×1 the fusion is inert on two-member isomer groups.** z with ddof 1 gives ±0.707. A swap needs Σλ(agree) − Σλ(disagree) > 1. With Σλ = 1, unanimity only ties, and `tie_eps` keeps the order. ×2 enables swaps with more than 75% weighted agreement, which happen in a few non-weak lists. +0.001 ≈ **one** public molecule moving rank 3 → 2. | `gl_fuse.py:127-136` (docstring L102-105 states the ±0.7071·(1−.5−.5)=0 tie); `c36:150-152` (Σλ = 2.0 asserted); `c36:809-816` |
| **lam ×4 (X4)** | −0.005 | **H2: ×4 lets a 62.5% weighted minority override the upstream rank prior.** The rescorers (ICE/GL/jnliang) are weaker than the rank prior on rank-2 answers, so rank-2 hits get pushed down. Rank 1 is safe (KEEP1), so all the damage is at ranks 2–25. −0.005 ≈ 4–5 public molecules going from rank 2 to 3, or 1–2 going from rank 2 to deep. | `c36:818-823` (KEEP1); X4 log `pos_lams [1.0,…]`, `n_5p_r1_moved 0` |
| lam scaling in general | small | **H3: the domain is small.** STRAT reverts every weak list (≈ 69% by polarity) to the pre-fusion snapshot. Negative-only lists use `neg_lams` (no ICE/GL). Lib-hit lists already have the answer at rank 1. | `c38:26-34`, `c37:20`, `c35`, `iceberg__fuse.py:54` |
| **swap cap 15 → 25 (Y25)** | flat | **H4: the cap rarely binds.** Arm a needs an ICE-blind list (mostly negative-only, about 27 of 400) ∧ lib < .825 ∧ a same-formula isomer ∧ all **four** models agreeing. If eligible ≤ 15, Y25 is byte-identical to X531. Any fires beyond 15 have the smallest agreed margins, so they are closer to 50/50. | `c39:20,125,128,156-157,259` |
| **gated rank-1 release d = 0.2 (XG2)** | flat | **H5: the gate's domain is about empty.** It requires (a) not lib-protected, (b) both ICE and GL scored, (c) the free leader ≠ the KEEP1 leader with the same formula, (d) both raw ICE and GL gaps ≥ 0.2, and (e) survival through STRAT, so the list must be non-weak: in practice **mixed-polarity, non-library** lists. C2 cannot rescue or undo these because they are ICE-covered. The commit gave no signal (all 12 lib-protected). | `work/g524/build_gate.py:25-36`; `c37:20`; `c39:125` |
| **lib_tau 0.80 / 0.85 (T80/T85, STRAT base)** | flat | **H6: the threshold only reclassifies all-positive, APEX-unchanged lists with library_max in [.80,.85).** Those are few, and they have strong library evidence, so the answer is usually at rank 1. The rank-1 difference between groups is then limited to FC moves from ranks 2–4. | `c37:5,20`; `c36:63-66` |
| all of the above | ±0.001 | **H7: noise floor.** The public LB has about 125 molecules. Memory records that pure noise gives +0.005 in 45% of resamples, and +0.001 equals 0.13 reciprocal-rank units, less than one molecule. | memory note (suyuchuan) |
| fusion cannot fix wrong leaders | structural | **H8: every rank-1 error that the fusion "sees" is locked by KEEP1.** Rank-1 changes now come only from FC (prior/mass heuristics) and C2a (ICE-blind lists only). The biggest remaining lever, rank 1 on ICE-covered non-weak lists, has **no active mover** except the 0.50x stack and VT. | `c36:818-823`, `c39:125` |
| time interaction (risk, untested) | ? | **H9: in the rerun, the ICE/GL budget shrinks with session time** (`min(1500, max(120,(left−360)·.45))`). If ICE/GL time out, lists become ICE-blind. That moves them from the 6P ICE/GL branch into `neg_lams` and makes them eligible for C2 arm a, so outcomes can differ between submissions through runtime alone. The D-L1 session guard is also dead. | `c36:777-778`, `c36:806-816`, `c15:421` |

### Implications (no runs proposed here)
- A knob inside c36 step 6 is capped by H1–H3. The real headroom is in **rank 1 of the weak group** (only the 0.50x stack and C2 touch it)
  and in **rank 1 of ICE-covered non-weak lists** (nothing touches it after FC).
- Any new rank-1 scorer should be plugged in **after c39** (control point A) or as a per-molecule choice inside STRAT (B). Its
  hidden-volume counter should be logged so that the commit dry run reports something meaningful. The current commit set is
  library-protected and synthetic, so commit counters will read 0 regardless.

---

## Appendix: decode snippet

```python
import json, re, base64, lzma, zlib
nb = json.load(open('experiment/X531_s531.ipynb'))
for i, c in enumerate(nb['cells']):
    if c['cell_type'] != 'code': continue
    s = ''.join(c['source']); out = s
    m = re.search(r"b85decode\('([^']+)'\)", s)
    if 'V66AG code cell' in s and m: out = lzma.decompress(base64.b85decode(m.group(1))).decode()
    elif '_E160_CELL35_Z' in s:
        out = zlib.decompress(base64.b64decode(re.search(r"_E160_CELL35_Z = '([^']+)'", s).group(1))).decode()
        out = s.splitlines()[0] + '\n' + out          # keeps line numbers = c36:L above
    open(f'c{i:02d}.py', 'w').write(out)
# c06: ast.literal_eval the MODULES[...] / FROZEN_B64 assignments; c08: _physical/_post strings; c33: _VT_FILES (b64)
```
