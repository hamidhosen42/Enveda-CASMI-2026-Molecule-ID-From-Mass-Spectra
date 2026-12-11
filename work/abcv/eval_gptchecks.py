"""Checks asked by the GPT review (12-11 night):
A) reconcile dev fires 48/43/45 (ABCV cache) vs 47/42/44 (ABCV2 cache) on the same 251 molecules;
B) KEEP1-like proxy: keep the leader, reorder ranks 2-25 by the neural weighted z fusion (as the pipeline's e160 cell does before C2),
   then measure the rule's INCREMENTAL effect and the challenger's post-fusion rank;  C) N1 vs N3 decision overlap.
usage: .venv/bin/python work/abcv/eval_gptchecks.py <abcv2_scores.json> <abcv_as2.json (ABCV cache in abcv2 format)>"""
import json, math, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SC = json.load(open(sys.argv[1]))['scores']; OLD = json.load(open(sys.argv[2]))['scores']
NM = ('v10', 'v9', 'cp', 'v11'); LAM = (0.48, 0.22, 0.16, 0.14)
ns = {'__name__': 'c2_test'}; exec(compile(open('work/xc/cell40_XCT1.py').read(), 'cell', 'exec'), ns); formula, key = ns['_c2_chem'](); zf = ns['_c2_z']
def fires(D, rule, lists=None):
    ms = [m for m in D if all(D[m].get(n) for n in NM)]
    L = lists or {m: D[m]['smiles'][:25] for m in ms}
    ev, _ = ns['_c2_nrule'](rule, 'all', None, {m: L[m] for m in ms}, {'_%s_out' % n: {m: D[m][n] for m in ms} for n in NM}, {}, None, formula, key, float('inf'), set())
    return {e['mid']: e for e in ev}
print('A) reconciliation on the development molecules')
dev = [m for m in OLD if m in SC]; print('  dev molecules in ABCV cache', len(OLD), '| also in ABCV2', len(dev))
same_list = sum(OLD[m]['smiles'][:25] == SC[m]['smiles'][:25] for m in dev); same_set = sum(set(OLD[m]['smiles'][:25]) == set(SC[m]['smiles'][:25]) for m in dev)
print('  identical top-25 order', same_list, '| identical top-25 set', same_set)
mx = max((abs(OLD[m][n][s] - SC[m][n][s]) for m in dev for n in NM for s in OLD[m][n] if s in SC[m][n] and OLD[m][n][s] is not None and SC[m][n][s] is not None), default=0)
print('  max |score difference| on shared candidates', round(mx, 5))
for rule in ('n1', 'n2', 'n3'):
    a = fires({m: OLD[m] for m in dev}, rule); b = fires({m: SC[m] for m in dev}, rule)
    only_a = sorted(set(a) - set(b)); only_b = sorted(set(b) - set(a)); dc = [m for m in a if m in b and a[m]['chal'] != b[m]['chal']]
    print(f'  {rule}: ABCV {len(a)} | ABCV2 {len(b)} | only ABCV {only_a} | only ABCV2 {only_b} | different challenger {dc}')
    for m in only_a + only_b:
        e = a.get(m) or b.get(m)
        print('     ', m, 'metric', e['metric'], 'second', e['second'], '| lists identical', OLD[m]['smiles'][:25] == SC[m]['smiles'][:25],
              '| n scored old/new', [sum(v is not None for v in OLD[m][n].values()) for n in NM], [sum(v is not None for v in SC[m][n].values()) for n in NM])
print('B) KEEP1-like proxy on all', len(SC), 'molecules: ranks 2-25 reordered by the neural weighted z fusion before the rule')
mids = [m for m in SC if all(SC[m].get(n) for n in NM)]
kof = {m: dict(zip(SC[m]['smiles'], SC[m]['keys'])) for m in mids}; T = {m: SC[m]['truth'] for m in mids}
def rr(L, m): return next((1.0 / (i + 1) for i, s in enumerate(L) if kof[m][s] == T[m]), 0.0)
L0 = {m: SC[m]['smiles'][:25] for m in mids}; L1 = {}
for m in mids:
    l = L0[m]; Z = [zf(l, SC[m][n]) for n in NM]
    f = {s: sum(w * (z[s] if math.isfinite(z[s]) else 0.0) for w, z in zip(LAM, Z)) for s in l}
    L1[m] = [l[0]] + sorted(l[1:], key=lambda s: -f[s])
print('  MRR: FPNet lists %.4f | after KEEP1 neural reorder %.4f | top1 %.3f (unchanged by construction)' % (np.mean([rr(L0[m], m) for m in mids]), np.mean([rr(L1[m], m) for m in mids]), np.mean([kof[m][L0[m][0]] == T[m] for m in mids])))
rng = np.random.default_rng(0); picks = {}
for rule in ('n1', 'n2', 'n3'):
    E = fires(SC, rule, L1); picks[rule] = E
    E0 = fires(SC, rule); assert {m: e['chal'] for m, e in E.items()} == {m: e['chal'] for m, e in E0.items()}, 'reorder changed the fires'
    def after(m): c = E[m]['chal']; return [c, L1[m][0]] + [s for s in L1[m][1:] if s != c]
    d = np.array([rr(after(m), m) - rr(L1[m], m) if m in E else 0.0 for m in mids]); lo, hi = np.percentile([d[rng.integers(0, len(d), len(d))].mean() for _ in range(3000)], [2.5, 97.5])
    fx = sum(kof[m][E[m]['chal']] == T[m] for m in E); br = sum(kof[m][L1[m][0]] == T[m] for m in E); dn = sum(x < 0 for x in d) - br
    print(f'  {rule}: fired {len(E)} fix {fx} break {br} other down {dn} | incremental dMRR over the KEEP1 proxy %+.4f [%+.4f, %+.4f]' % (d.mean(), lo, hi))
    for nm, a, b in (('post-fusion rank 2', 2, 2), ('rank 3-5', 3, 5), ('rank 6-25', 6, 25)):
        f = [m for m in E if a <= E[m]['rank'] <= b]
        print('      challenger at %-18s fired %3d fix %3d break %d neither %d' % (nm, len(f), sum(kof[m][E[m]['chal']] == T[m] for m in f), sum(kof[m][L1[m][0]] == T[m] for m in f),
              sum(kof[m][E[m]['chal']] != T[m] and kof[m][L1[m][0]] != T[m] for m in f)))
    conf = [m for m in mids if m not in OLD]; dcf = np.array([rr(after(m), m) - rr(L1[m], m) if m in E else 0.0 for m in conf])
    print('      confirmation molecules only (%d): incremental dMRR %+.4f' % (len(conf), dcf.mean()))
print('C) decision overlap on all molecules')
a, b, c = picks['n1'], picks['n3'], picks['n2']
print('  N1', len(a), 'N3', len(b), '| both', len(set(a) & set(b)), '| same challenger', sum(a[m]['chal'] == b[m]['chal'] for m in set(a) & set(b)), '| only N1', len(set(a) - set(b)), '| only N3', len(set(b) - set(a)))
for nm, s in (('only N1', set(a) - set(b)), ('only N3', set(b) - set(a))):
    E = a if nm == 'only N1' else b
    print('   ', nm, 'fix', sum(kof[m][E[m]['chal']] == T[m] for m in s), 'break', sum(kof[m][L1[m][0]] == T[m] for m in s), 'of', len(s))
print('  N2', len(c), '| N2 within N1', len(set(c) & set(a)), '| only N2', len(set(c) - set(a)))
