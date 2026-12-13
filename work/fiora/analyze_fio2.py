"""FIO2 analysis: FIORA scored per spectrum group (molecule x adduct x energy x instrument), both polarities (kernel hosen42/casmi26-fio2).
Rules defined here before the FIO2 scores were seen (all on the XIW3 order, same formula, other key, exact reciprocal-rank outcomes):
  P0   = XF3 recomputed from FIO2 (mean over all groups of both polarities)                        rank<=3, 4/4, margin 0.10, cap 30
  P1   = XF3 + every polarity that has groups agrees (challenger's polarity mean > leader's)      rank<=3, 4/4, margin 0.10
  P2   = wider: rank<=3, >=3/4 neural, margin 0.05, AND both polarities present and agree             (cross-polarity GX5)
  E1   = rank<=3, 4/4, challenger beats the leader in >= 2/3 of its measured-energy groups (>= 2 groups, 35 eV fallback excluded)  (GX2)
  E2   = rank<=3, >=3/4, challenger beats the leader in EVERY group (>= 3 groups)
  U    = union XF3 | P2 | E2 (one swap per list: highest mean margin)
usage: .venv/bin/python -I work/fiora/analyze_fio2.py > experiment/runs/FIO2/analyze_fio2.txt
"""
import contextlib, io, json, os, collections
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ns = {'__file__': os.path.abspath('work/fiora/analyze_fio.py')}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open('work/fiora/analyze_fio.py').read().split("XF3 = rule_xf(")[0], 'a', 'exec'), ns)
O, INFO, SUB, ctx, votes, rr, swap = ns['O'], ns['INFO'], ns['SUB'], ns['ctx'], ns['votes'], ns['rr'], ns['swap']
RNG = np.random.default_rng(0)
F2 = json.load(open('experiment/runs/FIO2/fio2_cohort.json'))
G = collections.defaultdict(dict)                      # m -> {group: {smiles: score}}
for pid, sc in F2.items():
    m, g = pid.split('#', 1)
    if sc: G[m][g] = sc
print('molecules with FIO2 groups', len(G), '| groups', sum(len(v) for v in G.values()),
      '| both polarities', sum(1 for v in G.values() if {g.split('|')[0] for g in v} >= {'[M+H]+', '[M-H]-'}))


def gstats(m, s):
    """per group score of SMILES s (None if missing)"""
    return {g: v.get(s) for g, v in G[m].items()}


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def rule(maxrank, npos, margin=None, polagree=False, needboth=False, energy_frac=None, energy_min=2, unanimous_min=None, cap=40):
    out = []
    for m, order in O.items():
        if m not in G or len(order) < 2: continue
        k2s, k2f, neu, _ = ctx(m); lead = order[0]; gl = gstats(m, k2s[lead])
        fl = mean(gl.values())
        if fl is None: continue
        best = None
        for j in range(1, min(maxrank, len(order))):
            c = order[j]
            if k2f[c] != k2f[lead] or votes(neu, k2s, c, lead) < npos: continue
            gc = gstats(m, k2s[c]); fc = mean(gc.values())
            if fc is None: continue
            if margin is not None and fc - fl < margin: continue
            pols = {g.split('|')[0] for g in gc}
            if needboth and not pols >= {'[M+H]+', '[M-H]-'}: continue
            if polagree or needboth:
                ok = True
                for p in pols:
                    a = mean(v for g, v in gc.items() if g.startswith(p)); b = mean(v for g, v in gl.items() if g.startswith(p))
                    if a is None or b is None or a <= b: ok = False
                if not ok: continue
            if energy_frac is not None:
                ge = [g for g in gc if g.split('|')[1] != 'fb' and gc[g] is not None and gl.get(g) is not None]
                if len(ge) < energy_min or sum(gc[g] > gl[g] for g in ge) < energy_frac * len(ge): continue
            if unanimous_min is not None:
                gg = [g for g in gc if gc[g] is not None and gl.get(g) is not None]
                if len(gg) < unanimous_min or not all(gc[g] > gl[g] for g in gg): continue
            if best is None or fc - fl > best[1]: best = (j, fc - fl)
        if best is None: continue
        new = swap(order, best[0]); d = rr(new, INFO[m]['truth']) - rr(order, INFO[m]['truth'])
        out.append(dict(m=m, j=best[0] + 1, margin=best[1], d=d))
    out.sort(key=lambda e: (-e['margin'], e['m']))
    return {e['m']: e for e in out[:cap]}


def table(name, fires):
    print(f'\n{name}: {len(fires)} fires')
    for s in ('all', 'unseen', 'seen', 'np', 'tims', 'conf', 'dev'):
        ms = [m for m in O if m in G and SUB[s](INFO[m])]
        d = np.array([fires[m]['d'] if m in fires else 0.0 for m in ms])
        b = d[RNG.integers(0, len(d), (4000, len(d)))].mean(1)
        fz = [fires[m]['d'] for m in ms if m in fires]
        print(f'  {s:7s} n {len(ms):3d} fires {len(fz):3d} up {sum(x > 1e-12 for x in fz):3d} down {sum(x < -1e-12 for x in fz):2d}'
              f'  dMRR {d.mean():+.4f} [{np.percentile(b, 2.5):+.4f}, {np.percentile(b, 97.5):+.4f}]')


R = {}
R['P0'] = rule(3, 4, margin=0.10, cap=30)
R['P1'] = rule(3, 4, margin=0.10, polagree=True, cap=30)
R['P2'] = rule(3, 3, margin=0.05, needboth=True)
R['E1'] = rule(3, 4, energy_frac=2 / 3, energy_min=2)
R['E2'] = rule(3, 3, unanimous_min=3)
U = {}
for k in ('P0', 'P2', 'E2'):
    for m, e in R[k].items():
        if m not in U or e['margin'] > U[m]['margin']: U[m] = e
R['U'] = dict(sorted(U.items(), key=lambda kv: -kv[1]['margin'])[:40])
for k, v in R.items(): table(k, v)
_E = json.load(open('work/fiora/fio_expected.json')); assert _E['params']['maxrank'] == 3 and _E['params']['cap'] == 30, _E['params']
X3 = {e['mid'] for e in _E['fires']}
print('\noverlap with the submitted XF3 (FIO1 scores):', {k: len(set(v) & X3) for k, v in R.items()}, '| new vs XF3:', {k: len(set(v) - X3) for k, v in R.items()})
for k in ('P2', 'E2', 'U'):
    z = [R[k][m]['d'] for m in set(R[k]) - X3]
    print(f'  {k} fires outside XF3: {len(z)} up {sum(x > 0 for x in z)} down {sum(x < 0 for x in z)}')
