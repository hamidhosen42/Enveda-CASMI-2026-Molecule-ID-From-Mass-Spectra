"""CPU unit test of the XF FIORA rank-1 rule (_fio_run) with a table scorer in place of the model (g['FIO_SCORER']).
usage: python work/fiora/test_fio.py <cell.py> <expected changed mids, comma-separated> [--commit] [--boom] [--xfg] [--xf2w]
  (--xf2w = rank 2 only, 4/4, margin 0 -> expected f1,f3,f8 with G2 on f8)
  (--xfu = XF3 rule + XF2W rule on the remaining lists -> expected f1,f3,f8 with G3 on f8 (XF3 keeps its pick); only f3 added by w2)
  (--xfg = the XFG parameters: rank 2 only, 3/4 neural, margin 0.08, rank-3 gap 0.04 -> expected f1,f2 ; f8 is rejected by the gap)
  f1  4/4 neural prefer rank 2, FIORA margin 0.15                      -> rank 2 takes rank 1
  f2  3/4 neural                                                       -> never
  f3  4/4 neural, FIORA margin 0.05                                    -> never
  f4  4/4 neural + margin only for the rank-4 candidate                -> never (maxrank 3)
  f5  as f1, library match 0.90                                        -> guarded in the rerun (fires in the commit dry run)
  f6  the 4/4 + margin candidate at rank 2 has another formula         -> never
  f7  as f1 but the leader has no FIORA score                          -> never
  f8  ranks 2 and 3 both pass, rank 3 has the higher FIORA score       -> rank 3 takes rank 1
  f9  as f1 but only [M+Na]+ spectra                                   -> never (no query)
"""
import os, sys, tempfile, time
import numpy as np, pandas as pd
cell_path, expect = sys.argv[1], set(filter(None, sys.argv[2].split(',')))
commit, boom = '--commit' in sys.argv, '--boom' in sys.argv
G1, G2, G3, G4 = 'OCC1OC(O)C(O)C(O)C1O', 'OCC1(O)OCC(O)C(O)C1O', 'OC1C(O)C(O)C(O)C(O)C1O', 'OCC(O)C(O)C(O)C(O)C=O'
F = ['CCCCO', 'c1ccccc1O', 'CC(=O)OCC', 'NCCO']
L = [G1, G2, G3, G4] + F
L6 = [G1, F[0], G2, G3, G4] + F[1:]
LISTS = {m: L for m in ('f1', 'f2', 'f3', 'f4', 'f5', 'f7', 'f8', 'f9')}; LISTS['f6'] = L6
work = tempfile.mkdtemp(); ids = list(LISTS)
pd.DataFrame({'molecule_id': ids, 'smiles': [';'.join(LISTS[m]) for m in ids]}).to_csv(os.path.join(work, 'submission.csv'), index=False)
before = open(os.path.join(work, 'submission.csv')).read()
ns = {'__name__': 'c2_test'}
exec(compile(open(cell_path).read(), cell_path, 'exec'), ns)
def neural(pref, n):                                   # n of the 4 scorers put `pref` above everything else
    out = []
    for k in range(4):
        d = {s: 0.1 * (len(L) - i) for i, s in enumerate(L)}; d.update({F[0]: 0.05})
        if k < n: d[pref] = 5.0
        out.append(d)
    return out
NEU = {'f1': neural(G2, 4), 'f2': neural(G2, 3), 'f3': neural(G2, 4), 'f4': neural(G4, 4), 'f5': neural(G2, 4), 'f6': neural(F[0], 4), 'f7': neural(G2, 4),
       'f9': neural(G2, 4)}
f8 = []
for k in range(4):
    d = {s: 0.1 for s in L}; d[G2] = 3.0; d[G3] = 2.0; f8.append(d)
NEU['f8'] = f8
S = {n: {m: NEU[m][i] for m in NEU} for i, n in enumerate(ns['_C2_NEURAL'])}
FIO = {'f1': {G1: 0.30, G2: 0.45}, 'f2': {G1: 0.30, G2: 0.60}, 'f3': {G1: 0.30, G2: 0.35}, 'f4': {G1: 0.30, G4: 0.70}, 'f5': {G1: 0.30, G2: 0.45},
       'f6': {G1: 0.30, F[0]: 0.80}, 'f7': {G1: None, G2: 0.45}, 'f8': {G1: 0.30, G2: 0.45, G3: 0.50}, 'f9': {G1: 0.30, G2: 0.45}}
calls = []
def scorer(Q, C):
    if boom: raise ValueError('injected')
    calls.append((sorted(set(Q.molecule_id)), {m: list(v) for m, v in C.items()}))
    assert set(C) <= set(Q.molecule_id) and 'f9' not in C
    return {m: {s: FIO[m].get(s) for s in cs} for m, cs in C.items()}
def row(m, adduct): return dict(molecule_id=m, adduct=adduct, precursor_mz=181.07, collision_energy_ev=30.0, instrument_type='timsTOF',
                                ms2_mzs=np.array([50.0, 60.0]), ms2_normalized_intensities=np.ones(2))
pd.DataFrame([row(m, '[M+Na]+' if m == 'f9' else '[M+H]+') for m in ids]).to_parquet(os.path.join(work, 'test.parquet'))
g = dict(IS_RERUN=not commit, NB_T0=time.time() - 3600, LIB_MAX={'f5': 0.90}, COMP=work, _C2_E160_STATE=S, FIO_SCORER=scorer)
if commit and boom: g['XI_SOFT'] = True
audit = ns['_fio_run'](work=work, g=g)
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
if commit:
    assert open(os.path.join(work, 'submission.csv')).read() == before, 'commit must not touch submission.csv'
    after = pd.read_csv(os.path.join(work, 'fio_dryrun.csv'), dtype=str, keep_default_na=False)
changed = {m for m, x in zip(after.molecule_id, after.smiles) if x.split(';') != LISTS[m]}
assert changed == expect, (changed, expect, audit.get('reason'), audit.get('stats'))
for m, x in zip(after.molecule_id, after.smiles):
    if m in changed:
        want = G3 if (m == 'f8' and '--xf2w' not in sys.argv) else G2
        o = x.split(';'); assert o[0] == want and o[1] == G1 and sorted(o) == sorted(LISTS[m]), (m, o)
if '--xfu' in sys.argv and not boom:
    assert audit.get('w2_added') == 1 and [e['mid'] for e in audit['fired'] if e.get('tier') == 'w2'] == ['f3'], audit
if boom:
    assert audit['fallback_unchanged'] and 'injected' in audit['reason'] and not changed
elif not commit:
    assert os.path.isfile(os.path.join(work, 'submission_pre_fio.csv')) and open(os.path.join(work, 'submission_pre_fio.csv')).read() == before
    c = calls[0][1]                                                       # the model only sees the leader + qualified challengers (+ rank 3 for the gap rule)
    assert 'f4' not in c and 'f6' not in c and c['f8'] == ([G1, G2] if '--xf2w' in sys.argv else [G1, G2, G3]) and (('f2' in c) == ('--xfg' in sys.argv)), c
print('case', sys.argv[2:], 'changed', sorted(changed), 'stats', dict(audit.get('stats') or {}), 'PASS')
