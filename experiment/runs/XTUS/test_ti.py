"""CPU unit test of the XT tims-ICE triple-agreement rule (_ti_run) with table scorers for FIORA and ICE.
usage: python work/ticv/test_ti.py <cell.py> <expected changed mids> [--commit] [--boom] [--lowmem]
  --lowmem: free RAM reported as 1 GB -> ICE skipped, submission.csv unchanged
  t1 3/4 neural, FIORA and ICE prefer G2 (rank 2)                  -> G2 to rank 1
  t2 2/4 neural                                                    -> never
  t3 FIORA prefers G2, ICE does not                                -> never
  t4 as t1 but the FIORA rule already changed this list            -> never (skipped)
  t5 as t1, library match 0.90                                     -> guarded in the rerun (fires in the commit dry run)
  t6 G2 and G3 both qualify, G3 has the larger ICE margin          -> G3 to rank 1
  t7 leader without an ICE score                                   -> never
"""
import json, os, sys, tempfile, time
import numpy as np, pandas as pd
cell_path, expect = sys.argv[1], set(filter(None, sys.argv[2].split(',')))
commit, boom, lowmem = '--commit' in sys.argv, '--boom' in sys.argv, '--lowmem' in sys.argv
G1, G2, G3, G4 = 'OCC1OC(O)C(O)C(O)C1O', 'OCC1(O)OCC(O)C(O)C1O', 'OC1C(O)C(O)C(O)C(O)C1O', 'OCC(O)C(O)C(O)C(O)C=O'
F = ['CCCCO', 'c1ccccc1O', 'CC(=O)OCC', 'NCCO']
L = [G1, G2, G3, G4] + F
ids = ['t1', 't2', 't3', 't4', 't5', 't6', 't7']
work = tempfile.mkdtemp()
pd.DataFrame({'molecule_id': ids, 'smiles': [';'.join(L)] * len(ids)}).to_csv(os.path.join(work, 'submission.csv'), index=False)
before = open(os.path.join(work, 'submission.csv')).read()
json.dump({'fired': [{'mid': 't4'}], 'fallback_unchanged': False}, open(os.path.join(work, 'fio_audit.json'), 'w'))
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
NEU = {m: neural(3) for m in ids}; NEU['t2'] = neural(2); NEU['t6'] = neural(3, (G2, G3))
S = {n: {m: NEU[m][i] for m in ids} for i, n in enumerate(ns['_C2_NEURAL'])}
FIO = {m: {G1: 0.3, G2: 0.4, G3: 0.35} for m in ids}
ICE = {m: {G1: 0.3, G2: 0.4, G3: 0.2} for m in ids}
ICE['t3'] = {G1: 0.5, G2: 0.4}; ICE['t6'] = {G1: 0.3, G2: 0.4, G3: 0.6}; ICE['t7'] = {G2: 0.4}
def fsc(Q, C):
    if boom: raise ValueError('injected')
    return {m: {s: FIO[m].get(s) for s in cs} for m, cs in C.items()}
def isc(cand):
    assert 't4' not in cand and 't2' not in cand, sorted(cand)
    return {m: {s: ICE[m][s] for s in v[1] if s in ICE[m]} for m, v in cand.items()}
def row(m): return dict(molecule_id=m, adduct='[M+H]+', precursor_mz=181.07, collision_energy_ev=30.0, instrument_type='timsTOF',
                        ms2_mzs=np.array([50.0, 60.0]), ms2_normalized_intensities=np.ones(2))
pd.DataFrame([row(m) for m in ids]).to_parquet(os.path.join(work, 'test.parquet'))
g = dict(IS_RERUN=not commit, NB_T0=time.time() - 3600, LIB_MAX={'t5': 0.90}, COMP=work, _C2_E160_STATE=S, FIO_SCORER=fsc, TICE_SCORER=isc)
if commit and boom: g['XI_SOFT'] = True
if lowmem: g['TI_FREE_GB'] = 1.0
audit = ns['_ti_run'](work=work, g=g)
if lowmem:
    assert audit['fallback_unchanged'] and 'free RAM' in audit['reason'] and audit['free_gb'] == 1.0, audit
    assert open(os.path.join(work, 'submission.csv')).read() == before
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
if commit:
    assert open(os.path.join(work, 'submission.csv')).read() == before
    after = pd.read_csv(os.path.join(work, 'ti_dryrun.csv'), dtype=str, keep_default_na=False)
changed = {m for m, x in zip(after.molecule_id, after.smiles) if x.split(';') != L}
assert changed == expect, (changed, expect, audit.get('reason'), audit.get('stats'))
for m, x in zip(after.molecule_id, after.smiles):
    if m in changed:
        o = x.split(';'); want = G3 if m == 't6' else G2
        assert o[0] == want and o[1] == G1 and sorted(o) == sorted(L), (m, o)
if boom:
    assert audit['fallback_unchanged'] and 'injected' in audit['reason'] and not changed
print('case', sys.argv[2:], 'changed', sorted(changed), 'stats', dict(audit.get('stats') or {}), 'PASS')
