# Analog-candidate dataset and ranker: provenance

## Code
- `analogkit.py`, `build_and_train.py`: written for this project, MIT licence. No third-party analog code is used.
  - sha256 `analogkit.py`: 9037d5f19db87e53f9cff240f116b7302b43f06432fef5b880d4adc570485b28
  - sha256 `build_and_train.py`: 365b4517e5fc2fca5dc93b9b38ab0c83d5fa09877ba553b69b8b2c310b61ec81
  - The Kaggle kernel ran exactly these files (the hashes of the copies downloaded from the kernel output match).
- Libraries: rdkit 2025.9.2 (BSD-3), lightgbm (MIT), pandas, numpy, pyarrow.
- The earlier pilot `hosen42/casmi26-analog-train-pilot` embedded third-party code. It is a benchmark only and is not part of this deliverable.

## Data
- Only input: the competition `train.parquet`, used under the competition rules.
  - Spectra from `ingest_lib == "enveda-180"` are excluded.
- No test data, external spectra or private datasets are used.
- Edit SMARTS (36 biotransformations: O-glycosides, acyl and prenyl groups, OH/OMe, H2O, ...) were written by hand. Their mass deltas were measured with RDKit on probe molecules.

## Construction
- Library: 1,193,707 spectra, 90,298 structures (keyed by metric key: stereo removed, canonical tautomer, InChIKey14).
- Queries: leave-one-structure-out.
  - The query structure is excluded from its own neighbours (`exclude={s}`).
  - Structure mass is limited to 150–1200 Da; query order is shuffled with seed 0.
- Neighbours:
  - modified cosine of at least 0.5 with at least 4 matched peaks
  - at most 8 neighbours
  - precursor-mass shift equal to a 1–2 step edit, within 0.006 Da
- Candidates: the edits applied to each neighbour structure.
  - Label: candidate metric key equals the query metric key.
- Features: 14 (`ak.FEATURES`).
- Folds: md5(query metric key) % 5.
- Ranker: LightGBM lambdarank, learning rate 0.05, 31 leaves, min_data_in_leaf 50, 400 rounds.

## Commands
```
python3 work/tools/push_cpu_net.py experiment/ANALOG_OWN_full.ipynb hosen42/casmi26-analog-own-full "casmi26 analog own full" experiment/sources_ANALOG_OWN.json
# inside the kernel:
python build_and_train.py /kaggle/input/.../train.parquet /kaggle/working/out 25000 9.0
python3 work/tools/wait_kernel.py hosen42 casmi26-analog-own-full experiment/runs/ANALOG_OWN_full
```

## Results (Kaggle CPU, stopped at the 9.0 h budget)
- Queries processed: 9,509
  - ok: 6,038
  - no neighbour: 1,090
  - no candidate: 2,381
- Dataset: 325,649 rows
  - sha256 `analog_dataset.parquet`: 270e9db0c8552c580bbe7224d435da9f669fa3dae40c8ee0fb5068b0faa561d6
- Validation:
  - duplicate (qid, cand_key): 0
  - missing values: 0
  - labels per query: at most 1
  - query structure used as a neighbour: 0
  - query metric key in more than one fold: 0
  - prevalence: 0.0052
- Recall (ok queries): 28.1% (1,694 positives)
- MRR, out-of-fold, on queries that have a positive: 0.569
  - baseline, neighbour cosine: 0.378
  - baseline, fragment score: 0.315
- Ranker: `analog_ranker_own.txt`
  - sha256: ba44a25d2b0a918277330a3f0ad70c692ea23d7b0e29c14319e9360b58a1756a
