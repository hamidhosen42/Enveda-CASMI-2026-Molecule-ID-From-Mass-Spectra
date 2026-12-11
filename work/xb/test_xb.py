"""CPU unit test of the XB C2 cells on a synthetic e160 state (no Kaggle data needed).
usage: python work/xb/test_xb.py <cell.py> <expected changed mids, comma-separated> [--commit]
Lists (all C6H12O6 isomers with distinct InChIKey-14 + fillers):
  m1 ICE-blind, 4 neural agree                      -> arm a
  m2 ICE+GL, weak, 4 neural + ICE + GL agree        -> arm b strict (weak)
  m3 ICE+GL, weak, 4 neural agree, ICE+GL disagree a little, fused > 0 -> arm b fused only
  m4 ICE+GL, non-weak, all agree                    -> arm b strict (non-weak)
  m5 ICE+GL, non-weak, all agree, library 0.90      -> guarded (never)
  m6 ICE+GL, weak, neural split                     -> never
  m7 GL only, non-weak, 4 neural + GL agree         -> arm b strict (non-weak)
"""
import json, os, sys, tempfile, time
import pandas as pd
cell_path, expect = sys.argv[1], set(filter(None, sys.argv[2].split(',')))
commit = '--commit' in sys.argv
G1, G2, G3, G4 = 'OCC1OC(O)C(O)C(O)C1O', 'OCC1(O)OCC(O)C(O)C1O', 'OC1C(O)C(O)C(O)C(O)C1O', 'OCC(O)C(O)C(O)C(O)C=O'
F = ['CCCCO', 'c1ccccc1O', 'CC(=O)OCC', 'NCCO']
L = [G1, G2, G3, G4] + F                                   # leader G1, challenger G2 (rank 2)


def sc(lead, chal, rest=0.0):
    d = {s: rest for s in L}
    d[G1], d[G2] = lead, chal
    return d


up, down = sc(0.2, 0.9), sc(0.9, 0.2)
small_down = sc(0.55, 0.5)
state = {k: {} for k in ('_v10_out', '_v9_out', '_cp_out', '_v11_out', '_ice_out', '_gl_out')}
spec = {  # mid: (neural, ice, gl)
    'm1': ([up] * 4, None, None),
    'm2': ([up] * 4, up, up),
    'm3': ([up] * 4, small_down, small_down),
    'm4': ([up] * 4, up, up),
    'm5': ([up] * 4, up, up),
    'm6': ([up, down, up, down], up, up),
    'm7': ([up] * 4, None, up),
}
for mid, (nn, ice, gl) in spec.items():
    for k, d in zip(('_v10_out', '_v9_out', '_cp_out', '_v11_out'), nn):
        state[k][mid] = d
    if ice is not None:
        state['_ice_out'][mid] = ice
    if gl is not None:
        state['_gl_out'][mid] = gl
state['_audit'] = {'status': 'applied'}
work = tempfile.mkdtemp()
ids = list(spec) + ['p%d' % i for i in range(5)]
pd.DataFrame({'molecule_id': ids, 'smiles': [';'.join(L)] * len(ids)}).to_csv(os.path.join(work, 'submission.csv'), index=False)
before = open(os.path.join(work, 'submission.csv')).read()
ns = {'__name__': 'c2_test'}
exec(compile(open(cell_path).read(), cell_path, 'exec'), ns)
g = dict(IS_RERUN=not commit, NB_T0=time.time() - 3600, _C2_E160_STATE=state, LIB_MAX={'m5': 0.90},
         _weak_group=lambda w: ['m1', 'm2', 'm3', 'm6'])
audit = ns['_c2_run'](work=work, g=g)
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
if commit:
    assert open(os.path.join(work, 'submission.csv')).read() == before, 'commit must not change submission.csv'
    after = pd.read_csv(os.path.join(work, 'c2_real_dryrun.csv'), dtype=str, keep_default_na=False)
changed = {m for m, s in zip(after.molecule_id, after.smiles) if s != ';'.join(L)}
for m in changed:
    s = dict(zip(after.molecule_id, after.smiles))[m].split(';')
    assert s[0] == G2 and s[1] == G1 and sorted(s) == sorted(L), (m, s[:3])
print(os.path.basename(cell_path), 'commit' if commit else 'rerun', 'changed', sorted(changed),
      '| b:', {k: audit.get(k) for k in ('b_mode', 'b_scope', 'fired_b', 'fired_b_weak')}, '| stats b', audit['stats']['b'])
assert changed == expect, (sorted(changed), sorted(expect))
print('PASS')
