import numpy as np, pandas as pd, lightgbm as lgb
P = pd.read_parquet("work/ea2/out/features.parquet")
g = P.groupby("qid")
for c in ["fp", "pop"] + [c for c in P.columns if c.startswith("fr_")]:
    P[c + "_z"] = (P[c] - g[c].transform("mean")) / (g[c].transform("std") + 1e-9)
P["proxy"] = P.fp_z + 0.25 * P.pop_z * g["pop"].transform("std").fillna(0).values  # = z(fp)+0.25*pop up to a per-group constant
P["proxy"] = P.fp_z + 0.25 * P["pop"]
P["prank"] = P.groupby("qid").proxy.rank(ascending=False, method="first")
FE = [c for c in P.columns if (c.startswith("fr_") or c.startswith("ds_")) and not c.endswith("_raw")] + ["fp_z", "pop_z", "pop", "prank"]
ids = np.array(sorted(P.qid.unique())); rng = np.random.default_rng(0); rng.shuffle(ids)
fold = {q: i % 5 for i, q in enumerate(ids)}; P["fold"] = P.qid.map(fold); P["m"] = np.nan
for f in range(5):
    tr = P[P.fold != f].sort_values("qid"); te = P[P.fold == f]
    m = lgb.LGBMRanker(n_estimators=400, learning_rate=0.03, num_leaves=31, min_child_samples=20, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, verbose=-1)
    m.fit(tr[FE], tr.label, group=tr.groupby("qid", sort=True).size().values); P.loc[te.index, "m"] = m.predict(te[FE])
def mrr(col, freeze_top=False):
    rr = []
    for q, gg in P.groupby("qid"):
        gg = gg.sort_values("prank")
        if freeze_top:
            lead = gg.iloc[:1]; rest = gg.iloc[1:].sort_values(col, ascending=False); order = pd.concat([lead, rest])
        else:
            order = gg.sort_values(col, ascending=False)
        r = int(np.argmax(order.label.values)) + 1
        rr.append(1 / r if r <= 25 else 0)
    return np.array(rr)
b = mrr("proxy"); print("proxy MRR", b.mean().round(4))
for col, fz in [("m", False), ("m", True), ("fr_def_z", True)]:
    r = mrr(col, fz); d = r - b; bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
    print(col, "rank1 fixed" if fz else "full", r.mean().round(4), f"{d.mean():+.4f} [{np.percentile(bs,2.5):+.4f},{np.percentile(bs,97.5):+.4f}]")
