"""Validate the generated analog-ranking dataset for schema, quality, and split leakage."""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))

EXPECTED_COLUMNS = [
    "query_id", "query_ik14", "query_metric_key", "fold",
    "cand_ik14", "cand_metric_key", "cand_smiles", "label",
    "n_neighbors", "max_modcos", "sum_modcos", "min_neighbor_rank",
    "max_matched_peaks", "min_edit_steps", "n_isomer_alternatives",
    "primary_edit_type", "query_best_modcos", "modcos_gap", "direct_match_cos",
    "n_candidates", "heavy_atoms", "mass_error_da",
    "frag_explained_intensity", "frag_rank", "frag_gap",
    "source_dataset", "source_license",
]

DISALLOWED_LICENSES = {"CC BY-SA 4.0", "CC BY-NC 4.0", "CC BY-NC-SA 4.0"}


def validate(out_dir: str) -> dict:
    ds_path = os.path.join(out_dir, "analog_ranker_dataset.parquet")
    audit_path = os.path.join(out_dir, "query_audit.parquet")
    manifest_path = os.path.join(out_dir, "provenance_manifest.json")

    df = pd.read_parquet(ds_path)
    audit = pd.read_parquet(audit_path)
    manifest = json.load(open(manifest_path, encoding="utf-8"))
    strict_cv = bool(manifest.get("cli_args", {}).get("strict_cv", True))

    checks: dict[str, dict] = {}
    all_passed = True

    def record(name: str, passed: bool, details: dict) -> None:
        nonlocal all_passed
        checks[name] = {"passed": bool(passed), **details}
        if not passed:
            all_passed = False

    # 1. Schema check
    missing_cols = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    extra_cols = [c for c in df.columns if c not in EXPECTED_COLUMNS]
    record("schema", len(missing_cols) == 0 and len(extra_cols) == 0, {
        "missing_columns": missing_cols,
        "extra_columns": extra_cols,
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
    })

    # 2. Duplicate check on (query_id, cand_metric_key)
    dup_count = int(df.duplicated(subset=["query_id", "cand_metric_key"]).sum())
    record("duplicates", dup_count == 0, {"duplicate_query_candidate_pairs": dup_count})

    # 3. Missing values & non-finite numeric audit
    null_counts = {c: int(df[c].isna().sum()) for c in df.columns if int(df[c].isna().sum()) > 0}
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    inf_counts = {c: int(np.isinf(df[c]).sum()) for c in num_cols if int(np.isinf(df[c]).sum()) > 0}
    critical_no_nulls = [c for c in EXPECTED_COLUMNS if c not in ("frag_explained_intensity", "frag_rank", "frag_gap")]
    crit_nulls = {c: int(df[c].isna().sum()) for c in critical_no_nulls if int(df[c].isna().sum()) > 0}
    record("missing_and_finite", len(crit_nulls) == 0 and len(inf_counts) == 0, {
        "all_null_counts": null_counts,
        "critical_null_counts": crit_nulls,
        "non_finite_counts": inf_counts,
    })

    # 4. Label integrity
    label_vals = sorted(df["label"].unique().tolist())
    label_match = bool((df["label"] == (df["cand_metric_key"] == df["query_metric_key"]).astype(int)).all())
    pos_per_query_max = int(df.groupby("query_id")["label"].sum().max()) if len(df) else 0
    record("label_integrity", set(label_vals).issubset({0, 1}) and label_match and pos_per_query_max <= 1, {
        "unique_labels": label_vals,
        "matches_metric_key_equality": label_match,
        "max_positives_per_query": pos_per_query_max,
    })

    # 5. Split leakage: no query_metric_key spans >1 fold
    mk_folds = df.groupby("query_metric_key")["fold"].nunique()
    leaked_mks = int((mk_folds > 1).sum())
    fold_vals = sorted(int(x) for x in df["fold"].unique().tolist())
    record("fold_metric_key_disjoint", leaked_mks == 0 and set(fold_vals).issubset({0, 1, 2, 3, 4}), {
        "metric_keys_in_multiple_folds": leaked_mks,
        "folds_present": fold_vals,
    })

    # 6. Competition fold alignment check against work/validation/out/structures.parquet
    comp_path = os.path.join(PROJ, "work", "validation", "out", "structures.parquet")
    if os.path.exists(comp_path):
        comp = pd.read_parquet(comp_path, columns=["metric_key", "fold"]).drop_duplicates("metric_key")
        q_folds = df[["query_metric_key", "fold"]].drop_duplicates()
        merged = q_folds.merge(comp, left_on="query_metric_key", right_on="metric_key", how="inner", suffixes=("_ds", "_comp"))
        mismatches = int((merged["fold_ds"] != merged["fold_comp"]).sum())
        record("competition_fold_alignment", mismatches == 0, {
            "overlapping_query_metric_keys": int(len(merged)),
            "fold_mismatches": mismatches,
        })

    # 7. Neighbor leakage check (self-match and same-fold neighbor)
    self_nb_leaks = 0
    same_fold_nb_leaks = 0
    for r in audit.itertuples(index=False):
        nb_mks = [x for x in str(r.neighbor_metric_keys).split("|") if x]
        nb_fs = [int(x) for x in str(r.neighbor_folds).split("|") if x]
        if str(r.query_metric_key) in nb_mks:
            self_nb_leaks += 1
        if int(r.query_fold) in nb_fs:
            same_fold_nb_leaks += 1
    nb_ok = (self_nb_leaks == 0) and ((same_fold_nb_leaks == 0) if strict_cv else True)
    record("neighbor_leakage", nb_ok, {
        "strict_cv_enabled": strict_cv,
        "self_metric_key_neighbor_leaks": self_nb_leaks,
        "same_fold_neighbor_leaks": same_fold_nb_leaks,
    })

    # 8. License compliance check
    licenses = df["source_license"].value_counts().to_dict()
    bad_licenses = sorted(set(licenses.keys()) & DISALLOWED_LICENSES)
    record("license_compliance", len(bad_licenses) == 0, {
        "row_counts_by_license": licenses,
        "disallowed_licenses_found": bad_licenses,
    })

    # 9. Summary statistics
    pos_queries = int(df.groupby("query_id")["label"].max().sum())
    n_queries = int(df["query_id"].nunique())
    summary = {
        "rows": int(len(df)),
        "queries": n_queries,
        "positive_queries": pos_queries,
        "positive_query_recall": round(pos_queries / n_queries, 4) if n_queries else 0.0,
        "mean_candidates_per_query": round(len(df) / n_queries, 2) if n_queries else 0.0,
        "fold_row_counts": {int(k): int(v) for k, v in df["fold"].value_counts().sort_index().items()},
        "fold_query_counts": {int(k): int(v) for k, v in df.groupby("fold")["query_id"].nunique().sort_index().items()},
    }

    report = {"all_passed": all_passed, "summary": summary, "checks": checks}
    report_path = os.path.join(out_dir, "validation_report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate generated analog-ranking dataset.")
    parser.add_argument("--out-dir", default=os.path.join(HERE, "out"))
    args = parser.parse_args()
    report = validate(args.out_dir)
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
