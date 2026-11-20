# Enveda CASMI 2026 — Molecule ID From Mass Spectra

Work for the Kaggle competition [Enveda CASMI 2026](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra): predict 2D structures (SMILES) of natural products from timsTOF MS/MS spectra, scored by MRR@25 on tautomer-canonical InChIKey14. Code competition: offline notebook, 9 h, T4 GPU.

Competition data and downloaded datasets are not in this repo. Put the competition files in `data/` and the public Kaggle datasets in `external/datasets/<owner>__<slug>/` to run the code.

## Current standing (2026-11-20)

- Best public LB: **0.495**, an unmodified fork of the public notebook `taeyangg4/casmi26-lb-0-495-network-fr-p5-tail` (local copy `work/tp/t0.ipynb`). It is the v589 two-engine pipeline plus four stages: APEX external-library promotion, the FR 3–25 fragment reranker, P5 tail generation and the D-L1 spectral network.
- Single-change probes on this base, none above 0.495:

| Variant | Change | Public LB |
|---|---|---|
| TP12 / TP20 | P5 tail from 12 / 20 parents (was 6) | 0.495 / 0.495 |
| NL1 | network library tau 0.5, K 20 | 0.494 |
| NF1 | FR reranker may move rank 2 | 0.487 |
| LGA / LGB / LGC | library-neighbour generation at rank 2 / gated rank 2 / rank 3 | 0.489 / 0.490 / 0.494 |
| AP1–AP5 | APEX: TAU 0.85, TAU 0.90, LIB_TAU 0.85, off, TAU 0.85 + LIB_TAU 0.85 | pending |

## Layout

| Path | Contents |
|---|---|
| `eda/` | Data analysis: train metadata, decoy-test check, Class 1 / Class 2 simulation, local MRR@25 metric |
| `work/tp/` | The 0.495 base notebook (`t0.ipynb`) and its Kaggle metadata |
| `work/<exp>/build_*.py` | One build script per experiment family (`nl`, `nf`, `lg`, `ap`, …): patch one thing in the base and write `experiment/<NAME>.ipynb` + `experiment/sources_<NAME>.json` |
| `work/npv/` | NPV bench: runs the whole 0.495 notebook on a pseudo-test made from `enveda-np-examples` (`build_npv.py`, `npv_prelude.py`, `npv_eval.py`, `score_local.py`, `pop_split.py`) |
| `work/lx/` | Library-expansion check (MoNA natural-product libraries vs train + extlib) |
| `work/tools/` | Kaggle helpers: `push_when_free.py` (push when a GPU slot frees), `run_validate_submit.py` (wait, validate, submit, wait for score), `wait_kernel_sel.py` (download selected outputs) |
| `work/gpt_pack/` | Brief and files for an independent review of the NPV method and results |
| `experiment/` | Built notebooks; `experiment/runs/` holds run logs and downloaded outputs |
| `work/engine/`, `work/submission/` | Early 0.341 engine and the gated PubChem-only channel (LB 0.339) |
| `resources/` | Catalog of 840 public resources (datasets, notebooks, papers, repos, databases, tools) |

## Key findings

- The downloadable `test.parquet` is 1,213 `enveda-180` training rows; the hidden test is ~400 natural products.
- Offline benches have not predicted the LB direction (rp3, NB4 component bench, natural-product panels).
- NPV bench (2026-11-20), full 0.495 pipeline on 250 `enveda-np-examples` molecules:
  - C1 (np-example rows removed): inner pipeline MRR 0.942.
  - C2 (all 56,783 rows of these structures removed): inner 0.918, and every later layer lowers MRR (final 0.851).
  - The LB says the opposite, so NPV fails calibration. The public pretrained models were trained on train including these structures and spectra, so no train-derived bench can mimic hidden Class 2 without retraining every model.
- The one model-independent signal from NPV-C2: when the truth has no library reference, APEX promoted a wrong neighbour to rank 1 in 18 of 19 cases. The AP1–AP5 probes test this on the LB.
- Library expansion is exhausted: MoNA natural-product libraries (383k spectra, 51,467 structures) add only 124 structures that are in neither train nor the GNPS-full extlib.
- One molecule moving from rank 2 to rank 1 on the public LB (~125–133 molecules) is worth about +0.004, so 3-decimal LB differences of 0.001–0.003 are noise.
