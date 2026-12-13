"""Offline test of in-silico candidate INSERTION on cohort C (needs experiment/runs/ISDBR/isdbr_cohort.json from build_isdbr.py).
Rule INS(t, margin, P, kmin): X = best ISDB isomer hit (same polarity, precursor within 0.01) whose standard key is not in the top-25
list; insert X at rank P (list cut back to 25) if cos(X) >= t, cos(X) >= best in-list cosine + margin, and X has >= kmin matched peaks.
Applied on top of XIW3 (rank-1 swap, cos 0.3 / margin 0.1 / 4 of 4 neural / rank <= 3).
Reports, per rule:
  real  : dMRR on the real lists (truth in the top 25 for 96%; the cost side: pushes truths at rank >= P down)
  absent: the truth removed from the list (simulates a truth outside the list); counted only over molecules whose truth is among
          the library isomers; base 0, gain 1/P when X == truth (the gain side; precision of the inserted hit)
  any   : fires among molecules whose truth is NOT among the library isomers with the truth removed (gate rate when nothing can be won)
usage: ISDB_COHORT=experiment/runs/ISDBW/isdbw_cohort.json .venv/bin/python work/isdbw/eval_isdbr.py"""
import json, os
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
os.environ.setdefault('ISDB_COHORT', 'experiment/runs/ISDBW/isdbw_cohort.json')
ns = {'__file__': os.path.abspath('work/isdb/eval_isdb2.py')}
exec(compile(open('work/isdb/eval_isdb2.py').read().split("print('group      n")[0], 'eval_isdb2', 'exec'), ns)
AB, isdb_col, _z, fuse_keep1, rr, base, G, ci = (ns[k] for k in ('AB', 'isdb_col', '_z', 'fuse_keep1', 'rr', 'base', 'G', 'ci'))
R = json.load(open('experiment/runs/ISDBR/isdbr_cohort.json'))
FK = {m: fuse_keep1(m) for m in AB}
DEVM = set(G['np dev'] + G['hold dev'])


def xiw3(m):
    a = AB[m]; keys = a['keys'][:25]; k2s = dict(zip(keys, a['smiles'][:25])); fk = list(FK[m])
    c0 = isdb_col(m)
    if c0 is None: return fk
    cs = [dict(zip(keys, c0))[k] for k in fk]
    j = max(range(len(cs)), key=lambda i: (-1.0 if cs[i] is None else cs[i]))
    if j == 0 or cs[j] is None or cs[j] < 0.3 or j + 1 > 3: return fk
    if cs[0] is not None and cs[0] >= cs[j] - 0.1: return fk
    f = dict(zip(keys, a['formulas'][:25]))
    if f[fk[j]] != f[fk[0]]: return fk
    zs = [_z([a[n].get(k2s[k]) for k in fk]) for n in ('v10', 'v9', 'cp', 'v11')]
    if sum(z[j] > z[0] for z in zs) < 4: return fk
    return [fk[j]] + [k for i, k in enumerate(fk) if i != j]


X3 = {m: xiw3(m) for m in AB}
B3 = {m: rr(X3[m], AB[m]['truth']) for m in AB}
print('XIW3 base MRR %.4f (4-neural KEEP1 %.4f)' % (np.mean(list(B3.values())), np.mean(list(base.values()))))


def adduct(r):
    return None if not r['adducts'] else r['adducts'][max(r['adducts'], key=lambda x: (r['adducts'][x]['tims'], r['adducts'][x]['n_spec']))]


INLIB = [m for m in AB if m in R and adduct(R[m]) and adduct(R[m])['truth_rank'] is not None]
NOLIB = [m for m in AB if m in R and adduct(R[m]) and adduct(R[m])['truth_rank'] is None]
x = [adduct(R[m]) for m in AB if m in R and adduct(R[m])]
print('molecules with a query: %d | truth among library isomers %d (%.3f) | truth = top isomer hit %.3f | top-3 %.3f | median isomer keys %d' % (
    len(x), len(INLIB), len(INLIB) / len(x), np.mean([a['truth_rank'] == 1 for a in x]), np.mean([(a['truth_rank'] or 99) <= 3 for a in x]),
    np.median([a['n_iso_keys'] for a in x])))
print('truth among library isomers but outside the top 25: %d' % sum(AB[m]['truth'] not in AB[m]['keys'][:25] for m in INLIB))


def pick(m, drop_truth, t, margin, kmin):
    r = R[m]; a = adduct(r); lst = set(r['list_std'])
    tstd = r['truth_std']
    c0 = isdb_col(m, mask_truth=drop_truth) or []
    inbest = max([v for v in c0 if v is not None] or [0.0])
    for k, v, nn, s in a['top']:
        if k in lst and not (drop_truth and k == tstd): continue
        if v < t or v < inbest + margin or nn < kmin: return None
        return k
    return None


def run(t, margin, P, kmin):
    real, absent, anyf = {}, {}, 0
    nreal = nabs = 0
    for m in AB:
        real[m] = 0.0
        if m not in R or not adduct(R[m]): continue
        k = pick(m, False, t, margin, kmin)
        if k is not None:
            nreal += 1; tr = AB[m]['truth']; tstd = R[m]['truth_std'] or m   # metric key when the truth SMILES was not available (equal to std key for 96%)
            if k == tstd: real[m] = 1.0 / P - B3[m] if B3[m] < 1.0 / P else 0.0
            else:
                o = list(X3[m]); o.insert(P - 1, '__ins__'); real[m] = rr(o[:25], tr) - B3[m]
    for m in INLIB:
        k = pick(m, True, t, margin, kmin); absent[m] = 0.0
        if k is not None:
            nabs += 1; absent[m] = 1.0 / P if k == R[m]['truth_std'] else 0.0
    for m in NOLIB:
        anyf += pick(m, True, t, margin, kmin) is not None
    return real, nreal, absent, nabs, anyf


def S(d, M):
    v = [d[m] for m in M]; lo, hi = ci(v)
    return '%+.4f [%+.4f,%+.4f] %d/%d' % (np.mean(v), lo, hi, sum(q > 1e-12 for q in v), sum(q < -1e-12 for q in v))


print('\nrule                       | real lists (cost side): fires, dMRR all | dev | conf || truth removed, truth in library (n=%d): fires, hits, precision, dMRR | gate on no-library truths (n=%d)' % (len(INLIB), len(NOLIB)))
for P in (2, 3):
    for t in (0.4, 0.5, 0.6, 0.7):
        for margin in (0.0, 0.1, 0.2):
            for kmin in (3, 6):
                real, nr, ab, na, af = run(t, margin, P, kmin)
                hits = sum(v > 0 for v in ab.values())
                conf = [m for m in AB if m not in DEVM]; dev = [m for m in AB if m in DEVM]
                print('P%d cos>=%.1f mg %.1f k>=%d  | f %3d %s | %s | %s || f %3d hits %3d prec %.2f %+.4f | f %3d (%.2f)' % (
                    P, t, margin, kmin, nr, S(real, list(AB)), S(real, dev), S(real, conf), na, hits, hits / max(na, 1),
                    np.mean(list(ab.values())) if ab else 0.0, af, af / max(len(NOLIB), 1)), flush=True)
