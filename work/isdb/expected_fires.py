"""Expected fires of rule i on cohort C for a given configuration, computed on the 4-neural KEEP1-fused list order (the analog of
the pipeline's final list at cell 40) with the cell's exact logic. Writes the fused SMILES order and the expected fires for the
Kaggle parity smoke. usage: .venv/bin/python work/isdb/expected_fires.py NAME [cos:0.3] [margin:0.1] [npos:4] [maxrank:K]
-> work/isdb/xi_expected_NAME.json  {order: {mid: [smiles...]}, fires: {mid: [challenger key, cos, rank]}, cfg, dmrr}"""
import json, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ns = {'__file__': os.path.abspath('work/isdb/eval_isdb2.py')}
exec(compile(open('work/isdb/eval_isdb2.py').read().split("print('group      n")[0], 'eval_isdb2', 'exec'), ns)
AB, isdb_col, _z, fuse_keep1, rr, base, G, ci = (ns[k] for k in ('AB', 'isdb_col', '_z', 'fuse_keep1', 'rr', 'base', 'G', 'ci'))
name = sys.argv[1]
kw = dict(x.split(':') for x in sys.argv[2:])
thr, margin, npos = float(kw.get('cos', 0.3)), float(kw.get('margin', 0.1)), int(kw.get('npos', 4))
maxrank = int(kw['maxrank']) if 'maxrank' in kw else None
order, fires, d = {}, {}, {}
for m, a in AB.items():
    keys, sm = a['keys'][:25], a['smiles'][:25]
    k2s = dict(zip(keys, sm))
    fk = fuse_keep1(m)                                   # keys in fused order (leader locked)
    L = [k2s[k] for k in fk]; order[m] = L
    c0 = isdb_col(m)                                     # cosines aligned with the FPNet order
    d[m] = 0.0
    if c0 is None: continue
    cmap = dict(zip(keys, c0)); cs = [cmap[k] for k in fk]
    zs = [_z([a[n].get(s) for s in L]) for n in ('v10', 'v9', 'cp', 'v11')]
    j = max(range(len(cs)), key=lambda i: (-1.0 if cs[i] is None else cs[i]))
    if j == 0 or cs[j] is None or cs[j] < thr: continue
    if cs[0] is not None and cs[0] >= cs[j] - margin: continue
    f = dict(zip(keys, a['formulas'][:25]))
    if f[fk[j]] != f[fk[0]]: continue
    if maxrank is not None and j + 1 > maxrank: continue
    if sum(z[j] > z[0] for z in zs) < npos: continue
    fires[m] = [fk[j], cs[j], j + 1]
    new = [fk[j]] + [k for k in fk if k != fk[j]]
    d[m] = rr(new, a['truth']) - base[m]
out = dict(cfg=dict(cos=thr, margin=margin, npos=npos, maxrank=maxrank), order=order, fires=fires)
for g, M in G.items():
    x = [d[m] for m in M]; lo, hi = ci(x)
    out.setdefault('dmrr', {})[g] = [round(float(np.mean(x)), 5), round(float(lo), 5), round(float(hi), 5), sum(v > 1e-12 for v in x), sum(v < -1e-12 for v in x)]
json.dump(out, open(f'work/isdb/xi_expected_{name}.json', 'w'))
print(name, out['cfg'], 'fires', len(fires), '| dMRR by group [mean, lo, hi, up, down]:', out['dmrr'])
