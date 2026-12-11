"""Offline analysis of an HNT cv run (leak-free: 516-molecule ABCV2 cohort, Stage-1 checkpoints only).
For every checkpoint stage in hnt_eval.json (orig = untouched Stage-1 V10, s<step> = hard-negative tuned):
  1. V10 alone: MRR@25 / top-1 / same-formula isomer win rate, paired bootstrap of the per-molecule reciprocal-rank change vs orig
  2. fused neural z-score (0.48 V10 + 0.22 V9 + 0.16 CP + 0.14 V11; V9/CP/V11 from ABCV2): same metrics
  3. the frozen swap rules N1/N3 of the pipeline cell (work/xc/cell40_XCT1.py) on the FPNet base lists: fired / fix / break / dMRR
Sanity: 'orig' must reproduce ABCV2's V10 scores (same checkpoint and code; spectra ties may differ).
usage: .venv/bin/python work/hn/eval_hn.py <hnt_eval.json> [abcv2_scores.json]"""
import json, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
H = json.load(open(sys.argv[1]))
AB = json.load(open(sys.argv[2] if len(sys.argv) > 2 else 'experiment/runs/ABCV2/abcv2_scores.json'))['scores']
for _s in [s for s in list(H['eval']) if s != 'orig']:   # 2-seed analog of deployment as an EXTRA seed: mean(orig, tuned)
    H['eval']['avg_' + _s] = {m: [None if (a is None or b is None) else 0.5 * (a + b) for a, b in zip(H['eval']['orig'][m], v)]
                              for m, v in H['eval'][_s].items() if m in H['eval']['orig']}
NM = ('v10', 'v9', 'cp', 'v11'); W = dict(v10=0.48, v9=0.22, cp=0.16, v11=0.14)
mids = [m for m in H['cohort'] if m in AB and all(AB[m].get(n) for n in NM) and all(m in H['eval'][s] for s in H['eval'])]
print('cohort', len(H['cohort']), '| usable (all scorers + every stage)', len(mids), '| stages', list(H['eval']), '| steps', H['steps'])
def v10d(stage, m): return {s: x for s, x in zip(AB[m]['smiles'][:25], H['eval'][stage][m]) if x is not None}
# sanity vs ABCV2
d = [abs(v10d('orig', m)[s] - AB[m]['v10'][s]) for m in mids for s in AB[m]['smiles'][:25] if s in AB[m]['v10'] and AB[m]['v10'][s] is not None and s in v10d('orig', m)]
same_top = np.mean([max(v10d('orig', m), key=v10d('orig', m).get) == max({k: v for k, v in AB[m]['v10'].items() if v is not None}, key=lambda k: AB[m]['v10'][k]) for m in mids])
print('sanity orig vs ABCV2 v10: |diff| median %.2e  p99 %.2e  max %.3f | same V10 leader %.3f' % (np.median(d), np.percentile(d, 99), max(d), same_top))
def z(dct, cs):
    v = np.array([dct.get(s, np.nan) for s in cs], float); ok = np.isfinite(v)
    if ok.sum() < 2 or np.nanstd(v) < 1e-12: return np.zeros(len(cs))
    out = (v - np.nanmean(v)) / np.nanstd(v); out[~ok] = np.nanmin(out[ok]) - 1.0; return out
def rank_stats(score_of):
    rr, t1, iso = [], [], []
    for m in mids:
        cs, ks, t = AB[m]['smiles'][:25], AB[m]['keys'][:25], AB[m]['truth']
        if t not in ks: rr.append(0.0); t1.append(0.0); continue
        s = score_of(m, cs); ti = ks.index(t); rk = 1 + int(np.sum(s > s[ti]))
        rr.append(1.0 / rk); t1.append(float(rk == 1))
        same = [j for j in range(len(cs)) if j != ti and AB[m]['formulas'][j] == AB[m]['formulas'][ti]]
        if same: iso.append(float(s[ti] > max(s[j] for j in same)))
    return np.array(rr), np.array(t1), np.array(iso)
rng = np.random.default_rng(0)
def boot(x):
    return np.percentile([x[rng.integers(0, len(x), len(x))].mean() for _ in range(4000)], [2.5, 97.5])
ns = {'__name__': 'c2_test'}; exec(compile(open('work/xc/cell40_XCT1.py').read(), 'cell', 'exec'), ns)
formula, key = ns['_c2_chem']()
L = {m: AB[m]['smiles'][:25] for m in mids}; kof = {m: dict(zip(AB[m]['smiles'], AB[m]['keys'])) for m in mids}; T = {m: AB[m]['truth'] for m in mids}
pos = {m: (AB[m]['keys'][:25].index(T[m]) + 1 if T[m] in AB[m]['keys'][:25] else 0) for m in mids}
def rr_list(ks, t): return next((1.0 / (i + 1) for i, k in enumerate(ks) if k == t), 0.0)
def delta(m, chal):
    new = [chal, L[m][0]] + [s for s in L[m][1:] if s != chal]
    return rr_list([kof[m][s] for s in new], T[m]) - rr_list([kof[m][s] for s in L[m]], T[m])
DEV = set(json.load(open('experiment/runs/ABCV/abcv_scores.json'))['scores'])
ALL = list(mids)
print('dev (ABCV ids) %d | confirm %d' % (sum(m in DEV for m in ALL), sum(m not in DEV for m in ALL)))
SPLIT = os.environ.get('SPLIT', 'all')            # all | dev | confirm (choose a checkpoint on dev, confirm on the rest)
mids = [m for m in ALL if SPLIT == 'all' or (m in DEV) == (SPLIT == 'dev')]
print('SPLIT', SPLIT, 'n', len(mids))
base = {}
for stage in H['eval']:
    v10 = {m: v10d(stage, m) for m in mids}
    r1, t1, i1 = rank_stats(lambda m, cs: z(v10[m], cs))
    rf, tf, if_ = rank_stats(lambda m, cs: sum(W[n] * z(v10[m] if n == 'v10' else {k: v for k, v in AB[m][n].items() if v is not None}, cs) for n in NM))
    if stage == 'orig': base = dict(r1=r1, rf=rf)
    print('\n== %s' % stage)
    print('  V10 alone : MRR %.4f top1 %.3f isomer-win %.3f (n %d)' % (r1.mean(), t1.mean(), i1.mean(), len(i1)), end='')
    if stage != 'orig':
        dd = r1 - base['r1']; lo, hi = boot(dd); print('  | dMRR vs orig %+.4f [%+.4f, %+.4f] up %d down %d' % (dd.mean(), lo, hi, (dd > 0).sum(), (dd < 0).sum()), end='')
    print('\n  fused 4   : MRR %.4f top1 %.3f isomer-win %.3f' % (rf.mean(), tf.mean(), if_.mean()), end='')
    if stage != 'orig':
        dd = rf - base['rf']; lo, hi = boot(dd); print('  | dMRR vs orig %+.4f [%+.4f, %+.4f] up %d down %d' % (dd.mean(), lo, hi, (dd > 0).sum(), (dd < 0).sum()), end='')
    print()
    S = {'_%s_out' % n: {m: (v10[m] if n == 'v10' else AB[m][n]) for m in mids} for n in NM}
    for rule in ('n1', 'n3'):
        ev, st = ns['_c2_nrule'](rule, 'all', None, {m: L[m] for m in mids}, S, {}, None, formula, key, float('inf'), set())
        picks = {e['mid']: e['chal'] for e in ev}
        dl = np.array([delta(m, picks[m]) if m in picks else 0.0 for m in mids])
        fx = sum(kof[m][picks[m]] == T[m] for m in picks); br = sum(pos[m] == 1 for m in picks); lo, hi = boot(dl)
        print('  rule %s on FPNet base: fired %3d fix %3d break %2d | dMRR %+.4f [%+.4f, %+.4f]' % (rule, len(picks), fx, br, dl.mean(), lo, hi))
