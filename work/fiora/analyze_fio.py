"""FIORA rules on cohort C with exact reciprocal-rank outcomes (12-13 night, after the external audit).

Fix vs fio_expected.py: an outcome is the real change of 1/rank after the cell's swap ([chal, lead] + rest), so a rank-3
promotion that pushes a rank-2 truth to rank 3 is a loss (-1/6), not neutral.
Sections: A rules XF3 / XFG by subset with bootstrap CIs; B overlap and XF3-exclusive fires; C interaction with rule i;
D FIORA + ISDB same-challenger consensus (rule frozen in this docstring before it was run); E generalization: pairwise accuracy
of FIORA on leader-vs-challenger pairs, by FIORA-seen / unseen and np / hold.
Rule D (frozen here): challenger at rank 2-3, same formula as the leader, other key, >= 3 of 4 neural above the leader,
FIORA(c) >= FIORA(leader) + 0.10, ISDB cosine(c) >= 0.30 and >= ISDB(leader) + 0.10 (leader without ISDB spectrum counts as 0),
the best FIORA score among qualifying challengers wins, cap 30 by FIORA margin.
usage: .venv/bin/python -I work/fiora/analyze_fio.py > experiment/runs/FIO1/analyze_fio.txt
"""
import ast, contextlib, io, json, os
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
os.environ.setdefault('ISDB_COHORT', 'experiment/runs/ISDBW/isdbw_cohort.json')
with contextlib.redirect_stdout(io.StringIO()):
    ns = {'__file__': os.path.abspath('work/isdbw/eval_isdbr.py')}
    exec(compile(open('work/isdbw/eval_isdbr.py').read().split("print('\\nrule")[0], 'eval_isdbr', 'exec'), ns)
AB, FK, X3, isdb_col = ns['AB'], ns['FK'], ns['X3'], ns['isdb_col']
F = json.load(open('experiment/runs/FIO1/fiora_cohort.json'))
R = json.load(open('experiment/runs/ISDBR/isdbr_cohort.json'))
IW = json.load(open('experiment/runs/ISDBW/isdbw_cohort.json'))
ABR = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
O = json.load(open('work/isdbw/ins_expected.json'))['order']
assert all(O[m] == X3[m] for m in O), 'XIW3 order mismatch'
P = lambda v: ast.literal_eval(v) if isinstance(v, str) else v
RNG = np.random.default_rng(0)

INFO = {}
for m in O:
    libs = ABR[m]['libs'].split('|')
    tims = any((a or {}).get('tims', 0) for a in (IW.get(m, {}).get('adducts') or {}).values())
    INFO[m] = dict(grp=R[m]['group'], dev=R[m]['dev'], seen='pluskal_ms2' in libs, strict=('pluskal_ms2' not in libs and 'gnps' not in libs), tims=tims,
                   truth={m, R[m]['truth_std'] or m})
SUB = {'all': lambda i: True, 'unseen': lambda i: not i['seen'], 'seen': lambda i: i['seen'], 'strict': lambda i: i['strict'],
       'np': lambda i: i['grp'] == 'np', 'hold': lambda i: i['grp'] == 'hold', 'np-unseen': lambda i: i['grp'] == 'np' and not i['seen'],
       'tims': lambda i: i['tims'], 'tims-unseen': lambda i: i['tims'] and not i['seen'], 'dev': lambda i: i['dev'] == 1, 'conf': lambda i: i['dev'] != 1}


def rr(order, truth):
    return next((1.0 / (i + 1) for i, k in enumerate(order[:25]) if k in truth), 0.0)


def swap(order, j):
    return [order[j], order[0]] + [k for i, k in enumerate(order[1:], 1) if i != j]


def ctx(m):
    a = ABR[m]; keys = P(a['keys']); k2s = dict(zip(keys, P(a['smiles']))); k2f = dict(zip(keys, P(a['formulas'])))
    neu = {s: P(a[s]) for s in ('v10', 'v9', 'cp', 'v11')}
    ic = isdb_col(m); k2i = dict(zip(AB[m]['keys'][:25], ic)) if ic is not None else {}
    return k2s, k2f, neu, k2i


def votes(neu, k2s, c, lead):
    return sum(1 for d in neu.values() if d.get(k2s[c]) is not None and d.get(k2s[lead]) is not None and d[k2s[c]] > d[k2s[lead]])


def rule_xf(maxrank, margin, npos, cap, gap3=None, isdb=None):
    out = []
    for m, order in O.items():
        if not F.get(m) or len(order) < 2: continue
        k2s, k2f, neu, k2i = ctx(m); f = lambda k: F[m].get(k2s.get(k))
        lead = order[0]; f0 = f(lead)
        if f0 is None: continue
        best = None
        for j in range(1, min(maxrank, len(order))):
            c = order[j]; fc = f(c)
            if fc is None or fc - f0 < margin or k2f[c] != k2f[lead]: continue
            if gap3 is not None and j == 1 and len(order) > 2 and f(order[2]) is not None and fc - f(order[2]) < gap3: continue
            if votes(neu, k2s, c, lead) < npos: continue
            if isdb is not None:
                ic, il = k2i.get(c), k2i.get(lead)
                if ic is None or ic < isdb[0] or ic < (il or 0.0) + isdb[1]: continue
            if best is None or fc > best[1]: best = (j, fc)
        if best is None: continue
        new = swap(order, best[0]); d = rr(new, INFO[m]['truth']) - rr(order, INFO[m]['truth'])
        out.append(dict(m=m, j=best[0] + 1, margin=best[1] - f0, d=d, ichanged=X3[m][0] != FK[m][0]))
    out.sort(key=lambda e: (-e['margin'], e['m']))
    return {e['m']: e for e in out[:cap]}


def table(name, fires):
    print(f'\n{name}: {len(fires)} fires')
    for s, flt in SUB.items():
        ms = [m for m in O if F.get(m) and flt(INFO[m])]
        d = np.array([fires[m]['d'] if m in fires else 0.0 for m in ms])
        if not len(ms): continue
        b = d[RNG.integers(0, len(d), (5000, len(d)))].mean(1)
        fz = [fires[m]['d'] for m in ms if m in fires]
        print(f'  {s:12s} n {len(ms):3d} fires {len(fz):3d}  up {sum(x > 1e-12 for x in fz):3d} down {sum(x < -1e-12 for x in fz):2d} neutral {sum(abs(x) <= 1e-12 for x in fz):2d}'
              f'  dMRR {d.mean():+.4f}  95% CI [{np.percentile(b, 2.5):+.4f}, {np.percentile(b, 97.5):+.4f}]')


XF3 = rule_xf(3, 0.10, 4, 30)
XFG = rule_xf(2, 0.08, 3, 12, gap3=0.04)
table('A1 XF3 (rank<=3, 4/4, margin 0.10, cap 30)', XF3)
table('A2 XFG (rank 2, >=3/4, margin 0.08, gap3 0.04, cap 12)', XFG)
print('\n  XF3 losses:', [(m, XF3[m]['j'], round(XF3[m]['d'], 3), 'seen' if INFO[m]['seen'] else 'unseen', INFO[m]['grp']) for m in XF3 if XF3[m]['d'] < 0])

print('\nB overlap')
both, x3only, fgonly = set(XF3) & set(XFG), set(XF3) - set(XFG), set(XFG) - set(XF3)
for name, S in (('both', both), ('XF3 only', x3only), ('XFG only', fgonly)):
    for s in ('all', 'unseen', 'np'):
        z = [XF3[m]['d'] if m in XF3 else XFG[m]['d'] for m in S if SUB[s](INFO[m])]
        print(f'  {name:9s} {s:7s} fires {len(z):2d} up {sum(x > 0 for x in z):2d} down {sum(x < 0 for x in z):2d} sum dRR {sum(z):+.3f}')
same = sum(1 for m in both if XF3[m]['j'] == XFG[m]['j'])
print(f'  on shared molecules the same challenger: {same} of {len(both)}')

print('\nC interaction with rule i (XIW3 changed rank 1 on the cohort list)')
ich = [m for m in O if X3[m][0] != FK[m][0]]
print(f'  rule i changed {len(ich)} lists; XF3 fires there {sum(m in XF3 for m in ich)}, XFG {sum(m in XFG for m in ich)}')
for name, fz in (('XF3', XF3), ('XFG', XFG)):
    z = [fz[m]['d'] for m in ich if m in fz]
    print(f'  {name} on rule-i lists: up {sum(x > 0 for x in z)} down {sum(x < 0 for x in z)} (a down here reverses a rule-i swap)')

GXD = rule_xf(3, 0.10, 3, 30, isdb=(0.30, 0.10))
table('D FIORA + ISDB consensus (rank<=3, >=3/4, FIORA +0.10, ISDB >=0.30 and +0.10, cap 30)', GXD)
print('  overlap with XF3:', len(set(GXD) & set(XF3)), '| new vs XF3:', len(set(GXD) - set(XF3)),
      '| up/down of new:', sum(GXD[m]['d'] > 0 for m in set(GXD) - set(XF3)), sum(GXD[m]['d'] < 0 for m in set(GXD) - set(XF3)))

print('\nE pairwise accuracy: same-formula pairs (leader, challenger at rank 2-5) where exactly one is the truth')
for s in ('seen', 'unseen', 'np', 'np-unseen', 'hold', 'tims', 'tims-unseen'):
    win = tot = nwin = ntot = 0
    for m, order in O.items():
        if not F.get(m) or not SUB[s](INFO[m]): continue
        k2s, k2f, neu, _ = ctx(m); tr = INFO[m]['truth']
        for j in range(1, min(5, len(order))):
            a, c = order[0], order[j]
            if k2f[a] != k2f[c] or ((a in tr) == (c in tr)): continue
            fa, fc = F[m].get(k2s[a]), F[m].get(k2s[c])
            if fa is None or fc is None or fa == fc: continue
            t, o = (a, c) if a in tr else (c, a)
            tot += 1; win += (F[m][k2s[t]] > F[m][k2s[o]])
            v = sum(1 for d in neu.values() if d.get(k2s[t]) is not None and d.get(k2s[o]) is not None and d[k2s[t]] != d[k2s[o]])
            if v:
                ntot += 1; nwin += sum(1 for d in neu.values() if d.get(k2s[t]) is not None and d.get(k2s[o]) is not None and d[k2s[t]] > d[k2s[o]]) >= 3
    print(f'  {s:12s} pairs {tot:3d}  FIORA picks truth {win / max(1, tot):.3f}  | neural >=3/4 picks truth {nwin / max(1, ntot):.3f} (pairs {ntot})')

print('\nF error independence on the same pairs: does FIORA fix the pairs the neural vote gets wrong?')
for s in ('all', 'unseen', 'seen', 'np', 'hold'):
    c = {'both right': 0, 'both wrong': 0, 'neural wrong, FIORA right': 0, 'neural right, FIORA wrong': 0}
    agree_m = []
    for m, order in O.items():
        if not F.get(m) or not SUB[s](INFO[m]): continue
        k2s, k2f, neu, _ = ctx(m); tr = INFO[m]['truth']
        for j in range(1, min(5, len(order))):
            a, cc = order[0], order[j]
            if k2f[a] != k2f[cc] or ((a in tr) == (cc in tr)): continue
            fa, fc = F[m].get(k2s[a]), F[m].get(k2s[cc])
            if fa is None or fc is None or fa == fc: continue
            t, o = (a, cc) if a in tr else (cc, a)
            fr = F[m][k2s[t]] > F[m][k2s[o]]
            nr = sum(1 for d in neu.values() if d.get(k2s[t]) is not None and d.get(k2s[o]) is not None and d[k2s[t]] > d[k2s[o]]) >= 3
            c[('both right' if fr else 'neural right, FIORA wrong') if nr else ('neural wrong, FIORA right' if fr else 'both wrong')] += 1
    n = sum(c.values()); ag = c['both right'] + c['both wrong']
    exp_bw = (1 - (c['both right'] + c['neural right, FIORA wrong']) / n) * (1 - (c['both right'] + c['neural wrong, FIORA right']) / n) * n if n else 0
    print(f'  {s:7s} pairs {n:3d} | ' + ' | '.join(f'{k} {v}' for k, v in c.items()) +
          f' | accuracy when they agree {c["both right"] / max(1, ag):.3f} | both-wrong observed {c["both wrong"]} vs {exp_bw:.1f} if independent')
