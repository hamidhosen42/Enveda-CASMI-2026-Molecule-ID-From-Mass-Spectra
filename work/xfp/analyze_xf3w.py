"""XF3W = same additions on the real XF3 base instead of XFU. XFUW (12-14 ~17:35, frozen before run): real XFU cell lists; on lists XFU left unchanged apply the FIO2 rules P2 (rank<=3, >=3/4
neural, FIO2 margin 0.05, both polarities present and agree) and E2 (rank<=3, >=3/4 neural, challenger beats the leader in every
FIO2 group, >= 3 groups), as frozen in work/fiora/analyze_fio2.py; one swap per list (highest mean margin), cap 20 additions.
Bar = same as analyze_xfp.py (incremental over real XFU: up > down on fiora-unseen, clean, conf; scaf-disjoint up >= down; LB > 0).
Also reports test-set coverage proxies (test spectra with both polarities / >= 3 energies)."""
import contextlib, io, json, os
import numpy as np, pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
nx = {'__file__': os.path.abspath('work/xgold/analyze_xgold.py')}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open('work/xgold/analyze_xgold.py').read().split("def evidence(")[0], 'x', 'exec'), nx)
    n2 = {'__file__': os.path.abspath('work/fiora/analyze_fio2.py')}
    exec(compile(open('work/fiora/analyze_fio2.py').read().split("def table(")[0], 'f2', 'exec'), n2)
INFO, SUB, MS, rr, swap, O = (nx[k] for k in ('INFO', 'SUB', 'MS', 'rr', 'swap', 'O'))
XFU = nx['BASES']['XF3']   # base = real XF3 cell lists (XF3W variant)
rule = n2['rule']
P2, E2 = rule(3, 3, margin=0.05, needboth=True), rule(3, 3, unanimous_min=3)
# tie fix (12-14 17:55, the 11:30 rule 'must beat the leader by > 1e-9'): smoke showed E2 decided by float-noise ties (both ~1e-16);
# a group where the challenger is not ahead by > 1e-9 is not a win; same for the per-polarity means of P2
_EPS = 1e-9
def _ok(m, e, kind):
    k2s = n2['ctx'](m)[0]; l, c = k2s[n2['O'][m][0]], k2s[n2['O'][m][e['j'] - 1]]
    G = n2['G'][m]; gc = {g: v.get(c) for g, v in G.items()}; gl = {g: v.get(l) for g, v in G.items()}
    if kind == 'E2':
        gg = [g for g in gc if gc[g] is not None and gl.get(g) is not None]
        return len(gg) >= 3 and all(gc[g] > gl[g] + _EPS for g in gg)
    mean = n2['mean']
    for p in {g.split('|')[0] for g in gc}:
        a = mean(v for g, v in gc.items() if g.startswith(p)); b = mean(v for g, v in gl.items() if g.startswith(p))
        if a is None or b is None or a <= b + _EPS: return False
    return True
P2 = {m: e for m, e in P2.items() if _ok(m, e, 'P2')}; E2 = {m: e for m, e in E2.items() if _ok(m, e, 'E2')}
add = {}
for R in (P2, E2):
    for m, e in R.items():
        if XFU[m][0] != O[m][0]: continue
        if m not in add or e['margin'] > add[m]['margin']: add[m] = e
add = dict(sorted(add.items(), key=lambda kv: (-kv[1]['margin'], kv[0]))[:20])
new = {m: list(o) for m, o in XFU.items()}
for m, e in add.items(): new[m] = swap(O[m], e['j'] - 1)
RNG = np.random.default_rng(0)
Dd = {m: rr(new[m], INFO[m]['truth']) - rr(XFU[m], INFO[m]['truth']) for m in MS if new[m][0] != XFU[m][0]}
print(f'P2 fires {len(P2)}, E2 fires {len(E2)}; additions on lists XFU left unchanged: {len(add)} (P2 {sum(m in P2 for m in add)}, E2 {sum(m in E2 for m in add)})')
res = {}
for s, flt in SUB.items():
    ms = [m for m in MS if flt(INFO[m])]; z = [Dd[m] for m in ms if m in Dd]; d = np.array([Dd.get(m, 0.0) for m in ms])
    b = d[RNG.integers(0, len(d), (4000, len(d)))].mean(1); res[s] = (sum(v > 1e-12 for v in z), sum(v < -1e-12 for v in z), np.percentile(b, 2.5))
    print(f'  {s:13s} n {len(ms):3d} changed {len(z):2d} up {res[s][0]:2d} down {res[s][1]:2d} neutral {sum(abs(v) <= 1e-12 for v in z):2d} dMRR {d.mean():+.4f} [{np.percentile(b, 2.5):+.4f}, {np.percentile(b, 97.5):+.4f}]')
bar = all(res[s][0] > res[s][1] for s in ('fiora-unseen', 'clean', 'conf')) and res['scaf-disjoint'][0] >= res['scaf-disjoint'][1] and res['all'][2] > 0
print('ACCEPTANCE BAR (frozen):', 'PASS' if bar else 'FAIL')
t = pd.read_parquet('data/test.parquet', columns=['molecule_id', 'adduct', 'collision_energy_ev'])
t = t[t.adduct.isin(['[M+H]+', '[M-H]-'])]
both = t.groupby('molecule_id').adduct.nunique().ge(2).sum()
ev = t.groupby(['molecule_id', 'adduct']).collision_energy_ev.apply(lambda s: len({round(float(np.mean(np.atleast_1d(v))), 1) for v in s}))
print(f'test coverage: molecules with both polarities {both} / 400; molecule-adducts with >= 3 energies {int((ev >= 3).sum())}')
