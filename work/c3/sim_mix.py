"""Mixed-class sim of the C3 cell: per seed each C2 id is Class 1 (28%, truth rank 1, lib 0.95), Class 2 (20%, base
list), Class 3 (52%, truth removed). Compares neighbour gates NBMIN (0.9 = anchors only, deployed EL7; 0.0 = all)."""
import os, sys, numpy as np, pandas as pd, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "ee"))
import n1c_offline as N
from rdkit import Chem
src = open(os.path.join(HERE, "el7_cell_full.py")).read().split("\ntry:\n    _c3gen()")[0]
ns = {}; exec(compile(src, "el7_cell", "exec"), ns)
TK = {k: Chem.MolToInchiKey(Chem.MolFromSmiles(N.TRUTH[k]))[:14] for k in N.KEYS}
def rr(lst, k):
    for i, s in enumerate(lst[:25]):
        m = Chem.MolFromSmiles(s)
        if m is not None and Chem.MolToInchiKey(m)[:14] == TK[k]: return 1 / (i + 1)
    return 0.0
Q = N.Q.rename(columns={"inchikey14": "molecule_id"})
cfgs = [dict(NBMIN=0.9, KMAX=2), dict(NBMIN=0.0, KMAX=2), dict(NBMIN=0.0, KMAX=3)]
res = {i: [] for i in range(len(cfgs))}
for sd in range(int(os.environ.get("SEEDS", "3"))):
    rng = np.random.default_rng(100 + sd); u = rng.random(len(N.KEYS))
    cls = {k: (1 if x < .28 else 2 if x < .48 else 3) for k, x in zip(N.KEYS, u)}
    d = tempfile.mkdtemp(dir=os.environ["SCR"]); Q.to_parquet(os.path.join(d, "test.parquet"))
    rows, ev = [], []
    for k in N.KEYS:
        l = N.LISTS[k]
        if cls[k] == 1: l = [N.TRUTH[k]] + [x for x in l if x != N.TRUTH[k]][:24]
        elif cls[k] == 3: l = [x for x in l if x != N.TRUTH[k]]
        rows.append((k, ";".join(l))); ev.append((k, 0.95 if cls[k] == 1 else 0.5))
    base = pd.DataFrame(rows, columns=["molecule_id", "smiles"])
    pd.DataFrame(ev, columns=["molecule_id", "library_max"]).to_parquet(os.path.join(d, "frozen_candidate_evidence.parquet"))
    b0 = np.array([rr(s.split(";"), k) for k, s in zip(base.molecule_id, base.smiles)])
    for i, c in enumerate(cfgs):
        base.to_csv(os.path.join(d, "submission.csv"), index=False)
        ns["_c3gen"](work=d, inp=d, **c)
        b = pd.read_csv(os.path.join(d, "submission.csv"))
        b1 = np.array([rr(s.split(";"), k) for k, s in zip(b.molecule_id, b.smiles)])
        dd = {c_: float((b1 - b0)[[cls[k] == c_ for k in N.KEYS]].sum() / len(N.KEYS)) for c_ in (1, 2, 3)}
        res[i].append((b1 - b0).mean())
        print(sd, c, f"overall {np.mean(b1-b0):+.4f}  by class (share of overall) {dd}", flush=True)
for i, c in enumerate(cfgs):
    print(c, "mean overall delta", round(float(np.mean(res[i])), 4))
