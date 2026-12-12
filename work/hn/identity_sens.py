"""Sensitivity check after the Codex review (2026-12-12): cohort molecules whose canonical identity is linked in the candidate pool
to a DIFFERENT raw training id (same structure under another inchikey14) could have been seen in the HN fine-tuning under that
other id. Flag them with the local pool + fold-safe split, then recompute the main HN numbers without them.
usage: .venv/bin/python work/hn/identity_sens.py"""
import json, os, sys
import numpy as np, pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.argv = ['select_hn.py', 'A=experiment/runs/HNT_cv/hnt_eval.json', 'B=experiment/runs/HNT_cvB/hnt_eval.json']
exec(open('work/hn/select_hn.py').read().split("ns = {'__name__': 'c2_test'}")[0])     # RUNS, AB, DEV, mids, CAND, R
sp = pd.read_parquet('external/foldsafe/split.parquet'); pool = pd.read_parquet('experiment/runs/R3_rank_knobs_cpu/pool_meta.parquet', columns=['key', 'train_sid'])
sid = dict(zip(sp.inchikey14, sp.sid)); ck = dict(zip(sp.inchikey14, sp.key))
links = pool[pool.train_sid >= 0].groupby('key').train_sid.agg(set).to_dict()
dupkey = sp.groupby('key').inchikey14.nunique(); dupkey = set(dupkey[dupkey > 1].index)
flag = {}
for m in mids:
    why = []
    if m not in sid: why.append('not in split')
    else:
        if ck[m] != m: why.append('canonical key differs from the raw id')
        if links.get(ck[m], set()) - {sid[m]}: why.append('pool links this structure to another training id')
        if ck[m] in dupkey: why.append('two raw ids share the canonical key in the split')
    if why: flag[m] = why
print('cohort', len(mids), 'flagged', len(flag))
for m, w in flag.items(): print('  ', m, AB[m]['group'], 'dev' if m in DEV else 'conf', '|', '; '.join(w))
rng = np.random.default_rng(0)
def ci(x):
    x = np.asarray(x, float); b = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(4000)]
    return '%+.4f [%+.4f, %+.4f] n=%d' % (x.mean(), *np.percentile(b, [2.5, 97.5]), len(x))
for c in ('A_avg_s10402', 'A_s10402'):
    for name, keep in (('all cohort molecules', lambda m: True), ('without flagged', lambda m: m not in flag)):
        con = [m for m in mids if m not in DEV and keep(m)]; al = [m for m in mids if keep(m)]
        V, Fu, K = R[c]; V0, F0, K0 = R['orig']
        print(f'{c:13s} {name:22s} | conf V10 {ci([V[m] - V0[m] for m in con])} | conf fused {ci([Fu[m] - F0[m] for m in con])} | KEEP1 all {ci([K[m] - K0[m] for m in al])}')
