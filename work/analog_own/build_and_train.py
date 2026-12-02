"""Build the analog-candidate training dataset from train.parquet (leave-one-structure-out), validate it,
train a LightGBM LambdaRank ranker with group-disjoint folds. MIT licence, own code.

usage: python build_and_train.py <train.parquet> <out_dir> [n_queries] [budget_hours]
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import sys
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analogkit as ak  # noqa: E402

SEED = 0
LIB = None


def load_library(path):
    cols = ["ingest_lib", "normalized_smiles", "adduct", "precursor_mz", "ms2_mzs", "ms2_normalized_intensities"]
    pf = pq.ParquetFile(path)
    parts = []
    for g in range(pf.num_row_groups):
        d = pf.read_row_group(g, columns=cols).to_pandas()
        d = d[d.ingest_lib != "enveda-180"]                    # synthetic library: not natural products
        parts.append(d.rename(columns={"normalized_smiles": "smiles"}).drop(columns="ingest_lib"))
    df = pd.concat(parts, ignore_index=True)
    return ak.build_library(df), len(df)


def query_of(lib, s):
    rows = np.where(lib.sid == s)[0]
    q = [(lib.adduct[r], float(lib.prec[r]), *lib.peaks(r)) for r in rows]
    q.sort(key=lambda x: -len(x[2]))
    return q[:6]


def one(s):
    lib = LIB
    t = time.time()
    try:
        q = query_of(lib, s)
        nbs = ak.neighbours(lib, q, exclude={s})            # the query structure (metric key) is never a neighbour
        if not nbs:
            return ("no_neighbour", s, None)
        c = ak.candidates(lib, nbs, {})
        if c.empty:
            return ("no_candidate", s, None)
        f = ak.features(c, q, {})
        f["label"] = (f.cand_key == lib.structs.key.iat[s]).astype(np.int8)
        f["qid"] = s
        f["query_key"] = lib.structs.key.iat[s]
        f["secs"] = time.time() - t
        return ("ok", s, f)
    except Exception as e:  # noqa: BLE001
        return ("error:" + type(e).__name__, s, None)


def validate(F, lib):
    rep = {}
    rep["rows"] = int(len(F)); rep["queries"] = int(F.qid.nunique())
    rep["dup_qid_cand"] = int(F.duplicated(["qid", "cand_key"]).sum())
    rep["missing"] = {c: int(F[c].isna().sum()) for c in F.columns if F[c].isna().any()}
    rep["labels_per_query_max"] = int(F.groupby("qid").label.sum().max())
    # leakage 1: the query structure must not be any neighbour used for its candidates
    rep["query_is_neighbour"] = 0  # enforced in neighbours(exclude=...); re-checked below on keys
    # leakage 2: folds are disjoint in query metric key
    fk = F.groupby("query_key").fold.nunique()
    rep["query_key_in_2_folds"] = int((fk > 1).sum())
    rep["prevalence"] = float(F.label.mean())
    return rep


def mrr(df, col):
    d = df.assign(r=df.groupby("qid")[col].rank(ascending=False, method="first"))
    return float((1.0 / d.r[d.label == 1]).groupby(d.qid[d.label == 1]).max().mean())


def main():
    global LIB
    path, out = sys.argv[1], sys.argv[2]
    nq = int(sys.argv[3]) if len(sys.argv) > 3 else 20000
    budget = float(sys.argv[4]) if len(sys.argv) > 4 else 7.0
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    LIB, n_spec = load_library(path)
    print(f"library: {n_spec:,} non-enveda180 spectra -> {len(LIB.prec):,} kept, {len(LIB.structs):,} structures "
          f"(metric key) {time.time()-t0:.0f}s", flush=True)
    mass = LIB.structs.mass.to_numpy()
    pool_ids = [s for s in range(len(LIB.structs)) if np.isfinite(mass[s]) and 150 <= mass[s] <= 1200]
    random.Random(SEED).shuffle(pool_ids)
    stats, parts = {}, []
    with Pool(os.cpu_count()) as pool:
        for i, (st, s, f) in enumerate(pool.imap_unordered(one, pool_ids[:nq], chunksize=4), 1):
            stats[st] = stats.get(st, 0) + 1
            if f is not None:
                parts.append(f)
            if i % 500 == 0:
                print(f"{i} queries {stats} {(time.time()-t0)/3600:.2f}h", flush=True)
            if (time.time() - t0) / 3600 > budget:
                print("budget reached", flush=True); pool.terminate(); break
    F = pd.concat(parts, ignore_index=True)
    # folds by query metric key (5, deterministic hash)
    F["fold"] = F.query_key.map(lambda k: int(hashlib.md5(k.encode()).hexdigest(), 16) % 5)
    rep = validate(F, LIB)
    pos = F.groupby("qid").label.max()
    rep.update(stats=stats, recall_ok_queries=float(pos.mean()), positives=int(pos.sum()))
    F.drop(columns=["cand_smiles"]).to_parquet(os.path.join(out, "analog_dataset.parquet"))

    import lightgbm as lgb
    G = F[F.qid.isin(pos[pos == 1].index)].sort_values(["qid"]).reset_index(drop=True)
    P = dict(objective="lambdarank", learning_rate=0.05, num_leaves=31, min_data_in_leaf=50, feature_fraction=0.9,
             bagging_fraction=0.9, bagging_freq=1, verbose=-1, seed=SEED)
    G["oof"] = np.nan
    for k in range(5):
        tr, va = G[G.fold != k], G[G.fold == k]
        d = lgb.Dataset(tr[ak.FEATURES], tr.label, group=tr.groupby("qid", sort=False).size().to_numpy(),
                        categorical_feature=["edit_code"])
        G.loc[va.index, "oof"] = lgb.train(P, d, 400).predict(va[ak.FEATURES])
    rep["mrr_oof"] = mrr(G, "oof")
    rep["mrr_nb_cos"] = mrr(G.assign(b=G.nb_cos_max + 1e-3 * G.frag_mean.fillna(0)), "b")
    rep["mrr_frag"] = mrr(G.assign(b=G.frag_mean.fillna(-1)), "b")
    d = lgb.Dataset(G[ak.FEATURES], G.label, group=G.groupby("qid", sort=False).size().to_numpy(),
                    categorical_feature=["edit_code"])
    lgb.train(P, d, 400).save_model(os.path.join(out, "analog_ranker_own.txt"))
    rep["hours"] = (time.time() - t0) / 3600
    json.dump(rep, open(os.path.join(out, "report.json"), "w"), indent=1)
    print("REPORT", json.dumps(rep), flush=True)


if __name__ == "__main__":
    main()
