"""J1 swap rule on C2: lists = top-25 by the proxy order nn_z + 0.25 pop_z (stand-in for the pipeline order);
LightGBM judge (5-fold by id) trained on those lists; swap = judge's best of top-K over rank 1 by margin >= m ->
best to rank 1, old rank 1 to rank 2. Scenario A (real docs) and B (truth docs = random decoy docs)."""
import sys, numpy as np, pandas as pd, lightgbm as lgb
sys.path.insert(0, "work/j1"); import judge_c2 as J
FE = [f for f in J.FEATS if f not in ("train", "fp_na", "pop_na", "n_list")]
import os; D = pd.read_pickle(os.environ["ROWS"]) if os.environ.get("ROWS") else J.build(); D = D[D.fp.notna() & D["pop"].notna()]
D = D[(D.groupby("id").y.transform("sum") > 0) & (D.groupby("id").y.transform("size") >= 2)]
cols = ["pop", "log1p_pubmed", "log1p_patents", "n_vendors", "n_depositors", "np_coconut", "np_lotus", "src_spectral_library", "src_natural_product", "src_metabolite_pathway"]


def cf(df, seed):
    df = df.copy(); rng = np.random.default_rng(seed)
    for k, g in df.groupby("id"):
        dec = g[g.y == 0]; df.loc[g[g.y == 1].index, cols] = dec.iloc[rng.integers(len(dec))][cols].values
    return df


def prep(df):
    df = J.add_feats(df); df["proxy"] = df.nn_z + 0.25 * df.pop_z.fillna(-3)
    df["prank"] = df.groupby("id").proxy.rank(ascending=False, method="first")
    df = df[df.prank <= 25].copy()
    return J.add_feats(df.drop(columns=[c for c in df.columns if c.endswith(("_z", "_rk", "_gap"))]).assign()).assign(prank=df.prank.values, proxy=df.proxy.values)


def evaluate(df, tag):
    ids = np.array(sorted(df.id.unique())); rng = np.random.default_rng(0); rng.shuffle(ids)
    fold = {k: i % 5 for i, k in enumerate(ids)}; df["fold"] = df.id.map(fold); df["judge"] = np.nan
    feats = FE + ["prank"]
    for f in range(5):
        tr = df[df.fold != f].sort_values("id"); te = df[df.fold == f]
        m = lgb.LGBMRanker(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=20, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, verbose=-1)
        m.fit(tr[feats], tr.y, group=tr.groupby("id", sort=True).size().values); df.loc[te.index, "judge"] = m.predict(te[feats])
    print(f"\n[{tag}]")
    for K in (5, 10):
        for mg in (0.0, 0.5, 1.0, 2.0, 3.0):
            rr0, rr1, sw, good, bad = [], [], 0, 0, 0
            for k, g in df.groupby("id"):
                g = g.sort_values("prank"); y = g.y.values; js = g.judge.values
                r0 = int(np.argmax(y)) + 1 if y.any() else 0
                order = list(range(len(g)))
                top = int(np.argmax(js[:K]))
                if top != 0 and js[top] - js[0] >= mg:
                    order = [top, 0] + [i for i in order if i not in (top, 0)]; sw += 1
                    good += int(y[top] == 1); bad += int(y[0] == 1)
                r1 = order.index(int(np.argmax(y))) + 1 if y.any() else 0
                rr0.append(1 / r0 if 0 < r0 <= 25 else 0); rr1.append(1 / r1 if 0 < r1 <= 25 else 0)
            print(f"  K{K} margin {mg:.1f}: proxy MRR {np.mean(rr0):.4f} -> {np.mean(rr1):.4f} ({np.mean(rr1)-np.mean(rr0):+.4f})  swaps {sw}  right {good}  wrong-removed {bad}")


if __name__ == "__main__":
    evaluate(prep(D), "A real docs")
    evaluate(prep(cf(D, 0)), "B undocumented truth, seed 0")
