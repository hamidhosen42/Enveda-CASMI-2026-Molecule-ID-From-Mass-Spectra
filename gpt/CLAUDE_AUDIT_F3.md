# Independent audit of the GX1-GX9 plan and the F3 package (Claude, 2026-12-13 23:15 UTC+6)

Reviewed: `CASMI26_Review.zip` (START_HERE.txt, F3/, mock_results.txt, diagrams) and the chat text. Nothing from the package was
run on Kaggle. `validate.py` was run locally, unchanged, on our real outputs (`fiora_cohort.json` from kernel
`hosen42/casmi26-fio1`, `abcv2_scores.json`, `isdbr_cohort.json`). No GPU job, no submission.

## Verdict

| Item | Verdict |
|---|---|
| F3 idea (FIORA margin + neural votes, rank 2 → 1) | **PASS on accuracy**, small leak-free sample |
| F3 by its own frozen gate (`validate.py`) | **FAIL on bookkeeping**: 1 missing score, change rate 4.0% > 3% |
| `XR5_F3.ipynb` / `F3_cell.py` as written | **Do not submit**: three abort conditions make a silent no-op likely |
| GX8 (ranks 2-10 with FIORA) | **REJECT**, measured |
| GX2-GX7, GX9 | Unbuilt hypotheses; none can be validated and scored before the deadline except as noted |
| Gold (0.554) | Not supported by any evidence we have; silver (0.535) is one public molecule away |

## 1. Notebook integrity (task 1)

`XR5_F3.ipynb` has 43 cells; cells 0-41 are identical to our `experiment/XR5.ipynb`; cell 42 equals `F3_cell.py`. The fast-commit
cell replaces every later cell with `pass` in a commit run, so cell 42 is skipped there too; it runs only in the scoring rerun.
Appending after the proof cell (41) is harmless for scoring. `sources_F3.json` = XR5 sources + `ahmedberatozer/casmi26-fiora-os-v1`.

## 2. Frozen F3 rule on real FIORA scores (tasks 4-5)

Order = XIW3 proxy (top 10 of 516 cohort-C molecules; `proxy_order.json` equals our file). 509 molecules have FIORA scores.

`validate.py`, unchanged: `dev 251, eligible 81, missing 1, changes 10, outcomes {+0.5: 7, 0: 244}, dMRR +0.0139, lower05 +0.0060`
→ dev gate **False** (`missing == 0` fails; `changes <= 12*251/400 = 7.5` fails), so `--confirm` never ran.

Same rule computed by our script (`work/fiora/fio_expected.py 2 0.08 3 <cap> 0.04`), same-formula gate, all 509:

| Variant | Fires | Up | Down | Neutral | FIORA-unseen molecules (204) |
|---|---|---|---|---|---|
| F3, no cap | 22 | 18 | 1 | 3 | 10 fires: 8 up / 1 down |
| F3, top 12 by margin | 12 | 9 | 0 | 3 | 4 fires: 3 up / 0 down |
| F3 without the rank-3 gap | 34 | 23 | 2 | 9 | 11 fires: 9 up / 1 down |
| Our XF3 (rank ≤ 3, 4/4 neural, margin 0.10, cap 30) | 30 | 20 | 1 | 9 | 8 fires: 7 up / 0 down |

Baselines on the same lists (rank ≤ 3): 4/4 neural alone 109 fires, 46 up / 14 down; 4/4 neural where FIORA disagrees 37 fires,
9 up / 9 down. FIORA adds real discrimination on top of the neural votes.

## 3. Flaws in the validation design

1. **Leak not controlled.** FIORA OS v1.0.0 was trained on MSnLib v7 = `ingest_lib == pluskal_ms2` in train.parquet. 305 of the
   509 scored cohort molecules have spectra there. `validate.py` has no seen / unseen split. Only the 204 unseen molecules are
   leak-free for FIORA, and only 23 of them are natural products (0 fires on those 23 for either rule).
2. **"NP non-negative on confirmation" cannot be evaluated.** Cohort composition: dev = 201 np + 50 hold; confirmation = 265 hold,
   0 np. `report(False)` returns falsy for an empty NP list, so the confirmation gate can never pass. All NP evidence is in dev
   (F3 top-12: 5 fires, 3 up / 0 down; XF3: 13 fires, 8 up / 1 down).
3. **Proxy lists.** The cohort lists are FPNet fold-0 top 25 + neural KEEP1 fusion + rule i, not XR5 replays. A fold-safe XR5
   replay on train molecules does not exist (the pipeline's own models saw them). Earlier cohort gains of this size gave 0.532
   (rule i, +0.02) and 0.526 (N3, +0.05) on the public LB. Treat +0.014 as an upper bound.
4. The neural scores in the cohort are Stage-1 CV checkpoints that never saw these molecules (out-of-fold: yes).
5. Scaffold-disjoint and timsTOF-only subsets were not computed (unknown, not passed).

## 4. Code defects in `F3_cell.py` (task 7), with fixes

| # | Defect | Effect | Fix (as implemented in our `work/fiora/fio_block.py`) |
|---|---|---|---|
| 1 | `if not changed or len(changed) > 12: return` | More than 12 qualifying lists → **no swap at all**. On the cohort 22 lists qualify (≈ 17 per 400). | Sort by FIORA margin, keep the top `CAP` |
| 2 | `_f3_win` does `float(d[x])` for all three candidates; a `None` score raises | **One unscorable candidate (unsupported element, charged species) aborts every swap.** `validate.py` counted 1 missing-evidence molecule in the dev half | Skip that list only; leader unscored → no fire on that list |
| 3 | `lib.get(m, nan)` + `0 <= lib < .825` | A molecule without a `library_max` row never fires. Arm a and rule i treat a missing value as 0.0 | `lib.get(m, 0.0)`; guard only when `>= 0.825` |
| 4 | Requires 3 candidates and 3 distinct keys | Two-candidate lists can never fire | Rank-3 gap only when rank 3 exists and has a score |
| 5 | Gate in `validate.py`: `changes <= 12*n/400` and `missing == 0` | Rejects a rule with 7 up / 0 down | Report precision and CI; cap handled in the cell |

Not defects: subprocess isolation, CPU device, pure-python wheels with a `fastobo` stub, energy fallback 35 eV, time guard,
atomic replace, byte check of the pre-F3 file. Runtime is safe: our Kaggle CPU smoke of the same model took 34 s setup + 44 s
scoring for 103 lists (714 predictions, 0 errors).

Net: as written, the package most likely leaves `submission.csv` unchanged and scores 0.532, which would tell us nothing.

## 5. Provenance (task 6)

FIORA code: BAMeScience/fiora, MIT, commit pinned in the Kaggle dataset's SOURCE_MANIFEST. Weights `fiora_OS_v1.0.0_state.pt`:
params say `version FIORA OS v1.0.0`, `training_library MSnLib v7` (asserted at load). MSnLib is CC BY 4.0; no NIST. Training
code is in the public repo. Open points: the dataset's licence marker is "Other", no separate weight licence is stated, and we
did not hash the checkpoint against the GitHub release. At least one team at 0.543 discloses the same dataset.

## 6. The other arms

| Arm | Assessment |
|---|---|
| GX2 cross-energy | FIORA's energy token is HCD eV; 38% of cohort rows had no usable energy. Per-energy "votes" come from one model on one structure, so they are correlated, not independent. It tightens the rule; it adds no new evidence. Low priority |
| GX3 FIORA + ISDB | XIW3 already swaps on ISDB + 4/4 neural (30 cohort fires, 23 up / 2 down). Requiring FIORA as well can only remove swaps; there is little to remove. Expected 0.532 |
| GX4 diagnostic fragments | Needs peak-level FIORA output, new scoring code and a fresh validation. Not feasible to validate tonight |
| GX5 cross-polarity | Coverage on the hidden test unknown; checkable on the cohort, small |
| GX6 pairwise ranker | No out-of-fold feature matrix on real pipeline lists exists. Four earlier learned judges (J1, IJ1, RK1, rp3) lost on real lists or the LB |
| GX7 out-of-list rescue | In-silico insertion scored 0.531 (XIW3I). Our alternative uses **experimental** reference spectra of structures absent from train (5 public libraries, two 0.535 teams mount them); kernel `hosen42/casmi26-xlib` is measuring the false-fire rate now |
| GX8 ranks 2-10 | **Measured: no gain.** K=10, weight 0.5: unseen +0.0003 [−0.003, +0.004]; every K / weight interval crosses 0 |
| GX9 combination | Only if two components pass separately |

Arithmetic in the chat is correct after the START_HERE correction of GX8 (0.0300). The MS-GPT checkpoint and arXiv 2607.23607 were
not verified by us.

## 7. Recommendation

1. Do not submit `XR5_F3.ipynb`. Submit the same idea through the verified block:
   - **XFG** = XIW3 + F3 thresholds (rank 2, ≥ 3/4 neural, margin 0.08, rank-3 gap 0.04, top 12 by margin): cohort 9 up / 0 down.
   - **XF3** = XIW3 + rank ≤ 3, 4/4 neural, margin 0.10, cap 30: cohort 20 up / 1 down.
   Both: local unit tests 8/8; Kaggle CPU parity smoke with the real model (XF3 v1: 30 of 30 expected fires, margin diff 1e-6).
2. Expected public range for either: 0.528-0.540, most likely 0.532.
3. Final picks: keep **XR5** as the anchor (best-of-two means the second pick cannot lower the private result). Second pick =
   the FIORA variant if its public score is ≥ 0.532, otherwise XIW3.
4. Use a slot for the reference-library overlay only if its false-fire rate on the cohort is near zero.
5. No submission to fill quota.

## 8. Addendum (23:25): checks of the package's remaining claims

**Cross-energy consensus (GX2), coverage measured on cohort C:** distinct measured collision energies per molecule
(35 eV fallback excluded): 0 → 243, 1 → 22, 2 → 36, 3 → 54, 4+ → 154 molecules. The rule could act on about half of the lists.
It needs per-energy FIORA scores (the cohort run stored only the mean per molecule), so it needs one more CPU run. The
votes are still one model's predictions for one structure, so they are correlated, not independent evidence.

**Cross-polarity (GX5):** in the cohort run the chosen spectra were [M+H]+ for 467 molecules and [M-H]- for 42; the
selection used one polarity per molecule, so the dual-polarity share was not measured. The hidden test's dual-polarity share
is unknown (the visible test file is a decoy and says nothing about it). Not measured; not recommended tonight.

**MS-GPT / Hugging Face checkpoint (verified 12-13):** `nielsr/MS-GPT-MIST-MassSpecGym` exists, Apache-2.0, a MIST
**spectrum encoder only**, redistributed from FRIGID (Coley group, Apache-2.0), trained for MassSpecGym. arXiv 2607.23607
("MS-GPT", July 2026, v2 October) reports de novo Top-1 10.2% on MassSpecGym and 17.1% on NPLIB1. A de novo generator plus a
LoRA-tuned language model cannot be integrated, validated and scored in the time left. Our earlier generated-candidate inserts
at rank 2-3 (LGA/LGB/LGC, NF1) tied or lost on the LB. Not recommended for this competition.

**Out-of-list rescue with experimental spectra (our GX7 variant), first measurement:** kernel `hosen42/casmi26-xlib` v1
built 651,777 reference spectra of 285,883 structures absent from train (5 public datasets, CC BY / CC BY-SA / CC0; 39
NIST- or in-silico-named rows dropped). On the 516 cohort molecules, 15 had a novel-structure hit with cosine ≥ 0.80 that
is wrong by construction. Inspection: 4 have another formula (a guard on formula / mass consistency with the list removes
them), 1 is the truth itself under another key, the rest are isomers or near-identical spectra. The query spectra of most
cohort molecules come from public libraries, so this rate is not the hidden-test rate; v2 (timsTOF queries only, threshold
and matched-peak grid) is running.
