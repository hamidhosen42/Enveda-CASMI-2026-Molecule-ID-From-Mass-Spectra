# Verification brief for an independent reviewer (GPT)

Attach every file in this folder (`work/gpt_pack/`) with this prompt. If `npv_c1_summary.csv` / `npv_c2_summary.csv`
are present, results are in; otherwise review the method only.

---

You are reviewing the work of another ML engineer on the Kaggle competition **Enveda CASMI 2026 — Molecule ID From
Mass Spectra**. Be skeptical: your job is to find mistakes, leakage and wrong conclusions, not to agree. Quote exact
lines from the attached files when you point at a problem. Answer in English or Bangla.

## Competition facts (from the official pages)

- Input: LC-MS/MS spectra (Bruker timsTOF), ~1,500 spectra of ~400 hidden test molecules, 1–16 spectra per molecule.
  Output: up to 25 ranked SMILES per molecule. Metric: MRR@25. A guess is correct when the InChIKey first block
  (after RDKit 2026.03.3 tautomer canonicalisation) matches the answer.
- Novelty classes (mix hidden): Class 1 = structure has public reference MS/MS spectra; Class 2 = known structure
  (PubChem/COCONUT) without public spectra; Class 3 = not in PubChem (de novo).
- train.parquet: ~2.5M spectra / 275,810 structures, aggregated from enveda-180 (timsTOF, drug-like), MSnLib, RIKEN,
  GNPS, MassBank, MoNA, spectraverse, MS-DIAL, drug_plus, masaryk, and **enveda-np-examples** (1,151 spectra of 250
  common natural products, same instrument and processing as the test set).
- Code competition: notebook, offline, 9 h, T4 GPU; only attached public datasets. Public LB ≈ 125–133 molecules, so
  one molecule moving rank 2 → 1 ≈ +0.004; a 3-decimal LB cannot show smaller changes.

## Where the team stands

- Best public score 0.495 = an unmodified fork of the public notebook taeyangg4/casmi26-lb-0-495-network-fr-p5-tail
  (v589 two-engine pipeline + APEX external library promotion (GNPS full + MassBank) + FR 3-25 learned fragment
  reranker + P5 tail generation + D-L1 spectral network). Hundreds of public notebooks are tied at 0.495; the top of
  the LB is 0.549 (private code).
- About 60 LB probes on top of this family failed to beat it. The ones on the 0.495 base:

| Variant | Change | Offline bench said | Public LB |
|---|---|---|---|
| fork | none | — | 0.495 |
| TP12 / TP20 | P5 tail from 12 / 20 parents instead of 6 | — | 0.495 / 0.495 |
| NL1 | network library tau 0.5, K 20 | +0.005 (rp3 bench) | 0.494 |
| NF1 | FR reranker may move rank 2 (keep 1), W 5 | +0.010 (rp3 bench) | 0.487 |
| LGA | library-neighbour generation, best new product always at rank 2 | +0.05 EV (NB4 component bench) | 0.489 |
| LGB | same, rank 2 only if FPNet z beats current rank 2 | (NB4) | 0.490 |
| LGC | same, always rank 3 | (NB4) | 0.494 |

  Earlier, on a 0.492 base: a neural reranker with weight 1 for low-library molecules gave 0.386 although an
  offline natural-product panel predicted +0.04..0.06.
- Conclusion so far: the team's offline benches (rp3 = 80 MassBank/GNPS molecules through an older pipeline; NB4 =
  component-level Class-3 simulation) do not predict the LB direction.

## What was built today (please verify)

1. **NPV bench** (`build_npv.py`, `npv_prelude.py`, `npv_eval.py`): runs the *entire* 0.495 notebook on a
   pseudo-test made from enveda-np-examples, in two regimes:
   - `c1`: train minus the np-example rows only (other libraries keep these structures) → Class-1 simulation;
   - `c2`: train minus every row of these structures, and the APEX external references of these structures are
     dropped → Class-2 simulation.
   The test file is cleaned like the hidden test (10 adducts, peaks ≤ precursor + 2 Da, base peak ≥ 1,000,
   |precursor error| ≤ 20 ppm), molecule and spectrum ids are anonymised, labels are kept in a folder no pipeline code
   reads. The notebook's own path discovery is redirected in five places (prelude, outer cell 7, frozen-pipeline cell
   30 with re-encoded hash, outer cells 26 and 27). An evaluation cell scores every answer file written by the stages
   (plain InChIKey-14 match), giving MRR per pipeline stage.
2. **Library expansion check** (`lx_overlap.py`, `lx_overlap_result.txt`): MoNA natural-product libraries (BMDMS-NP,
   MSnLib, Vaniya/Fiehn NPL, ReSpect, PFP, alkaloid libraries, …: 383k MS2 spectra, 51,467 structures) add only 124
   structures that are in neither train.parquet nor the GNPS-full extlib → idea dropped.

## Questions

1. **Leakage / fidelity of NPV.** Which components of a pipeline like this could still "know" the held-out
   np-example structures in c1 or c2 (pretrained FPNet / spectrum models trained on train incl. np-examples, the
   precomputed candidate pool of "train structures + COCONUT", popularity priors, the FR reranker weights, the
   network library, anything keyed by train membership)? For each: does it bias c1, c2, or the *difference between
   two variants* (which is what we use for decisions)?
2. **Representativeness.** np-examples are "deliberately common" natural products. How does that bias the bench
   against the hidden test (popularity prior too helpful, Class 3 absent)? What would you change (subsets, reweighting,
   class mix ~ c1/c2 weighting)?
3. **Calibration plan.** We intend to trust NPV only if it reproduces the LB direction of the seven variants in the
   table (fork, TP12, TP20, NL1, NF1, LGA, LGB, LGC). Is that a sound acceptance test given that LB deltas of
   0.001–0.008 are 0–3 molecules? What statistic would you use (paired per-molecule sign test, bootstrap)?
4. **Code review.** Check `npv_prelude.py` and `build_npv.py` for bugs: the streaming train filter (null handling,
   c1 vs c2 masks), the test cleaning, id anonymisation, the hash re-encoding, the APEX reference filter, and
   `npv_eval.py` (rank computation, file discovery, plain vs tautomer InChIKey matching).
5. **Next experiments.** Given the results (if attached) and the failure history, which 2–3 experiments have the best
   chance of a real (private-LB) gain in the remaining ~3 weeks? Be concrete (component, data, how to validate on
   NPV, expected size of effect). Say plainly if you think the public 0.495 plateau cannot be beaten reliably.

Please end with a short verdict: what is solid, what is doubtful, what must be fixed before trusting NPV.

---

## Results added 2026-11-20 (please scrutinise)

- `npv_c1_inner_only.txt`: C1 run died in the frozen pipeline's E004 post-flight (it asserted the processed ids equal
  the ids recorded before our COMP switch; fixed in `build_npv.py`). Inner 0.465-pipeline output on C1: MRR 0.942,
  top1 0.912, recall@25 0.988.
- `npv_c2_summary.csv`: full C2 run (all 56,783 train rows of the 250 structures removed, APEX refs of them removed).
  Stage order by file mtime. Inner pipeline 0.918 → every later layer lowers MRR → final 0.851 (APEX promotions +
  FR: 18 molecules rank 1 → 2). P5 tail did not run (our patch referenced `E004_PREFLIGHT`, which its runner does not
  define; fixed). The 0.465 → 0.495 layers raised the public LB, so **NPV-C2 contradicts the LB direction**.
- `npv_c2_pop_split.csv` + `pop_split.py`: the truth is the most popular listed candidate for 177/250; even when it is
  not, inner MRR is 0.855.
- Our diagnosis: removing every train row of a structure cannot make it Class-2-like, because the public pretrained
  components (FPNet, neural scorers, FR reranker) were trained on train.parquet including these structures and these
  exact np-example spectra; the frozen pipeline also adds an external reference cache (751 spectra / 469 train
  structures, `external_delta.parquet`) keyed by train-structure membership, and the precomputed candidate pool marks
  them as train structures. Please check this reasoning and say whether any train-derived bench can be made valid.
