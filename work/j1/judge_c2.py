"""J1: does a learned joint judge (heliosli CV-JOINT idea) beat the neural + documentation order on leak-free NPs?

C2 bench (234 enveda np-examples, truth + pool decoys at 10 ppm). Signals, all leak-free for these ids:
  neural  NN1 ep16 + ep48 (np-examples held out; twins of the deployed sanpier v1 / v80 halves)
  fpnet   dmitriigluzdov fold-safe FPNet fold 0 (panel NPs excluded from its training), cached fold0_full scores
  docs    PubChem popularity prior (pop, pubmed, patents, vendors, sources, NP flags)
Judge = LightGBM lambdarank, 5-fold CV grouped by id. Compared with: neural only, neural + 0.25 z(pop).
Scenario B (Class-2-like): the truth's documentation is replaced by its list's median decoy documentation.
usage: python judge_c2.py
"""
import os, pickle, numpy as np, pandas as pd
from rdkit import Chem, RDLogger
RDLogger.DisableLog("rdApp.*")
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
C2 = os.path.join(PROJ, "work/c2/out"); EXT = os.path.join(PROJ, "external/datasets")
B = pickle.load(open(os.path.join(C2, "bench.pkl"), "rb"))["bench"]
S16 = np.load(os.path.join(C2, "scores_nn1_e016.npz")); S48 = np.load(os.path.join(C2, "scores_nn1_e048.npz"))
_k = {}


def k14(s):
    if s not in _k:
        m = Chem.MolFromSmiles(s); _k[s] = Chem.MolToInchiKey(m)[:14] if m is not None else None
    return _k[s]


def build():
    cache = os.path.join(HERE, "rows.pkl")
    if os.path.exists(cache):
        return pd.read_pickle(cache)
    pf = pd.read_parquet(os.path.join(EXT, "dmitriigluzdov__casmi26-fold-safe-fpnet/panel_fpnet_scores.parquet"),
                         columns=["molecule", "tier_row", "fold0_full"])
    T = os.path.join(EXT, "ahmedberatozer__casmi26-pubchem-tier")
    off = np.load(os.path.join(T, "pc_off.npy"), mmap_mode="r"); sm = np.load(os.path.join(T, "pc_smiles.npy"), mmap_mode="r")
    keys = sorted(set(S16.files) & set(S48.files) & set(B))
    pf = pf[pf.molecule.astype(str).isin(keys)]
    FP = {}
    for mol, g in pf.groupby(pf.molecule.astype(str)):
        d = {}
        for r, s in zip(g.tier_row.values, g.fold0_full.values):
            kk = k14(bytes(sm[off[r]:off[r + 1]]).decode())
            if kk and (kk not in d or s > d[kk]):
                d[kk] = float(s)
        FP[mol] = d
    pop = pd.read_csv(os.path.join(EXT, "dmitriigluzdov__casmi26-pubchem-popularity-prior/pool_popularity.csv"),
                      usecols=["inchikey14", "pop", "log1p_pubmed", "log1p_patents", "n_vendors", "n_depositors",
                               "np_coconut", "np_lotus", "src_spectral_library", "src_natural_product", "src_metabolite_pathway"])
    pop = pop.drop_duplicates("inchikey14").set_index("inchikey14")
    rows = []
    for k in keys:
        b = B[k]; smis = [b["truth_smiles"]] + list(b["cand_smiles"]); tr = [0] + [int(x) for x in b["cand_train"]]
        a16, a48 = np.asarray(S16[k], float), np.asarray(S48[k], float)
        ok = np.isfinite(a16) & np.isfinite(a48)
        z = lambda v: (v - v[ok].mean()) / (v[ok].std() + 1e-9)
        nn = 0.5 * z(a16) + 0.5 * z(a48)
        for i, s in enumerate(smis):
            if not ok[i]:
                continue
            kk = k14(s); p = pop.loc[kk] if kk in pop.index else None
            rows.append(dict(id=k, i=i, y=int(i == 0), nn=nn[i], fp=FP.get(k, {}).get(kk, np.nan), train=tr[i],
                             **({c: float(p[c]) for c in pop.columns} if p is not None else {c: np.nan for c in pop.columns})))
    df = pd.DataFrame(rows); df.to_pickle(cache)
    return df


def add_feats(df):
    df = df.copy()
    g = df.groupby("id")
    for c in ["nn", "fp", "pop", "log1p_pubmed", "n_vendors"]:
        mu, sd = g[c].transform("mean"), g[c].transform("std").fillna(0) + 1e-9
        df[c + "_z"] = (df[c] - mu) / sd
        df[c + "_rk"] = g[c].rank(ascending=False, method="min")
        df[c + "_gap"] = df[c] - g[c].transform("max")
    df["fp_na"] = df.fp.isna().astype(int); df["pop_na"] = df["pop"].isna().astype(int)
    df["n_list"] = g.y.transform("size")
    return df


FEATS = ["nn_z", "nn_rk", "nn_gap", "fp_z", "fp_rk", "fp_gap", "fp_na", "pop_z", "pop_rk", "pop_gap", "pop_na",
         "log1p_pubmed_z", "log1p_patents", "n_vendors_z", "n_depositors", "np_coconut", "np_lotus", "src_spectral_library",
         "src_natural_product", "src_metabolite_pathway", "train", "n_list"]


def mrr(df, col):
    rr, t1 = [], []
    for _, g in df.groupby("id"):
        s = g[col].fillna(-1e9).values; y = g.y.values
        r = 1 + int(np.sum(s > s[y == 1][0])) + int(np.sum((s == s[y == 1][0]) & (y == 0)))
        rr.append(1 / r if r <= 25 else 0.0); t1.append(r == 1)
    return np.array(rr), np.mean(t1)


def counterfactual(df):
    """Scenario B: truth documentation := median of its list's decoys (Class-2-like undocumented truth)."""
    df = df.copy(); cols = ["pop", "log1p_pubmed", "log1p_patents", "n_vendors", "n_depositors", "np_coconut", "np_lotus",
                            "src_spectral_library", "src_natural_product", "src_metabolite_pathway"]
    med = df[df.y == 0].groupby("id")[cols].median()
    for c in cols:
        df.loc[df.y == 1, c] = df.loc[df.y == 1, "id"].map(med[c]).values
    return df


def run(df, tag):
    import lightgbm as lgb
    df = add_feats(df)
    df["base_nn"] = df.nn
    df["base_doc"] = df.nn_z + 0.25 * df.pop_z.fillna(df.pop_z.min())
    ids = np.array(sorted(df.id.unique())); rng = np.random.default_rng(0); rng.shuffle(ids)
    fold = {k: i % 5 for i, k in enumerate(ids)}; df["fold"] = df.id.map(fold); df["judge"] = np.nan
    for f in range(5):
        tr, te = df[df.fold != f].sort_values("id"), df[df.fold == f]
        m = lgb.LGBMRanker(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=20, subsample=0.8,
                           subsample_freq=1, colsample_bytree=0.8, verbose=-1)
        m.fit(tr[FEATS], tr.y, group=tr.groupby("id", sort=True).size().values)
        df.loc[te.index, "judge"] = m.predict(te[FEATS])
    base, b1 = mrr(df, "base_nn")
    print(f"\n[{tag}] ids {df.id.nunique()}  fp coverage {1-df.fp_na.mean():.2f} (truth {1-df[df.y==1].fp_na.mean():.2f})")
    for c in ["base_nn", "base_doc", "fp", "judge"]:
        r, t1 = mrr(df, c); d = r - base; bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
        print(f"  {c:9s} MRR {r.mean():.4f} top1 {t1:.3f}  vs neural {d.mean():+.4f} [{np.percentile(bs,2.5):+.4f},{np.percentile(bs,97.5):+.4f}]")
    return df


if __name__ == "__main__":
    D = build()
    run(D, "A real documentation (Class-1/2 documented truths)")
    run(counterfactual(D), "B truth undocumented (Class-2-like)")
