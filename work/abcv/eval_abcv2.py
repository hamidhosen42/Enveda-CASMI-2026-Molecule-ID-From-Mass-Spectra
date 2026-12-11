"""Neural-only rank-1 swap rules on the ABCV2 leak-free cohort (fold-0 FPNet lists x Stage-1 CV neural scores; no ICE/GL).
1) the pipeline's own arm-a rule (`_c2_neural`, 4-neural unanimity) with margin thresholds / caps;
2) relaxed rules (3-of-4, mean-z) and 3) a cross-validated learned gate (logistic regression on z-margins).
usage: .venv/bin/python work/abcv/eval_abcv2.py <abcv2_scores.json> [out.json]"""
import json, math, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SC = json.load(open(sys.argv[1]))['scores']
ns = {'__name__': 'c2_test'}; exec(compile(open('work/xb/cell40_XB1.py').read(), 'cell40', 'exec'), ns)
formula, key = ns['_c2_chem'](); zf = ns['_c2_z']
NM = ('v10', 'v9', 'cp', 'v11'); LAM = (0.48, 0.22, 0.16, 0.14)
mids = [m for m in SC if all(SC[m].get(n) for n in NM)]
L = {m: SC[m]['smiles'][:25] for m in mids}; kof = {m: dict(zip(SC[m]['smiles'], SC[m]['keys'])) for m in mids}; T = {m: SC[m]['truth'] for m in mids}
pos = {m: (SC[m]['keys'][:25].index(T[m]) + 1 if T[m] in SC[m]['keys'][:25] else 0) for m in mids}
N = len(mids); n1 = sum(pos[m] == 1 for m in mids); n2 = sum(pos[m] >= 2 for m in mids)
print(f'cohort {N} | groups', {g: sum(SC[m]["group"] == g for m in mids) for g in ("np", "hold")}, '| roles',
      {r: sum(SC[m].get("role") == r for m in mids) for r in sorted({SC[m].get("role") for m in mids})})
print('base: top1 %.3f (%d) | truth at 2-25 %.3f (%d) | absent %d | MRR %.4f' % (n1 / N, n1, n2 / N, n2, N - n1 - n2, np.mean([1 / pos[m] if pos[m] else 0 for m in mids])))
def rr(ks, t): return next((1.0 / (i + 1) for i, k in enumerate(ks) if k == t), 0.0)
def delta(m, chal):
    new = [chal, L[m][0]] + [s for s in L[m][1:] if s != chal]
    return rr([kof[m][s] for s in new], T[m]) - rr([kof[m][s] for s in L[m]], T[m])
def show(name, picks, sub=None, rng=np.random.default_rng(0)):
    """picks: {mid: challenger smiles}"""
    co = [m for m in mids if sub is None or m in sub]; n = len(co)
    d = np.array([delta(m, picks[m]) if m in picks else 0.0 for m in co])
    fx = sum(kof[m][picks[m]] == T[m] for m in co if m in picks); br = sum(pos[m] == 1 for m in co if m in picks); f = sum(m in picks for m in co)
    c1 = sum(pos[m] == 1 for m in co)
    bs = [d[rng.integers(0, n, n)].mean() for _ in range(3000)]; lo, hi = np.percentile(bs, [2.5, 97.5])
    print('%-44s n %4d fired %3d (%.0f%%) fix %3d break %3d | break/correct-leaders %.3f | prec %.2f | dMRR %+.4f [%+.4f,%+.4f]' % (
        name, n, f, 100 * f / n, fx, br, br / max(1, c1), fx / max(1, fx + br), d.mean(), lo, hi))
    return dict(rule=name, n=n, fired=f, fix=fx, brk=br, dMRR=float(d.mean()), lo=float(lo), hi=float(hi))
# per-list challenger features
F = {}
for m in mids:
    l = L[m]; lead = l[0]; fl = formula(lead)
    same = [s for s in l[1:] if fl and formula(s) == fl and kof[m][s] != kof[m][lead]]
    if not same: continue
    Z = [zf(l, SC[m][n]) for n in NM]; raw = [SC[m][n] for n in NM]
    rows = []
    for c in same:
        dz = [z[c] - z[lead] for z in Z]
        if not all(math.isfinite(x) for x in dz): continue
        rows.append(dict(c=c, dz=dz, n_pos=sum(x > 0 for x in dz), mn=min(dz), mean=float(np.dot(LAM, dz)), rank=l.index(c) + 1))
    if rows: F[m] = rows
print('lists with a scored same-formula challenger:', len(F))
rows_out = []
ns['C2_B_MODE'] = None
ev, st = ns['_c2_neural']('a', L, {'_%s_out' % n: {m: SC[m][n] for m in mids} for n in NM}, {}, None, formula, key, float('inf'))
print('pipeline arm-a rule stats', dict(st))
for thr in (None, 0.25, 0.5, 0.75, 1.0, 1.5):
    rows_out.append(show(f'arm-a rule (4/4), agreed margin >= {thr}', {e['mid']: e['chal'] for e in ev if thr is None or e['metric'] >= thr}))
for cap in (15, 30, 60):
    c = max(1, round(cap / 400 * N)); rows_out.append(show(f'arm-a rule, top {c} by margin (= cap {cap} of 400)', {e['mid']: e['chal'] for e in ev[:c]}))
for g in ('np', 'hold'):
    sub = {m for m in mids if SC[m]['group'] == g}
    for thr in (None, 0.5, 1.0):
        rows_out.append(show(f'[{g}] arm-a rule, margin >= {thr}', {e['mid']: e['chal'] for e in ev if thr is None or e['metric'] >= thr}, sub))
print('-- relaxed rules (best challenger by weighted mean z-margin)')
best = {m: max(r, key=lambda x: x['mean']) for m, r in F.items()}
for k in (3, 4):
    for thr in (0.5, 1.0, 1.5, 2.0):
        rows_out.append(show(f'>= {k}/4 positive and weighted mean z-margin >= {thr}', {m: b['c'] for m, b in best.items() if b['n_pos'] >= k and b['mean'] >= thr}))
print('-- learned gate (5-fold CV logistic on the best challenger: dz x4, min, mean, n_pos, rank, fp gap)')
try:
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold
    ms = list(best); X = np.array([best[m]['dz'] + [best[m]['mn'], best[m]['mean'], best[m]['n_pos'], best[m]['rank'],
                                                  SC[m]['fp'][0] - SC[m]['fp'][best[m]['rank'] - 1]] for m in ms])
    y = np.array([2 if kof[m][best[m]['c']] == T[m] else (0 if pos[m] == 1 else 1) for m in ms])      # 2 fix, 0 break, 1 neutral
    X = (X - X.mean(0)) / (X.std(0) + 1e-9); pr = np.zeros((len(ms), 3))
    for a, b in StratifiedKFold(5, shuffle=True, random_state=0).split(X, y):
        pr[b] = LogisticRegression(C=0.3, max_iter=2000).fit(X[a], y[a]).predict_proba(X[b])
    gain = pr[:, 2] * 1.0 - pr[:, 0] * 0.5                                                              # expected RR change (fix ~ +0.5..1, break -0.5)
    for thr in (0.0, 0.05, 0.1, 0.2, 0.3):
        rows_out.append(show(f'learned gate, P(fix) - 0.5 P(break) > {thr}', {m: best[m]['c'] for m, g in zip(ms, gain) if g > thr}))
except Exception as e:
    print('gate skipped:', repr(e))
if len(sys.argv) > 2: json.dump(rows_out, open(sys.argv[2], 'w'), indent=1)
