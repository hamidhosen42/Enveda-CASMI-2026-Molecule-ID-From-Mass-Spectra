"""Does a replay run order our known submissions the way the public LB did?  If not, it must not be used for tuning.

usage: python concord_rp.py <run_dir> <truth.parquet> <replay test.parquet>
Pairs with a public-LB answer (same 0.465 pipeline underneath):
  variants: V0 0.465 < V1 0.466 < V2 0.468 < final(EB2) 0.481      (files of the run)
  ED1 0.469 < EB2 0.481   (W_NEUR 0.5, OFFSET 6, MASS_W 0, CUSTOM leader; remerge)
  ED2 0.478 < EB2 0.481   (W_NEUR 1.0; remerge)
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
run, truth_p, test_p = sys.argv[1:4]
sys.argv = [sys.argv[0], run, truth_p]
src = open(os.path.join(HERE, "eval_rp.py")).read(); exec(src[:src.index("files = sorted")])   # key(), T, truth
from remerge import Run
R = Run(run, test_p)


def rr_lists(lists):
    out = {}
    for m in R.ids:
        if m in T:
            r = next((i + 1 for i, s in enumerate(lists[m][:25]) if key(s) == T[m]), 0)
            out[m] = 1.0 / r if r else 0.0
    return pd.Series(out)


def rr_file(f):
    d = pd.read_csv(os.path.join(run, f), dtype=str, keep_default_na=False)
    return rr_lists({m: s.split(';') for m, s in zip(d.molecule_id, d.smiles)})


S = {"V0": rr_file("variants/submission_V0.csv"), "V1": rr_file("variants/submission_V1.csv"), "V2": rr_file("variants/submission_V2.csv"),
     "EB2": rr_lists(R.rebuild()), "ED1": rr_lists(R.rebuild(W_NEUR=0.5, OFFSET=6.0, MASS_W=0.0, LEADER="custom")),
     "ED2": rr_lists(R.rebuild(W_NEUR=1.0))}
LB = dict(V0=0.465, V1=0.466, V2=0.468, EB2=0.481, ED1=0.469, ED2=0.478)
rng = np.random.default_rng(0)
print(f"n={len(S['EB2'])}")
print(" ".join(f"{k}={v.mean():.4f}(LB {LB[k]})" for k, v in S.items()))
ok = 0; pairs = [("V0", "EB2"), ("V1", "EB2"), ("V2", "EB2"), ("ED1", "EB2"), ("ED2", "EB2")]
for a, b in pairs:
    d = (S[b] - S[a]).to_numpy(); B = rng.integers(0, len(d), (2000, len(d))); bs = d[B].mean(1)
    agree = d.mean() > 0
    ok += agree
    print(f"  {b} - {a}: replay {d.mean():+.4f} [{np.quantile(bs, .025):+.4f}, {np.quantile(bs, .975):+.4f}]  LB {LB[b] - LB[a]:+.3f}  "
          f"{'AGREE' if agree else 'DISAGREE'}  (up {int((d > 0).sum())}, down {int((d < 0).sum())})")
print(f"concordant {ok}/{len(pairs)}")
