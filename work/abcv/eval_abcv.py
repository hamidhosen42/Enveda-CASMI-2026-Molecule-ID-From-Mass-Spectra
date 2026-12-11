"""Leak-free fix/break evaluation of C2 rank-1 swap rules (arm b) on the ABCV score cache.
Base list = FP1 panel (fpnet_fold0 top-25, never saw these molecules); neural scores = jnliang Stage-1 CV checkpoints (never saw
them); ICE/GL = FP1 panel scores (MassSpecGym checkpoints; overlap unknown -> neural-only rules are reported too).
The swap rule is the pipeline's own `_c2_neural` (from work/xb/cell40_XB1.py), not a re-implementation.
usage: .venv/bin/python work/abcv/eval_abcv.py <abcv_scores.json> [out.json]
"""
import json, math, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
A = json.load(open(sys.argv[1])); SC = A['scores']
P = json.load(open('experiment/runs/FP1/fp1_panel.json'))
ns = {'__name__': 'c2_test'}
exec(compile(open('work/xb/cell40_XB1.py').read(), 'cell40', 'exec'), ns)
formula, key = ns['_c2_chem']()
mids = [m for m in SC if SC[m].get('cv_unseen') and all(SC[m].get(n) for n in ('v10', 'v9', 'cp', 'v11'))]
print('molecules in cache', len(SC), '| cv_unseen with 4 neural scores', len(mids), '| np', sum(SC[m]['group'] == 'np' for m in mids),
      '| timnp', sum(bool(SC[m].get('timnp')) for m in mids), '| val1000', sum(bool(SC[m].get('val1000')) for m in mids))
final = {m: P[m]['smiles'][:25] for m in mids}
k_of = {m: dict(zip(P[m]['smiles'], P[m]['keys'])) for m in mids}
truth = {m: P[m]['truth'] for m in mids}


def rr(order_keys, t):
    return next((1.0 / (i + 1) for i, k in enumerate(order_keys) if k == t), 0.0)


base_rr = {m: rr(P[m]['keys'][:25], truth[m]) for m in mids}
print('base: MRR %.4f | top1 %.3f | truth in top25 %.3f | truth at rank 2-5 %.3f' % (
    np.mean(list(base_rr.values())), np.mean([v == 1.0 for v in base_rr.values()]), np.mean([v > 0 for v in base_rr.values()]),
    np.mean([0.2 <= v < 1.0 for v in base_rr.values()])))


def state(use_icegl):
    S = {'_%s_out' % n: {m: SC[m][n] for m in mids} for n in ('v10', 'v9', 'cp', 'v11')}
    S['_ice_out'] = {m: (P[m].get('ice') or {}) for m in mids} if use_icegl else {}
    S['_gl_out'] = {m: (P[m].get('gl') or {}) for m in mids} if use_icegl else {}
    return S


def fires(arm, mode, use_icegl=True):
    ns['C2_B_MODE'] = mode
    out, st = ns['_c2_neural'](arm, final, state(use_icegl), {}, None, formula, key, float('inf'))
    return out, dict(st)


def outcome(e):
    m = e['mid']; L = final[m]; ks = [k_of[m][s] for s in L]
    new = [e['chal'], e['lead']] + [s for s in L[1:] if s != e['chal']]
    d = rr([k_of[m][s] for s in new], truth[m]) - rr(ks, truth[m])
    return ('fix' if k_of[m][e['chal']] == truth[m] else 'break' if k_of[m][e['lead']] == truth[m] else 'neutral'), d


def report(name, ev, n_total, rng=np.random.default_rng(0)):
    res = [outcome(e) for e in ev]
    fx, br, nu = (sum(r[0] == t for r in res) for t in ('fix', 'break', 'neutral'))
    d = np.zeros(n_total); d[:len(res)] = [r[1] for r in res]
    bs = [d[rng.integers(0, n_total, n_total)].mean() for _ in range(4000)] if len(res) else [0.0]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    row = dict(rule=name, fired=len(ev), fix=fx, brk=br, neutral=nu, precision=round(fx / max(1, fx + br), 3),
               dMRR=round(float(d.mean()), 5), ci95=[round(float(lo), 5), round(float(hi), 5)])
    print('%-46s fired %3d | fix %3d break %3d neutral %3d | precision %.2f | dMRR %+.4f [%+.4f, %+.4f]' % (
        name, len(ev), fx, br, nu, row['precision'], row['dMRR'], lo, hi))
    return row


N = len(mids); rows = []
for label, arm, mode, icegl in (('arm b fused (XB1 rule)', 'b', 'fused', True), ('arm b strict (XB2 rule)', 'b', 'strict', True),
                                ('4-neural only (arm a rule on all lists)', 'a', 'fused', False)):
    ev, st = fires(arm, mode, icegl)
    print('\n==', label, '| stats', st)
    rows.append(report(label + ' / all eligible', ev, N))
    for cap_rate, cap_name in ((15 / 400, 'cap 15 of 400'), (30 / 400, 'cap 30 of 400'), (60 / 400, 'cap 60 of 400')):
        c = max(1, int(round(cap_rate * N)))
        rows.append(report(f'{label} / top {c} by margin ({cap_name})', ev[:c], N))
    for thr in (0.5, 1.0, 1.5, 2.0):
        sel = [e for e in ev if e['metric'] >= thr]
        rows.append(report(f'{label} / metric >= {thr}', sel, N))
    for g in ('np', 'hold'):
        sel = [e for e in ev if SC[e['mid']]['group'] == g]
        rows.append(report(f'{label} / group {g} (n={sum(SC[m]["group"] == g for m in mids)})', sel, N))
    sel = [e for e in ev if e['rank'] == 2]
    rows.append(report(f'{label} / challenger at rank 2 only', sel, N))
if len(sys.argv) > 2:
    json.dump(dict(n=N, base_mrr=float(np.mean(list(base_rr.values()))), rows=rows), open(sys.argv[2], 'w'), indent=1)
