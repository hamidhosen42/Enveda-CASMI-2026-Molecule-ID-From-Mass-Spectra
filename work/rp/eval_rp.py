"""Score every answer file of a replay run against the panel truth (MRR@25 with the competition metric identity, applied to both sides).

usage: python eval_rp.py <run_dir> [truth.parquet]   (run_dir holds the downloaded kernel outputs: *.csv, variants/*.csv, ...)
prints MRR / top-1 / hit@25 per file, per subgroup for the main files, and where the truth was lost (candidate stages).
"""
import glob, json, os, sys
from functools import lru_cache
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = sys.argv[1]
truth = pd.read_parquet(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "truth.parquet"))
_run_ids = set(pd.read_csv(os.path.join(RUN, "submission.csv"), dtype=str).molecule_id) if os.path.exists(os.path.join(RUN, "submission.csv")) else None
if _run_ids:                                               # smoke runs hold a subset of the panel
    truth = truth[truth.molecule_id.isin(_run_ids)].reset_index(drop=True)


@lru_cache(maxsize=None)
def key(smi):
    """The competition metric's identity (frozen cell 47): stereo removed BEFORE tautomer canonicalisation, InChIKey14."""
    from rdkit import Chem, RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    RDLogger.DisableLog("rdApp.*")
    try:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            return None
        Chem.RemoveStereochemistry(m)
        return Chem.MolToInchiKey(rdMolStandardize.TautomerEnumerator().Canonicalize(m))[:14] or None
    except Exception:
        return None


T = {m: key(s) for m, s in zip(truth.molecule_id, truth.smiles)}   # truth through the same metric function


def ranks(path):
    f = pd.read_csv(path, dtype=str, keep_default_na=False)
    out = {}
    for mid, s in zip(f.molecule_id, f.smiles):
        if mid not in T:
            continue
        r = 0
        for i, x in enumerate([x for x in s.split(";") if x][:25]):
            if key(x) == T[mid]:
                r = i + 1; break
        out[mid] = r
    return pd.Series(out)


def summary(r):
    rr = np.where(r > 0, 1.0 / r.clip(lower=1), 0.0)
    return dict(n=len(r), mrr=round(float(rr.mean()), 4), top1=round(float((r == 1).mean()), 3), hit25=round(float((r > 0).mean()), 3))


files = sorted(glob.glob(os.path.join(RUN, "*.csv")) + glob.glob(os.path.join(RUN, "variants", "*.csv")))
rows, R = [], {}
for p in files:
    try:
        r = ranks(p)
    except Exception as e:
        continue
    if len(r) < len(T) * 0.9:
        continue
    R[os.path.relpath(p, RUN)] = r
    rows.append(dict(file=os.path.relpath(p, RUN), **summary(r)))
board = pd.DataFrame(rows).sort_values("mrr", ascending=False)
print(board.to_string(index=False))

main = "submission.csv" if "submission.csv" in R else board.file.iloc[0]
r = R[main].reindex(truth.molecule_id).fillna(0)
tr = truth.set_index("molecule_id")
print(f"\n== {main} by subgroup ==")
for col in ("in_pool", "in_coconut", "src"):
    for v, idx in tr.groupby(col).groups.items():
        print(f"  {col}={v}: {summary(r.loc[idx])}")

# where was the truth lost? candidate stages from the pipeline's own record
p = os.path.join(RUN, "e004_candidate_inputs.json")
if os.path.exists(p):
    d = json.load(open(p))
    def has(mid, lst):
        return any(key(x) == T[mid] for x in lst if isinstance(x, str))
    def smi_list(v):
        if isinstance(v, dict):
            for k in ("smiles", "pc", "list"):
                if k in v:
                    return smi_list(v[k])
            return [x for vv in v.values() for x in smi_list(vv)]
        if isinstance(v, (list, tuple)):
            out = []
            for x in v:
                out += [x] if isinstance(x, str) else smi_list(x)
            return out
        return []
    st = {}
    for stage in ("prefusion", "engine2", "pubchem", "base_tail", "fusion_overflow"):
        if stage in d:
            st[stage] = np.mean([has(m, smi_list(d[stage].get(m, []))) for m in T])
    print("\ntruth present in stage lists:", {k: round(v, 3) for k, v in st.items()})
ev = os.path.join(RUN, "frozen_candidate_evidence.parquet")
if os.path.exists(ev):
    e = pd.read_parquet(ev)
    print("evidence columns:", list(e.columns))
