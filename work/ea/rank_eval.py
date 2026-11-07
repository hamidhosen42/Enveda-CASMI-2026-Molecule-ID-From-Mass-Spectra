"""E-A evaluation on the isomer panels: single scorers vs LightGBM lambdarank (formula-grouped CV), paired bootstrap.

usage: python rank_eval.py  -> prints tables, writes work/ea/out/results.json
MRR@25 per query; ties broken at random (seeded) so constant scorers get chance-level MRR.
"""
import json, os, sys
import numpy as np, pandas as pd
import lightgbm as lgb
from sklearn.model_selection import GroupKFold

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
rng = np.random.default_rng(0)
P = pd.read_parquet(os.path.join(OUT, "features.parquet")).reset_index(drop=True)
P["tie"] = rng.random(len(P))
FR = [c for c in P.columns if c.startswith("fr_")]
DS = [c for c in P.columns if c.startswith("ds_")]
NN = ["nn_sanpier"]


def zq(df, cols):
    g = df.groupby("qid")[cols]
    return ((df[cols] - g.transform("mean")) / g.transform("std").replace(0, np.nan)).fillna(0.0).add_prefix("z_")


P = pd.concat([P, zq(P, FR + DS + NN)], axis=1)


def rr(df, score):
    s = df.assign(_s=np.nan_to_num(score, nan=-1e9))
    s = s.sort_values(["qid", "_s", "tie"], ascending=[True, False, False])
    s["rank"] = s.groupby("qid").cumcount() + 1
    t = s[s.label == 1].set_index("qid")["rank"]
    return pd.Series(np.where(t <= 25, 1.0 / t, 0.0), index=t.index)


def boot(a, b, n=2000):
    d = (a - b).values
    idx = rng.integers(0, len(d), (n, len(d)))
    m = d[idx].mean(1)
    return float(d.mean()), float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))


res = {"single": {}, "lgb": {}}
panels = {"NP": P[P.panel == "NP"], "VAL": P[P.panel == "VAL"]}
print("queries", {k: v.qid.nunique() for k, v in panels.items()}, "| mean cands", round(P.groupby("qid").size().mean(), 1))
print("\n== single scorers (MRR@25) ==")
for name, df in panels.items():
    row = {"random": float(rr(df, np.zeros(len(df))).mean())}
    for c in FR + NN + DS:
        if df[c].notna().any():
            row[c] = float(rr(df, df[c].values).mean())
            row["-" + c] = float(rr(df, -df[c].values).mean()) if c.startswith("ds_") else None
    res["single"][name] = row
    best = sorted(((v, k) for k, v in row.items() if v is not None), reverse=True)[:12]
    print(name, " | ".join(f"{k} {v:.3f}" for v, k in best))

SETS = {"FR": FR + ["z_" + c for c in FR], "FR+DS": FR + DS + ["z_" + c for c in FR + DS],
        "FR+NN": FR + NN + ["z_" + c for c in FR + NN], "FR+DS+NN": FR + DS + NN + ["z_" + c for c in FR + DS + NN],
        "NN": NN + ["z_nn_sanpier"], "DS": DS + ["z_" + c for c in DS]}
PARAMS = dict(objective="lambdarank", metric="map", eval_at=[25], learning_rate=0.05, num_leaves=15, min_data_in_leaf=40,
              feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, lambda_l2=1.0, verbose=-1, seed=0)


def cv(df, cols, rounds=300):
    df = df.sort_values("qid").reset_index(drop=True)
    oof = np.full(len(df), np.nan)
    for tr, te in GroupKFold(5).split(df, groups=df.formula):
        a, b = df.iloc[tr], df.iloc[te]
        ds_ = lgb.Dataset(a[cols], a.label, group=a.groupby("qid", sort=False).size().values)
        m = lgb.train(PARAMS, ds_, rounds)
        oof[te] = m.predict(b[cols])
    return df, oof


print("\n== LightGBM lambdarank, 5-fold GroupKFold by formula (OOF MRR@25) ==")
base = {}
for sname, cols in SETS.items():
    use = P if "NN" not in sname else P[P.panel == "VAL"]   # sanpier saw the NP structures: NN models on VAL only
    df, oof = cv(use, cols)
    out = {}
    for pn in ("NP", "VAL"):
        sub = df.panel == pn
        if sub.sum() == 0:
            continue
        r = rr(df[sub], oof[sub.values])
        out[pn] = float(r.mean())
        base.setdefault((pn, sname), r)
    res["lgb"][sname] = out
    print(f"{sname:9s}", " | ".join(f"{k} {v:.3f}" for k, v in out.items()))

print("\n== paired bootstrap vs MetFrag-lite default (fr_def) ==")
res["boot"] = {}
for (pn, sname), r in base.items():
    ref = rr(panels[pn], panels[pn]["fr_def"].values).reindex(r.index)
    m, lo, hi = boot(r, ref)
    res["boot"][f"{pn}:{sname}"] = (m, lo, hi)
    print(f"{pn:3s} {sname:9s} delta {m:+.3f}  95% CI [{lo:+.3f}, {hi:+.3f}]")
json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
