"""Apply the pre-registered HN decision rule (work/hn/DECISION_RULE.md) to the HNT cv runs.
Candidates: for each run (A, B, ...) and checkpoint s<step>: 'tuned' (tuned V10 alone) and 'avg' (mean of orig and tuned V10 =
the 2-seed analog of keeping jnliang's final seed and replacing the CV seed). Choose ONE on dev (the 251 ABCV ids) by fused-4
MRR, then check it on confirm (the other 265): V10-alone dMRR >= +0.010 with CI lower > 0; fused-4 dMRR >= +0.005; N3 break
<= orig + 1 and N3 dMRR >= orig. Also prints the KEEP1 analog (FPNet leader locked, ranks 2-25 by fused-4) and NP/hold splits.
usage: .venv/bin/python work/hn/select_hn.py A=experiment/runs/HNT_cv/hnt_eval.json B=experiment/runs/HNT_cvB/hnt_eval.json"""
import json, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RUNS = {a.split('=')[0]: json.load(open(a.split('=')[1])) for a in sys.argv[1:]}
AB = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
DEV = set(json.load(open('experiment/runs/ABCV/abcv_scores.json'))['scores'])
NM = ('v10', 'v9', 'cp', 'v11'); W = dict(v10=0.48, v9=0.22, cp=0.16, v11=0.14)
ref = next(iter(RUNS.values()))
mids = [m for m in ref['cohort'] if m in AB and all(AB[m].get(n) for n in NM) and all(m in r['eval'][s] for r in RUNS.values() for s in r['eval'])]
orig = {m: ref['eval']['orig'][m] for m in mids}
for k, r in RUNS.items():   # every run re-scored the untouched checkpoint: must agree with the reference run
    d = max(abs(a - b) for m in mids for a, b in zip(r['eval']['orig'][m], orig[m]) if a is not None and b is not None)
    print('run', k, 'steps', r['steps'], 'cfg', {x: r['cfg'][x] for x in ('lr', 'tau', 'lam_spec', 'B', 'epochs')}, '| orig max |diff| vs ref %.2e' % d)
CAND = {'orig': orig}
for k, r in RUNS.items():
    for s in r['eval']:
        if s == 'orig': continue
        CAND[f'{k}_{s}'] = {m: r['eval'][s][m] for m in mids}
        CAND[f'{k}_avg_{s}'] = {m: [None if (a is None or b is None) else 0.5 * (a + b) for a, b in zip(orig[m], r['eval'][s][m])] for m in mids}
def z(v):
    v = np.array([np.nan if x is None else x for x in v], float); ok = np.isfinite(v)
    if ok.sum() < 2 or np.nanstd(v) < 1e-12: return np.zeros(len(v))
    o = (v - np.nanmean(v)) / np.nanstd(v); o[~ok] = np.nanmin(o[ok]) - 1.0; return o
def zd(m, n): return z([AB[m][n].get(s) for s in AB[m]['smiles'][:25]])
ZO = {m: {n: zd(m, n) for n in ('v9', 'cp', 'v11')} for m in mids}
def rr(m, s, keep1=False):
    ks, t = AB[m]['keys'][:25], AB[m]['truth']
    if t not in ks: return 0.0
    ti = ks.index(t)
    if keep1: return 1.0 if ti == 0 else 1.0 / (2 + int(np.sum(s[1:] > s[ti])))
    return 1.0 / (1 + int(np.sum(s > s[ti])))
def vecs(c):
    V, Fu, K = {}, {}, {}
    for m in mids:
        zv = z(CAND[c][m]); f = W['v10'] * zv + sum(W[n] * ZO[m][n] for n in ('v9', 'cp', 'v11'))
        V[m], Fu[m], K[m] = rr(m, zv), rr(m, f), rr(m, f, keep1=True)
    return V, Fu, K
R = {c: vecs(c) for c in CAND}
ns = {'__name__': 'c2_test'}; exec(compile(open('work/xc/cell40_XCT1.py').read(), 'cell', 'exec'), ns)
formula, key = ns['_c2_chem']()
L = {m: AB[m]['smiles'][:25] for m in mids}; kof = {m: dict(zip(AB[m]['smiles'], AB[m]['keys'])) for m in mids}; T = {m: AB[m]['truth'] for m in mids}
pos = {m: (AB[m]['keys'][:25].index(T[m]) + 1 if T[m] in AB[m]['keys'][:25] else 0) for m in mids}
def rrl(ks, t): return next((1.0 / (i + 1) for i, k in enumerate(ks) if k == t), 0.0)
def n3(c, sub):
    S = {'_%s_out' % n: {m: (dict(zip(L[m], CAND[c][m])) if n == 'v10' else AB[m][n]) for m in sub} for n in NM}
    ev, _ = ns['_c2_nrule']('n3', 'all', None, {m: L[m] for m in sub}, S, {}, None, formula, key, float('inf'), set())
    pk = {e['mid']: e['chal'] for e in ev}
    d = [rrl([kof[m][s] for s in [pk[m], L[m][0]] + [x for x in L[m][1:] if x != pk[m]]], T[m]) - rrl([kof[m][s] for s in L[m]], T[m]) if m in pk else 0.0 for m in sub]
    return len(pk), sum(kof[m][pk[m]] == T[m] for m in pk), sum(pos[m] == 1 for m in pk), float(np.mean(d))
rng = np.random.default_rng(0)
def ci(x): return np.percentile([x[rng.integers(0, len(x), len(x))].mean() for _ in range(4000)], [2.5, 97.5])
dev = [m for m in mids if m in DEV]; con = [m for m in mids if m not in DEV]
grp = {m: AB[m]['group'] for m in mids}
print('\ncohort', len(mids), 'dev', len(dev), 'confirm', len(con))
for nm, sub in (('dev', dev), ('confirm', con), ('all', mids)):
    Vo, Fo, Ko = R['orig']
    print('base %-8s V10-alone MRR %.4f | fused-4 MRR %.4f | KEEP1 MRR %.4f' % (nm, np.mean([Vo[m] for m in sub]), np.mean([Fo[m] for m in sub]), np.mean([Ko[m] for m in sub])))
print('%-18s | dev fused-4 | dev V10 | conf fused-4 | conf V10 | all KEEP1 | np KEEP1 | np fused-4' % 'candidate')
for c in CAND:
    V, Fu, K = R[c]; Vo, Fo, Ko = R['orig']
    f = lambda D, Do, sub: np.mean([D[m] - Do[m] for m in sub])
    npm = [m for m in mids if grp[m] == 'np']
    print('%-18s | %+.5f    | %+.5f | %+.5f     | %+.5f  | %+.5f   | %+.5f  | %+.5f' % (c, f(Fu, Fo, dev), f(V, Vo, dev), f(Fu, Fo, con), f(V, Vo, con), f(K, Ko, mids), f(K, Ko, npm), f(Fu, Fo, npm)))
best = max([c for c in CAND if c != 'orig'], key=lambda c: np.mean([R[c][1][m] for m in dev]))
V, Fu, K = R[best]; Vo, Fo, Ko = R['orig']
dv = np.array([V[m] - Vo[m] for m in con]); df = np.array([Fu[m] - Fo[m] for m in con]); dk = np.array([K[m] - Ko[m] for m in mids])
n3o, n3b = n3('orig', con), n3(best, con)
c1 = dv.mean() >= 0.010 and ci(dv)[0] > 0; c2 = df.mean() >= 0.005; c3 = n3b[2] <= n3o[2] + 1 and n3b[3] >= n3o[3]
print('\nCHOSEN ON DEV:', best)
print('  confirm V10-alone dMRR %+.5f CI [%+.5f, %+.5f] -> %s' % (dv.mean(), *ci(dv), 'PASS' if c1 else 'FAIL'))
print('  confirm fused-4 dMRR   %+.5f CI [%+.5f, %+.5f] -> %s' % (df.mean(), *ci(df), 'PASS' if c2 else 'FAIL'))
print('  confirm N3 orig fired %d fix %d break %d dMRR %+.4f | chosen fired %d fix %d break %d dMRR %+.4f -> %s' % (*n3o, *n3b, 'PASS' if c3 else 'FAIL'))
print('  all-cohort KEEP1 analog dMRR %+.4f CI [%+.4f, %+.4f]' % (dk.mean(), *ci(dk)))
print('  DECISION:', 'GO' if (c1 and c2 and c3) else 'NO-GO (pre-registered rule)')
