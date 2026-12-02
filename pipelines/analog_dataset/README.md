# Clean-Room Analog-Ranking Dataset Pipeline (CASMI 2026)

Reproducible, leak-free dataset-generation pipeline for natural-product analog candidate ranking from MS/MS spectra.

## Provenance & License Notes

1. **Audit of `foysalemonshanto/casmi26-analog-src`**:
   - Verified via Kaggle API on 2026-12-02: `isPrivate: true` (`403 Forbidden` unauthenticated; `200 OK` only with local credentials).
   - Listed license: `CC0: Public Domain`, but upstream Python modules originate from public Kaggle notebooks (`v66ag`) and the three `.txt` LightGBM rankers lack training provenance.
   - Because of private status and unclear upstream provenance, **no code or model weights from `foysalemonshanto/casmi26-analog-src` are copied or redistributed here**. All code in `pipelines/analog_dataset/` is a clean-room implementation written from scratch.
2. **Permitted Local Data Sources**:
   - `--source massbank`: `external/libs/massbank_open_spectra.parquet`, filtered strictly to permissive non-share-alike licenses (`CC0 1.0`, `CC BY 4.0`, `dl-de/by-2-0`; `CC BY-SA 4.0` is excluded by default).
   - `--source train`: `data/train.parquet` (when present locally), excluding `enveda-180` decoy rows.
   - `data/test.parquet` is never used for labels or training, and its `spectrum_id` values are explicitly excluded.
3. **Split Preservation & Leakage Prevention**:
   - Every structure is canonicalized to its RDKit tautomer-canonical InChIKey14 (`metric_key`), matching the CASMI 2026 MRR@25 evaluation key.
   - Folds (`0..4`) are aligned to `work/validation/out/structures.parquet` wherever `metric_key` overlaps, and deterministically assigned via `sha256(metric_key) % 5` otherwise.
   - In default `--strict-cv` mode, neighbor retrieval for any query in fold `k` excludes both the query's `metric_key` and all library structures in fold `k`.

## Commands

```bash
# 1. Build dataset from permissive local MassBank open spectra
.venv/bin/python pipelines/analog_dataset/build_dataset.py --source massbank --max-queries 800 --seed 42

# 2. Validate schema, duplicates, missing values, licenses, and split leakage
.venv/bin/python pipelines/analog_dataset/validate_dataset.py

# Optional: run on competition train.parquet once placed in data/train.parquet
.venv/bin/python pipelines/analog_dataset/build_dataset.py --source train --max-queries 20000 --seed 42
```
