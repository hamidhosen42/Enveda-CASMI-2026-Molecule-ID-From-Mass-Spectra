"""CPU unit test of the XIW3I insertion arm (_ins_run) on a synthetic list file, test file, npy library and SMILES table.
usage: python work/isdbw/test_ins.py <cell.py> <expected changed mids, comma-separated> [--commit] [--boom] [--nolib] [--nosmi]
  n1  query = library spectrum of X1 (not in list), list members score 0          -> insert X1 at rank 3
  n2  query matches X1 and list member G2 equally                                  -> never (list close)
  n3  best cosine 0.17                                                             -> never
  n4  as n1, library match 0.90                                                    -> guarded in the rerun (fires in the commit dry run)
  n5  query = spectrum of X2, whose precursor is 0.03 Da away                      -> never (outside the window)
  n6  negative mode, query = spectrum of X3                                        -> insert X3 at rank 3
  n7  query = spectrum of XB, whose table SMILES has another key                   -> never (no SMILES)
  n8  query = 2-peak spectrum of X5 (cos 1, 2 matched peaks)                       -> never (kmin 3)
  n9  as n1 but X1 is already in the list                                          -> never
  n10 as n1 with a 25-entry list                                                   -> insert X1 at rank 3, last entry dropped
"""
import os, sys, tempfile, time
import numpy as np, pandas as pd
cell_path, expect = sys.argv[1], set(filter(None, sys.argv[2].split(',')))
commit, boom, nolib, nosmi = '--commit' in sys.argv, '--boom' in sys.argv, '--nolib' in sys.argv, '--nosmi' in sys.argv
G1, G2, G3, G4 = 'OCC1OC(O)C(O)C(O)C1O', 'OCC1(O)OCC(O)C(O)C1O', 'OC1C(O)C(O)C(O)C(O)C1O', 'OCC(O)C(O)C(O)C(O)C=O'
F = ['CCCCO', 'c1ccccc1O', 'CC(=O)OCC', 'NCCO']
L = [G1, G2, G3, G4] + F
X1, X2, X3, XB, X5 = 'OC1CCC(O)C(O)C1O', 'OCC1OC(O)C(O)C1O', 'OC(=O)C(O)C(O)C(O)C(O)CO', 'CC(O)C(O)C(O)C(O)C(O)O', 'NC1CCC(O)C(O)C1O'
L25 = L + ['C' * k + 'N' for k in range(1, 18)]
LISTS = {'n1': L, 'n2': L, 'n3': L, 'n4': L, 'n5': L, 'n6': L, 'n7': L, 'n8': L, 'n9': L + [X1], 'n10': L25, 'p0': L}
assert len(L25) == 25
work = tempfile.mkdtemp()
ids = list(LISTS)
pd.DataFrame({'molecule_id': ids, 'smiles': [';'.join(LISTS[m]) for m in ids]}).to_csv(os.path.join(work, 'submission.csv'), index=False)
before = open(os.path.join(work, 'submission.csv')).read()
ns = {'__name__': 'c2_test'}
exec(compile(open(cell_path).read(), cell_path, 'exec'), ns)
formula, key = ns['_c2_chem'](); sk = ns['_c2_i_stdkey']
A, B, C, D, E, F2, GB = [50.0, 60.0, 70.0], [55.0, 65.0, 75.0], [52.0, 62.0, 72.0], [41.0, 51.0, 61.0], [53.0, 63.0, 73.0], [57.0, 67.0], [58.0, 68.0, 78.0]
PM, PMN = 181.07, 179.06
LIB = [(sk(X1), 1, PM, A), (sk(G2), 1, PM, B), (sk(X2), 1, PM + 0.03, C), (sk(X3), 0, PMN, D), (sk(G3), 1, 300.0, E), (sk(XB), 1, PM, GB), (sk(X5), 1, PM, F2)]
assert all(k for k, *_ in LIB) and len({k for k, *_ in LIB}) == len(LIB)
wd = os.path.join(work, 'isdbw'); os.makedirs(wd, exist_ok=True)
cnt = np.array([len(x[3]) for x in LIB], dtype=np.int32); off = np.zeros(len(LIB) + 1, np.int64); off[1:] = np.cumsum(cnt)
for n, a in (('keys', np.array([x[0] for x in LIB], dtype='S14')), ('pol', np.array([x[1] for x in LIB], np.int8)), ('src', np.zeros(len(LIB), np.int8)),
             ('off', off), ('mz', np.concatenate([np.asarray(x[3], np.float32) for x in LIB])), ('it', np.ones(int(cnt.sum()), np.float32)),
             ('pmz', np.array([x[2] for x in LIB], np.float32)), ('nfrag', cnt)):
    np.save(os.path.join(wd, n + '.npy'), a)
tsv = os.path.join(work, 'key_smiles.tsv')
with open(tsv, 'w') as h:
    for s in (X1, G2, X2, X3, G3, X5):
        h.write(sk(s) + '\t' + s + '\n')
    h.write(sk(XB) + '\t' + 'CCCCCCCCO' + '\n')                       # wrong SMILES for XB's key
def row(m, adduct, mz, pmz=PM): return dict(molecule_id=m, adduct=adduct, precursor_mz=pmz, ms2_mzs=np.array(mz), ms2_normalized_intensities=np.ones(len(mz)))
rows = [row('n1', '[M+H]+', A), row('n2', '[M+H]+', A + B), row('n3', '[M+H]+', [50.0] + [80.0 + i for i in range(10)]), row('n4', '[M+H]+', A),
        row('n5', '[M+H]+', C), row('n6', '[M-H]-', D, PMN), row('n7', '[M+H]+', GB), row('n8', '[M+H]+', F2), row('n9', '[M+H]+', A), row('n10', '[M+H]+', A),
        row('p0', '[M+Na]+', A)]
pd.DataFrame(rows).to_parquet(os.path.join(work, 'test.parquet'))
if boom:
    def _boom(*a, **k): raise ValueError('injected')
    ns['_ins_select'] = _boom
g = dict(IS_RERUN=not commit, NB_T0=time.time() - 3600, LIB_MAX={'n4': 0.90}, COMP=work, XI_ISDBW_DIR=os.path.join(work, 'missing' if nolib else 'isdbw'),
         INS_SMI_PATH=os.path.join(work, 'missing.tsv' if nosmi else 'key_smiles.tsv'))
if commit and (boom or nolib or nosmi): g['XI_SOFT'] = True
audit = ns['_ins_run'](work=work, g=g)
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
if commit:
    assert open(os.path.join(work, 'submission.csv')).read() == before, 'commit must not change submission.csv'
    after = pd.read_csv(os.path.join(work, 'ins_dryrun.csv'), dtype=str, keep_default_na=False)
elif not expect:
    assert open(os.path.join(work, 'submission.csv')).read() == before, 'no fire: submission.csv must stay byte-identical'
got = dict(zip(after.molecule_id, after.smiles))
changed = {m for m in ids if got[m] != ';'.join(LISTS[m])}
for m in changed:
    s = got[m].split(';'); x = X3 if m == 'n6' else X1; L0 = LISTS[m]
    assert s[2] == x and s[:2] == L0[:2] and s[3:] == L0[2:len(s) - 1] and len(s) == min(len(L0) + 1, 25), (m, s[:4], len(s))
print(os.path.basename(cell_path), 'commit' if commit else 'rerun', 'boom' if boom else '', 'nolib' if nolib else '', 'nosmi' if nosmi else '',
      'changed', sorted(changed), '| reason', audit.get('reason') if not audit.get('reason') or len(str(audit.get('reason'))) < 120 else str(audit['reason'])[-120:],
      '| stats', audit.get('stats'), '| fired', [(e['mid'], e['cos'], e['n_match'], e['inbest']) for e in audit.get('fired', [])])
assert changed == expect, (sorted(changed), sorted(expect))
print('PASS')
