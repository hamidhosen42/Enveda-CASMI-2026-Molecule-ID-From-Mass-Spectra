# Enveda CASMI 2026 — Molecule ID From Mass Spectra

Work for the Kaggle competition [Enveda CASMI 2026](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra): predict 2D structures (SMILES) of natural products from timsTOF MS/MS spectra, scored by MRR@25 on tautomer-canonical InChIKey14.

Competition data and downloaded datasets are not in this repo. Put the competition files in `data/` and the public Kaggle datasets in `external/datasets/<owner>__<slug>/` to run the code.

## Layout

| Path | Contents |
|---|---|
| `eda/` | Data analysis: train metadata, decoy-test check, Class 1 / Class 2 simulation, local MRR@25 metric |
| `work/engine/` | The 0.341 two-ranker engine (from public notebooks), the gated PubChem-only channel (`pc_channel.py`), and the local validation harness on `enveda-np-examples` (`exp_np.py`, `pc_eval.py`, `pc_grid.py`, `exp_fpz.py`, `smoke_nb.py`) |
| `work/submission/` | The submitted notebook `casmi26-engine-pubchem-gated.ipynb` (public LB 0.339) |
| `resources/` | Catalog of 840 public resources (datasets, notebooks, papers, repos, databases, tools) |

## Key findings

- The downloadable `test.parquet` is 1,213 `enveda-180` training rows; the hidden test is ~400 natural products.
- Library search reaches MRR ≈ 0.91 on Class 1 molecules; the remaining score comes from ranking Class 2 isomers.
- Gated PubChem-only channel (library gate 0.9, slots 4, 6, …, 24): +0.057 MRR on PubChem-only simulated molecules, −0.001 / −0.007 on the other classes; public LB 0.339 vs 0.341 base (within noise).
