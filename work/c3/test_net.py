"""C3: the real test-set network (visible test.parquet, deployed N-1c edge rules) and the delta-mass transformations
on its edges, using EL4's commit-run submission top-1 as the neighbour structure. Counts how many test molecules could
receive network-delta generated candidates, and how many of those products are new (absent from the molecule's list).
usage: python test_net.py
"""
import os, sys, time, pickle
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import gen_feas as G  # noqa: E402
from rdkit import Chem  # noqa: E402
from rdkit.Chem import Descriptors  # noqa: E402

AD = {"[M+H]+": 1.007276, "[M-H]-": -1.007276}


def main():
    t0 = time.time()
    T = pd.read_parquet(os.path.join(PROJ, "data/test.parquet"))
    sub = pd.read_csv(os.path.join(PROJ, "experiment/runs/el1s_budget_smoke/submission.csv"))
    col = [c for c in sub.columns if c != "molecule_id"][0]
    L = {str(r.molecule_id): str(getattr(r, col)).split(";") for r in sub.itertuples()}
    T = T.rename(columns={"molecule_id": "inchikey14"}); T["inchikey14"] = T.inchikey14.astype(str)
    G.N.Q = T; G.N.BENCH = {k: None for k in T.inchikey14.unique()}
    SP = G.N.spectra({"[M+H]+", "[M-H]-"}); E = G.N.edges(SP)
    print(f"test molecules {T.inchikey14.nunique()} with 2-adduct spectra {len(SP)} networked {len(E)} "
          f"edges {sum(map(len, E.values()))//2}  {time.time()-t0:.0f}s", flush=True)
    nm = {}
    for m, d in SP.items():
        ad, (_, _, pr) = next(iter(d.items()))
        nm[m] = pr - AD[ad]
    rows = []
    for m in sorted(E):
        lst = L.get(m, []); lk = {G.ik14(Chem.MolFromSmiles(s)) for s in lst if Chem.MolFromSmiles(s) is not None}
        top_mass = Descriptors.ExactMolWt(Chem.MolFromSmiles(lst[0])) if lst and Chem.MolFromSmiles(lst[0]) else None
        gen = {}
        for b, w in E[m]:
            if not L.get(b):
                continue
            for s, pth in G.generate(L[b][0], top_mass if top_mass else nm[m]).items():
                k = G.ik14(Chem.MolFromSmiles(s))
                if k and k not in gen:
                    gen[k] = (s, pth, b, round(w, 2))
        new = [k for k in gen if k not in lk]
        rows.append((m, len(E[m]), len(gen), len(new), k in lk if gen else None))
        print(f"{m} nb {len(E[m])} gen {len(gen):4d} new {len(new):4d} in_list {len(gen)-len(new)}  {time.time()-t0:.0f}s", flush=True)
    g = np.array([r[2] for r in rows]); n = np.array([r[3] for r in rows])
    print(f"\nnetworked {len(rows)}: with >=1 generated {int((g>0).sum())}, with >=1 NEW {int((n>0).sum())}, "
          f"median gen {np.median(g[g>0]) if (g>0).any() else 0}")
    pickle.dump(rows, open(os.path.join(HERE, "out_test_net.pkl"), "wb"))


if __name__ == "__main__":
    main()
