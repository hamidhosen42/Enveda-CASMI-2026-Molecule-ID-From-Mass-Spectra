"""Offline value of the ISDB-LOTUS in-silico cosine as an extra scorer on cohort C (516 train molecules, FPNet fold-0 lists,
jnliang Stage-1 CV neural scores). Emulates XR5's ranks 2-25 fusion (leader locked, same-formula groups,
z(base) + sum lam * z(scorer), uncovered -> z 0; base = 1 / position).
usage: .venv/bin/python work/isdb/eval_isdb2.py
Reports dMRR vs the 4-neural baseline with paired bootstrap intervals, by group, for
  cov  : in-silico scores as measured
  mask : the correct structure's in-silico score removed (what happens when the truth is not in LOTUS, e.g. Class 3)."""
import json, math, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
AB = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
DEV = set(json.load(open('experiment/runs/ABCV/abcv_scores.json'))['scores'])
IS = json.load(open(os.environ.get('ISDB_COHORT', 'experiment/runs/ISDB2/isdb2_cohort.json')))   # override: another library's cohort cosines
NEU = ('v10', 'v9', 'cp', 'v11'); LAM4 = (0.96, 0.44, 0.32, 0.28)


def _z(vals):
    ok = [v is not None and isinstance(v, (int, float)) and math.isfinite(v) for v in vals]
    xs = [float(v) for v, o in zip(vals, ok) if o]; n = len(xs)
    if n < 2: return [0.0] * len(vals)
    mu = sum(xs) / n; sd = math.sqrt(sum((x - mu) ** 2 for x in xs) / (n - 1))
    if not sd > 0: return [0.0] * len(vals)
    return [((float(v) - mu) / sd) if o else 0.0 for v, o in zip(vals, ok)]


def rerank(scores, formulas, cols, lams, min_covered=2, tie_eps=1e-9):
    n = len(scores); order = list(range(n)); groups = {}
    for i in range(n): groups.setdefault(formulas[i], []).append(i)
    for f, idx in groups.items():
        if len(idx) < 2: continue
        cc = [([c[i] for i in idx], lam) for c, lam in zip(cols, lams) if c is not None]
        cc = [(v, lam, sum(x is not None for x in v)) for v, lam in cc]
        if not any(c >= max(2, min_covered) for _, _, c in cc): continue
        fused = _z([scores[i] for i in idx]); n_act = 0
        for v, lam, c in cc:
            if c >= 2:
                fused = [a + lam * b for a, b in zip(fused, _z(v))]; n_act += 1
        if n_act >= 2 and tie_eps > 0: fused = [round(x / tie_eps) for x in fused]
        new = [idx[k] for k in sorted(range(len(idx)), key=lambda k: (-fused[k], k))]
        for slot, src in zip(idx, new): order[slot] = src
    return order


def isdb_col(m, mask_truth=False, floor=None):
    r = IS.get(m, {}).get('adducts') or {}
    if not r: return None
    a = max(r, key=lambda k: (r[k]['tims'], r[k]['n_spec'])); c = r[a]['cand']
    keys = AB[m]['keys'][:25]; out = []
    for k, x in zip(keys, c):
        v = None if x is None else float(x[0])
        if mask_truth and k == AB[m]['truth']: v = None
        if floor is not None and v is not None and v < floor: v = floor
        out.append(v)
    return out if any(v is not None for v in out) else None


def lists(m):
    a = AB[m]; sm = a['smiles'][:25]; keys = a['keys'][:25]; fm = a['formulas'][:25]
    neu = [[a[n].get(s) for s in sm] for n in NEU]
    return sm, keys, fm, neu


def rr(keys, t): return next((1.0 / (i + 1) for i, k in enumerate(keys) if k == t), 0.0)


def fuse_keep1(m, extra=None, lam=0.0):
    sm, keys, fm, neu = lists(m)
    if len(keys) <= 2: return keys
    cols = [c[1:] for c in neu]; lams = list(LAM4)
    if extra is not None: cols.append(extra[1:]); lams.append(lam)
    o = rerank([1.0 / (i + 2) for i in range(len(keys) - 1)], fm[1:], cols, lams)
    return [keys[0]] + [keys[1:][i] for i in o]


mids = [m for m in AB]
G = {'np dev': [m for m in mids if m in DEV and AB[m]['group'] == 'np'], 'hold dev': [m for m in mids if m in DEV and AB[m]['group'] != 'np'],
     'confirm': [m for m in mids if m not in DEV], 'all': mids}
rng = np.random.default_rng(0)
def ci(x):
    x = np.asarray(x, float); return np.percentile([x[rng.integers(0, len(x), len(x))].mean() for _ in range(4000)], [2.5, 97.5])

base = {m: rr(fuse_keep1(m), AB[m]['truth']) for m in mids}
raw = {m: rr(AB[m]['keys'][:25], AB[m]['truth']) for m in mids}
cov_t = {m: (isdb_col(m) is not None and isdb_col(m)[AB[m]['keys'][:25].index(AB[m]['truth'])] is not None) if AB[m]['truth'] in AB[m]['keys'][:25] else False for m in mids}
print('group      n   FPNet MRR  4-neural KEEP1 MRR  leader right  truth in list  truth has in-silico spectrum  any candidate has one')
for g, M in G.items():
    print('%-9s %4d   %.4f     %.4f              %.3f         %.3f          %.3f                         %.3f' % (
        g, len(M), np.mean([raw[m] for m in M]), np.mean([base[m] for m in M]), np.mean([raw[m] == 1 for m in M]),
        np.mean([AB[m]['truth'] in AB[m]['keys'][:25] for m in M]), np.mean([cov_t[m] for m in M]), np.mean([isdb_col(m) is not None for m in M])))

print('\nranks 2-25 fusion with the in-silico cosine as a 5th scorer (dMRR vs 4-neural KEEP1; [95% CI])')
for mode in ('cov', 'mask'):
    for lam in (0.25, 0.5, 1.0, 1.5, 2.0):
        row = '%-4s lam %.2f' % (mode, lam)
        for g, M in G.items():
            d = [rr(fuse_keep1(m, isdb_col(m, mask_truth=(mode == 'mask')), lam), AB[m]['truth']) - base[m] for m in M]
            lo, hi = ci(d); row += ' | %-8s %+.4f [%+.4f,%+.4f] up %d dn %d' % (g, np.mean(d), lo, hi, sum(x > 1e-12 for x in d), sum(x < -1e-12 for x in d))
        print(row)

# rank-1 rules: challenger = best in-silico match inside the list
print('\nrank-1 swap by in-silico evidence (applied after the 4-neural KEEP1 fusion; challenger goes to rank 1, leader to rank 2)')
def zfull(m):
    sm, keys, fm, neu = lists(m); return [_z(c) for c in neu]
for mode in ('cov', 'mask'):
    for thr in (0.3, 0.4, 0.5, 0.6):
        for need in (0, 2, 3, 4):
            row = '%-4s cos>=%.1f neural>=%d/4' % (mode, thr, need)
            for g, M in G.items():
                d = []; fired = 0
                for m in M:
                    c = isdb_col(m, mask_truth=(mode == 'mask')); keys = AB[m]['keys'][:25]; t = AB[m]['truth']
                    if c is None: d.append(0.0); continue
                    j = max(range(len(c)), key=lambda i: (-1 if c[i] is None else c[i]))
                    if c[j] is None or c[j] < thr or j == 0 or (c[0] is not None and c[0] >= c[j] - 0.1): d.append(0.0); continue
                    if AB[m]['formulas'][j] != AB[m]['formulas'][0]: d.append(0.0); continue
                    zs = zfull(m)
                    if sum(z[j] > z[0] for z in zs) < need: d.append(0.0); continue
                    k0 = fuse_keep1(m); new = [keys[j]] + [k for k in k0 if k != keys[j]]
                    d.append(rr(new, t) - base[m]); fired += 1
                lo, hi = ci(d); row += ' | %-8s f %3d %+.4f [%+.4f,%+.4f] up %d dn %d' % (g, fired, np.mean(d), lo, hi, sum(x > 1e-12 for x in d), sum(x < -1e-12 for x in d))
            print(row)

# frozen candidate rules (union of two arms); utility at an assumed truth coverage c
print('\nunion rules: fire if (cos >= a and neural >= ka/4) or (cos >= b and neural >= kb/4); margin over the leader cosine 0.1')
def fire(m, mode, arms, margin=0.1):
    c = isdb_col(m, mask_truth=(mode == 'mask')); keys = AB[m]['keys'][:25]
    if c is None: return None
    j = max(range(len(c)), key=lambda i: (-1 if c[i] is None else c[i]))
    if c[j] is None or j == 0 or (c[0] is not None and c[0] >= c[j] - margin) or AB[m]['formulas'][j] != AB[m]['formulas'][0]: return None
    npos = sum(z[j] > z[0] for z in zfull(m))
    return j if any(c[j] >= a and npos >= k for a, k in arms) else None
RULES = {'A  .3/4': [(0.3, 4)], 'B  .6/2': [(0.6, 2)], 'AB .3/4|.6/2': [(0.3, 4), (0.6, 2)], 'C  .3/4|.5/3': [(0.3, 4), (0.5, 3)], 'D  .4/4|.6/3': [(0.4, 4), (0.6, 3)]}
for name, arms in RULES.items():
    res = {}
    for mode in ('cov', 'mask'):
        for g, M in G.items():
            d = []; f = 0
            for m in M:
                j = fire(m, mode, arms)
                if j is None: d.append(0.0); continue
                keys = AB[m]['keys'][:25]; k0 = fuse_keep1(m); d.append(rr([keys[j]] + [k for k in k0 if k != keys[j]], AB[m]['truth']) - base[m]); f += 1
            res[mode, g] = (f, float(np.mean(d)), sum(x > 1e-12 for x in d), sum(x < -1e-12 for x in d), ci(d))
    for g in G:
        a, b = res['cov', g], res['mask', g]
        print('%-13s %-8s cov f %3d %+.4f [%+.4f,%+.4f] up %2d dn %2d | mask f %3d %+.4f dn %2d | net at c=0.5 %+.4f  c=0.35 %+.4f  c=0.2 %+.4f' % (
            name, g, a[0], a[1], a[4][0], a[4][1], a[2], a[3], b[0], b[1], b[3], 0.5 * a[1] + 0.5 * b[1], 0.35 * a[1] + 0.65 * b[1], 0.2 * a[1] + 0.8 * b[1]))
