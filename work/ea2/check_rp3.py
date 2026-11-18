"""EA2 on the rp3 replay (80 labelled molecules, REAL pipeline final lists): ranks 2-25 overlay, rank 1 fixed,
training-set structures frozen in their slots, others reordered by z(-log pos) + ALPHA * z(model). MRR vs pipeline."""
import os, sys, json, numpy as np, pandas as pd, lightgbm as lgb, pyarrow.parquet as pq
sys.path.insert(0, "work/ea"); sys.path.insert(0, "work/j1")
import features_ea2 as FE_, fp0
from rdkit import Chem, RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize
RDLogger.DisableLog("rdApp.*"); TE = rdMolStandardize.TautomerEnumerator()
R = "experiment/runs/rp3/"
# ---- final model on the full EA2 panel ----
P = pd.read_parquet("work/ea2/out/features.parquet")
def addz(D, gcol):
    g = D.groupby(gcol)
    for c in ["fp", "pop"] + [c for c in D.columns if c.startswith("fr_") and not c.endswith("_z")]:
        D[c + "_z"] = (D[c] - g[c].transform("mean")) / (g[c].transform("std") + 1e-9)
    return D
P = addz(P, "qid"); P["proxy"] = P.fp_z + 0.25 * P["pop"]; P["prank"] = P.groupby("qid").proxy.rank(ascending=False, method="first")
FE = [c for c in P.columns if (c.startswith("fr_") or c.startswith("ds_"))] + ["fp_z", "pop_z", "pop", "prank"]
P = P.sort_values("qid")
M = lgb.LGBMRanker(n_estimators=400, learning_rate=0.03, num_leaves=31, min_child_samples=20, subsample=0.8, subsample_freq=1,
                   colsample_bytree=0.8, verbose=-1, random_state=0).fit(P[FE], P.label, group=P.groupby("qid", sort=True).size().values)
M.booster_.save_model("work/ea2/ea2_model.txt"); json.dump(FE, open("work/ea2/ea2_feats.json", "w"))
# ---- rp3 rows ----
sub = pd.read_csv(R + "submission.csv"); lists = {str(m): s.split(";")[:25] for m, s in zip(sub.molecule_id, sub.smiles)}
ev = pd.read_parquet(R + "frozen_candidate_evidence.parquet", columns=["molecule_id", "library_max"])
lib = {str(m): float(v) for m, v in ev.groupby("molecule_id").library_max.max().items()}
Lg = np.load("work/ea2/rp3_fold0_logits.npz"); logit = {str(k): Lg["fold0"][i] for i, k in enumerate(Lg["keys"])}
bits = np.load("external/datasets/dmitriigluzdov__casmi26-fold-safe-fpnet/fp_bits.npy")
pop = pd.read_csv("external/datasets/dmitriigluzdov__casmi26-pubchem-popularity-prior/pool_popularity.csv", usecols=["inchikey14", "pop"]).drop_duplicates("inchikey14").set_index("inchikey14")["pop"]
trainkeys = set(pq.read_table("data/train.parquet", columns=["inchikey14"]).column(0).to_pylist())
spec = pd.read_parquet("work/rp/panel_r3/replay_test.parquet")
def ik(s):
    m = Chem.MolFromSmiles(s); return Chem.MolToInchiKey(m)[:14] if m is not None else None
def mkey(s):
    m = Chem.MolFromSmiles(s)
    if m is None: return None
    Chem.RemoveStereochemistry(m); return Chem.MolToInchiKey(TE.Canonicalize(m))[:14]
rows = []
for m, L in lists.items():
    if lib.get(m, 0) >= 0.9 or m not in logit or len(L) < 3: continue
    for pos, s in enumerate(L):
        f = fp0.raw_fp(s); k = ik(s)
        rows.append(dict(qid=m, smiles=s, pos=pos, prank=pos + 1, key=k, frozen=int(k in trainkeys),
                         fp=float(f[bits].astype(np.float32) @ logit[m]) if f is not None else np.nan, pop=float(pop.get(k, 0.0))))
D = pd.DataFrame(rows)
S = spec.rename(columns={"molecule_id": "inchikey14"})
by = {q: FE_.spectra_of(g) for q, g in S.groupby("inchikey14")}
F = {}
for q, g in D.groupby("qid", sort=False):
    F[q] = FE_.frag_job((q, g.smiles.tolist(), by.get(q, [])))[1]
for c in next(iter(F.values())):
    D[c] = np.concatenate([np.asarray(F[q][c], float) for q in D.qid.unique()])
D = pd.concat([D.reset_index(drop=True), pd.DataFrame([FE_.desc_job(s) for s in D.smiles])], axis=1)
D = addz(D, "qid"); D["mscore"] = M.predict(D[FE].values)
truth = pd.read_parquet("work/rp/out/truth_r3.parquet").set_index("molecule_id").key
def score(L2):
    rr = []
    for m, l in L2.items():
        ks = [mkey(s) for s in l[:25]]; t = truth.get(m); rr.append(1 / (ks.index(t) + 1) if t in ks else 0.0)
    return np.array(rr)
base = score(lists); print("pipeline MRR", base.mean().round(4), "| eligible lists", D.qid.nunique())
for A in (0.5, 1.0, 2.0, 4.0):
    new = dict(lists)
    for q, g in D.groupby("qid"):
        g = g.sort_values("pos"); mov = g[(g.pos > 0) & (g.frozen == 0)]
        if len(mov) < 2: continue
        zpos = -np.log(mov.pos.values + 1.0); zpos = (zpos - zpos.mean()) / (zpos.std() + 1e-9)
        zm = (mov.mscore.values - mov.mscore.mean()) / (mov.mscore.std() + 1e-9)
        order = mov.smiles.values[np.argsort(-(zpos + A * zm), kind="stable")]
        L = list(g.smiles.values); slots = list(mov.pos.values)
        for sl, s in zip(slots, order): L[sl] = s
        new[q] = L
    r = score(new); d = r - base
    print(f"alpha {A}: MRR {r.mean():.4f} ({d.mean():+.4f}) improved {(d>0).sum()} worse {(d<0).sum()}")
