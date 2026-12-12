"""Rule i (the XI cell's rank-1 in-silico swap) on cohort C for maxrank None / 2 / 3, with the same logic as expected_fires.py
(4-neural KEEP1-fused order, cos >= 0.3, leader none or lower by >= 0.1, same formula, 4/4 neural above the leader).
Reports per configuration: fires, dMRR by group with 95% bootstrap CI and up/down counts, the same with the truth's in-silico
spectrum masked (the case where the correct structure has no in-silico spectrum), and the split by whether the truth has one.
usage: [ISDB_COHORT=path/to/cohort.json] .venv/bin/python work/isdb/eval_xi_variants.py [cos:0.3] [margin:0.1] [npos:4]"""
import json, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ns = {'__file__': os.path.abspath('work/isdb/eval_isdb2.py')}
exec(compile(open('work/isdb/eval_isdb2.py').read().split("print('group      n")[0], 'eval_isdb2', 'exec'), ns)
AB, isdb_col, _z, fuse_keep1, rr, base, G, ci, cov_t = (ns[k] for k in ('AB', 'isdb_col', '_z', 'fuse_keep1', 'rr', 'base', 'G', 'ci', 'cov_t'))
kw = dict(x.split(':') for x in sys.argv[1:])
thr, margin, npos = float(kw.get('cos', 0.3)), float(kw.get('margin', 0.1)), int(kw.get('npos', 4))
FK = {m: fuse_keep1(m) for m in AB}


def run(maxrank, mask=False):
    d, fires = {}, {}
    for m, a in AB.items():
        keys, sm = a['keys'][:25], a['smiles'][:25]
        k2s = dict(zip(keys, sm)); fk = FK[m]; L = [k2s[k] for k in fk]
        d[m] = 0.0
        c0 = isdb_col(m, mask_truth=mask)
        if c0 is None: continue
        cmap = dict(zip(keys, c0)); cs = [cmap[k] for k in fk]
        j = max(range(len(cs)), key=lambda i: (-1.0 if cs[i] is None else cs[i]))
        if j == 0 or cs[j] is None or cs[j] < thr: continue
        if cs[0] is not None and cs[0] >= cs[j] - margin: continue
        f = dict(zip(keys, a['formulas'][:25]))
        if f[fk[j]] != f[fk[0]]: continue
        if maxrank is not None and j + 1 > maxrank: continue
        zs = [_z([a[n].get(s) for s in L]) for n in ('v10', 'v9', 'cp', 'v11')]
        if sum(z[j] > z[0] for z in zs) < npos: continue
        fires[m] = j + 1
        d[m] = rr([fk[j]] + [k for k in fk if k != fk[j]], a['truth']) - base[m]
    return d, fires


def show(label, d, M):
    x = [d[m] for m in M]; lo, hi = ci(x)
    return '%s %+.4f [%+.4f,%+.4f] %d/%d' % (label, np.mean(x), lo, hi, sum(v > 1e-12 for v in x), sum(v < -1e-12 for v in x))


print('cohort cosines:', os.environ.get('ISDB_COHORT', 'experiment/runs/ISDB2/isdb2_cohort.json'), '| cos', thr, 'margin', margin, 'npos', npos)
print('truth in list with an in-silico spectrum:', {g: round(float(np.mean([cov_t[m] for m in M])), 3) for g, M in G.items()})
cov = [m for m in AB if cov_t[m]]; unc = [m for m in AB if not cov_t[m]]
for mr in (None, 3, 2):
    d, f = run(mr); dm, fm = run(mr, mask=True)
    by_rank = {}
    for r in f.values(): by_rank[r] = by_rank.get(r, 0) + 1
    print(f'\nmaxrank {mr}: fires {len(f)} (challenger rank: count {dict(sorted(by_rank.items()))})')
    print('   ', ' | '.join(show(g, d, M) for g, M in G.items()))
    print('    truth covered (%d): %s | truth not covered (%d): %s' % (len(cov), show('', d, cov), len(unc), show('', d, unc)))
    print('    truth spectrum masked: fires %d | %s' % (len(fm), show('all', dm, list(AB))))
