"""Offline search for extensions of rule i (XIW3) on cohort C, ISDBW cosines. Select on dev (np dev + hold dev), check on confirm.
Arms tested on top of XIW3 (cos 0.3, margin 0.1, 4/4 neural, rank <= 3, same formula):
  P2   promote the best in-silico candidate at ranks 3..K to rank 2 (vs the rank-2 candidate: cos >= thr, margin, npos/4 neural)
  R1x  XIW3 with an extra rank-1 arm (other rank limits / npos / cosine for rank 2 only)
  DF   allow a different formula from the leader
usage: ISDB_COHORT=experiment/runs/ISDBW/isdbw_cohort.json .venv/bin/python work/isdb/explore_xi_ext.py"""
import os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ns = {'__file__': os.path.abspath('work/isdb/eval_isdb2.py')}
exec(compile(open('work/isdb/eval_isdb2.py').read().split("print('group      n")[0], 'eval_isdb2', 'exec'), ns)
AB, isdb_col, _z, fuse_keep1, rr, base, G, ci = (ns[k] for k in ('AB', 'isdb_col', '_z', 'fuse_keep1', 'rr', 'base', 'G', 'ci'))
FK = {m: fuse_keep1(m) for m in AB}
DEVM = G['np dev'] + G['hold dev']; CONF = G['confirm']


def prep(m, mask):
    a = AB[m]; keys = a['keys'][:25]; k2s = dict(zip(keys, a['smiles'][:25])); fk = FK[m]
    c0 = isdb_col(m, mask_truth=mask)
    cs = None if c0 is None else [dict(zip(keys, c0))[k] for k in fk]
    f = dict(zip(keys, a['formulas'][:25])); fo = [f[k] for k in fk]
    zs = [_z([a[n].get(k2s[k]) for k in fk]) for n in ('v10', 'v9', 'cp', 'v11')]
    return fk, cs, fo, zs


def r1(fk, cs, fo, zs, thr=0.3, margin=0.1, npos=4, maxrank=3, same_f=True, arms=None):
    """index j of the rank-1 challenger or None (XIW3 logic; arms = extra (maxrank, cos, npos) tuples OR-ed)."""
    if cs is None: return None
    j = max(range(len(cs)), key=lambda i: (-1.0 if cs[i] is None else cs[i]))
    if j == 0 or cs[j] is None: return None
    if cs[0] is not None and cs[0] >= cs[j] - margin: return None
    if same_f and fo[j] != fo[0]: return None
    np_ = sum(z[j] > z[0] for z in zs)
    ok = cs[j] >= thr and np_ >= npos and (maxrank is None or j + 1 <= maxrank)
    for mr, t, k in (arms or []):
        ok = ok or (cs[j] >= t and np_ >= k and j + 1 <= mr)
    return j if ok else None


def p2(fk, cs, fo, zs, K=5, thr=0.3, margin=0.1, npos=4):
    """index j in 2..K-1 to move to rank 2 (position 1), or None."""
    if cs is None or len(fk) < 3: return None
    rng_ = range(2, min(K, len(fk)))
    cand = [i for i in rng_ if cs[i] is not None]
    if not cand: return None
    j = max(cand, key=lambda i: cs[i])
    if cs[j] < thr or (cs[1] is not None and cs[1] >= cs[j] - margin) or fo[j] != fo[1]: return None
    if sum(z[j] > z[1] for z in zs) < npos: return None
    return j


def evaluate(rule, mask=False):
    d = {}; nf = 0
    for m in AB:
        fk, cs, fo, zs = prep(m, mask); order = list(fk)
        order2 = rule(order, cs, fo, zs)
        if order2 != order: nf += 1
        d[m] = rr(order2, AB[m]['truth']) - base[m]
    return d, nf


def mv(order, j, to):
    o = list(order); x = o.pop(j); o.insert(to, x); return o


def S(d, M):
    x = [d[m] for m in M]; lo, hi = ci(x)
    return '%+.4f [%+.4f,%+.4f] %d/%d' % (np.mean(x), lo, hi, sum(v > 1e-12 for v in x), sum(v < -1e-12 for v in x))


def report(name, rule):
    d, nf = evaluate(rule); dm, nfm = evaluate(rule, mask=True)
    print('%-34s f %3d | dev %s | conf %s | all %s | masked f %d %s' % (name, nf, S(d, DEVM), S(d, CONF), S(d, list(AB)), nfm, S(dm, list(AB))), flush=True)


def xiw3(o, cs, fo, zs, **kw):
    j = r1(o, cs, fo, zs, **kw); return o if j is None else mv(o, j, 0)


report('XIW3', xiw3)
report('XIW2', lambda o, c, f, z: xiw3(o, c, f, z, maxrank=2))
for mr, t, k in ((2, 0.4, 3), (2, 0.5, 3), (2, 0.5, 2), (2, 0.6, 2), (4, 0.5, 4), (5, 0.5, 4), (4, 0.6, 4)):
    report('XIW3 + arm r<=%d cos>=%.1f n>=%d' % (mr, t, k), lambda o, c, f, z, a=(mr, t, k): xiw3(o, c, f, z, arms=[a]))
report('XIW3 diff formula allowed', lambda o, c, f, z: xiw3(o, c, f, z, same_f=False))
for mg in (0.05, 0.0):
    report('XIW3 margin %.2f' % mg, lambda o, c, f, z, mg=mg: xiw3(o, c, f, z, margin=mg))


def xiw3_p2(o, cs, fo, zs, **kw):
    j = r1(o, cs, fo, zs)
    if j is not None: return mv(o, j, 0)
    k = p2(o, cs, fo, zs, **kw)
    return o if k is None else mv(o, k, 1)


for K in (4, 5, 7, 10):
    for thr, npos in ((0.3, 4), (0.3, 3), (0.4, 4)):
        report('XIW3 + P2 K=%d cos>=%.1f n>=%d' % (K, thr, npos), lambda o, c, f, z, K=K, t=thr, n=npos: xiw3_p2(o, c, f, z, K=K, thr=t, npos=n))
