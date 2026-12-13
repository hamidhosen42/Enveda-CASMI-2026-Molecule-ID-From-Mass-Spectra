"""Expected fires of the frozen FIORA rank-1 rule on cohort C (XIW3 order) -> work/fiora/fio_expected.json, with the up/down table.
Rule XF: challenger at rank 2..MAXRANK of the final list, same formula as the leader, all NPOS of 4 neural scorers above the leader,
FIORA score >= leader's + MARGIN (leader must have a FIORA score); best FIORA score wins; at most CAP lists by margin.
usage: fio_expected.py <fiora_cohort.json> [maxrank=3] [margin=0.1] [npos=4] [cap=30]"""
import ast, json, sys
import numpy as np
F = json.load(open(sys.argv[1]))
J = int(sys.argv[2]) if len(sys.argv) > 2 else 3; MARGIN = float(sys.argv[3]) if len(sys.argv) > 3 else 0.1
NPOS = int(sys.argv[4]) if len(sys.argv) > 4 else 4; CAP = int(sys.argv[5]) if len(sys.argv) > 5 else 30
GAP3 = float(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6] != 'None' else None; OUTF = sys.argv[7] if len(sys.argv) > 7 else 'work/fiora/fio_expected.json'
AB = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
O = json.load(open('work/isdbw/ins_expected.json'))['order']
R = json.load(open('experiment/runs/ISDBR/isdbr_cohort.json'))
P = lambda v: ast.literal_eval(v) if isinstance(v, str) else v
fires = []
for m in sorted(O):
    if not F.get(m): continue
    keys = P(AB[m]['keys']); k2s = dict(zip(keys, P(AB[m]['smiles']))); k2f = dict(zip(keys, P(AB[m]['formulas'])))
    order = O[m]; t = R[m]['truth_std'] or m
    f0 = F[m].get(k2s[order[0]])
    if f0 is None: continue
    best = None
    for j in range(1, min(J, len(order))):
        k = order[j]; fj = F[m].get(k2s[k])
        if fj is None or fj - f0 < MARGIN or k2f[k] != k2f[order[0]]: continue
        if GAP3 is not None and j == 1 and len(order) > 2 and F[m].get(k2s[order[2]]) is not None and fj - F[m].get(k2s[order[2]]) < GAP3: continue
        votes = sum(1 for s in ('v10', 'v9', 'cp', 'v11') if (lambda a, b: a is not None and b is not None and a > b)(P(AB[m][s]).get(k2s[k]), P(AB[m][s]).get(k2s[order[0]])))
        if votes < NPOS: continue
        if best is None or fj > best[1]: best = (j, fj, k)
    if best is None: continue
    tr = next((i for i, k in enumerate(order) if k in (m, t)), None)
    libs = AB[m]['libs'].split('|')
    fires.append(dict(mid=m, lead=order[0], chal=best[2], rank=best[0] + 1, margin=round(best[1] - f0, 6), f_lead=f0, f_chal=best[1],
                      outcome=(1 if tr == best[0] else (-1 if tr == 0 else 0)), seen='pluskal_ms2' in libs, grp=R[m]['group'], dev=R[m]['dev']))
fires.sort(key=lambda e: (-e['margin'], e['mid'])); allf = len(fires); fires = fires[:CAP]
def tab(name, flt):
    fs = [e for e in fires if flt(e)]
    print(f'  {name:10s} fires {len(fs):3d} up {sum(e["outcome"] == 1 for e in fs):3d} down {sum(e["outcome"] == -1 for e in fs):3d} neutral {sum(e["outcome"] == 0 for e in fs):3d}')
print(f'rule XF: maxrank {J} margin {MARGIN} npos {NPOS} cap {CAP} gap3 {GAP3} same formula | eligible {allf} written {len(fires)}')
for n, f in (('all', lambda e: True), ('unseen', lambda e: not e['seen']), ('seen', lambda e: e['seen']), ('dev', lambda e: e['dev'] == 1), ('conf', lambda e: e['dev'] != 1),
             ('np', lambda e: e['grp'] == 'np'), ('hold', lambda e: e['grp'] == 'hold')): tab(n, f)
print('  by rank:', {r: (sum(e['outcome'] == 1 for e in fires if e['rank'] == r), sum(e['outcome'] == -1 for e in fires if e['rank'] == r), sum(e['outcome'] == 0 for e in fires if e['rank'] == r)) for r in sorted({e['rank'] for e in fires})})
json.dump(dict(params=dict(maxrank=J, margin=MARGIN, npos=NPOS, cap=CAP, gap3=GAP3), fires=fires), open(OUTF, 'w'), indent=1)
