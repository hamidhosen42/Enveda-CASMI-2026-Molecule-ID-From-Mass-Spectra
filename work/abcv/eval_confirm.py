"""Frozen rules N1/N2/N3 (work/abcv/FROZEN_RULES.md) on the ABCV2 cohort, split into the development molecules (the 251 of ABCV)
and the confirmation molecules (never looked at). Runs the pipeline cell's own `_c2_nrule` (work/xc/cell40_XCT*.py).
usage: .venv/bin/python work/abcv/eval_confirm.py <abcv2_scores.json> <abcv_scores.json (dev ids)> [out.json]"""
import json, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SC = json.load(open(sys.argv[1]))['scores']; DEV = set(json.load(open(sys.argv[2]))['scores'])
NM = ('v10', 'v9', 'cp', 'v11')
mids = [m for m in SC if all(SC[m].get(n) for n in NM)]
L = {m: SC[m]['smiles'][:25] for m in mids}; kof = {m: dict(zip(SC[m]['smiles'], SC[m]['keys'])) for m in mids}; T = {m: SC[m]['truth'] for m in mids}
pos = {m: (SC[m]['keys'][:25].index(T[m]) + 1 if T[m] in SC[m]['keys'][:25] else 0) for m in mids}
S = {'_%s_out' % n: {m: SC[m][n] for m in mids} for n in NM}
def rr(ks, t): return next((1.0 / (i + 1) for i, k in enumerate(ks) if k == t), 0.0)
def delta(m, chal):
    new = [chal, L[m][0]] + [s for s in L[m][1:] if s != chal]
    return rr([kof[m][s] for s in new], T[m]) - rr([kof[m][s] for s in L[m]], T[m])
ns = {'__name__': 'c2_test'}; exec(compile(open('work/xc/cell40_XCT1.py').read(), 'cell', 'exec'), ns)
formula, key = ns['_c2_chem']()
bad = [m for m in mids for s in L[m][:1] if key(s) != kof[m][s]]
print('cohort', len(mids), '| dev', sum(m in DEV for m in mids), '| confirm', sum(m not in DEV for m in mids), '| leader key mismatch (cell vs cache)', len(bad))
SUB = {'dev': [m for m in mids if m in DEV], 'confirm': [m for m in mids if m not in DEV]}
for r in sorted({SC[m].get('role') for m in mids}, key=str): SUB['confirm/' + str(r)] = [m for m in SUB['confirm'] if SC[m].get('role') == r]
for g in ('np', 'hold'): SUB['confirm/' + g] = [m for m in SUB['confirm'] if SC[m]['group'] == g]
SUB['confirm/no-public-lib'] = [m for m in SUB['confirm'] if not SC[m].get('libs')]
SUB['all'] = mids
out = []; rng = np.random.default_rng(0)
for name, co in SUB.items():
    n = len(co)
    if not n: continue
    print('== %s: n %d | base top1 %.3f | truth at 2-25 %.3f | MRR %.4f' % (name, n, np.mean([pos[m] == 1 for m in co]), np.mean([pos[m] >= 2 for m in co]),
          np.mean([1 / pos[m] if pos[m] else 0 for m in co])))
    for rule, thr in (('n1', None), ('n2', None), ('n3', None), ('n2', 1.0), ('n1', 1.5)):
        ev, st = ns['_c2_nrule'](rule, 'all', thr, {m: L[m] for m in co}, S, {}, None, formula, key, float('inf'), set())
        picks = {e['mid']: e['chal'] for e in ev}
        d = np.array([delta(m, picks[m]) if m in picks else 0.0 for m in co])
        fx = sum(kof[m][picks[m]] == T[m] for m in picks); br = sum(pos[m] == 1 for m in picks)
        up = sum(delta(m, picks[m]) > 0 for m in picks); dn = sum(delta(m, picks[m]) < 0 for m in picks)
        lo, hi = np.percentile([d[rng.integers(0, n, n)].mean() for _ in range(3000)], [2.5, 97.5])
        c1 = sum(pos[m] == 1 for m in co)
        tag = rule + (' (frozen)' if thr is None else f' thr {thr} (exploratory)')
        print('  %-26s fired %3d (%2.0f%%) fix %3d break %3d other up %d down %d | break/correct leaders %.3f | prec %.2f | dMRR %+.4f [%+.4f, %+.4f]' % (
            tag, len(picks), 100 * len(picks) / n, fx, br, up - fx, dn - br, br / max(1, c1), fx / max(1, fx + br), d.mean(), lo, hi))
        out.append(dict(subset=name, n=n, rule=rule, thr=thr, fired=len(picks), fix=fx, brk=br, dMRR=float(d.mean()), lo=float(lo), hi=float(hi)))
if len(sys.argv) > 3: json.dump(out, open(sys.argv[3], 'w'), indent=1)
