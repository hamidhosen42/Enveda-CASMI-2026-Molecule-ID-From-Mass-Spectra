"""TICV analysis: timsTOF fine-tuned ICEBERG (tims_ft3, tims_ft2) on cohort C, XIW3 order, exact reciprocal-rank outcomes.
Leak split: the fine-tune used train.parquet timsTOF spectra (minus the author's rulers) -> molecules WITH timsTOF spectra ('tims') may be
seen; molecules without timsTOF spectra ('no-tims') are unseen by the fine-tune (their queries come from other instruments).
Rules (defined before the full TICV scores were seen):
  F05 / F10  the author's fusion, free mode, w 0.5 / 1.0 (top 10)
  T1   rank<=3, same formula, 4/4 neural, ICE (mean of the two checkpoints' scores) >= leader's + 0.05
  T2   rank<=3, same formula, >=3/4 neural, FIORA > leader AND ICE > leader (triple agreement)
  T3   = XF3 | T2 (one swap per list, larger FIORA margin first)
usage: .venv/bin/python -I work/ticv/analyze_ticv.py <ticv_dir> > <out.txt>
"""
import contextlib, io, json, os, sys
import numpy as np, pandas as pd
D = sys.argv[1]
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ns = {'__file__': os.path.abspath('work/fiora/analyze_fio.py')}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open('work/fiora/analyze_fio.py').read().split("XF3 = rule_xf(")[0], 'a', 'exec'), ns)
O, INFO, SUB, ctx, votes, rr, swap, F, rule_xf = ns['O'], ns['INFO'], ns['SUB'], ns['ctx'], ns['votes'], ns['rr'], ns['swap'], ns['F'], ns['rule_xf']
RNG = np.random.default_rng(0)
S = pd.read_parquet(os.path.join(D, 'ice_scores.parquet'))
S['ice_mean'] = S[['ice_tims_ft3', 'ice_tims_ft2']].mean(axis=1)
ICE = {(m, s): v for m, s, v in zip(S.mol, S.smiles, S.ice_mean)}
mols = sorted(set(S.mol))
print('molecules', len(mols), '| candidates', len(S), '| ICE finite', int(np.isfinite(S.ice_mean).sum()))
SUBT = {'all': lambda m: True, 'tims(seen?)': lambda m: INFO[m]['tims'], 'no-tims(unseen)': lambda m: not INFO[m]['tims'],
        'np': lambda m: INFO[m]['grp'] == 'np', 'hold': lambda m: INFO[m]['grp'] == 'hold', 'conf': lambda m: INFO[m]['dev'] != 1}


def report(name, delta):
    print(f'\n{name}')
    for s, f in SUBT.items():
        ms = [m for m in mols if f(m)]
        d = np.array([delta.get(m, 0.0) for m in ms])
        b = d[RNG.integers(0, len(d), (4000, len(d)))].mean(1)
        print(f'  {s:16s} n {len(ms):3d} changed {sum(abs(delta.get(m, 0)) > 1e-12 for m in ms):3d} up {sum(delta.get(m, 0) > 1e-12 for m in ms):3d} '
              f'down {sum(delta.get(m, 0) < -1e-12 for m in ms):3d}  dMRR {d.mean():+.4f} [{np.percentile(b, 2.5):+.4f}, {np.percentile(b, 97.5):+.4f}]')


for f, name in (('sub_free_w0.5.csv', 'F05 author fusion free w0.5'), ('sub_free_w1.csv', 'F10 author fusion free w1.0'), ('sub_safe_w1.csv', 'author fusion safe (rank 1 kept) w1.0')):
    sub = pd.read_csv(os.path.join(D, f), dtype=str, keep_default_na=False)
    delta = {}
    for m, x in zip(sub.molecule_id, sub.smiles):
        k2s, *_ = ctx(m); s2k = {v: k for k, v in k2s.items()}
        new = [s2k.get(s, s) for s in x.split(';')] + O[m][10:]
        delta[m] = rr(new, INFO[m]['truth']) - rr(O[m], INFO[m]['truth'])
    report(name, delta)


def ice(m, k2s, k):
    v = ICE.get((m, k2s[k]))
    return None if v is None or not np.isfinite(v) else float(v)


def rule(maxrank, npos, ice_margin=None, need_fiora=False, cap=40):
    out = {}
    for m in mols:
        order = O[m]
        if len(order) < 2: continue
        k2s, k2f, neu, _ = ctx(m); lead = order[0]; il = ice(m, k2s, lead)
        if il is None: continue
        best = None
        for j in range(1, min(maxrank, len(order))):
            c = order[j]; ic = ice(m, k2s, c)
            if ic is None or k2f[c] != k2f[lead] or votes(neu, k2s, c, lead) < npos: continue
            if ice_margin is not None and ic - il < ice_margin: continue
            if need_fiora:
                fl, fc = (F.get(m) or {}).get(k2s[lead]), (F.get(m) or {}).get(k2s[c])
                if fl is None or fc is None or fc <= fl or ic <= il: continue
            if best is None or ic - il > best[1]: best = (j, ic - il)
        if best is None: continue
        out[m] = dict(j=best[0], margin=best[1], d=rr(swap(order, best[0]), INFO[m]['truth']) - rr(order, INFO[m]['truth']))
    top = sorted(out, key=lambda m: -out[m]['margin'])[:cap]
    return {m: out[m] for m in top}


T1 = rule(3, 4, ice_margin=0.05); report('T1 rank<=3, 4/4 neural, ICE +0.05', {m: e['d'] for m, e in T1.items()})
T2 = rule(3, 3, need_fiora=True); report('T2 rank<=3, >=3/4 neural, FIORA and ICE both prefer the challenger', {m: e['d'] for m, e in T2.items()})
XF3 = rule_xf(3, 0.10, 4, 30)
T3 = {m: e['d'] for m, e in XF3.items() if m in mols}
for m, e in T2.items():
    T3.setdefault(m, e['d'])
report('T3 = XF3 | T2', T3)
report('XF3 alone (same molecules)', {m: e['d'] for m, e in XF3.items() if m in mols})
print('\nT2 overlap with XF3:', len(set(T2) & set(XF3)), '| T2 new:', len(set(T2) - set(XF3)),
      'up', sum(T2[m]['d'] > 0 for m in set(T2) - set(XF3)), 'down', sum(T2[m]['d'] < 0 for m in set(T2) - set(XF3)))
print('XF3 fires where ICE disagrees (ICE challenger <= leader):',
      [(m, round(XF3[m]['d'], 3)) for m in XF3 if m in mols and (lambda k2s: (ice(m, k2s, O[m][XF3[m]['j'] - 1]) or -1) <= (ice(m, k2s, O[m][0]) or -1))(ctx(m)[0])])

print('\npairwise accuracy (leader vs same-formula challenger at rank 2-5, exactly one true)')
for s, f in SUBT.items():
    tot = win = 0
    for m in mols:
        if not f(m): continue
        k2s, k2f, _, _ = ctx(m); tr = INFO[m]['truth']; order = O[m]
        for j in range(1, min(5, len(order))):
            a, c = order[0], order[j]
            if k2f[a] != k2f[c] or ((a in tr) == (c in tr)): continue
            ia, ic = ice(m, k2s, a), ice(m, k2s, c)
            if ia is None or ic is None or ia == ic: continue
            t, o = (ia, ic) if a in tr else (ic, ia)
            tot += 1; win += t > o
    print(f'  {s:16s} pairs {tot:3d} ICE picks truth {win / max(1, tot):.3f}')
