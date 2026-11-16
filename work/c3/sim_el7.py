"""End-to-end check of the deployed C3 cell (el7_cell_full.py) on the C2 bench in a fake /kaggle/working.
Scenario C3: non-anchor truths removed from their lists; C2: truths kept. Anchors (AF) get truth at rank 1, lib 0.95."""
import os, sys, numpy as np, pandas as pd, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "ee"))
import n1c_offline as N
from rdkit import Chem
src = open(os.path.join(HERE, "el7_cell_full.py")).read().split("\ntry:\n    _c3gen()")[0]
ns = {}; exec(compile(src, "el7_cell", "exec"), ns)
ik = lambda s: Chem.MolToInchiKey(Chem.MolFromSmiles(s))[:14]
TK = {k: ik(N.TRUTH[k]) for k in N.KEYS}
def rr(lst, k):
    for i, s in enumerate(lst[:25]):
        m = Chem.MolFromSmiles(s)
        if m is not None and Chem.MolToInchiKey(m)[:14] == TK[k]: return 1 / (i + 1)
    return 0.0
Q = N.Q.rename(columns={"inchikey14": "molecule_id"})
for scen in ("C3", "C2"):
    res = []
    for sd in range(3):
        rng = np.random.default_rng(sd); anch = set(rng.choice(N.KEYS, size=int(0.3 * len(N.KEYS)), replace=False))
        d = tempfile.mkdtemp(dir=os.environ["SCR"]); Q.to_parquet(os.path.join(d, "test.parquet"))
        rows, ev = [], []
        for k in N.KEYS:
            l = N.LISTS[k]
            if k in anch: l = [N.TRUTH[k]] + [x for x in l if x != N.TRUTH[k]][:24]
            elif scen == "C3": l = [x for x in N.BENCH[k]["cand_smiles"]][:25] if False else [x for x in l if x != N.TRUTH[k]]
            rows.append((k, ";".join(l))); ev.append((k, 0.95 if k in anch else 0.5))
        pd.DataFrame(rows, columns=["molecule_id", "smiles"]).to_csv(os.path.join(d, "submission.csv"), index=False)
        pd.DataFrame(ev, columns=["molecule_id", "library_max"]).to_parquet(os.path.join(d, "frozen_candidate_evidence.parquet"))
        ns["_c3gen"](work=d, inp=d)
        a = pd.read_csv(os.path.join(d, "submission_pre_c3gen.csv")); b = pd.read_csv(os.path.join(d, "submission.csv"))
        na = [i for i, k in enumerate(a.molecule_id) if k not in anch]
        before = np.mean([rr(a.smiles[i].split(";"), a.molecule_id[i]) for i in na]); after = np.mean([rr(b.smiles[i].split(";"), b.molecule_id[i]) for i in na])
        top1_same = all(x.split(";")[0] == y.split(";")[0] for x, y in zip(a.smiles, b.smiles))
        res.append(after - before); print(scen, sd, f"non-anchor MRR {before:.4f} -> {after:.4f}  ({after-before:+.4f}) top1 unchanged {top1_same}", flush=True)
    print(scen, "mean delta per non-anchor id", round(float(np.mean(res)), 4))
