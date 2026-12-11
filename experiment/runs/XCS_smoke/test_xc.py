"""CPU unit test of the XC C2 cells on a synthetic e160 state.
usage: python work/xc/test_xc.py <cell.py> <expected changed mids, comma-separated> [--commit] [--boom] [--noweak]
  m1  ICE-blind, 4 strong agree                      -> arm a (as XR5)
  m2  covered, 4 strong agree (dz 2.37)              -> n1 n2 n3
  m5  covered, 4 strong agree, library 0.90          -> guarded in the rerun (fires in the commit dry run: guard open)
  m6  covered, neural split 2/2                      -> never
  m8  covered, 3 strong + V11 slightly below         -> n3 only
  m9  covered, 4 weak agree (dz 0.42)                -> never
  m10 covered, 4 medium agree (dz 0.90)              -> n2 only
  m11 covered, 3 strong + V11 weak (dz 0.42)         -> n1 n3
  m13 ICE-blind, 3 strong + V11 slightly below       -> n3 with scope 'all' only (arm a does not fire)
  m14 covered, 4 strong agree on the rank-3 isomer   -> n1 n2 n3 unless maxrank < 3
"""
import os, sys, tempfile, time
import pandas as pd
cell_path, expect = sys.argv[1], set(filter(None, sys.argv[2].split(',')))
commit, boom, noweak = '--commit' in sys.argv, '--boom' in sys.argv, '--noweak' in sys.argv
G1, G2, G3, G4 = 'OCC1OC(O)C(O)C(O)C1O', 'OCC1(O)OCC(O)C(O)C1O', 'OC1C(O)C(O)C(O)C(O)C1O', 'OCC(O)C(O)C(O)C(O)C=O'
F = ['CCCCO', 'c1ccccc1O', 'CC(=O)OCC', 'NCCO']
L = [G1, G2, G3, G4] + F
def sc(lead, chal):
    d = {s: 0.0 for s in L}; d[G1], d[G2] = lead, chal; return d
up, down, sdown, weak, mid = sc(0.2, 0.9), sc(0.9, 0.2), sc(0.55, 0.5), sc(0.5, 0.6), sc(0.4, 0.6)
up3 = {s: 0.0 for s in L}; up3[G1], up3[G3] = 0.2, 0.9                 # challenger = G3 (rank 3)
spec = {  # mid: (neural x4 [V10, V9, CP, V11], covered)
    'm1': ([up] * 4, False), 'm2': ([up] * 4, True), 'm5': ([up] * 4, True), 'm6': ([up, down, up, down], True),
    'm8': ([up, up, up, sdown], True), 'm9': ([weak] * 4, True), 'm10': ([mid] * 4, True), 'm11': ([up, up, up, weak], True),
    'm13': ([up, up, up, sdown], False), 'm14': ([up3] * 4, True)}
state = {k: {} for k in ('_v10_out', '_v9_out', '_cp_out', '_v11_out', '_ice_out', '_gl_out')}
for m, (nn, cov) in spec.items():
    for k, d in zip(('_v10_out', '_v9_out', '_cp_out', '_v11_out'), nn): state[k][m] = d
    if cov: state['_ice_out'][m] = down; state['_gl_out'][m] = down       # ICE/GL disagree: the neural-only rule must ignore them
state['_audit'] = {'status': 'applied'}
work = tempfile.mkdtemp()
ids = list(spec) + ['p%d' % i for i in range(5)]
pd.DataFrame({'molecule_id': ids, 'smiles': [';'.join(L)] * len(ids)}).to_csv(os.path.join(work, 'submission.csv'), index=False)
before = open(os.path.join(work, 'submission.csv')).read()
ns = {'__name__': 'c2_test'}
exec(compile(open(cell_path).read(), cell_path, 'exec'), ns)
if boom:
    def _boom(*a, **k): raise ValueError('injected')
    ns['_c2_nrule'] = _boom
g = dict(IS_RERUN=not commit, NB_T0=time.time() - 3600, _C2_E160_STATE=state, LIB_MAX={'m5': 0.90})
if not noweak: g['_weak_group'] = lambda w: ['m1', 'm2', 'm6']
audit = ns['_c2_run'](work=work, g=g)
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
if commit:
    assert open(os.path.join(work, 'submission.csv')).read() == before, 'commit must not change submission.csv'
    after = pd.read_csv(os.path.join(work, 'c2_real_dryrun.csv'), dtype=str, keep_default_na=False)
changed = {m for m, s in zip(after.molecule_id, after.smiles) if s != ';'.join(L)}
for m in changed:
    s = dict(zip(after.molecule_id, after.smiles))[m].split(';')
    c = G3 if m == 'm14' else G2
    assert s[0] == c and s[1] == G1 and s[2:] == [t for t in L[1:] if t != c], (m, s[:4])
print(os.path.basename(cell_path), 'commit' if commit else 'rerun', 'boom' if boom else '', 'changed', sorted(changed),
      '|', {k: audit.get(k) for k in ('n_rule', 'n_scope', 'n_cap', 'fired_n', 'fired_n_weak', 'fired_n_cov', 'n_stats')})
assert changed == expect, (sorted(changed), sorted(expect))
print('PASS')
