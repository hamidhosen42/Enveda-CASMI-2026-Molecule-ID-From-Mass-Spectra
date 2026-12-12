"""CPU unit test of the XI C2 cell (in-silico rank-1 rule i) on a synthetic e160 state, test file and in-silico library.
usage: python work/isdb/test_xi.py <cell.py> <expected changed mids, comma-separated> [--commit] [--boom] [--nolib]
  m1  ICE-blind, 4 neural agree                                   -> arm a (as XR5); rule i must skip it
  i1  covered, 4 neural agree, query = in-silico spectrum of G2   -> i (G2 to rank 1)
  i2  as i1 but the query matches the leader's spectrum equally   -> never (leader close)
  i3  as i1 but only 3 of 4 neural scorers agree                  -> never with npos 4
  i4  as i1 but the cosine is 0.17                                -> never
  i5  as i1, library match 0.90                                   -> guarded in the rerun (fires in the commit dry run)
  i6  best in-silico match is a candidate of another formula      -> never
  i7  as i1 but the only adduct is [M+Na]+                        -> never
  i8  negative mode, query = in-silico spectrum of G3 (rank 3)    -> i (G3 to rank 1)
  i9  as i1 but the neural scores are missing for the molecule    -> never
"""
import os, sys, tempfile, time
import numpy as np, pandas as pd
cell_path, expect = sys.argv[1], set(filter(None, sys.argv[2].split(',')))
commit, boom, nolib = '--commit' in sys.argv, '--boom' in sys.argv, '--nolib' in sys.argv
G1, G2, G3, G4 = 'OCC1OC(O)C(O)C(O)C1O', 'OCC1(O)OCC(O)C(O)C1O', 'OC1C(O)C(O)C(O)C(O)C1O', 'OCC(O)C(O)C(O)C(O)C=O'
F = ['CCCCO', 'c1ccccc1O', 'CC(=O)OCC', 'NCCO']
L = [G1, G2, G3, G4] + F
def sc(lead, chal, who=G2):
    d = {s: 0.0 for s in L}; d[G1], d[who] = lead, chal; return d
up, down, up3 = sc(0.2, 0.9), sc(0.9, 0.2), sc(0.2, 0.9, G3)
spec = {'m1': ([up] * 4, False), 'i1': ([up] * 4, True), 'i2': ([up] * 4, True), 'i3': ([up, up, up, down], True), 'i4': ([up] * 4, True),
        'i5': ([up] * 4, True), 'i6': ([up] * 4, True), 'i7': ([up] * 4, True), 'i8': ([up3] * 4, True), 'i9': (None, True)}
state = {k: {} for k in ('_v10_out', '_v9_out', '_cp_out', '_v11_out', '_ice_out', '_gl_out')}
for m, (nn, cov) in spec.items():
    if nn is not None:
        for k, d in zip(('_v10_out', '_v9_out', '_cp_out', '_v11_out'), nn): state[k][m] = d
    if cov: state['_ice_out'][m] = down; state['_gl_out'][m] = down
state['_audit'] = {'status': 'applied'}
work = tempfile.mkdtemp()
ids = list(spec) + ['p%d' % i for i in range(3)]
pd.DataFrame({'molecule_id': ids, 'smiles': [';'.join(L)] * len(ids)}).to_csv(os.path.join(work, 'submission.csv'), index=False)
before = open(os.path.join(work, 'submission.csv')).read()
ns = {'__name__': 'c2_test'}
exec(compile(open(cell_path).read(), cell_path, 'exec'), ns)
formula, key = ns['_c2_chem']()
A, B, C, D = [50.0, 60.0, 70.0], [55.0, 65.0, 75.0], [52.0, 62.0, 72.0], [41.0, 51.0, 61.0]
one = [1.0, 1.0, 1.0]
lib = pd.DataFrame([dict(inchikey14=key(G2), inchikey_file=key(G2) + '-UHFFFAOYSA-N', polarity='pos', mz=A, intensity=one),
                    dict(inchikey14='ZZZZZZZZZZZZZZ', inchikey_file=key(G1) + '-UHFFFAOYSA-N', polarity='pos', mz=B, intensity=one),   # file key only
                    dict(inchikey14=key(G3), inchikey_file=key(G3) + '-UHFFFAOYSA-N', polarity='neg', mz=C, intensity=one),
                    dict(inchikey14=key(F[0]), inchikey_file=key(F[0]) + '-UHFFFAOYSA-N', polarity='pos', mz=D, intensity=one),
                    dict(inchikey14='AAAAAAAAAAAAAA', inchikey_file='AAAAAAAAAAAAAA-UHFFFAOYSA-N', polarity='pos', mz=A, intensity=one)])
lib.to_parquet(os.path.join(work, 'isdb_spectra.parquet'))
# the same library as npy arrays (the ISDB v5 LOTUS + Wikidata layout of the casmi26-isdbw kernel; keys = standard InChIKey-14 = file key)
wd = os.path.join(work, 'isdbw'); os.makedirs(wd, exist_ok=True)
_cnt = np.array([len(x) for x in lib.mz], dtype=np.int32); _off = np.zeros(len(lib) + 1, np.int64); _off[1:] = np.cumsum(_cnt)
for _n, _a in (('keys', np.array([k[:14] for k in lib.inchikey_file], dtype='S14')), ('pol', np.array([1 if x == 'pos' else 0 for x in lib.polarity], np.int8)),
               ('src', np.zeros(len(lib), np.int8)), ('off', _off), ('mz', np.concatenate([np.asarray(x, np.float32) for x in lib.mz])),
               ('it', np.concatenate([np.asarray(x, np.float32) for x in lib.intensity])), ('pmz', np.full(len(lib), 181.07, np.float32)), ('nfrag', _cnt)):
    np.save(os.path.join(wd, _n + '.npy'), _a)
PM = 181.07
def row(m, adduct, mz, it=None): return dict(molecule_id=m, adduct=adduct, precursor_mz=PM, ms2_mzs=np.array(mz), ms2_normalized_intensities=np.array(it or [1.0] * len(mz)))
rows = [row('m1', '[M+H]+', A), row('i1', '[M+H]+', A), row('i1', '[M+H]+', A + [180.5]), row('i1', '[M+Na]+', B), row('i2', '[M+H]+', A + B), row('i3', '[M+H]+', A),
        row('i4', '[M+H]+', [50.0] + [80.0 + i for i in range(10)]), row('i5', '[M+H]+', A), row('i6', '[M+H]+', D), row('i7', '[M+Na]+', A),
        row('i8', '[M-H]-', C), row('i8', '[M-H]-', C), row('i8', '[M+H]+', A), row('i9', '[M+H]+', A), row('p0', '[M+H]+', [100.0, 110.0])]
pd.DataFrame(rows).to_parquet(os.path.join(work, 'test.parquet'))
if boom:
    def _boom(*a, **k): raise ValueError('injected')
    ns['_c2_irule'] = _boom
g = dict(IS_RERUN=not commit, NB_T0=time.time() - 3600, _C2_E160_STATE=state, LIB_MAX={'i5': 0.90}, COMP=work,
         XI_ISDB_PATH=os.path.join(work, 'missing.parquet' if nolib else 'isdb_spectra.parquet'),
         XI_ISDBW_DIR=os.path.join(work, 'missing' if nolib else 'isdbw'), _weak_group=lambda w: ['m1', 'i1'])
if commit and (boom or nolib): g['XI_SOFT'] = True
audit = ns['_c2_run'](work=work, g=g)
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
if commit:
    assert open(os.path.join(work, 'submission.csv')).read() == before, 'commit must not change submission.csv'
    after = pd.read_csv(os.path.join(work, 'c2_real_dryrun.csv'), dtype=str, keep_default_na=False)
changed = {m for m, s in zip(after.molecule_id, after.smiles) if s != ';'.join(L)}
for m in changed:
    s = dict(zip(after.molecule_id, after.smiles))[m].split(';')
    c = G3 if m == 'i8' else G2
    assert s[0] == c and s[1] == G1 and s[2:] == [t for t in L[1:] if t != c], (m, s[:4])
print(os.path.basename(cell_path), 'commit' if commit else 'rerun', 'boom' if boom else '', 'nolib' if nolib else '', 'changed', sorted(changed),
      '|', {k: audit.get(k) for k in ('fired_i', 'fired_i_weak', 'i_stats')}, '| fired', [(e['mid'], e['branch'], e['metric'], e['second']) for e in audit.get('fired', []) if e['branch'].startswith('i')])
assert changed == expect, (sorted(changed), sorted(expect))
print('PASS')
