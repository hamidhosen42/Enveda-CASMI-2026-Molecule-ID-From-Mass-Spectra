"""Clean-room, reproducible analog-ranking dataset builder for CASMI 2026.

Supports:
  --source massbank : Permissively licensed open spectra from external/libs/massbank_open_spectra.parquet
                      (default licenses: CC0 1.0, CC BY 4.0, dl-de/by-2-0; excludes CC BY-SA 4.0 by default).
  --source train    : Competition training spectra from data/train.parquet (excluding enveda-180 decoy rows).

Guarantees:
- Uses tautomer-canonical InChIKey14 (`metric_key`) for labels, deduplication, and split alignment.
- Preserves competition 5-fold splits from work/validation/out/structures.parquet wherever metric_key overlaps,
  and assigns remaining structures deterministically via sha256(metric_key) % 5.
- Strict fold-safe neighbor retrieval (`--strict-cv`, default True): for any query in fold k, excludes all
  library structures sharing the query's metric_key AND all library structures in fold k.
- Never reads or uses data/test.parquet labels; verifies zero spectrum_id overlap with data/test.parquet.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import random
import sys
import time
from dataclasses import dataclass

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import chemistry as ch
import spectra as sp

PERMISSIVE_MASSBANK_LICENSES = ("CC0 1.0", "CC BY 4.0", "dl-de/by-2-0")
PREC_TOL_DA = 0.012
FRAG_TOL_DA = 0.02
MIN_MODCOS = 0.50
MIN_MATCHED_PEAKS = 4
TOP_NEIGHBORS = 8
MAX_QUERY_SPECTRA = 6


@dataclass
class SpectralLibrary:
    precursor_mz: np.ndarray
    struct_idx: np.ndarray
    adduct_id: np.ndarray
    offsets: np.ndarray
    mz: np.ndarray
    intensity: np.ndarray
    structs: pd.DataFrame  # ik14, metric_key, smiles, exact_mass, heavy_atoms, fold, source_dataset, source_license
    adduct_to_id: dict[str, int]
    id_to_adduct: dict[int, str]
    by_adduct: dict[int, tuple[np.ndarray, np.ndarray]]
    spectrum_ids: list[str]
    source_summary: dict

    def peaks(self, row: int) -> tuple[np.ndarray, np.ndarray]:
        return self.mz[self.offsets[row]: self.offsets[row + 1]], self.intensity[self.offsets[row]: self.offsets[row + 1]]


def load_competition_folds(structures_path: str) -> dict[str, int]:
    """Load metric_key -> competition fold (0..4) from work/validation/out/structures.parquet."""
    if not os.path.exists(structures_path):
        return {}
    df = pd.read_parquet(structures_path, columns=["metric_key", "fold"])
    # Verify competition fold integrity before trusting it
    nunique = df.groupby("metric_key")["fold"].nunique()
    if int(nunique.max()) != 1:
        raise ValueError("structures.parquet has a metric_key spanning multiple folds")
    return dict(zip(df["metric_key"], df["fold"].astype(int)))


def load_test_spectrum_ids(test_path: str) -> set[str]:
    if not os.path.exists(test_path):
        return set()
    df = pq.read_table(test_path, columns=["spectrum_id"]).to_pandas()
    return set(df["spectrum_id"].astype(str))


def build_library_from_massbank(
    parquet_path: str,
    comp_folds: dict[str, int],
    allowed_licenses: tuple[str, ...],
    test_spec_ids: set[str],
) -> SpectralLibrary:
    cols = ["accession", "smiles", "precursor_type", "precursor_mz", "license", "mz", "intensity"]
    df = pq.read_table(parquet_path, columns=cols).to_pandas()
    total_raw = len(df)
    df = df[df["license"].isin(allowed_licenses)].copy()
    after_license = len(df)
    df = df[df["precursor_type"].isin(ch.ADDUCT_MASS_SHIFT)].copy()
    df = df[~df["accession"].astype(str).isin(test_spec_ids)].copy()
    after_adduct = len(df)

    # Deduplicate/canonicalize unique SMILES once
    unique_smiles = df["smiles"].dropna().unique().tolist()
    smi_info: dict[str, tuple[str, str, float, int]] = {}
    for smi in unique_smiles:
        ik14, mk, mass, ha = ch.canonical_keys(smi)
        if mk is not None and mass is not None and np.isfinite(mass):
            smi_info[smi] = (ik14, mk, mass, ha)

    mk_to_sidx: dict[str, int] = {}
    struct_rows: list[dict] = []
    adduct_to_id: dict[str, int] = {}
    prec_list: list[float] = []
    sidx_list: list[int] = []
    add_list: list[int] = []
    offsets: list[int] = [0]
    mz_chunks: list[np.ndarray] = []
    it_chunks: list[np.ndarray] = []
    spec_ids: list[str] = []

    for r in df.itertuples(index=False):
        info = smi_info.get(r.smiles)
        if info is None or not np.isfinite(r.precursor_mz):
            continue
        mzs, its = sp.preprocess_peaks(r.mz, r.intensity, float(r.precursor_mz))
        if len(mzs) < 3:
            continue
        ik14, mk, exact_mass, heavy_atoms = info
        sidx = mk_to_sidx.get(mk)
        if sidx is None:
            sidx = len(struct_rows)
            mk_to_sidx[mk] = sidx
            fold = comp_folds.get(mk, ch.deterministic_fold(mk))
            struct_rows.append(
                {
                    "ik14": ik14,
                    "metric_key": mk,
                    "smiles": r.smiles,
                    "exact_mass": exact_mass,
                    "heavy_atoms": heavy_atoms,
                    "fold": int(fold),
                    "in_comp_folds": mk in comp_folds,
                    "source_dataset": "massbank_open_spectra",
                    "source_license": str(r.license),
                }
            )
        aid = adduct_to_id.setdefault(str(r.precursor_type), len(adduct_to_id))
        prec_list.append(float(r.precursor_mz))
        sidx_list.append(sidx)
        add_list.append(aid)
        mz_chunks.append(mzs)
        it_chunks.append(its)
        offsets.append(offsets[-1] + len(mzs))
        spec_ids.append(str(r.accession))

    structs_df = pd.DataFrame(struct_rows)
    prec_arr = np.asarray(prec_list, dtype=np.float64)
    sidx_arr = np.asarray(sidx_list, dtype=np.int32)
    add_arr = np.asarray(add_list, dtype=np.int16)
    off_arr = np.asarray(offsets, dtype=np.int64)
    mz_arr = np.concatenate(mz_chunks) if mz_chunks else np.zeros(0, dtype=np.float32)
    it_arr = np.concatenate(it_chunks) if it_chunks else np.zeros(0, dtype=np.float32)

    by_adduct: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    for aid in np.unique(add_arr):
        rows = np.where(add_arr == aid)[0]
        rows = rows[np.argsort(prec_arr[rows])]
        by_adduct[int(aid)] = (rows, prec_arr[rows])

    summary = {
        "source": "massbank_open_spectra",
        "path": os.path.relpath(parquet_path, PROJ),
        "raw_rows": int(total_raw),
        "rows_after_license_filter": int(after_license),
        "rows_after_adduct_and_test_exclusion": int(after_adduct),
        "indexed_spectra": int(len(prec_arr)),
        "unique_metric_keys": int(len(structs_df)),
        "overlap_with_competition_folds": int(structs_df["in_comp_folds"].sum()) if len(structs_df) else 0,
        "allowed_licenses": list(allowed_licenses),
        "license_counts_by_structure": structs_df["source_license"].value_counts().to_dict() if len(structs_df) else {},
    }
    return SpectralLibrary(
        precursor_mz=prec_arr,
        struct_idx=sidx_arr,
        adduct_id=add_arr,
        offsets=off_arr,
        mz=mz_arr,
        intensity=it_arr,
        structs=structs_df,
        adduct_to_id=adduct_to_id,
        id_to_adduct={v: k for k, v in adduct_to_id.items()},
        by_adduct=by_adduct,
        spectrum_ids=spec_ids,
        source_summary=summary,
    )


def build_library_from_train(
    parquet_path: str,
    comp_folds: dict[str, int],
    test_spec_ids: set[str],
    skip_libs: tuple[str, ...] = ("enveda-180",),
) -> SpectralLibrary:
    pf = pq.ParquetFile(parquet_path)
    avail_cols = set(pf.schema_arrow.names)
    has_spec_id = "spectrum_id" in avail_cols
    cols = ["ingest_lib", "inchikey14", "normalized_smiles", "adduct", "precursor_mz", "ms2_mzs", "ms2_normalized_intensities"]
    if has_spec_id:
        cols.insert(0, "spectrum_id")
    mk_to_sidx: dict[str, int] = {}
    smi_cache: dict[str, tuple[str, str, float, int] | None] = {}
    struct_rows: list[dict] = []
    adduct_to_id: dict[str, int] = {}
    prec_list: list[float] = []
    sidx_list: list[int] = []
    add_list: list[int] = []
    offsets: list[int] = [0]
    mz_chunks: list[np.ndarray] = []
    it_chunks: list[np.ndarray] = []
    spec_ids: list[str] = []

    raw_rows = 0
    for rg in range(pf.num_row_groups):
        df = pf.read_row_group(rg, columns=cols).to_pandas()
        raw_rows += len(df)
        df = df[~df["ingest_lib"].isin(skip_libs)]
        df = df[df["adduct"].isin(ch.ADDUCT_MASS_SHIFT)]
        if has_spec_id and test_spec_ids:
            df = df[~df["spectrum_id"].astype(str).isin(test_spec_ids)]
        for r in df.itertuples(index=False):
            if r.normalized_smiles not in smi_cache:
                ik14, mk, mass, ha = ch.canonical_keys(r.normalized_smiles)
                smi_cache[r.normalized_smiles] = (ik14, mk, mass, ha) if mk is not None else None
            info = smi_cache[r.normalized_smiles]
            if info is None or not np.isfinite(r.precursor_mz):
                continue
            mzs, its = sp.preprocess_peaks(r.ms2_mzs, r.ms2_normalized_intensities, float(r.precursor_mz))
            if len(mzs) < 3:
                continue
            ik14, mk, exact_mass, heavy_atoms = info
            sidx = mk_to_sidx.get(mk)
            if sidx is None:
                sidx = len(struct_rows)
                mk_to_sidx[mk] = sidx
                fold = comp_folds.get(mk, ch.deterministic_fold(mk))
                struct_rows.append(
                    {
                        "ik14": ik14,
                        "metric_key": mk,
                        "smiles": r.normalized_smiles,
                        "exact_mass": exact_mass,
                        "heavy_atoms": heavy_atoms,
                        "fold": int(fold),
                        "in_comp_folds": mk in comp_folds,
                        "source_dataset": f"train:{r.ingest_lib}",
                        "source_license": "CASMI26-competition-train",
                    }
                )
            aid = adduct_to_id.setdefault(str(r.adduct), len(adduct_to_id))
            prec_list.append(float(r.precursor_mz))
            sidx_list.append(sidx)
            add_list.append(aid)
            mz_chunks.append(mzs)
            it_chunks.append(its)
            offsets.append(offsets[-1] + len(mzs))
            spec_ids.append(str(r.spectrum_id) if has_spec_id else f"row_{len(spec_ids)}")

    structs_df = pd.DataFrame(struct_rows)
    prec_arr = np.asarray(prec_list, dtype=np.float64)
    sidx_arr = np.asarray(sidx_list, dtype=np.int32)
    add_arr = np.asarray(add_list, dtype=np.int16)
    off_arr = np.asarray(offsets, dtype=np.int64)
    mz_arr = np.concatenate(mz_chunks) if mz_chunks else np.zeros(0, dtype=np.float32)
    it_arr = np.concatenate(it_chunks) if it_chunks else np.zeros(0, dtype=np.float32)

    by_adduct: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    for aid in np.unique(add_arr):
        rows = np.where(add_arr == aid)[0]
        rows = rows[np.argsort(prec_arr[rows])]
        by_adduct[int(aid)] = (rows, prec_arr[rows])

    summary = {
        "source": "competition_train",
        "path": os.path.relpath(parquet_path, PROJ),
        "raw_rows": int(raw_rows),
        "excluded_ingest_libs": list(skip_libs),
        "indexed_spectra": int(len(prec_arr)),
        "unique_metric_keys": int(len(structs_df)),
        "overlap_with_competition_folds": int(structs_df["in_comp_folds"].sum()) if len(structs_df) else 0,
    }
    return SpectralLibrary(
        precursor_mz=prec_arr,
        struct_idx=sidx_arr,
        adduct_id=add_arr,
        offsets=off_arr,
        mz=mz_arr,
        intensity=it_arr,
        structs=structs_df,
        adduct_to_id=adduct_to_id,
        id_to_adduct={v: k for k, v in adduct_to_id.items()},
        by_adduct=by_adduct,
        spectrum_ids=spec_ids,
        source_summary=summary,
    )


def find_neighbors(
    lib: SpectralLibrary,
    query_spectra: list[tuple[str, float, np.ndarray, np.ndarray]],
    exclude_sidx: int,
    exclude_fold: int | None,
    deltas: list[float],
) -> list[tuple[int, float, int, float]]:
    """Return top neighbors [(sidx, modcos, matched_peaks, delta_mass)] excluding query & optionally its fold."""
    masses = lib.structs["exact_mass"].to_numpy()
    folds = lib.structs["fold"].to_numpy()
    best: dict[int, tuple[float, int, float]] = {}

    for adduct, prec, qmz, qit in query_spectra[:MAX_QUERY_SPECTRA]:
        aid = lib.adduct_to_id.get(adduct)
        if aid is None or adduct not in ch.ADDUCT_MASS_SHIFT or aid not in lib.by_adduct:
            continue
        target_neutral = prec - ch.ADDUCT_MASS_SHIFT[adduct]
        rows, precs = lib.by_adduct[aid]
        for delta in deltas:
            lo = int(np.searchsorted(precs, prec - delta - PREC_TOL_DA, side="left"))
            hi = int(np.searchsorted(precs, prec - delta + PREC_TOL_DA, side="right"))
            for r in rows[lo:hi]:
                s = int(lib.struct_idx[r])
                if s == exclude_sidx:
                    continue
                if exclude_fold is not None and int(folds[s]) == exclude_fold:
                    continue
                dm_exact = target_neutral - float(masses[s])
                if abs(dm_exact - delta) > max(0.006, 1e-5 * target_neutral):
                    continue
                lmz, lit = lib.peaks(int(r))
                sc, nm = sp.modified_cosine(qmz, qit, lmz, lit, prec - float(lib.precursor_mz[r]), FRAG_TOL_DA)
                if nm >= MIN_MATCHED_PEAKS and sc >= MIN_MODCOS:
                    prev = best.get(s)
                    if prev is None or sc > prev[0]:
                        best[s] = (float(sc), int(nm), float(dm_exact))
    ranked = sorted(best.items(), key=lambda kv: (-kv[1][0], kv[0]))[:TOP_NEIGHBORS]
    return [(s, sc, nm, dm) for s, (sc, nm, dm) in ranked]


def main() -> None:
    parser = argparse.ArgumentParser(description="Build leak-free analog-ranking dataset for CASMI 2026.")
    parser.add_argument("--source", choices=("massbank", "train"), default="massbank")
    parser.add_argument("--max-queries", type=int, default=800, help="Maximum number of query structures to evaluate.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--strict-cv", action="store_true", default=True, help="Exclude same-fold neighbors (default True).")
    parser.add_argument("--no-strict-cv", dest="strict_cv", action="store_false")
    parser.add_argument("--train-path", default=os.path.join(PROJ, "data", "train.parquet"))
    parser.add_argument("--test-path", default=os.path.join(PROJ, "data", "test.parquet"))
    parser.add_argument("--budget-hours", type=float, default=6.0, help="Graceful wall-clock stop budget in hours.")
    parser.add_argument("--out-dir", default=os.path.join(HERE, "out"))
    args = parser.parse_args()

    t0 = time.time()
    os.makedirs(args.out_dir, exist_ok=True)
    comp_folds = load_competition_folds(os.path.join(PROJ, "work", "validation", "out", "structures.parquet"))
    test_spec_ids = load_test_spectrum_ids(args.test_path)

    if args.source == "massbank":
        src_path = os.path.join(PROJ, "external", "libs", "massbank_open_spectra.parquet")
        if not os.path.exists(src_path):
            raise FileNotFoundError(f"Missing MassBank parquet: {src_path}")
        lib = build_library_from_massbank(src_path, comp_folds, PERMISSIVE_MASSBANK_LICENSES, test_spec_ids)
    else:
        src_path = args.train_path
        if not os.path.exists(src_path):
            raise FileNotFoundError(f"Missing competition train parquet: {src_path}")
        lib = build_library_from_train(src_path, comp_folds, test_spec_ids)

    print(
        f"[library] source={args.source} spectra={len(lib.precursor_mz):,} "
        f"unique_metric_keys={len(lib.structs):,} elapsed={time.time() - t0:.1f}s",
        flush=True,
    )
    sp.warmup_jit()

    # Group spectrum row indices by struct_idx
    order = np.argsort(lib.struct_idx, kind="stable")
    starts = np.searchsorted(lib.struct_idx[order], np.arange(len(lib.structs) + 1))

    masses = lib.structs["exact_mass"].to_numpy()
    eligible = [s for s in range(len(lib.structs)) if np.isfinite(masses[s]) and 150.0 <= masses[s] <= 1200.0]
    rng = random.Random(args.seed)
    rng.shuffle(eligible)
    selected = eligible[: args.max_queries]

    deltas = ch.enumerate_mass_deltas(max_steps=2)
    cand_key_cache: dict[str, tuple[str | None, str | None, float | None, int | None]] = {}
    frag_cache: dict = {}

    dataset_frames: list[pd.DataFrame] = []
    audit_rows: list[dict] = []
    stats = {"processed": 0, "no_neighbors": 0, "no_candidates": 0, "with_candidates": 0, "with_positive": 0}

    for q_idx, sidx in enumerate(selected):
        stats["processed"] += 1
        s_row = lib.structs.iloc[sidx]
        q_mk = str(s_row["metric_key"])
        q_ik14 = str(s_row["ik14"])
        q_fold = int(s_row["fold"])
        q_mass = float(s_row["exact_mass"])

        spec_rows = order[starts[sidx]: starts[sidx + 1]]
        q_specs = []
        for r in spec_rows:
            mzs, its = lib.peaks(int(r))
            q_specs.append((lib.id_to_adduct[int(lib.adduct_id[r])], float(lib.precursor_mz[r]), mzs, its))
        q_specs.sort(key=lambda x: -float(np.sum(x[3])))
        q_specs = q_specs[:MAX_QUERY_SPECTRA]

        exclude_fold = q_fold if args.strict_cv else None
        direct_nb = find_neighbors(lib, q_specs, exclude_sidx=sidx, exclude_fold=exclude_fold, deltas=[0.0])
        direct_cos = direct_nb[0][1] if direct_nb else 0.0

        nb = find_neighbors(lib, q_specs, exclude_sidx=sidx, exclude_fold=exclude_fold, deltas=deltas)
        if not nb:
            stats["no_neighbors"] += 1
            continue

        raw_cands: list[dict] = []
        nb_mks = []
        nb_folds = []
        for rank, (ns, sc, nm, dm) in enumerate(nb):
            nb_row = lib.structs.iloc[ns]
            nb_mk = str(nb_row["metric_key"])
            nb_mks.append(nb_mk)
            nb_folds.append(int(nb_row["fold"]))
            nb_smi = str(nb_row["smiles"])
            for path in ch.matching_edit_paths(dm, tol=0.006, max_steps=2):
                for prod_smi in ch.apply_edit_sequence(nb_smi, path):
                    if prod_smi not in cand_key_cache:
                        cand_key_cache[prod_smi] = ch.canonical_keys(prod_smi)
                    c_ik14, c_mk, c_mass, c_ha = cand_key_cache[prod_smi]
                    if c_mk is None or c_mk == nb_mk:
                        continue
                    raw_cands.append(
                        {
                            "cand_ik14": c_ik14,
                            "cand_metric_key": c_mk,
                            "cand_smiles": prod_smi,
                            "nb_rank": rank,
                            "nb_sc": sc,
                            "nb_nm": nm,
                            "nb_sidx": ns,
                            "path": "/".join(path),
                            "steps": len(path),
                            "heavy_atoms": c_ha,
                            "mass_error_da": abs(float(c_mass) - q_mass),
                        }
                    )

        if not raw_cands:
            stats["no_candidates"] += 1
            continue

        cdf = pd.DataFrame(raw_cands)
        alt_counts = cdf.groupby(["nb_sidx", "path"])["cand_metric_key"].transform("nunique")
        cdf["n_alt"] = alt_counts

        agg = (
            cdf.sort_values(["nb_sc", "steps", "nb_rank"], ascending=[False, True, True])
            .groupby("cand_metric_key", as_index=False)
            .agg(
                cand_ik14=("cand_ik14", "first"),
                cand_smiles=("cand_smiles", "first"),
                n_neighbors=("nb_sidx", "nunique"),
                max_modcos=("nb_sc", "max"),
                sum_modcos=("nb_sc", "sum"),
                min_neighbor_rank=("nb_rank", "min"),
                max_matched_peaks=("nb_nm", "max"),
                min_edit_steps=("steps", "min"),
                n_isomer_alternatives=("n_alt", "min"),
                primary_edit_type=("path", "first"),
                heavy_atoms=("heavy_atoms", "first"),
                mass_error_da=("mass_error_da", "min"),
            )
        )
        agg["primary_edit_type"] = agg["primary_edit_type"].str.split("/").str[0]
        frag_scores = sp.score_fragment_explanation(q_specs, agg["cand_smiles"].tolist(), cache=frag_cache)
        agg["frag_explained_intensity"] = np.asarray(frag_scores, dtype=np.float64)
        agg["frag_rank"] = agg["frag_explained_intensity"].rank(ascending=False, method="average")
        max_frag = float(np.nanmax(agg["frag_explained_intensity"])) if np.isfinite(agg["frag_explained_intensity"]).any() else np.nan
        agg["frag_gap"] = agg["frag_explained_intensity"] - max_frag
        agg["n_candidates"] = int(len(agg))
        q_best = float(agg["max_modcos"].max())
        agg["query_best_modcos"] = q_best
        agg["modcos_gap"] = agg["max_modcos"] - q_best
        agg["direct_match_cos"] = float(direct_cos)

        agg["query_id"] = int(sidx)
        agg["query_ik14"] = q_ik14
        agg["query_metric_key"] = q_mk
        agg["fold"] = np.int8(q_fold)
        agg["label"] = (agg["cand_metric_key"] == q_mk).astype(np.int8)
        agg["source_dataset"] = str(s_row["source_dataset"])
        agg["source_license"] = str(s_row["source_license"])

        has_pos = int(agg["label"].max()) == 1
        stats["with_candidates"] += 1
        if has_pos:
            stats["with_positive"] += 1

        dataset_frames.append(agg)
        audit_rows.append(
            {
                "query_id": int(sidx),
                "query_metric_key": q_mk,
                "query_fold": q_fold,
                "n_neighbors": len(nb),
                "n_candidates": int(len(agg)),
                "has_positive": has_pos,
                "neighbor_metric_keys": "|".join(nb_mks),
                "neighbor_folds": "|".join(str(f) for f in nb_folds),
            }
        )

        if (q_idx + 1) % 100 == 0:
            print(f"[progress] {q_idx + 1}/{len(selected)} queries | {stats} | {time.time() - t0:.1f}s", flush=True)
        if (time.time() - t0) / 3600.0 >= args.budget_hours:
            print(f"[budget] reached {args.budget_hours}h at query {q_idx + 1}", flush=True)
            break

    if not dataset_frames:
        raise RuntimeError("No candidate rows were generated; check input library or thresholds.")

    col_order = [
        "query_id", "query_ik14", "query_metric_key", "fold",
        "cand_ik14", "cand_metric_key", "cand_smiles", "label",
        "n_neighbors", "max_modcos", "sum_modcos", "min_neighbor_rank",
        "max_matched_peaks", "min_edit_steps", "n_isomer_alternatives",
        "primary_edit_type", "query_best_modcos", "modcos_gap", "direct_match_cos",
        "n_candidates", "heavy_atoms", "mass_error_da",
        "frag_explained_intensity", "frag_rank", "frag_gap",
        "source_dataset", "source_license",
    ]
    out_df = pd.concat(dataset_frames, ignore_index=True)[col_order]
    out_parquet = os.path.join(args.out_dir, "analog_ranker_dataset.parquet")
    out_df.to_parquet(out_parquet, index=False)

    audit_df = pd.DataFrame(audit_rows)
    audit_parquet = os.path.join(args.out_dir, "query_audit.parquet")
    audit_df.to_parquet(audit_parquet, index=False)

    manifest = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "pipeline_version": "clean-room-v1",
        "cli_args": vars(args),
        "source_summary": lib.source_summary,
        "generation_stats": stats,
        "output_rows": int(len(out_df)),
        "output_queries": int(out_df["query_id"].nunique()),
        "positive_queries": int(out_df.groupby("query_id")["label"].max().sum()),
        "positive_recall": float(out_df.groupby("query_id")["label"].max().mean()),
        "fold_query_counts": out_df.groupby("fold")["query_id"].nunique().to_dict(),
        "provenance_and_compliance": {
            "clean_room_implementation": True,
            "kaggle_reference_audited": "foysalemonshanto/casmi26-analog-src",
            "kaggle_reference_status": "isPrivate=true (403 Forbidden unauthenticated); NOT copied or redistributed.",
            "test_parquet_used_for_labels": False,
            "enveda_180_excluded": True,
            "strict_cv_fold_isolation": bool(args.strict_cv),
            "competition_folds_source": "work/validation/out/structures.parquet (tautomer-canonical metric_key)",
        },
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    manifest_path = os.path.join(args.out_dir, "provenance_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)

    print(
        f"[done] rows={len(out_df):,} queries={manifest['output_queries']:,} "
        f"pos_queries={manifest['positive_queries']:,} ({manifest['positive_recall']:.1%}) "
        f"elapsed={manifest['elapsed_seconds']}s",
        flush=True,
    )


if __name__ == "__main__":
    main()
