# Enveda CASMI26 · EE0_base.ipynb complete code audit and experiment plan

**Source:** attached `EE0_base.ipynb`, 32 cells (17 code cells), 801 KB. SHA-256: `4908ec04d79d9a1518e367837b1c69fb77996649e9b0e647179fed580be8677c`.  All 17 top-level code cells were parsed/compiled, including the 529,460-character embedded source cell 12, its 59-cell frozen notebook, eight embedded helper modules, the physical postprocessor in cell 14, the provenance reranker in cell 17, and the encoded RR8 source/feature files in cell 23. None of the notebook's code cells contains saved execution outputs. This is a static audit, not a Kaggle/GPU execution or a new leaderboard measurement.

**Do not submit the generated `EE0_validation_only.ipynb`.** It is an explicitly modified, source-hash-repinned validation experiment that substitutes labelled training spectra for an artificial test set. The seven separate single-change notebooks in `casmi_single_experiments/` each start from the unmodified attached notebook; no fixes are silently combined.

## 1. Execution order as actually implemented

1. **Cells 5–6** configure CUSTOM (leader w=0.25; secondary w=0.75), locate competition data, and classify `IS_RERUN` using environment variable or an MD5 of all spectrum IDs (`cell_06.py:88–99`).
2. **Cell 12** has embedded SHA-checked helpers (`runner.py`, `export_evidence.py`, `neural_scores.py`, `submission.py`, `ranking.py`, `bundle.py`, `consensus.py`, `outsiders.py`) and a SHA-checked 59-cell frozen baseline notebook. Only the **public** neural bundle is SHA pinned by `MODEL_PINS`.
3. **Cell 13** materializes helpers, installs official RDKit and executes every frozen code cell in `runner.py` subprocess; it exports the frozen final25 plus query spectra, stage evidence and reports. Optional outsider collection is budget-gated.
4. **Cell 15** discovers an alternate private checkpoint, executes frozen pipeline, runs the public neural scorer, then the alternate scorer, blends per-molecule z-scores 50/50 if the second completes, constructs all variants and initially submits CUSTOM. If the second fails, it silently proceeds with public neural features. It saves `submission_control_V2.csv` even though this is actually the selected CUSTOM submission (the filename is misleading).
5. **Cell 16**: `parallax_physical.apply` **reads `variants/submission_V2.csv` explicitly**, NOT the currently selected CUSTOM submission. Cell 21's comparison of `p[0]` with `v[0]` therefore correctly identifies physical-V2 rank-1 promotions when the physical stage runs. This is *not* a false-promotion bug. Time/exception fallbacks can produce different outcomes.
6. **Cell 18** imports an embedded provenance module even though `PROVENANCE=False`; its exception recovery can overwrite the physical result with the CUSTOM control.
7. **Cell 20** prepares v8 mass tables for candidate evidence. **Cell 21** merges physical V2 leaders with CUSTOM secondary order, applies documentary/NP/source heuristics, ranks 2–25 with a mass penalty, then deduplicates and fills via outsider/LOTUS candidates.
8. **Cell 23** applies mass rank-1 guard, then conditionally RR8. Here `RR8=False` in configuration; RR8 runtime `RR8_LIMIT_SECONDS` cannot currently skip any *active* model stage.
9. **Cell 24** unconditionally searches external reference spectra and promotes eligible matches to rank 1. **Cell 25** then applies a positive-vs-negative neutral mass rule. The later APEX and dual-mode overlays can overwrite earlier top-1 decisions.
10. **Cell 27** reads the *final* submission for its last reported layer even when the annotated layer says physical/merge. It is not a trustworthy full intermediate-stage comparison; the generated validation notebook saves real stage snapshots.

## 2. Verified issues and impact, with exact evidence

| Priority | Cell / specific source | Evidence (literal snippet) | Consequence | Exact remedy |
|---|---|---|---|---|
| **P0** | 15:14–41 | `_P('/kaggle/input').rglob('final_model.pt')`; `_src = _hits[0].parent`; `BUNDLE = OURS_BUNDLE` | Scoring depends on the first *unsorted*, non-pinned secondary model file. Another attached checkpoint can silently change the ensemble, or lack of private file can make it public-only. The public model's hashes are verified but this alternate model is not. Very plausible source of score drift; not proven to have happened. | Compare SHA-256 for every `final_model.pt`, private `config.json` and dataset version. Require exactly one *expected* private hash and abort otherwise. |
| **P0** | 15:30–35 + embedded `neural_scores.py:13` | `_s.copy2(_cfg, _dst / 'config_used.json')`; `_s.copy2(_P(base_bundle) / 'config.json', _dst / 'config.json')`; loader reads `config.json` | Private training's `config_used.json` is copied but ignored. If weight architecture/config differs, the model load may fail and public-only neural features remain. | Compare the actual private training config against the scorer's public `config.json`, including `fp_bits`, peak encoder dimensions, metadata and network sizes; pin and use only the configuration *proven compatible* with that checkpoint. |
| **P0** | 15:59–81 | `if score_final_lists(): ...` followed by `BUNDLE = OURS_BUNDLE`, then `score_outside_candidates(needed=True)` | On secondary scorer failure, final25 and outsider score models may disagree. On per-molecule secondary failures, `neural_ok = public_ok & private_ok` silently switches that molecule back to the baseline order. | Fail loudly if alternate scoring was required; ensure `neural_public.parquet`, `neural_ours.parquet`, `neural_candidate_features.parquet` have the same identities and valid flags; use the same selected model policy for outside candidates. |
| **P1** | 18:2–17 | `try: import importlib.util; ... spec.loader.exec_module(module)` then `if not PROVENANCE: ...`; `except: shutil.copy2(... submission_control_V2.csv, submission.csv)` | **Even when provenance is OFF**, a module import/initialization error restores the older CUSTOM control, silently erasing physical V2 promotions. | Don't import the module at all with `PROVENANCE=False`. Single-edit notebook: `provenance_off_import.ipynb`. |
| **P1** | 24:193–218 | mass matching uses `q_prec` window; `if ref[0] != q_mode: continue`; then promotes `ref[5]` directly | Adduct compatibility and **candidate neutral exact mass** are not checked before direct promotion; matching m/z with different adducts can select a wrong structure. APEX runs **after** the v8 mass rank-1 rule. | Mass-consistency gate for references carrying verified exact mass; avoid hard rejection when chemical metadata are absent. Single-edit notebook: `apex_exact_mass_gate.ipynb`. |
| **P1** | 24:214–219 | `new_smis = ([match_smi] + smis)[:25]` | External candidate with the same tautomer-canonical InChIKey14 as a previous candidate can create duplicate scoring identities. A duplicate burns a tail slot, and only exact SMILES duplicates are asserted later. | Replace by K14-based unique list, preserving the external winner. Single-edit notebook: `apex_metric_identity_replace.ipynb`. |
| **P1** | 21:304–312 | `if s and s not in res: res.append(s)` | This **reintroduces metric-identity duplicates** after earlier `seen_k` deduplication. `ENABLE_K14_DEDUP` toggle from cell 5 is never consulted. | Require `_to_k14(s) not in seen_k` in fallback, or return a shorter valid list. Single-edit notebook: `metric_dedup_fallback.ipynb`. |
| **P1** | 25:49–55 | `adduct.map(adduct_masses).fillna(1.007276)` and analogous negative fallback | Unknown adducts get a proton/deprotonation mass **without verification**. Wrong consensus could change rank-1 within the top five. | Exclude unrecognized adducts from a supposedly confirmed neutral-mass consensus. Single-edit notebook: `dual_known_adducts_only.ipynb`. |
| **P1** | 20:24–46 | Per-candidate `Chem.MolFromSmiles(s)` under one outer `try/except` | Any unexpected RDKit exception can cancel **all** mass priors, `MASS_PPM={}` and disable the rank-1 mass rule. | Per-candidate `try/except`, count bad entries and assert mass-table coverage on a full rerun. |
| **P1** | 24:244–249 | `_apex_extlib_overlay()` always runs, unconditionally | Fast commit still scans loaded external spectra and operates on dummy candidates. This may slow the commit and it cannot validate true hidden rankings. | Bypass experimental overlays when `not PIPELINE_DONE and COMMIT_MODE=='fast'`, or report their execution as dummy-only. |
| **P2** | 13:132–150; 16:9–15; 23:68–75 | `TIME_GUARD_HOURS=7.5`; physical budget from 8.55h; RR8 near 8.5h | Possible time-dependent skipped outsider collection, physical stage, or RR8. At the reported normal 4.5h runtime, the first two **should not** trigger; RR8 is currently OFF. Never claim these actually skipped without logs. | Parse `STAGES`, `spectral_parallax_report.json`, `v8_report.json`, and `execution_receipt.json`. Fail an experiment if the compared runs differ in stage completion. |
| **P2** | 5, 21 | `ENABLE_K14_DEDUP=True`, `ENABLE_TAIL_SLOT=True` only assigned in cell 5; no uses later | Dead configuration switches; toggling has no effect. | Either wire them into cell 21 or remove comments suggesting they control behavior. |
| **P2** | 6:97; frozen 30:5 | `TEST_SIGNATURE != '654e030e4173780e945252b4a5adf70b'` | A regenerated visible dummy test with different spectrum IDs can accidentally trigger **full mode during a commit**, even if it is not the hidden scoring rerun. In addition, `bool(os.getenv('KAGGLE_IS_COMPETITION_RERUN'))` treats the literal string `'0'` or `'False'` as True. | Log the signature and official rerun environment. For official baseline preserve current expected rerun behavior; don't use signature mismatch as a proof of hidden truth. |
| **P2** | Notebook metadata | `kaggle.accelerator='nvidiaTeslaT4'` but `kaggle.isGpuEnabled=false` | Contradictory metadata. Does *not* prove GPU disabled at hidden execution, but it requires checking actual `nvidia-smi` and preflight logs. | Compare Kaggle runtime logs, not metadata alone. |

### Explaining the ambiguous 0.483 results

The notebook has **no recorded code-cell output** and no attached hidden execution logs. Therefore neither a scored `0.487` baseline in this exact copy nor a reproducible `0.483` rerun can be established from the file alone. The strongest local hypotheses are secondary-model selection, checkpoint config mismatch, altered attached dataset versions, stage rollback and completion differences. To rule them out, record on both kernels: public and alternate `final_model.pt` hashes, effective `config.json` hash, every attached dataset version, `neural_ok` coverage per molecule, stage receipts, `submission.csv` SHA, `merge_report.json`, `apex_extlib_audit.json`, and GPU status. Use `casmi_parity.py` and compare its two JSON results.

## 3. Offline validation: precise workflow

The original `COMMIT_MODE='smoke'` does **not** validate ground truth: it processes only 12 visible dummy molecules. A valid labelled pseudo-test requires actual train rows as query spectra, completely excluded from `train.parquet` used to build the live reference-spectrum cache, plus a fabricated `sample_submission.csv` and custom path resolution in *both* outer and frozen source. The generated `EE0_validation_only.ipynb` already makes these path/receipt/snapshot edits and repins the frozen SHA, but leaves the scoring algorithms unchanged.

**Run commands on a Kaggle offline GPU runtime with all original public assets attached** (not in the 3-minute dummy commit):

```bash
# Before starting, install the already-attached competition RDKit 2026.03.3 wheel offline.
# First: create labelled, roughly test-like held-out molecules, pseudo test and filtered train.
python casmi_audit.py prepare \
    --comp /kaggle/input/competitions/enveda-CASMI26-molecule-id-mass-spectra \
    --output /kaggle/working/casmi_val_comp --n 120 --seed 2026

# Optional: rebuild the generated validation notebook yourself from your exact EE0 copy.
python casmi_audit.py patch --source EE0_base.ipynb \
    --output EE0_validation_only.ipynb \
    --validation-dir /kaggle/working/casmi_val_comp

# Next: open EE0_validation_only.ipynb and RUN ALL in a fresh Kaggle GPU session;
# this is a custom full offline validation run, NOT a Kaggle LB scoring run.
# The notebook uses the pinned internal pipeline source, with only validation-path edits.

# Once the notebook finishes, report actual candidate ranks and overlay deltas.
python casmi_audit.py report \
    --work /kaggle/working \
    --truth /kaggle/working/casmi_val_comp/val_truth.csv \
    --output /kaggle/working/casmi_audit_report
```

The `prepare` command prioritizes training molecules whose `ingest_lib` resembles `enveda-np-examples`/natural products and whose instrument resembles Bruker timsTOF, with **at least 2 spectra** and valid metric keys; it stops if fewer than the requested molecules exist. `--allow-non-np` is an explicit fallback, **not** an equivalent test-domain validation. It streams the real train file to remove all chosen InChIKey14 IDs before constructing the pseudo-test. It never uses the labelled dummy `test.parquet` to compute a score.

### Stage report CSV outputs

- `stage_metrics.csv`: MRR@25, top-1, Recall@25, MRR delta versus the previous available stage, rank-1 changes, corrected and broken top-1 decisions, and truths added/lost.
- `rank1_decisions.csv`: every changed molecule ID, previous/next rank, old/new leader, exact per-molecule reciprocal-rank gain.
- `paired_bootstrap.json`: descriptive paired bootstrap 95% CI over held-out molecule IDs.
- `stage_receipts.json`: stage receipts and failure/skip diagnostics, so a seemingly strong result does not hide a fallback.

**Hard limitation:** removing held-out IDs from the runtime train-spectrum cache does **not** remove target knowledge already baked into pretrained neural weights, frozen pool/index tables, or published external libraries. Thus this harness is an engineering/chemistry **regression test** (especially for false APEX promotions and dedup), **not an unbiased hidden-LB estimator**. For independent true generalization, select identities absent from *all* pretrained sources, or retrain/index them in an out-of-fold pipeline. Splits must be molecule/metric-identity-disjoint, never spectrum-row-disjoint.

### Accept/reject protocol

For each one-edit experiment, record number of eligible molecules and actual changed leaders, gain/loss in MRR, rank-1 corrections vs regressions, chemistry support, 2,000-bootstrap paired CI, source/instrument/adduct breakdown, and the model/dataset hash match. **Reject without spending an LB submission** if no eligible molecules, if the original pipeline stages failed, if changes are chemically implausible, or if a key domain's performance regresses. Because this panel is partially training-overlapping via pretrained assets, even positive offline MRR is *not* sufficient for acceptance; the physical mechanism must be coherent.

## 4. Ranked independent single-edit experiments (all derived directly from EE0)

### E1 — APEX verified neutral exact-mass gate (first LB edit, conditional)

**File:** `casmi_single_experiments/apex_exact_mass_gate.ipynb`; **cell 24**. The original external-library match tests ion mode, near precursor m/z and matched-peak cosine but not whether the proposed molecular neutral mass agrees with the query's **identified adduct**. Add `adduct` to `queries[mid]`, mark external references with verified neutral mass (from metadata or MassBank), and before `calc_cosine`:

```python
_ad_mass = {'[M+H]+':1.007276, '[M-H]-':-1.007276,
            '[M+Na]+':22.989218, '[M+NH4]+':18.033823,
            '[M+K]+':38.963158, '[M+Cl]-':34.969402,
            '[M+CH2O2-H]-':44.998201, '[M+HCOO]-':44.998201}
if ref[7] and q['adduct'] in _ad_mass and ref[6] > 0:
    _qm = q_prec - _ad_mass[q['adduct']]
    if abs(_qm-ref[6])/ref[6]*1e6 > 5.0:
        continue
```

Full exact source edits, including the two additional metadata flags, are in `casmi_single_edits.py`. This one edit is a **filter**, not a new candidate generator. Prevents physically impossible cross-adduct source matches from overwriting an earlier correct leader. **Expected change:** 0–several affected hidden molecules; +0.004 for **one** rank-2→rank-1 correction over 125 public molecules, but gains or losses could be zero/negative. **Risk:** medium (reference exact masses may be wrong; known-adduct table incomplete); **runtime:** negligible O(1) per existing reference comparison. **Offline:** stage-APEX paired rank-1 decisions on timsTOF NP panel, plus manually check every rejected match's adducts/masses.

### E2 — APEX metric-identity dedup on promotion

**File:** `apex_metric_identity_replace.ipynb`; **cell 24**. Replace:

```python
new_smis = ([match_smi] + smis)[:25]
```

with an order-preserving scan that starts from `match_smi` and retains only the first stereochemistry-stripped, tautomer-canonical InChIKey14 identity (the variant contains full code). Direct effect: a new external reference cannot occupy a rank-1 slot **and** leave an identical scoring identity occupying another slot. **Expected:** 0–small positive; +0.001 requires corrected rank ordering or newly usable tail coverage, so an unconditional improvement is not assured. **Risk:** low assuming exact competition RDKit; **runtime:** approximately O(25) RDKit metric-key conversions per promoted molecule. **Offline:** count duplicate K14 removed and whether correct structures were lost or moved up.

### E3 — Bypass provenance imports when PROVENANCE=False

**File:** `provenance_off_import.ipynb`; **cell 18**. Old behavior: `spec.loader.exec_module(module)` runs before `if not PROVENANCE`. New behavior:

```python
if PROVENANCE:
    # existing import + run + fallback block
    ...
else:
    PROVENANCE_REPORT = {'status': 'disabled_no_import'}
```

The generated notebook preserves the old active path inside the `if`. **Expected:** zero if module always imports; potentially one/multiple recovered physical rank-1 improvements if import failure previously triggered fallback. **Risk:** extremely low; **runtime:** slightly lower. **Offline:** inject an import failure with `PROVENANCE=False` and verify `submission.csv` SHA is unchanged after this cell; compare to original rollback.

### E4 — APEX two-spectrum independent support gate

**File:** `apex_two_spectra.ipynb`; **cell 24**. Replace `for q in q_list:` by `for _qi,q in enumerate(q_list):`, track `_replicates[ref[5]].add(_qi)` for a >=4-peak, cosine >= `max(0.75, TAU-0.10)` reference hit, and change the final promotion condition to include:

```python
and len(_replicates.get(match_smi,set())) >= 2
```

A spectacular single noisy spectrum no longer overwrites an otherwise strong leader. **Expected:** 0–several protected/cancelled promotions; **risk:** medium–high because a genuine molecule measured once will lose a true promotion. **Runtime:** effectively unchanged; **offline:** stratify source and number of independently measured spectra, compare previously promoted candidates with 1 vs 2+ support. Do not score unless precision improves more than recall falls.

### E5 — Only recognized adducts in dual-mode mass guard

**File:** `dual_known_adducts_only.ipynb`; **cell 25**. Replace:

```python
pos = g[g['ionization_mode'] == 'positive']
neg = g[g['ionization_mode'] == 'negative']
```

with:

```python
pos = g[(g['ionization_mode'] == 'positive') & g['adduct'].isin(adduct_masses)]
neg = g[(g['ionization_mode'] == 'negative') & g['adduct'].isin(adduct_masses)]
```

Unknown adducts no longer receive silently guessed proton/deprotonation masses. **Expected:** zero if all hidden adducts recognized; possible benefit if wrong mass guards previously demoted correct leaders. **Risk:** very low for physical validity, but can lose a truly useful guard for an unlisted adduct. **Runtime:** negligible. **Offline:** print unknown adduct frequencies, evaluate guard changes only on recognized pairs.

### E6 — Final-layer K14 dedup must stay deduplicated

**File:** `metric_dedup_fallback.ipynb`; **cell 21**. Replace the fallback's:

```python
if s and s not in res:
    res.append(s)
```

with:

```python
if s and s not in res:
    _key = _to_k14(s)
    if not _key or _key in seen_k:
        continue
    seen_k.add(_key)
    res.append(s)
```

This fixes an internal invariant rather than generating new candidates. **Expected:** generally zero direct MRR, but prevents loss of effective unique candidate slots and makes later overlays safer. **Risk:** low; a list may have fewer than 25 candidates (valid). **Runtime:** tiny. **Offline:** compare unique K14 count before/after and detect cases where a true identity moves within top25.

### E7 — Restrict low-evidence natural-product leader promotions

**File:** `np_high_precision_gate.ipynb`; **cell 21**. Old condition:

```python
nr_r < nr_l and np_r == 1 and np_l == 0 and (sc_r > sc_l + _np_margin)
```

New condition adds:

```python
and br_r <= 3 and m_lib < 0.65
```

NP membership by itself is a prior, not spectrum-specific proof. Restricting high-stakes rank-1 swaps to well-supported base candidates reduces speculative rescues. **Expected:** 0 or more cancelled promotions, with unknown net MRR; **risk:** medium–high, because some correct NP promotions are blocked. **Runtime:** negligible. **Offline:** enumerate every previous NP promotion, whether its leader was correct and if the rule would allow it; if no false promotions are removed, reject.

### Higher-ceiling experiments that must be trained and calibrated before LB tests

**A. Gated LightGBM LambdaRank on stage features.** Use the labelled molecule-disjoint pseudo-test framework to generate training candidate-level features (`baseline_rank`, neural rank/public+private score, `library_max`, `main_rank`, `engine2_rank`, `pubchem_rank`, `ice`, `gl`, `MASS_PPM`, spectral prior, NP/doc prior and fragment delta). Train on genuine **out-of-fold** stage features with a LightGBM `lambdarank` model and `lambdarank_truncation_level=25`; hold out different source and scaffold groups for calibration, save `booster.txt` and feature schema into a private, appropriately licensed Kaggle dataset. Inference should apply **only to rank-1 candidates among existing top 5**, with an independently calibrated probability/margin gate, preserve rank 2–25 by default and require unchanged candidate identities. **No fixed expected improvement:** offline anti-concordance already exists and a model trained on the precomputed training-overlapping features would be misleading. **Runtime:** inference seconds to minutes, training is separate offline. **Not supplied as a ready-to-submit one-edit notebook because no out-of-fold training features or verified booster are attached.**

**B. Same-formula physical-fragment reranking.** RR8 is disabled and earlier retrains lost LB points. Before trying a new forward fragmentation model, audit the existing `spectral_parallax_audit.csv` plus `frag_rescore` evidence. Build a feature only from measured fragment support at **distinct collision energies and correctly identified ion modes**, calibrate among formula-identical isomers and test as a strict confidence-gated swap within the top 3. Extra model weights require an offline trained, license-compliant private dataset and a stage-completion budget. Don't relabel this as a tested improvement.

**C. Candidate-pool expansion.** Before adding new databases, measure candidate coverage versus ranker error. The notebook already attempts PubChem, LOTUS, outsider and DREAMS-NP backfill. New candidates can enter only if source files and licenses are verified offline; promote them to top 25 only with mass, adduct and fragmentation support. Simply adding more candidates is not a reliable LB strategy.

## 5. Deployment / scoring protocol

1. Capture the existing **exact-copy** control's Kaggle dataset versions, private model SHA and hidden rerun receipts using `casmi_parity.py`. If the unmodified copy truly scores ~0.483, don't attribute gains to the original public 0.487 until hashes/stages match. No `COMMIT_MODE='fast'` score is informative.
2. Build the validation pseudo-test once and reuse the same `val_truth.csv` and train cache across all experiments. The two raw paths/Source SHA are changed **only** in the custom validation notebook. Record failure rates and source-domain stratification; check that all actual `IS_RERUN` stage receipts and competitor-specific asset hashes match.
3. Test one single-edit notebook at a time. Score and inspect affected molecules locally with the stage report. For a baseline 0.487, a public lift of 0.001–0.003 is plausible from one net good high-ranking move; on ~125 molecules, one rank-2→rank-1 change contributes about +0.004, with smaller changes possible from non-top1 ranks. None is guaranteed.
4. **First improvement submission (conditional): `apex_exact_mass_gate.ipynb`** once its mass metadata have been verified on the NP panel and the 0.487 control setup is reproduced. This attacks an identifiable violation of mass/adduct chemistry *after* earlier safeguards rather than increasing the weight of a neural model whose offline improvements have already transferred badly.
5. Combine individually positive effects **only after** both are positive on the same immutable control and still positive as a paired combined replay: APEX exact-mass gate + metric-identity replacement; provenance-off import protection + K14 fallback protection; dual known-adduct handling + APEX mass gate; only then consider multi-spectrum gating or NP promotion restriction. Retest full pipeline because the later overlay can undo an earlier rank-1 change.

**Run status:** Code inspected and validation/report scripts syntax-tested; the report MRR/rank1 accounting was regression-tested on 3 synthetic labelled molecules. The real competition Parquet files and attached Kaggle external datasets were **not** present in this container. Consequently no Kaggle stage completed here and **no offline or public LB performance change is claimed**.
