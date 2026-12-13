# Brief for GPT: beat 0.532 in Enveda CASMI 2026

Status as of 2026-12-10 00:30 (UTC+6). Read all of it before proposing anything.

## 0. Your job

You design experiments and write their code. Another assistant, Claude, validates your code against our real notebook and runs it. The user decides what is run on GPU and what is submitted.

**Goal:** raise the final (private) score above our 0.532 base. Public 0.533+ is the visible target, but a robust private score matters more.

**Your first reply must contain only this:**
1. The three experiments you would try first, ranked, each as an Experiment Card (section 9).
2. For each, which row of "Already tried" (section 6) is closest, and why yours differs.
3. The files or facts you need from Claude.

Wait for validation before writing more than the first experiment's code. Talk to the user in Bangla; keep code, cards and technical terms in English.

## 1. The competition

| Item | Detail |
|---|---|
| Task | Identify small molecules from MS/MS spectra. For each molecule, give up to 25 ranked SMILES, best first |
| Metric | MRR@25. A hit at rank r scores 1/r: rank 1 = 1.0, rank 2 = 0.5, rank 3 = 0.33. Matching uses the first 14 InChIKey characters, after removing stereochemistry and canonicalizing the tautomer |
| Hidden test | About 400 molecules, mostly natural products, timsTOF. One molecule can have several spectra (adducts, polarities, collision energies) |
| Public LB | About 125–133 molecules (estimate) |
| Format | Kaggle notebook, internet off, 9 h limit, T4 x2. Columns `molecule_id,smiles`; SMILES joined by `;` |
| Deadline | 2026-12-14 23:59 UTC. 5 submissions per UTC day. Two final picks |

Molecule classes: Class 1 has a public reference spectrum. Class 2 is in PubChem/COCONUT but has no public spectrum. Class 3 is novel, so it must be generated. One community estimate of the public split is 28% / 20% / 52%; it is not confirmed.

## 2. Where we are

- **Best score: 0.532.** The best public notebook in our 12-09 scan was 0.531. LB top on 12-10: 0.578, 0.575, 0.575, 0.569, 0.562. The leaders use methods that are not public.
- **Base for all new work: XR4** (`experiment/XR4_s531.ipynb`, 0.532). It is the 0.531 public notebook, plus doubled fusion weights, plus our own retrained analog ranker. It replaces one weight file with no training code, so it is our eligibility-safer pick. Other third-party weights in it are still uncertain.

Five submissions are pending. **Ask for these scores before choosing a direction.**

| ID | Change on XR4 | Score |
|---|---|---|
| XK1 | Adduct-pattern prior may change rank 1 (`APRIOR_KEEP1=False`, shield on) | pending |
| XK2 | XK1 + weak lists: VT candidates at ranks 3–10 + best analog at rank 2 | pending |
| XK3 | `NPX_LEAD_MAX` 0.02→0.5 + best analog at rank 2 on weak lists | pending |
| 2 from a teammate | Probably XR4 + VT fill on weak lists, ranks 3–10 and 3–17 | pending |

## 3. How the pipeline decides the answer

Cell numbers refer to XR4. Stages run in this order:

| Cell | Stage | Can change rank 1? |
|---|---|---|
| c09 | Frozen 0.465 pipeline: candidates from library, PubChem and COCONUT; fingerprint model (FPNet) and rankers; then neural consensus | yes |
| c10–c13 | Fragment check, merge, popularity/NP/mass priors | yes |
| c14–c16 | Network between test spectra (N1C), train-library network, mass sync | c14 only |
| c17 | APEX: external library match, cosine ≥ 0.80 takes rank 1 | yes |
| c18–c19 | New tail candidates (P5), fragment reranker (FR) | no |
| c20 | APRIOR: adduct-pattern prior | no in XR4; yes in XK1 |
| c21–c24 | UNIQ (duplicate leaders), NPX (NP-likeness), NPF, E180X (demotes synthetic compounds) | all but NPF |
| c31–c32 | Analog channel: writes `analog_cands.json` only | no |
| c33–c34 | VT: virtual natural products (derivatives of known ones). **Non-weak lists only** | yes |
| c35 | Saves `submission_pre_overlay.csv` | – |
| c36 | Formula consensus; analog at rank 2; ICEBERG/GLACIER plus four neural scorers re-sort same-formula isomers | formula consensus only |
| c38 | **STRAT: on weak lists, restores the c35 snapshot, so all of c36 is undone** | reverts |
| c39 | C2 neural swap: only lists with no ICEBERG/GLACIER score; at most 15 | yes, last word |

**Weak list** = all spectra positive, AND library match < 0.825, AND APEX did not move rank 1. On polarity alone, at most about 69% of lists qualify (estimated from the visible file).

**Why we are stuck:**
1. Public probes show that on weak lists the answer is at rank 1 or absent: ranks 2–25 hold only about 0.001 of the score. Reordering ranks 2–25 there cannot help. **You must fix rank 1, or add the missing molecule at rank 1–2.**
2. On non-weak lists, isomer fusion is locked out of rank 1 (KEEP1). Small gated unlocks were flat.
3. Fusion weights: x2 gave +0.001, x4 gave −0.005.

## 4. What we can and cannot measure

- **The commit run tells us nothing about score.** It sees a decoy test file. The hidden 400 run only at scoring (about 7–8 h).
- **Public noise is large.** One molecule moving rank 2→1 is worth about +0.004; absent→1 is about +0.0075. Pure noise gives +0.005 in 45% of resamples (community estimate). Treat any change under 0.01 as undecided.
- **No offline benchmark has reliably predicted the LB.** Each of these looked good offline:

| Offline result | LB result |
|---|---|
| Stronger neural model, library-gated: +0.04 to +0.06 | −0.106 |
| Replay-tuned final layer: +0.018 | −0.012 |
| FR reranker allowed at rank 2: +0.010 | −0.008 |
| Network with 2 rounds and anchors: +0.014 | −0.004 |
| Insert generated products at rank 2: about +0.05 | −0.006 |
| Fusion weights doubled again: positive | −0.005 |

Main cause: public models were trained on the same public data, so almost any labelled molecule is leaked. Use offline tests to **reject** ideas and catch bugs, not to claim a gain.

**The most useful labelled data we have** is the FP1 panel: 1,209 molecules (245 np + 964 hold), ranked by a FPNet that never saw them. Each has its top-25 candidates, formulas and ICEBERG/GLACIER scores. Limits: its base is weaker than the real pipeline, ICEBERG/GLACIER may have seen some molecules, and its "more weight is better" result failed on the LB.

## 5. Data and tools

Claude holds these files locally. Name the one you need:
- `experiment/XR4_s531.ipynb`: the base notebook
- `work/research_1208/pipeline_anatomy.md`: full cell-by-cell analysis
- `experiment/runs/FP1/fp1_panel.json` (5.8 MB). Per molecule: `group, truth, n_window, truth_rank_full, keys, smiles, formulas, fp, ice, gl`
- `experiment/runs/R4_full/`: analog ranker training set, features and report
- Decoded source of any XR4 cell

Useful objects inside the notebook:
- `IS_RERUN`, `COMP` (competition data path)
- `/kaggle/working/submission.csv`: current answer
- `frozen_candidate_evidence.parquet`: has `molecule_id`, `library_max` and candidate-level columns
- `analog_cands.json`: per molecule `direct`, `cands` {key: score}, `smiles` {key: SMILES}
- `_weak_group(work)` (c37): set of weak molecule IDs
- `_C2_E160_STATE` (after c36): dict of per-molecule, per-SMILES scores: `_ice_out`, `_gl_out`, `_v10_out`, `_v9_out`, `_cp_out`, `_v11_out`. **Can be missing or partial; always check**

Best places for new code: **after c39** (nothing overwrites it), or after c38. Stages c20–c24 also reach weak lists.

**Resources:** CPU is free. GPU is scarce. Our fast commit costs about 1 min of GPU instead of about 50, but no score has confirmed it yet.

## 6. Already tried: do not repeat

| Area | Tested | Result |
|---|---|---|
| Fusion weights | x1, x2, x4 | 0.531, 0.532, 0.527. x2 is best |
| Rank-1 unlock in fusion | Gate 0.2, 0.3 | 0.532, flat |
| C2 swap cap | 8 to 30 | Flat |
| STRAT threshold | 0.80, 0.85 | Flat |
| Neural scorer swaps and weights | More than 10 variants on older bases | All worse, −0.005 to −0.106 |
| N1C network strength | 0 to 1.0 | 0.35 best; 0.5+ clearly worse |
| N1C structure, train-network settings | Rounds, anchors, K, threshold | Flat or worse |
| APEX | Threshold, window, adduct fix, off | 0.80 is best; 0.85 and off lose 0.007 |
| VT | Insert margin, kmax, recall, two-step | kmax 1 is best; recall expansion adds about 3% |
| P5 tail | 12, 20 parents | Flat |
| FR reranker | Unlock rank 2 | −0.008 |
| Isomer rerankers, ranks 2–25 | Our LightGBM | −0.002 |
| Rank-1 judges | Two LightGBM judges | Lost more right leaders than they fixed offline; not submitted |
| Class 3 generation | FRIGID; biotransformation products from neighbours | FRIGID flat; products at rank 2–3 gave −0.001 to −0.006 |
| DreaMS embeddings | Rank 2–25 evidence | −0.004 |
| More libraries | MoNA NP sets, GNPS2 | Almost no new structures |
| MergedLib | Collision-energy-merged matching | Worse than single (0.8665 vs 0.8879); rejected |

Flat or negative on the LB does not prove a zero effect, since one notch is about one molecule. But repeating a knob is not worth a slot.

## 7. Directions worth your time

These are hypotheses, not findings. Improve or reject them.

- **A. Weak-list rank 1 (largest pool of points).** Is there independent evidence we are not using to replace a wrong leader? Examples: agreement across a molecule's adducts and polarities; fragment evidence specific to a structure; the leader's margin versus its alternatives. A replacement needs to be right more often than the current leader. On weak lists the true answer is rarely in ranks 2–25, so a pure reorder has little to find.
- **B. Missing molecules.** If Class 3 is really near half the test, most lost points are here. Off-the-shelf generation gave nothing. What would make an inserted candidate reliable enough for rank 1–2? XK2 and XK3 test a cheap version.
- **C. Confidence model.** Estimate P(leader is correct) from margin, scorer agreement, library match and formula-group size, then allow swaps only where it is low. Two earlier judges failed, so first explain what differs.
- **D. Private-score robustness.** Find stages that can silently skip when the rerun is slow, and fix them without changing normal output. No public gain expected, but this protects the final score.
- **E. Best pair of final picks.** Given the score table, which two notebooks are least likely to fail together?

If XK1 scores above 0.532, prefer building on it.

## 8. Hard rules

1. **No submission without the user's explicit yes, each time.** Same for any GPU job.
2. No hidden labels, no leaderboard probing to extract labels, no leaked data.
3. No NIST data or models trained on it. Every weight or table needs training code and permitted data (host ruling, 12-07). State source and license for anything new.
4. Never invent a score, file, dataset or result. If you did not run it, write "not run".
5. Never claim an LB gain that a submission has not confirmed.
6. Do not overwrite XR4; every experiment is a new notebook.
7. Do not ask for tokens, passwords or account details.

## 9. Experiment Card (required format)

```
ID: GX1                     (GX1, GX2, ...)
Base: XR4
One-sentence idea:
Why it can raise the score: which lists, and which rank transition (e.g. absent -> 1)
Closest item in section 6, and the difference:
Estimated lists changed: hidden N of 400, with the reasoning
Break-even: fixed vs broken leaders needed, in MRR
What could go wrong:
Offline check that could REJECT it, with the threshold set in advance:
Where the code goes: after cell cNN
Extra runtime; GPU needed (yes/no):
New data or weights, with source and license (or "none"):
Cell code:
Expected log line:
```

Change one thing per card. Do not bundle.

**Code rules:**
- One self-contained Python cell, for a Kaggle GPU image on Python 3.13, internet off. Use only installed packages (numpy, pandas, lightgbm, rdkit).
- **Fail closed:** on any error in the rerun, leave `submission.csv` byte-identical. In a commit run, raise the error so we see it.
- Keep the same molecules in the same order. 1–25 SMILES each, no blanks, no duplicate InChIKey14, all parseable by RDKit.
- Put every threshold in a constant at the top. Add a time guard and a cap on lists changed.
- Write to a temp file, then `os.replace`. Print one JSON audit line: eligible, changed, rank-1 changed, skipped, seconds.
- Do not use rank-1 changes on lists with library match ≥ 0.825 unless that is the hypothesis.

Skeleton:

```python
def _gx1(work='/kaggle/working'):
    import json, os, time
    import pandas as pd
    t0 = time.time()
    path = os.path.join(work, 'submission.csv')
    sub = pd.read_csv(path, dtype=str, keep_default_na=False)
    stats = dict(eligible=0, changed=0, rank1_changed=0, skipped=0)
    new = list(sub.smiles)
    # ... your logic edits `new` and `stats` ...
    res = sub.assign(smiles=new)
    assert len(res) == len(sub)
    assert all(1 <= len(v.split(';')) <= 25 and all(v.split(';')) for v in res.smiles)
    sub.to_csv(os.path.join(work, 'submission_pre_gx1.csv'), index=False)
    tmp = path + '.gx1_tmp'
    res.to_csv(tmp, index=False)
    os.replace(tmp, path)
    print('[gx1] applied:', json.dumps({**stats, 'seconds': round(time.time() - t0, 1)}), flush=True)

try:
    _gx1()
except Exception:
    import traceback
    traceback.print_exc()
    if not globals().get('IS_RERUN'):
        raise
    print('[gx1] failed in the rerun: submission.csv kept', flush=True)
```

## 10. How we work together

1. **You** send Experiment Cards.
2. **The user** pastes them to Claude.
3. **Claude** checks for repeats, rule problems and bugs, then runs a CPU test where possible. It returns `ACCEPT`, `FIX` or `REJECT` with evidence.
4. **You** fix and resend, or drop it.
5. **The user** approves GPU and submission.
6. **Claude** runs it and reports the score. You then update your ranking, stating what the result does and does not show.

Judge a result like this: below 0.530, drop it. 0.530–0.534, undecided; keep it only if the reasoning is strong. 0.535+, promising; confirm with a second variant.
