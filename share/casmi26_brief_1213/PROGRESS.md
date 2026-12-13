# Enveda CASMI 2026: where we stand (2026-12-13 22:40, UTC+6)

## 1. Competition

| Item | Detail |
|---|---|
| Task | Identify small molecules from MS/MS spectra: up to 25 ranked SMILES per molecule |
| Metric | MRR@25 on InChIKey first block (stereo removed, tautomer canonicalised) |
| Hidden test | About 400 molecules, mostly natural products, timsTOF; public LB about 124 of them, private about 276 |
| Format | Kaggle notebook, internet off, 9 h limit, T4 x2 |
| Deadline | 2026-12-14 23:59 UTC (12-15 05:59 local). About 31 h left |
| Submissions left | 4 until 12-14 06:00 local, then 5 more. A score takes 7-8 h, so the last useful submission is about 12-14 22:00 local |
| Final picks | 2. Currently XR5 (ref 59632576) and XIW3 (ref 59765929) |

## 2. Score and rank

- Team best public: **0.532** (XR5, XIW3, XI3 and more than ten other variants all tie at 0.532).
- Public rank 532 of 7,327. 505 teams are strictly above.
- Silver = top 5% = rank 366: needs public **0.535** (0.534 has 424 teams at or above it; ties are ordered by submission time).
- Bronze = top 10% = rank 732: 0.532 is inside it now, but about 1,000 teams share 0.532.
- Gold area: 0.554+. Leader 0.591.
- One public molecule moving rank 2 to 1 is worth about +0.004; a miss to rank 1 about +0.008. So 0.532 to 0.535 is one molecule.
- No public notebook scores above 0.532. Teams above disclose their own models: forward MS/MS models pretrained on
  MassSpecGym and fine-tuned on train.parquet, ISDB in-silico spectra, DreaMS fine-tunes, ICEBERG/GLACIER fine-tunes,
  hard-negative isomer scorers, MIST, msbuddy, FIORA.

## 3. Our pipeline (XR5 = base)

Public 0.531 stack (sanpier) with our changes: frozen 0.465 candidate pipeline (library + PubChem + COCONUT candidates,
FPNet fingerprint model, rankers) → priors → test-spectrum network rerank → APEX external-library match at rank 1 →
analog channel → virtual natural products (VT) → same-formula isomer fusion (ICEBERG, GLACIER, four neural scorers,
weights x2, rank 1 locked) → STRAT (on weak lists the fusion is reverted) → C2 neural rank-1 swap (4 of 4 scorers agree,
cap 15). XR5 removes one scorer with an unknown licence and uses our own retrained analog ranker.
Full cell-by-cell anatomy: `docs/pipeline_anatomy.md`. Notebook: `notebooks_key/XR5.ipynb`.

XIW3 = XR5 + "rule i": the same-formula candidate at rank 2-3 with the best cosine to its CFM-ID 4 in-silico spectrum
(ISDB v5, LOTUS + Wikidata, 1.0M structures) moves to rank 1 when cosine ≥ 0.30, margin ≥ 0.10 over the leader and all
four neural scorers agree. Code: `code/cell40_XIW3.py`.

## 4. Where the score is lost

Leak-free cohort C: 516 train molecules unseen by the list model (FPNet fold 0 top-25 lists, XIW3 order). MRR 0.665.

| Truth rank | Share of molecules | MRR lost |
|---|---|---|
| 1 | 52% | 0 |
| 2 | 18% | 0.092 |
| 3-5 | 16% | 0.115 |
| 6-25 | 10% | 0.089 |
| not in top 25 | 4% | 0.039 |

- Natural-product subset is worse: MRR 0.583 (hold-out subset 0.718).
- On the cohort, 88% of the loss is ranking. On the hidden test MRR is 0.53, so the "truth not in the list" share is
  larger there (novel molecules, Class 3, estimated near half of the test by the community; unconfirmed).
- 96% of rank-1 errors on NP lists are same-formula isomers: formula and mass gates do not help.

## 5. What was tried (LB results)

| Direction | Result |
|---|---|
| Fusion weights x1 / x2 / x4 | 0.531 / 0.532 / 0.527 |
| Rank-1 unlock gates in fusion, C2 cap 8-40, STRAT threshold | flat (0.532), cap 40 = 0.527 |
| C2 arm b (ICE-covered rank-1 swap), 4 variants | all 0.532 |
| Neural-only rank-1 rule N3 on all covered lists (XC1) | 0.526 (cohort said +0.05) |
| N3 only when challenger is rank 2 (XC2) | 0.532 |
| Own hard-negative fine-tune of the V10 scorer (XH1) | 0.532 |
| 12-architecture ranks 2-25 fusion (neon17), 2 variants | 0.532 |
| In-silico rank-1 rule i, LOTUS (XI3) and LOTUS + Wikidata (XIW3) | 0.532 both (cohort said +0.02) |
| XIW3 + insertion of the best non-list ISDB hit at rank 3 (XIW3I) | **0.531** |
| Adduct prior allowed at rank 1; VT fill on weak lists; analog at rank 2; NPX gate | 0.525-0.531 |
| Learned top-3 judges, isomer rerankers, FRIGID / reaction-rule generation at rank 2-3, DreaMS evidence, molecular-network variants (older bases) | flat or negative |

Pattern: offline gains measured on train-derived cohorts have not transferred. Almost every public model saw the public
data, so most labelled molecules are leaked; only models trained without competition data give leak-free evidence.

## 6. Running now

**FIORA as an independent forward-model voter** (`code/build_fio.py`, `code/eval_fio.py`). FIORA OS v1.0.0 (MIT code,
weights trained on MSnLib v7 only, no NIST) predicts a spectrum per candidate; score = entropy similarity to the query
spectra. Leak caveat: MSnLib is the Pluskal-lab library, which is also in train.parquet (`ingest_lib = pluskal_ms2`);
306 of the 516 cohort molecules have spectra there, so FIORA has seen them. The evaluation therefore accepts a rule
only on the 210 molecules without pluskal_ms2 spectra (stricter subset without GNPS either: 56). Kaggle CPU kernel is scoring the top 10 candidates of the 516 cohort molecules.
Smoke on 20 molecules ran clean (22 s). Offline evaluation will test (a) rank-1 swap with FIORA margin + neural votes
and (b) ranks 2-K reordering, reported separately for FIORA-seen and FIORA-unseen molecules with bootstrap intervals.
No result yet.

## 7. Checked on 12-13 (forum, GitHub, literature)

- Forum: no new method above 0.532 is public; a "stuck at 0.532" thread reports positive-mode rank-1 swaps, ICE/GL in
  the 2-25 fusion and stricter swap rules all at 0.531-0.532. No new host ruling.
- GitHub: competition repos are baselines (library search, 0.245-0.45 local). Model repos:
  MVP (HassounLab, contrastive candidate ranking, MassSpecGym weights, **no licence**, so not usable);
  DiffMS (MIT, de novo generation, heavy); MIST (MIT); DreaMS (MIT; DreaMS evidence already scored below base for us).
- Papers 2025-26: JESTR, MVP, GLMR (retrieval + generative rerank), SpecBridge (DreaMS encoder aligned to ChemBERTa),
  CSU-MS2. None ships a ready offline scorer we can verify in a day except FIORA and ICEBERG/GLACIER (already in).

## 8. Constraints for any new idea

- Internet off; every weight file must be a Kaggle dataset with a licence that allows it and training code or a public
  source. No NIST data or NIST-trained weights.
- One GPU commit ≈ 1 min (fast commit); scoring rerun 7-8 h; 9 slots left in total.
- A new rule is added after the last cell, with a fallback that leaves XR5's output on any error.
