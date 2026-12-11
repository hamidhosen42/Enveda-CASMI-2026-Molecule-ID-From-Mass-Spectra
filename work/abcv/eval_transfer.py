"""Transfer stress for the frozen rules on the 516 leak-free molecules: by challenger base rank, by base-leader confidence (FPNet gap),
and a 'strong leader' re-weighting (lists re-sampled so that base top-1 accuracy matches a stronger pipeline).
usage: .venv/bin/python work/abcv/eval_transfer.py <abcv2_scores.json>"""
import json, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SC = json.load(open(sys.argv[1]))['scores']; NM = ('v10', 'v9', 'cp', 'v11')
mids = [m for m in SC if all(SC[m].get(n) for n in NM)]
L = {m: SC[m]['smiles'][:25] for m in mids}; kof = {m: dict(zip(SC[m]['smiles'], SC[m]['keys'])) for m in mids}; T = {m: SC[m]['truth'] for m in mids}
pos = {m: (SC[m]['keys'][:25].index(T[m]) + 1 if T[m] in SC[m]['keys'][:25] else 0) for m in mids}
S = {'_%s_out' % n: {m: SC[m][n] for m in mids} for n in NM}
ns = {'__name__': 'c2_test'}; exec(compile(open('work/xc/cell40_XCT1.py').read(), 'cell', 'exec'), ns); formula, key = ns['_c2_chem']()
def rr(ks, t): return next((1.0 / (i + 1) for i, k in enumerate(ks) if k == t), 0.0)
def delta(m, chal):
    new = [chal, L[m][0]] + [s for s in L[m][1:] if s != chal]
    return rr([kof[m][s] for s in new], T[m]) - rr([kof[m][s] for s in L[m]], T[m])
gap = {m: SC[m]['fp'][0] - SC[m]['fp'][1] for m in mids}; q1, q2 = np.percentile(list(gap.values()), [33.3, 66.7])
for rule in ('n1', 'n2', 'n3'):
    ev, _ = ns['_c2_nrule'](rule, 'all', None, L, S, {}, None, formula, key, float('inf'), set())
    E = {e['mid']: e for e in ev}
    def line(name, co):
        f = [m for m in co if m in E]; fx = sum(kof[m][E[m]['chal']] == T[m] for m in f); br = sum(pos[m] == 1 for m in f)
        d = np.mean([delta(m, E[m]['chal']) if m in E else 0.0 for m in co]) if co else 0
        print('  %-44s lists %3d top1 %.2f | fired %3d fix %3d break %2d neither %3d | dMRR %+.4f' % (name, len(co), np.mean([pos[m] == 1 for m in co]) if co else 0, len(f), fx, br, len(f) - fx - br, d))
    print(rule)
    line('all', mids)
    for nm, lo, hi in (('challenger at base rank 2', 2, 2), ('rank 3-5', 3, 5), ('rank 6-25', 6, 25)):
        f = [m for m in E if lo <= E[m]['rank'] <= hi]; fx = sum(kof[m][E[m]['chal']] == T[m] for m in f); br = sum(pos[m] == 1 for m in f)
        print('  %-44s fired %3d fix %3d break %2d neither %3d' % (nm, len(f), fx, br, len(f) - fx - br))
    for nm, co in (('FPNet gap low third (unsure leader)', [m for m in mids if gap[m] <= q1]), ('FPNet gap mid third', [m for m in mids if q1 < gap[m] <= q2]),
                   ('FPNet gap top third (confident leader)', [m for m in mids if gap[m] > q2])):
        line(nm, co)
    line('truth in top 25 but not leader', [m for m in mids if pos[m] >= 2]); line('leader correct', [m for m in mids if pos[m] == 1]); line('truth absent', [m for m in mids if pos[m] == 0])
    # pipeline-like mixture: 45 % leader right, 20 % truth at 2-25, 35 % truth absent (absent lists: swap is metric-neutral)
    a = [m for m in mids if pos[m] == 1]; b = [m for m in mids if pos[m] >= 2]
    da = np.mean([delta(m, E[m]['chal']) if m in E else 0.0 for m in a]); db = np.mean([delta(m, E[m]['chal']) if m in E else 0.0 for m in b])
    fa = np.mean([m in E for m in a]); fb = np.mean([m in E for m in b])
    for pa, pb in ((0.45, 0.20), (0.45, 0.15), (0.50, 0.12)):
        print('  mixture leader-right %.2f / truth-at-2-25 %.2f / absent %.2f: dMRR %+.4f (fire rate on right %.3f, on fixable %.3f)' % (pa, pb, 1 - pa - pb, pa * da + pb * db, fa, fb))
