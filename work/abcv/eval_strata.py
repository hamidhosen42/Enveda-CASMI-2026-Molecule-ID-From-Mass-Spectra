"""ABCV strata: does the arm-b result survive on molecules with no public-library spectrum (ICE/GL cannot have seen them via MassSpecGym)?
Also break rate among correct leaders and fix rate among lists whose truth sits at ranks 2-25. usage: .venv/bin/python work/abcv/eval_strata.py"""
import json, os, sys
import numpy as np, pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
A = json.load(open('experiment/runs/ABCV/abcv_scores.json')); SC = A['scores']
P = json.load(open('experiment/runs/FP1/fp1_panel.json'))
tk = pd.read_parquet('experiment/runs/lx0/train_keys.parquet').set_index('inchikey14')
ns = {'__name__': 'c2_test'}; exec(compile(open('work/xb/cell40_XB1.py').read(), 'cell40', 'exec'), ns)
formula, key = ns['_c2_chem']()
mids = list(SC)
libs = {m: set(str(tk.libs.get(m, '')).split('|')) for m in mids}
print('libs of the 251:', pd.Series(['|'.join(sorted(libs[m])) for m in mids]).value_counts().head(12).to_dict())
private = {m for m in mids if libs[m] <= {'enveda-np-examples', 'enveda-180', ''}}
final = {m: P[m]['smiles'][:25] for m in mids}; kof = {m: dict(zip(P[m]['smiles'], P[m]['keys'])) for m in mids}; truth = {m: P[m]['truth'] for m in mids}
pos = {m: (P[m]['keys'][:25].index(truth[m]) + 1 if truth[m] in P[m]['keys'][:25] else 0) for m in mids}
def fires(arm, mode, icegl=True):
    ns['C2_B_MODE'] = mode
    S = {'_%s_out' % n: {m: SC[m][n] for m in mids} for n in ('v10', 'v9', 'cp', 'v11')}
    S['_ice_out'] = {m: (P[m].get('ice') or {}) for m in mids} if icegl else {}; S['_gl_out'] = {m: (P[m].get('gl') or {}) for m in mids} if icegl else {}
    return ns['_c2_neural'](arm, final, S, {}, None, formula, key, float('inf'))[0]
def rr(ks, t): return next((1.0 / (i + 1) for i, k in enumerate(ks) if k == t), 0.0)
def stat(name, ev, cohort):
    ev = [e for e in ev if e['mid'] in cohort]; n = len(cohort)
    fx = sum(kof[e['mid']][e['chal']] == truth[e['mid']] for e in ev); br = sum(kof[e['mid']][e['lead']] == truth[e['mid']] for e in ev)
    d = 0.0
    for e in ev:
        m = e['mid']; L = final[m]; new = [e['chal'], e['lead']] + [s for s in L[1:] if s != e['chal']]
        d += rr([kof[m][s] for s in new], truth[m]) - rr([kof[m][s] for s in L], truth[m])
    n1 = sum(pos[m] == 1 for m in cohort); n2 = sum(pos[m] >= 2 for m in cohort); n0 = sum(pos[m] == 0 for m in cohort)
    print('%-34s n %3d (truth r1 %3d, r2-25 %3d, absent %2d) | fired %3d fix %3d break %3d | break rate among correct leaders %.3f | fix rate among r2-25 %.3f | dMRR %+.4f' % (
        name, n, n1, n2, n0, len(ev), fx, br, br / max(1, n1), fx / max(1, n2), d / max(1, n)))
for label, arm, mode, ig in (('fused', 'b', 'fused', True), ('strict', 'b', 'strict', True), ('neural-only', 'a', 'fused', False)):
    ev = fires(arm, mode, ig)
    print('==', label)
    stat('all 251', ev, set(mids)); stat('no public-library spectrum', ev, private); stat('has public-library spectrum', ev, set(mids) - private)
    stat('timnp only', ev, {m for m in mids if SC[m].get('timnp')})
    for thr in (0.5, 1.0):
        stat(f'no public spectrum, metric>={thr}', [e for e in ev if e['metric'] >= thr], private)
