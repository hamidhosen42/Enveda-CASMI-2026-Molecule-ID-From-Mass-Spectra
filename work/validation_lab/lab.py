"""Validation lab: score ranker variants on the leak-free R4 analog dataset and write a self-contained HTML dashboard.

usage: .venv/bin/python lab.py <run_dir with r4_dataset.parquet + analog_ranker3.txt> <out.html>

Variants: ar3 (v66ag analog_ranker3, provenance unknown), r4 OOF (own training code, structure-disjoint 5-fold on
'hold' queries; NP panel scored by a model trained on all hold queries), baseline neighbour cosine.
Per query: rank of the truth under each variant, rescue / break vs ar3, paired bootstrap CI.
"""
import json
import sys

import lightgbm as lgb
import numpy as np
import pandas as pd

RUN, OUT = sys.argv[1], sys.argv[2]
FEATS = ["n_nb", "max_sc", "sum_sc", "min_rank", "max_nm", "min_steps", "n_alt", "frag", "frag_rank", "frag_gap",
         "n_cands", "path_code", "q_best_sc", "sc_gap", "atoms"]
FP = ["fp_ab_z", "fp_ab_rank", "fp_f0_z", "fp_f0_rank"]
P = dict(objective="lambdarank", learning_rate=0.05, num_leaves=31, min_data_in_leaf=40, feature_fraction=0.8,
         bagging_fraction=0.8, bagging_freq=1, lambda_l2=1.0, verbose=-1, seed=0, lambdarank_truncation_level=25)

F = pd.read_parquet(f"{RUN}/r4_dataset.parquet")
pos = F.groupby("qid").label.max()
G = F[F.qid.isin(pos[pos == 1].index)].sort_values("qid").reset_index(drop=True)
old = lgb.Booster(model_file=f"{RUN}/analog_ranker3.txt")
G["ar3"] = old.predict(G[old.feature_name()])
G["base"] = G.max_sc + 1e-3 * G.frag.fillna(0)


def fit(d, fe):
    return lgb.train(P, lgb.Dataset(d[fe], d.label, group=d.groupby("qid", sort=False).size().to_numpy(),
                                    categorical_feature=["path_code"]), 300)


H, N = G[G.is_np == 0].copy(), G[G.is_np == 1].copy()
for name, fe in (("r4", FEATS + FP), ("r4_noab", FEATS + [c for c in FP if "f0" in c])):
    for k in range(5):
        H.loc[H.fold == k, name] = fit(H[H.fold != k], fe).predict(H.loc[H.fold == k, fe])
    N[name] = fit(H, fe).predict(N[fe])
G = pd.concat([H, N])
VARS = ["ar3", "r4", "r4_noab", "base"]


def truth_rank(df, col):
    r = df.groupby("qid")[col].rank(ascending=False, method="first")
    return r[df.label == 1].groupby(df.qid[df.label == 1]).min()


Q = G.groupby("qid").agg(qkey=("qkey", "first"), is_np=("is_np", "first"), direct=("direct", "first"),
                         n_cands=("n_cands", "first"), q_best_sc=("q_best_sc", "first"))
for v in VARS:
    Q["rank_" + v] = truth_rank(G, v)
Q = Q.reset_index()


def summary(q):
    out = {"n": int(len(q))}
    rng = np.random.default_rng(0)
    for v in VARS:
        rr = 1.0 / q["rank_" + v]
        out[v] = {"mrr": float(rr.mean()), "top1": float((q["rank_" + v] == 1).mean())}
    for v in ("r4", "r4_noab"):
        d = (1.0 / q["rank_" + v] - 1.0 / q.rank_ar3).to_numpy()
        bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)] if len(d) else [0]
        out[v]["delta_vs_ar3"] = [float(d.mean()) if len(d) else 0, float(np.percentile(bs, 2.5)),
                                  float(np.percentile(bs, 97.5))]
        out[v]["rescues"] = int(((q["rank_" + v] == 1) & (q.rank_ar3 > 1)).sum())
        out[v]["breaks"] = int(((q["rank_" + v] > 1) & (q.rank_ar3 == 1)).sum())
    return out


panels = {"Panel A: fold-0 hold (OOF)": Q[Q.is_np == 0], "Panel B: Enveda NP holdout": Q[Q.is_np == 1],
          "Panel A, no direct match (direct<0.8)": Q[(Q.is_np == 0) & (Q.direct < 0.8)],
          "Panel B, no direct match (direct<0.8)": Q[(Q.is_np == 1) & (Q.direct < 0.8)]}
S = {k: summary(v) for k, v in panels.items()}
recall = {"hold": float(F[F.is_np == 0].groupby("qid").label.max().mean()),
          "np": float(F[F.is_np == 1].groupby("qid").label.max().mean())}
rows = Q.assign(d=1.0 / Q.rank_r4 - 1.0 / Q.rank_ar3).sort_values("d").round(4).to_dict("records")
data = {"summary": S, "recall": recall, "rows": rows, "run": RUN.split("/")[-1], "n_rows": int(len(F))}
json.dump(data, open(OUT.replace(".html", ".json"), "w"))
html = open(__file__.replace("lab.py", "dashboard_template.html")).read().replace("/*DATA*/null", json.dumps(data))
open(OUT, "w").write(html)
print(json.dumps(S, indent=1))
print("recall", recall, "->", OUT)
