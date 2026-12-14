"""Offline expected fires of the XW group rules (same code path as analyze_xfuw.py / analyze_xf3w.py) for the Kaggle smoke parity check.
usage: .venv/bin/python -I work/xfp/xw_expected.py -> work/xfp/xfuw_expected.json, work/xfp/xf3w_expected.json"""
import contextlib, io, json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
nx = {'__file__': os.path.abspath('work/xgold/analyze_xgold.py')}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open('work/xgold/analyze_xgold.py').read().split("def evidence(")[0], 'x', 'exec'), nx)
    n2 = {'__file__': os.path.abspath('work/fiora/analyze_fio2.py')}
    exec(compile(open('work/fiora/analyze_fio2.py').read().split("def table(")[0], 'f2', 'exec'), n2)
O, ctx = nx['O'], nx['ctx']
P2, E2 = n2['rule'](3, 3, margin=0.05, needboth=True), n2['rule'](3, 3, unanimous_min=3)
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
for name, base in (('xfuw', nx['cell_lists']('XTUS', ['fio'])), ('xf3w', nx['BASES']['XF3'])):
    add = {}
    for tag, R in (('P2', P2), ('E2', E2)):
        for m, e in R.items():
            if base[m][0] != O[m][0]: continue
            if m not in add or e['margin'] > add[m]['margin']: add[m] = dict(e, rule=tag)
    add = sorted(add.values(), key=lambda e: (-e['margin'], e['m']))[:20]
    k2s = lambda m: ctx(m)[0]
    fires = [dict(mid=e['m'], chal=k2s(e['m'])[O[e['m']][e['j'] - 1]], rank=e['j'], margin=round(e['margin'], 6), rule=e['rule'], d=e['d']) for e in add]
    json.dump(dict(fires=fires), open(f'work/xfp/{name}_expected.json', 'w'), indent=1)
    print(name, len(fires), 'fires', sum(f['d'] > 1e-12 for f in fires), 'up', sum(f['d'] < -1e-12 for f in fires), 'down')
