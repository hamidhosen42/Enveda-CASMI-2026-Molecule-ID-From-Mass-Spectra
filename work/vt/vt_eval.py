"""V-tims (Class-2-like, timsTOF): 2000 fold-0-hold enveda-180 structures; candidates = v2 pool within 10 ppm of the truth.
Signals: fold-safe FPNet fold0 (f.z), popularity prior (pop), NP flags. Reports MRR / top-1 per scorer and the lambda grid.
Also a 'counterfactual' with truth pop replaced by a random decoy's pop (undocumented Class-2 truth).
usage: python vt_eval.py   (needs work/vt/vt_fold0_logits.npz + vt_meta.parquet from kernel hosen42/casmi26-vt-logits)"""
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
P = os.path.join(PROJ, "external/datasets/ahmedberatozer__casmi26-v2-pool/")
pm = pd.read_parquet(P + "pool_meta.parquet", columns=["key", "mass", "src"]); fp = np.load(P + "pool_fp.npy", mmap_mode="r")
pop = pd.read_csv(os.path.join(PROJ, "external/datasets/dmitriigluzdov__casmi26-pubchem-popularity-prior/pool_popularity.csv"),
                  usecols=["pool_row", "pop", "np_coconut", "np_lotus"]).sort_values("pool_row")
POP = pop["pop"].values.astype(np.float32)
order = np.argsort(pm.mass.values); M = pm.mass.values[order]
key2row = {k: i for i, k in enumerate(pm.key.values)}
L = np.load(os.path.join(HERE, "vt_fold0_logits.npz")); meta = pd.read_parquet(os.path.join(HERE, "vt_meta.parquet"))
NB = 10226


def unpack(rows):
    return np.unpackbits(fp[rows], axis=1)[:, :NB].astype(np.float32)


def rank_of(s, t):
    return 1 + int(np.sum(s > s[t]))


rows_out = []
rng = np.random.default_rng(0)
for i, k in enumerate(L["keys"]):
    k = str(k)
    if k not in key2row: continue
    tr = key2row[k]; m = pm.mass.values[tr]
    lo, hi = np.searchsorted(M, m * (1 - 1e-5)), np.searchsorted(M, m * (1 + 1e-5), "right")
    rows = order[lo:hi]
    if len(rows) < 2: continue
    rows = np.array(sorted(set(rows) | {tr})); t = int(np.where(rows == tr)[0][0])
    f = unpack(rows) @ L["fold0"][i]; p = POP[rows].copy()
    z = (f - f.mean()) / (f.std() + 1e-9)
    pc = p.copy(); others = np.delete(np.arange(len(rows)), t); pc[t] = p[rng.choice(others)]
    r = dict(key=k, n=len(rows), fp=rank_of(f, t), pop=rank_of(p + 1e-6 * z, t), pop_cf=rank_of(pc + 1e-6 * z, t))
    for lam in (0.1, 0.25, 0.5, 1.0):
        r[f"z+{lam}pop"] = rank_of(z + lam * p, t); r[f"cf z+{lam}pop"] = rank_of(z + lam * pc, t)
    rows_out.append(r)
df = pd.DataFrame(rows_out); df.to_csv(os.path.join(HERE, "vt_ranks.csv"), index=False)
print(f"queries {len(df)}  median candidates {df.n.median():.0f}")
for c in [c for c in df.columns if c not in ("key", "n")]:
    rr = np.where(df[c] <= 25, 1 / df[c], 0.0)
    print(f"  {c:14s} MRR {rr.mean():.4f}  top1 {(df[c]==1).mean():.3f}  top10 {(df[c]<=10).mean():.3f}")
