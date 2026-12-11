"""The pipeline cell's `_c2_nrule` must fire on exactly the lists (and challengers) the offline evaluation counted.
usage: .venv/bin/python work/xc/test_equiv.py <abcv2-format scores.json>"""
import json, math, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SC = json.load(open(sys.argv[1]))['scores']
NM = ('v10', 'v9', 'cp', 'v11'); LAM = (0.48, 0.22, 0.16, 0.14)
mids = [m for m in SC if all(SC[m].get(n) for n in NM)]
L = {m: SC[m]['smiles'][:25] for m in mids}; kof = {m: dict(zip(SC[m]['smiles'], SC[m]['keys'])) for m in mids}
S = {'_%s_out' % n: {m: SC[m][n] for m in mids} for n in NM}
ok = True
for rule, name in (('n1', 'XCT1'), ('n2', 'XCT2'), ('n3', 'XCT3')):
    ns = {'__name__': 'c2_test'}; exec(compile(open(f'work/xc/cell40_{name}.py').read(), 'cell', 'exec'), ns)
    formula, key = ns['_c2_chem'](); zf = ns['_c2_z']
    got, st = ns['_c2_nrule'](rule, 'all', None, L, S, {}, None, formula, key, float('inf'), set())
    got = {e['mid']: e['chal'] for e in got}
    # reference = eval_abcv2.py logic
    if rule == 'n2':
        ns['C2_B_MODE'] = None
        ev, _ = ns['_c2_neural']('a', L, S, {}, None, formula, key, float('inf'))
        ref = {e['mid']: e['chal'] for e in ev if e['metric'] >= 0.5}
    else:
        k, thr = {'n1': (4, 1.0), 'n3': (3, 1.5)}[rule]; ref = {}
        for m in mids:
            l = L[m]; lead = l[0]; fl = formula(lead)
            same = [s for s in l[1:] if fl and formula(s) == fl and kof[m][s] != kof[m][lead]]
            Z = [zf(l, SC[m][n]) for n in NM]; rows = []
            for c in same:
                dz = [z[c] - z[lead] for z in Z]
                if all(math.isfinite(x) for x in dz): rows.append((c, sum(x > 0 for x in dz), float(np.dot(LAM, dz))))
            if rows:
                b = max(rows, key=lambda r: r[2])
                if b[1] >= k and b[2] >= thr: ref[m] = b[0]
    same_ = got == ref; ok &= same_
    print(rule, 'cell fires', len(got), '| reference', len(ref), '| identical', same_, '| stats', dict(st))
    if not same_:
        print('  only cell', sorted(set(got) - set(ref))[:5], 'only ref', sorted(set(ref) - set(got))[:5], 'diff chal', [m for m in got if m in ref and got[m] != ref[m]][:5])
print('PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)
