"""Paired bootstrap 95% CIs (4,000 resamples, seed 0) for every cell of the paper's HN table (Table 11).
Reuses the scoring code of select_hn.py (everything before the N3 section), so the point estimates are identical.
usage: .venv/bin/python work/hn/table_ci.py A=experiment/runs/HNT_cv/hnt_eval.json B=experiment/runs/HNT_cvB/hnt_eval.json"""
import os, sys, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'select_hn.py')).read()
exec(compile(src.split("ns = {'__name__': 'c2_test'}")[0], 'select_hn_head', 'exec'))   # defines mids, DEV, CAND, R
dev = [m for m in mids if m in DEV]; con = [m for m in mids if m not in DEV]
rng = np.random.default_rng(0)
def ci(x): return np.percentile([x[rng.integers(0, len(x), len(x))].mean() for _ in range(4000)], [2.5, 97.5])
def cell(c, j, sub):
    d = np.array([R[c][j][m] - R['orig'][j][m] for m in sub]); lo, hi = ci(d)
    return float(d.mean()), float(lo), float(hi)
rows = [('A, 1/3', 'A_s3467'), ('A, 2/3', 'A_s6935'), ('A, final', 'A_s10402'), ('A, final, avg', 'A_avg_s10402'),
        ('B, 1/3', 'B_s3228'), ('B, 2/3', 'B_s6455'), ('B, final', 'B_s9683'), ('B, final, avg', 'B_avg_s9683')]
out = {}
print('row | V10 dev | V10 conf | fused dev | fused conf | KEEP1 all   (* = 95% CI excludes zero)')
for name, c in rows:
    cells = [cell(c, 0, dev), cell(c, 0, con), cell(c, 1, dev), cell(c, 1, con), cell(c, 2, mids)]
    out[name] = cells
    print(name.ljust(14), ' | '.join('%+.3f [%+.3f, %+.3f]%s' % (d, lo, hi, '*' if (lo > 0 or hi < 0) else ' ') for d, lo, hi in cells))
json.dump(out, open('experiment/runs/HNT_cvB/table11_ci.json', 'w'), indent=1)
