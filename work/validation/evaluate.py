"""Score a predictions file on the E1 panels.

predictions: CSV with molecule_id (= ik14 of the query structure) and smiles (';'-joined, best first).
usage: python evaluate.py <predictions.csv> [panel ...]   (default panels: class2_proxy same_formula_panel np_panel)
"""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "eda"))
from metric import ik14 as metric_key  # tautomer-canonical InChIKey14, same as the scorer


def ranks(pred, truth_key):
    for i, s in enumerate(pred.split(";")[:25], 1):
        if metric_key(s.strip()) == truth_key:
            return i
    return None


def dashboard(r):
    r = pd.Series(r, dtype=float)
    hit = r.notna()
    return dict(n=len(r), MRR=float((1 / r).fillna(0).mean()), Top1=float((r == 1).mean()), Top3=float((r <= 3).mean()),
                Top5=float((r <= 5).mean()), Hit25=float(hit.mean()),
                CondMRR=float((1 / r[hit]).mean()) if hit.any() else 0.0, median_rank=float(r[hit].median()) if hit.any() else np.nan)


if __name__ == "__main__":
    pred = pd.read_csv(sys.argv[1]).set_index("molecule_id").smiles
    panels = sys.argv[2:] or ["class2_proxy", "same_formula_panel", "np_panel"]
    rows = []
    for p in panels:
        panel = pd.read_csv(os.path.join(HERE, "out", f"{p}.csv"))
        panel = panel[panel.ik14.isin(pred.index)]
        if panel.empty:
            continue
        rows.append(dict(panel=p, **dashboard([ranks(pred[m], k) for m, k in zip(panel.ik14, panel.metric_key)])))
    print(pd.DataFrame(rows).round(4).to_string(index=False))
