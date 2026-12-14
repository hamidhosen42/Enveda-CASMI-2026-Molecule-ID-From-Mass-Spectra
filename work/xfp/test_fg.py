"""CPU unit test of the XW FIORA per-group rules (_fg_run) with a table scorer.
usage: python work/xfp/test_fg.py <cell.py> <expected changed mids> [--commit] [--boom]
  p1 both polarities, G2 (rank 2) mean +0.10 and better in each polarity, 3/4 neural      -> G2 (P2)
  e1 one polarity, 3 energy groups, G2 better in every group, 3/4 neural                    -> G2 (E2)
  n1 as p1 but 2/4 neural                                                                   -> never
  s1 as p1 but the FIORA rule already changed this list                                     -> never (skipped)
  e2 one polarity, only 2 groups, G2 better in both                                          -> never (E2 needs 3, P2 needs 2 polarities)
  p2 both polarities, G2 mean +0.10 but worse in [M-H]-; one group lost                    -> never
  l1 as p1, library match 0.90                                                               -> guarded in the rerun (fires in the commit dry run)
  b1 G2 (P2, margin 0.10) and G3 (E2, margin 0.30) both qualify                              -> G3 (larger mean margin)
  t9 E2 candidate whose third group is a float-noise tie (1.1e-16 vs 0)                     -> never
"""
import json, os, sys, tempfile, time
import numpy as np, pandas as pd
cell_path, expect = sys.argv[1], set(filter(None, sys.argv[2].split(',')))
commit, boom = '--commit' in sys.argv, '--boom' in sys.argv
G1, G2, G3, G4 = 'OCC1OC(O)C(O)C(O)C1O', 'OCC1(O)OCC(O)C(O)C1O', 'OC1C(O)C(O)C(O)C(O)C1O', 'OCC(O)C(O)C(O)C(O)C=O'
F = ['CCCCO', 'c1ccccc1O', 'CC(=O)OCC', 'NCCO']
L = [G1, G2, G3, G4] + F
ids = ['p1', 'e1', 'n1', 's1', 'e2', 'p2', 'l1', 'b1', 't9']
work = tempfile.mkdtemp()
pd.DataFrame({'molecule_id': ids, 'smiles': [';'.join(L)] * len(ids)}).to_csv(os.path.join(work, 'submission.csv'), index=False)
before = open(os.path.join(work, 'submission.csv')).read()
json.dump({'fired': [{'mid': 's1'}], 'fallback_unchanged': False}, open(os.path.join(work, 'fio_audit.json'), 'w'))
ns = {'__name__': 'c2_test'}
exec(compile(open(cell_path).read(), cell_path, 'exec'), ns)


def neural(n, pref=(G2,)):
    out = []
    for k in range(4):
        d = {s: 0.1 * (len(L) - i) for i, s in enumerate(L)}
        if k < n:
            for p in pref: d[p] = 5.0
        out.append(d)
    return out


NEU = {m: neural(3) for m in ids}; NEU['n1'] = neural(2); NEU['b1'] = neural(3, (G2, G3))
S = {n: {m: NEU[m][i] for m in ids} for i, n in enumerate(ns['_C2_NEURAL'])}
POS, NEG = '[M+H]+', '[M-H]-'
# spectra rows per molecule: (adduct, energy) ; groups are adduct|energy|tims
ROWS = {'p1': [(POS, 20.0), (NEG, 30.0)], 'e1': [(POS, 10.0), (POS, 20.0), (POS, 40.0)], 'n1': [(POS, 20.0), (NEG, 30.0)],
        's1': [(POS, 20.0), (NEG, 30.0)], 'e2': [(POS, 10.0), (POS, 20.0)], 'p2': [(POS, 20.0), (POS, 40.0), (NEG, 30.0)],
        'l1': [(POS, 20.0), (NEG, 30.0)], 'b1': [(POS, 10.0), (POS, 20.0), (POS, 40.0), (NEG, 30.0)]}
T = {}   # (mid, group) -> {smiles: score}
for m, rows in ROWS.items():
    for a, e in rows:
        T[(m, f'{a}|{e}|tims')] = {G1: 0.30, G2: 0.40, G3: 0.25}
T[('e1', f'{POS}|10.0|tims')] = {G1: 0.30, G2: 0.31, G3: 0.2}          # E2 margins small: mean margin < 0.05 -> P2 impossible anyway (one polarity)
T[('p2', f'{NEG}|30.0|tims')] = {G1: 0.50, G2: 0.45, G3: 0.2}          # G2 loses in [M-H]-
T[('p2', f'{POS}|20.0|tims')] = {G1: 0.20, G2: 0.45, G3: 0.2}          # mean margin stays >= 0.05
for e in (10.0, 20.0, 40.0):
    T[('b1', f'{POS}|{e}|tims')] = {G1: 0.30, G2: 0.40, G3: 0.70}
T[('b1', f'{NEG}|30.0|tims')] = {G1: 0.30, G2: 0.40, G3: 0.50}           # G3: E2 in all 4 groups, both polarities, margin 0.325 > G2's 0.10
ROWS['t9'] = [(POS, 10.0), (POS, 20.0), (POS, 40.0)]                 # t9: G2 ahead in 2 groups, float-noise tie (1e-16 vs 0) in the third -> never
for e, (x, y) in zip((10.0, 20.0, 40.0), ((0.3, 0.4), (0.3, 0.4), (0.0, 1.1102230246251565e-16))):
    T[('t9', f'{POS}|{e}|tims')] = {G1: x, G2: y}


def fsc(Q, C):
    if boom: raise ValueError('injected')
    assert all('#' in p for p in C) and not any(p.startswith(('n1#', 's1#')) for p in C), sorted(C)
    out = {}
    for p, cs in C.items():
        m, grp = p.split('#', 1)
        out[p] = {s: T.get((m, grp), {}).get(s) for s in cs}
    return out


def row(m, a, e): return dict(molecule_id=m, adduct=a, precursor_mz=181.07, collision_energy_ev=e, instrument_type='timsTOF',
                              ms2_mzs=np.array([50.0, 60.0]), ms2_normalized_intensities=np.ones(2))
pd.DataFrame([row(m, a, e) for m, rows in ROWS.items() for a, e in rows]).to_parquet(os.path.join(work, 'test.parquet'))
g = dict(IS_RERUN=not commit, NB_T0=time.time() - 3600, LIB_MAX={'l1': 0.90}, COMP=work, _C2_E160_STATE=S, FG_SCORER=fsc)
if commit and boom: g['XI_SOFT'] = True
audit = ns['_fg_run'](work=work, g=g)
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
if commit:
    assert open(os.path.join(work, 'submission.csv')).read() == before
    after = pd.read_csv(os.path.join(work, 'fg_dryrun.csv'), dtype=str, keep_default_na=False)
changed = {m for m, x in zip(after.molecule_id, after.smiles) if x.split(';') != L}
assert changed == expect, (changed, expect, audit.get('reason'), audit.get('stats'), audit.get('fired'))
for m, x in zip(after.molecule_id, after.smiles):
    if m in changed:
        o = x.split(';'); want = G3 if m == 'b1' else G2
        assert o[0] == want and o[1] == G1 and sorted(o) == sorted(L), (m, o)
rules = {e['mid']: e['rule'] for e in audit.get('fired') or []}
if 'p1' in changed: assert rules['p1'] == 'P2', rules
if 'e1' in changed: assert rules['e1'] == 'E2', rules
if boom:
    assert audit['fallback_unchanged'] and 'injected' in audit['reason'] and not changed
print('case', sys.argv[2:], 'changed', sorted(changed), 'stats', dict(audit.get('stats') or {}), 'PASS')
