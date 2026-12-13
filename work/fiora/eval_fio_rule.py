"""Detail for one FIORA rank-1 rule on cohort C (XIW3 order). usage: eval_fio_rule.py <fiora_cohort.json> J margin npos"""
import ast, json, sys
import numpy as np
F = json.load(open(sys.argv[1])); J = int(sys.argv[2]); MARGIN = float(sys.argv[3]); NPOS = int(sys.argv[4])
AB = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
O = json.load(open('work/isdbw/ins_expected.json'))['order']
R = json.load(open('experiment/runs/ISDBR/isdbr_cohort.json'))
P = lambda v: ast.literal_eval(v) if isinstance(v, str) else v
rows = []
for m in O:
    if not F.get(m): continue
    k2s = dict(zip(P(AB[m]['keys']), P(AB[m]['smiles']))); t = R[m]['truth_std'] or m; order = O[m]
    f = [F[m].get(k2s.get(k)) for k in order[:J]]
    nu = [[P(AB[m][s]).get(k2s.get(k)) for s in ('v10', 'v9', 'cp', 'v11')] for k in order[:J]]
    tr = next((i for i, k in enumerate(order) if k in (m, t)), None)
    if f[0] is None: continue
    cands = []
    for j in range(1, len(f)):
        if f[j] is None: continue
        votes = sum(1 for a, b in zip(nu[j], nu[0]) if a is not None and b is not None and a > b)
        cands.append((j, f[j] - f[0], votes))
    libs = AB[m]['libs'].split('|')
    rows.append(dict(m=m, tr=tr, cands=cands, seen='pluskal_ms2' in libs, dev=R[m]['dev'], grp=R[m]['group']))
def outcome(tr, j):            # +1 truth promoted to 1, -1 truth was 1 and demoted, 0 other
    return 1 if tr == j else (-1 if tr == 0 else 0)
def run(sel, label):
    for name, flt in (('all', lambda r: True), ('unseen', lambda r: not r['seen']), ('seen', lambda r: r['seen']), ('dev', lambda r: r['dev'] == 1),
                      ('conf', lambda r: r['dev'] != 1), ('np', lambda r: r['grp'] == 'np'), ('hold', lambda r: r['grp'] == 'hold'),
                      ('np-unseen', lambda r: r['grp'] == 'np' and not r['seen'])):
        rs = [r for r in rows if flt(r)]; up = dn = z = 0
        for r in rs:
            j = sel(r)
            if j is None: continue
            o = outcome(r['tr'], j); up += o == 1; dn += o == -1; z += o == 0
        print(f'  {label:34s} {name:9s} n{len(rs):4d} fires {up + dn + z:3d}  up {up:3d} down {dn:3d} neutral {z:3d}')
def best(r, ok):
    c = [x for x in r['cands'] if ok(x)]
    return max(c, key=lambda x: x[1])[0] if c else None
print(f'rule: rank<= {J}, FIORA margin >= {MARGIN}, neural votes >= {NPOS}')
run(lambda r: best(r, lambda x: x[1] >= MARGIN and x[2] >= NPOS), 'FIORA margin + neural votes')
run(lambda r: best(r, lambda x: x[2] >= NPOS), 'neural votes only (no FIORA)')
run(lambda r: best(r, lambda x: x[2] >= NPOS and x[1] < 0), 'neural votes, FIORA disagrees (<0)')
run(lambda r: best(r, lambda x: x[1] >= MARGIN), 'FIORA margin only (no neural)')
