# Experiment brief: beat public LB 0.495 in Enveda CASMI 2026 (for GPT)

Attach every file in this folder (`work/gpt_exp/`, or the zip `gpt_exp_pack.zip`) together with this prompt.

---

You are a senior ML engineer helping a Kaggle team move past a plateau. Goal: **public LB ≥ 0.496, and a change that
is plausibly also positive on the private LB**. Be concrete and skeptical. Every idea must come with an exact patch
against the attached fork code, an expected effect in *molecules* (not just MRR), and the reason it should transfer to
the hidden test. Say plainly when you think an idea will not move the LB.

## 1. Competition facts

- Kaggle "Enveda CASMI 2026 — Molecule ID From Mass Spectra". Hidden test: ~400 molecules measured on Bruker timsTOF
  (1–16 MS/MS spectra each). Submission: up to 25 ranked SMILES per molecule. Metric MRR@25. A guess is correct if the
  first InChIKey block (after RDKit 2026.03.3 tautomer canonicalisation) matches.
- Public LB ≈ 125–133 molecules, so **one molecule moving rank 2 → 1 ≈ +0.004**; 3-decimal scores hide smaller changes.
- Novelty classes (hidden mix): Class 1 = public reference spectra exist; Class 2 = known structure (PubChem/COCONUT)
  without public spectra; Class 3 = not in PubChem.
- Code competition: one notebook, offline, ≤ 9 h, T4 GPU, only attached public Kaggle datasets/models (private
  datasets make a submission ineligible for prizes). 5 submissions per UTC day. Deadline 2026-12-14.
- train.parquet: ~2.5 M spectra / 275,810 structures (enveda-180 timsTOF, MSnLib, RIKEN, GNPS, MassBank, MoNA, …, and
  enveda-np-examples: 1,151 timsTOF spectra of 250 common natural products, same processing as test).

## 2. Our base: the public 0.495 notebook

`fork_code.py` = all code cells of `taeyangg4/casmi26-lb-0-495-network-fr-p5-tail` (our fork scores 0.495; huge base64
lines are replaced by `<LONG n sha …>`). Layers in run order:

| Cell (`# <cell>` markers in fork_code.py) | Layer |
|---|---|
| 13–19 | frozen inner pipeline (base64 FROZEN_B64, executed by runner.py): v589 two-engine pipeline, ≈0.465–0.488 alone |
| 21–24 | v8 timsTOF mass prior + mass rank-1 rule + learned isomer reranker |
| 26 | D-L1 neighbour network rerank (`_NNET_LAM = 0.35`, anchors, top-5 evidence) |
| 27 | **APEX**: external library (GNPS-full extlib 198,581 spectra + MassBank) rank-1 promotion, `TAU = 0.80`, `K = 4`, `LIB_TAU = 0.90` |
| 35 | FR 3–25 learned fragment reranker (only ranks 3–25, W = 3.0) |
| 37 | P5 tail: new generated candidates inserted at ranks 3–25 |

## 3. Everything we already tried on this base (public LB)

| Variant | Change | Public |
|---|---|---|
| fork | none | **0.495** |
| TP12 / TP20 | P5 tail from 12 / 20 parents instead of 6 | 0.495 / 0.495 |
| NL1 | network library tau 0.5, K 20 | 0.494 |
| NF1 | FR may move rank 2 (keep 1), W 5 | 0.487 |
| LGA / LGB / LGC | library-neighbour generation inserted at rank 2 / rank 2 if FPNet z wins / rank 3 | 0.489 / 0.490 / 0.494 |
| AP1 / AP2 | APEX TAU 0.85 / 0.90 | 0.488 / 0.488 |
| AP3 | APEX LIB_TAU 0.85 | 0.495 |
| AP4 | APEX off | 0.488 |
| AP5 | TAU 0.85 + LIB_TAU 0.85 | 0.488 |
| AP6 | TAU 0.75 | 0.495 |
| (older, 0.492 base) | neural reranker weight 1 for low-library molecules | 0.386 |

Public notebooks by others (see `diff_index.csv`, `diffs/`) show the same plateau: dozens of distinct variants
(λ 0.40, top-3 evidence, TAU 0.75 + 10 anchors, LOTUS np_map promotions, "apex498", 60-arm probes, …) all score
0.492–0.495. The one public 0.496 (`heliosli/casmi26-0-496-public-demo`) uses demo weights/private assets — treat
it as an eligibility risk, but its diff may still contain a useful idea.

Single-parameter variants by other teams (taken from their diffs against the same fork):

| Notebook | Change vs fork | Public |
|---|---|---|
| mathleteutd / jiyuhao1213 / wangmingye0829 | network `_NNET_LIB_K` 5 → 10 or 20 (± `_NNET_LIB_M` 200) | 0.495 |
| jiyuhao1213 v85 | APEX `LIB_TAU` 0.90 → 0.80 | 0.495 |
| jiyuhao1213 v103 | APEX `TAU` 0.80 → 0.75 + `LIB_TAU` 0.80 | 0.495 |
| moranzavdi v149 | network evidence top-5 → top-3 | 0.494 |
| bill123987 | `_NNET_LAM` 0.35 → 0.40 | 0.494 |
| jiyuhao1213 v100 | network arm D → base, LOCK1 off, LIB_TAU 0.80 | 0.494 |
| jiyuhao1213 v99 | `_NNET_LAM` 0.45 + LIB_TAU 0.80 | 0.491 |
| jacobcascone | `_NNET_LOCK1` False (network may move rank 1) | 0.491 |
| wangmingye0829 v101 "swapown" | same visible diff as LIB_K 20 (other changes hidden in base64/encoding) | 0.492 |

So: the network and APEX settings are at a flat optimum for public; anything that lets the network move rank 1 or
strengthens it loses 1–4 molecules.

## 4. What we learned (evidence, please use it)

1. **APEX is the only layer with a verified positive LB effect, and all of it (+0.007 ≈ 2 molecules) comes from
   promotions with cosine 0.80–0.85.** Turning it off or raising TAU to 0.85 gives 0.488. LIB_TAU does not matter.
   So some hidden-test molecules (Class 1) have a reference spectrum in GNPS/MassBank whose structure the pipeline
   did not rank first.
2. **Offline benches do not predict the LB.** Four benches built from train (rp3, NB4, NPV-C1/C2 on np-examples) gave
   the wrong sign for most variants. Reasons we found: the public pretrained models (FPNet, spectrum models, FR
   reranker) were trained on all train structures incl. np-examples; the popularity prior favours well-documented
   answers (truth = most popular candidate for 177/250 np-examples); the candidate pool marks train membership; an
   external reference cache is keyed by train membership.
3. **XN bench** (full 0.495 pipeline on 396 GNPS natural products not in train, their own references removed): layers
   before APEX raise MRR 0.571 → 0.599 (same direction as LB), APEX fires on 210/396, loses 68 rank-1s, gains none
   (by construction it can only be wrong there), final 0.477. A bench without references of its answers sees only
   APEX's cost.
4. Leak-free fingerprint network (fold-safe FPNet fold 0, never saw these structures): MRR 0.781 on held-out train
   structures but only 0.527 on np-examples (timsTOF) and 0.529 on XN. Neural scorers are much weaker on unseen NPs
   than public notebooks suggest.
5. MoNA natural-product libraries add only 124 structures beyond train + the GNPS-full extlib, so "more reference
   libraries" has little room unless a new source is found.

6. **APEX band map from the LB:** TAU 0.75 = 0.495, 0.80 = 0.495, 0.85 = 0.488, 0.90 = 0.488, off = 0.488. Matches
   in 0.75–0.80 add nothing (or cancel out); everything sits in 0.80–0.85.

## 4b. Round 2: your previous proposal was audited and REJECTED (do not re-propose it)

Your package `CASMI26_CLAUDE_0495_NOTEBOOK_FIXES_EXPERIMENTS.zip` (GNPS2 NIH Natural Products Round 2 as extra APEX
references, GNPS_R1 / GNPS_R2) was checked against the real repository (`AUDIT.md`, `gnps2_overlap.py` attached):

- Code: compiles, unit tests pass (synthetic, 1 molecule), patcher validates on the real 0.495 notebook, fails closed.
- Science: the MGFs actually downloaded from library.gnps2.org give

| GNPS2 library | unique InChIKey14 | already in train | NEW vs train + extlib + MassBank | new and in candidate pool |
|---|---|---|---|---|
| NIH-NP Round 2 positive + negative | 4,810 | 4,792 (99.6 %) | 18 | 7 |
| GNPS-LIBRARY | 4,256 | 4,046 | 180 | 115 |
| Tuebingen NP collection | 331 | 312 | 15 | 15 |
| LEAFBOT | 289 | 285 | 0 | 0 |

  Train spectra are already searched by the frozen pipeline's own library engine, so "in train" = covered.
  18 new structures → expected hidden-test hits ≈ 0 → rejected without spending a GPU run or submission.
- Lesson: any "more reference library" idea must first show **how many InChIKey14 are new versus train + extlib +
  MassBank and are in the candidate pool**, from real files, before any notebook work.

## 4c. Process constraints for your answer

- Our team runs nothing (no Kaggle kernel, no local experiment) and submits nothing without the owner's explicit
  approval for that specific item. So each proposal must be cheap to judge on paper first: give the evidence or the
  one inexpensive check that would justify spending a run.
- Do not re-propose: GNPS2 NIH-NP refs, APEX TAU/LIB_TAU changes, network λ / LIB_K / top-k / LOCK1, P5 parent count,
  FR moving rank 2, library-neighbour generation at rank 2/3, neural reranker weight changes, retraining public neural
  models (all already measured above).

## 5. What I want from you

A. **Read `diff_index.csv` and the diffs** (each `diffs/<notebook>.diff` lists the lines that differ from the fork;
   `-` = fork, `+` = that notebook). Group the ≥ 0.490 notebooks into families, say which change appears in 0.495
   vs 0.494/0.492 variants, and what that implies about which layers matter on the hidden test.

B. **Propose 6–8 experiments, ranked by probability of public ≥ 0.496.** For each:
   - the exact patch (cell number in fork_code.py, old line → new line, or a small new function);
   - the mechanism and which hidden-test class it targets;
   - expected molecules gained/lost on the ~130 public molecules and why;
   - whether it needs GPU, new public datasets (name them; must be public Kaggle datasets), or extra runtime;
   - a cheap sanity check we can run before spending a submission (we cannot trust offline MRR; think of checks like
     "how many lists change at rank 1", "overlap with APEX promotions", per-molecule diff against the fork output).
   Favour changes near the one verified lever (APEX / external references for Class 1) that are NOT threshold
   tweaks, e.g. multi-spectrum / multi-adduct cosine, modified or neutral-loss cosine, precursor-shifted (analog)
   matching, MassBank precursor taken from measured metadata instead of exact mass ± H, using the matched reference's
   structure when it is not in the candidate list, promotion to rank 2 instead of 1 for 0.70–0.80 matches. Also judge
   rank-2-only changes (they can at most add +0.5 per molecule).

C. **Submission plan.** With 5 submissions/day and ~3 weeks left: an order of experiments, what result of each would
   kill or continue a direction, and which two notebooks to select as final (one safe, one upside), with reasoning
   about public-vs-private overfitting (public is only ~130 molecules).

D. **Red flags.** Anything in our reasoning above that you think is wrong.

Output format: a ranked table first (experiment, patch summary, target class, expected Δ molecules, risk), then the
detailed patches, then the plan. Keep patches minimal: one variable or one function per experiment.
