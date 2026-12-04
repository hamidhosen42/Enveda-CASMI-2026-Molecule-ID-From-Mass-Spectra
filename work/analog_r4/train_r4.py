"""R4: leakage-free retraining of the v66ag analog ranker (own training code).

Uses the public v66ag analog code (analog_core / analog_gen / frag_rescore, published in a public Kaggle notebook
Output, Apache-2.0 by Kaggle's terms for public notebooks; credit Jose Pedro Solano) for candidate generation and
features, and trains a new LightGBM LambdaRank ranker on leave-one-structure-out queries.

Leakage controls
- query structure is never a neighbour (exclude_struct) and neighbours with the query's InChIKey14 are dropped
- queries come only from identity fold 'hold' / 'np' of dmitriigluzdov's fold-safe FPNet split, i.e. structures the
  fold-0 FPNet never saw; FPNet features for them come from fpnet_fold0.pt only
- query spectra are subsampled (<= QMAX per structure) to mimic the test file (about 3 of 6 spectra kept)
- CV folds = md5(query InChIKey14) % 5; the enveda-np-examples structures are a separate holdout (never trained on
  in the evaluation models)

usage: python train_r4.py <comp_dir> <analog_src_dir> <out_dir> <n_hold> <hours>
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import random
import subprocess
import sys
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd

COMP, SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
N_HOLD = int(sys.argv[4]) if len(sys.argv) > 4 else 6000
HOURS = float(sys.argv[5]) if len(sys.argv) > 5 else 5.0
QMAX = 4
SEED = 0
sys.path.insert(0, SRC)
import analog_core as ac  # noqa: E402

LIB = None
QS = {}
T0 = time.time()


def log(*a):
    print(f"[r4 {(time.time() - T0) / 60:6.1f}m]", *a, flush=True)


def find(pat):
    return sorted(glob.glob("/kaggle/input/**/" + pat, recursive=True))


def one(s):
    lib = LIB
    q = QS[s]
    key = lib.structs.ik14.iat[s]
    try:
        dm, _ = ac.direct_match(lib, q, exclude_struct=s)
        old = ac.TOP_NEIGHBOURS
        ac.TOP_NEIGHBOURS = old + 8
        nb = ac.neighbours(lib, q, exclude_struct=s)
        ac.TOP_NEIGHBOURS = old
        nb = [x for x in nb if lib.structs.ik14.iat[x[0]] != key][:old]
        if not nb:
            return ("no_neighbour", s, None)
        c = ac.generate_candidates(lib, nb)
        if c.empty:
            return ("no_candidate", s, None)
        f = ac.features(c, q, frag_cache={})
        f["label"] = (f.ik14 == key).astype(np.int8)
        f["qid"] = int(s)
        f["qkey"] = key
        f["direct"] = float(dm)
        return ("ok", s, f)
    except Exception as e:  # noqa: BLE001
        return ("error:" + type(e).__name__, s, None)


def mrr(df, col):
    d = df.assign(r=df.groupby("qid")[col].rank(ascending=False, method="first"))
    p = d[d.label == 1]
    rr = (1.0 / p.r).groupby(p.qid).max().reindex(df.qid.unique()).fillna(0.0)
    return float(rr.mean()), float((rr == 1).mean())


def boot_ci(df, a, b, n=2000):
    """Paired bootstrap over queries of MRR(a) - MRR(b)."""
    def rr(col):
        d = df.assign(r=df.groupby("qid")[col].rank(ascending=False, method="first"))
        p = d[d.label == 1]
        return (1.0 / p.r).groupby(p.qid).max().reindex(df.qid.unique()).fillna(0.0).to_numpy()
    x = rr(a) - rr(b)
    rng = np.random.default_rng(SEED)
    bs = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(n)]
    return float(x.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def main():
    global LIB, QS
    os.makedirs(OUT, exist_ok=True)
    rep = {}
    LIB = ac.library_from_parquet(os.path.join(COMP, "train.parquet"))
    log(f"library {len(LIB.prec):,} spectra / {len(LIB.structs):,} structures")
    split = pd.read_parquet(find("casmi26-fold-safe-fpnet/split.parquet")[0])
    hold = set(split.inchikey14[split.fold == "hold"])
    np_keys = set(split.inchikey14[split.fold == "np"])
    import pyarrow.parquet as pq
    have = set(pq.ParquetFile(os.path.join(COMP, "train.parquet")).schema_arrow.names)
    cols = [c for c in ["ingest_lib", "inchikey14", "adduct", "ionization_mode", "precursor_mz",
                        "collision_energy_ev", "ms2_mzs", "ms2_normalized_intensities", "base_peak_intensity"]
            if c in have]
    log("train columns used", cols)
    tr = pd.read_parquet(os.path.join(COMP, "train.parquet"), columns=cols)
    tr = tr[tr.ingest_lib != "enveda-180"]
    if "base_peak_intensity" not in tr:
        tr["base_peak_intensity"] = [float(np.max(x)) if len(x) else 0.0 for x in tr.ms2_normalized_intensities]
    if "collision_energy_ev" not in tr:
        tr["collision_energy_ev"] = None
    np_keys |= set(tr.inchikey14[tr.ingest_lib == "enveda-np-examples"])
    sid = {k: i for i, k in enumerate(LIB.structs.ik14)}
    mass = LIB.structs.mass.to_numpy()
    rng = random.Random(SEED)
    hold_ids = [sid[k] for k in hold if k in sid and np.isfinite(mass[sid[k]]) and 150 <= mass[sid[k]] <= 1200]
    rng.shuffle(hold_ids)
    hold_ids = hold_ids[:N_HOLD]
    np_ids = [sid[k] for k in np_keys if k in sid]
    qids = hold_ids + np_ids
    rep["n_hold_queries"], rep["n_np_queries"] = len(hold_ids), len(np_ids)
    # query spectra: <= QMAX rows per structure, sorted like the test file (base peak intensity desc)
    want = {LIB.structs.ik14.iat[s]: s for s in qids}
    sub = tr[tr.inchikey14.isin(want)].copy()
    sub["r"] = [rng.random() for _ in range(len(sub))]
    sub = sub.sort_values("r").groupby("inchikey14").head(QMAX)
    sub = sub.sort_values("base_peak_intensity", ascending=False)
    QS = {}
    for r in sub.itertuples(index=False):
        m, i = ac.top_peaks(r.ms2_mzs, r.ms2_normalized_intensities, r.precursor_mz)
        if len(m) >= 3:
            QS.setdefault(want[r.inchikey14], []).append((r.adduct, float(r.precursor_mz), m, i))
    qids = [s for s in qids if s in QS]
    log(f"queries with spectra: {len(qids)} (hold {sum(s in set(hold_ids) for s in qids)})")
    # fold-0 FPNet logits for the query spectra (fold 0 never saw these identities)
    fp_in = sub[sub.inchikey14.isin({LIB.structs.ik14.iat[s] for s in qids})].copy()
    fp_in["molecule_id"] = fp_in.inchikey14
    fp_in.drop(columns=["r"]).to_parquet(os.path.join(OUT, "q_spectra.parquet"))
    code = os.path.dirname(os.path.dirname(find("casmi26-v3-models/code/casmi/fpnet.py")[0]))
    fold0 = find("casmi26-fold-safe-fpnet/fpnet_fold0.pt")[0]
    bits = np.load(find("casmi26-v2-pool/fp_bits.npy")[0])
    r = subprocess.run([sys.executable, os.path.join(SRC, "analog_fpnet.py"), os.path.join(OUT, "q_spectra.parquet"),
                        os.path.join(OUT, "q_logits.npz"), code, fold0, fold0], capture_output=True, text=True)
    log("fpnet:", (r.stdout + r.stderr).strip().splitlines()[-1:])
    z = np.load(os.path.join(OUT, "q_logits.npz"))
    logits = {k: a.astype(np.float32) for k, a in zip(z["keys"], z["f0"])}
    # features, in parallel
    stats, parts = {}, []
    ac.frag_spectra  # noqa: B018  (import check)
    with Pool(os.cpu_count()) as pool:
        for i, (st, s, f) in enumerate(pool.imap_unordered(one, qids, chunksize=2), 1):
            stats[st] = stats.get(st, 0) + 1
            if f is not None:
                zz = logits.get(LIB.structs.ik14.iat[s])
                f = ac.add_fp_features(f, zz, zz, bits)
                parts.append(f)
            if i % 250 == 0:
                log(i, stats)
            if (time.time() - T0) / 3600 > HOURS:
                log("budget reached"); pool.terminate(); break
    F = pd.concat(parts, ignore_index=True)
    F["is_np"] = F.qkey.isin(np_keys).astype(np.int8)
    F["fold"] = F.qkey.map(lambda k: int(hashlib.md5(k.encode()).hexdigest(), 16) % 5)
    # validation of the dataset itself
    rep["stats"] = stats
    rep["rows"], rep["queries"] = int(len(F)), int(F.qid.nunique())
    rep["dup_qid_cand"] = int(F.duplicated(["qid", "ik14"]).sum())
    rep["labels_per_query_max"] = int(F.groupby("qid").label.sum().max())
    rep["qkey_in_2_folds"] = int((F.groupby("qkey").fold.nunique() > 1).sum())
    rep["hold_np_overlap"] = int(len(set(F.qkey[F.is_np == 0]) & set(F.qkey[F.is_np == 1])))
    rep["fp_missing_share"] = float(F.fp_f0_z.isna().mean())
    pos = F.groupby("qid").label.max()
    rep["recall_ok"] = float(pos.mean())
    rep["recall_ok_np"] = float(F[F.is_np == 1].groupby("qid").label.max().mean())
    F.drop(columns=["smiles"]).to_parquet(os.path.join(OUT, "r4_dataset.parquet"))
    log("dataset", {k: rep[k] for k in ("rows", "queries", "dup_qid_cand", "recall_ok", "recall_ok_np")})

    import lightgbm as lgb
    FE_ALL = ac.FEATS + ac.FP_FEATS
    FE_NOAB = [c for c in FE_ALL if not c.startswith("fp_ab")]
    G = F[F.qid.isin(pos[pos == 1].index)].sort_values("qid").reset_index(drop=True)
    G["path_code"] = G.path_code.astype("category")
    P = dict(objective="lambdarank", learning_rate=0.05, num_leaves=31, min_data_in_leaf=40, feature_fraction=0.8,
             bagging_fraction=0.8, bagging_freq=1, lambda_l2=1.0, verbose=-1, seed=SEED,
             lambdarank_truncation_level=25)
    NR = 300

    def fit(d, fe):
        return lgb.train(P, lgb.Dataset(d[fe], d.label, group=d.groupby("qid", sort=False).size().to_numpy(),
                                        categorical_feature=["path_code"]), NR)

    old = lgb.Booster(model_file=os.path.join(SRC, "analog_ranker3.txt"))
    G["ar3"] = old.predict(G[old.feature_name()])
    H = G[G.is_np == 0].reset_index(drop=True)
    N = G[G.is_np == 1].reset_index(drop=True)
    for name, fe in (("r4_all", FE_ALL), ("r4_noab", FE_NOAB)):
        H[name] = np.nan
        for k in range(5):
            m = fit(H[H.fold != k], fe)
            H.loc[H.fold == k, name] = m.predict(H.loc[H.fold == k, fe])
        N[name] = fit(H, fe).predict(N[fe]) if len(N) else []
    H["b_sc"] = H.max_sc + 1e-3 * H.frag.fillna(0)
    N["b_sc"] = N.max_sc + 1e-3 * N.frag.fillna(0) if len(N) else []
    for tag, D in (("hold_oof", H), ("np_holdout", N), ("hold_oof_direct_lt_0.8", H[H.direct < 0.8]),
                   ("np_direct_lt_0.8", N[N.direct < 0.8] if len(N) else N)):
        if len(D) == 0:
            continue
        rep[tag] = {c: mrr(D, c) for c in ("ar3", "r4_all", "r4_noab", "b_sc")}
        rep[tag]["n_queries"] = int(D.qid.nunique())
        rep[tag]["r4_all_minus_ar3"] = boot_ci(D, "r4_all", "ar3")
        rep[tag]["r4_noab_minus_ar3"] = boot_ci(D, "r4_noab", "ar3")
    best = "r4_all" if rep["hold_oof"]["r4_all"][0] >= rep["hold_oof"]["r4_noab"][0] else "r4_noab"
    fe = FE_ALL if best == "r4_all" else FE_NOAB
    final = fit(G, fe)   # all labelled queries (hold + np)
    final.save_model(os.path.join(OUT, "analog_ranker_r4.txt"))
    rep["final_model"] = best
    rep["final_features"] = fe
    rep["hours"] = (time.time() - T0) / 3600
    json.dump(rep, open(os.path.join(OUT, "report_r4.json"), "w"), indent=1)
    log("REPORT", json.dumps(rep))


if __name__ == "__main__":
    main()
