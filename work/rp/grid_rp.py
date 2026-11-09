"""Paired grid over the final-layer parameters on a replay run (remerge.Run), scored with the metric identity.
usage: python grid_rp.py <run_dir> [truth.parquet]"""
import itertools, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from remerge import Run, DEFAULT
run = sys.argv[1]
sys.argv = [sys.argv[0], run] + sys.argv[2:]
src = open(os.path.join(HERE, "eval_rp.py")).read(); exec(src[:src.index("files = sorted")])   # key(), T
R = Run(run)
def rr(lists):
    out = []
    for m in R.ids:
        r = next((i + 1 for i, s in enumerate(lists[m][:25]) if key(s) == T.get(m)), 0)
        out.append(1.0 / r if r else 0.0)
    return np.array(out)
base = rr(R.rebuild())
grid = dict(W_NEUR=[0.0, 0.5, 0.75, 1.0, 1.5], OFFSET=[1.0, 3.0, 6.0], PIN_OLD_LEADER=[True, False], MASS_W=[0.0, 0.15, 0.3],
            POP_W=[0.0, 0.10], LEADER=["physical", "custom"])
rng = np.random.default_rng(0); B = rng.integers(0, len(base), (2000, len(base)))
rows = []
for vals in itertools.product(*grid.values()):
    P = dict(zip(grid, vals)); x = rr(R.rebuild(**P)); d = x - base
    bs = d[B].mean(1)
    rows.append(dict(P, mrr=round(x.mean(), 4), delta=round(d.mean(), 4), lo=round(np.quantile(bs, .025), 4), hi=round(np.quantile(bs, .975), 4),
                     n_up=int((d > 0).sum()), n_dn=int((d < 0).sum())))
df = pd.DataFrame(rows).sort_values("delta", ascending=False)
print("base (EB2 defaults) MRR", round(base.mean(), 4), "| n", len(base))
print(df.head(15).to_string(index=False)); print("..."); print(df.tail(5).to_string(index=False))
