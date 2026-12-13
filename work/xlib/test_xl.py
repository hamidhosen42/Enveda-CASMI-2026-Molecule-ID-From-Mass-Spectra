"""CPU unit test of the XL extra-library overlay (_xl_run) on a synthetic library, test file and submission.
usage: python work/xlib/test_xl.py <cell.py> <expected changed mids, comma-separated> [--commit] [--boom] [--nolib]
  x1  query = library spectrum of X1 (novel, formula of the leader), 8/8 peaks         -> X1 inserted at rank 1
  x2  query matches X2 with 7 of 8 query peaks vs 9 library peaks (cos 0.825)          -> X2 inserted at rank 2
  x3  6 of 8 vs 12 library peaks (cos 0.61)                                            -> never
  x4  as x1, library match 0.95                                                         -> never (guarded)
  x5  query = spectrum of X5 (cos 1, formula in no top-5 candidate)                     -> never (tier-1 formula rule)
  x6  query = spectrum of G3, already at rank 3 of the list                              -> G3 moved to rank 1
  x7  query matches XP, whose precursor is 0.03 Da away                                 -> never (window)
  x8  query matches XM, precursor within 0.01 Da but structure mass 20 ppm off           -> never (mass check)
  x9  query matches X9 on 5 peaks only (cos 1)                                          -> never (kmin 6)
"""
import os, sys, tempfile, time
import numpy as np, pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors
cell_path, expect = sys.argv[1], set(filter(None, sys.argv[2].split(',')))
commit, boom, nolib = '--commit' in sys.argv, '--boom' in sys.argv, '--nolib' in sys.argv
G1, G2, G3, G4 = 'OCC1OC(O)C(O)C(O)C1O', 'OCC1(O)OCC(O)C(O)C1O', 'OC1C(O)C(O)C(O)C(O)C1O', 'OCC(O)C(O)C(O)C(O)C=O'
F = ['CCCCO', 'c1ccccc1O', 'CC(=O)OCC', 'NCCO']
L = [G1, G2, G3, G4] + F
X1, X2, X5, X9 = 'OCC1OC(O)(CO)C(O)C1O', 'CC(=O)OCC(O)CO', 'OC1CCC(O)C(O)C1O', 'OCC1OCC(O)C1O'
XP, XM = 'CC(=O)OCC(O)C(O)C', 'OCCOCCOCCO'
work = tempfile.mkdtemp(); ids = ['x1', 'x2', 'x3', 'x4', 'x5', 'x6', 'x7', 'x8', 'x9']
pd.DataFrame({'molecule_id': ids, 'smiles': [';'.join(L)] * len(ids)}).to_csv(os.path.join(work, 'submission.csv'), index=False)
before = open(os.path.join(work, 'submission.csv')).read()
ns = {'__name__': 'c2_test'}
exec(compile(open(cell_path).read(), cell_path, 'exec'), ns)
sk = lambda s: Chem.MolToInchiKey(Chem.MolFromSmiles(s))[:14]
mono = lambda s: Descriptors.ExactMolWt(Chem.MolFromSmiles(s))
H = 1.007276
pk = lambda base, n: [base + 3.0 * i for i in range(n)]
A, B, C, D, E = pk(40.1, 8), pk(41.2, 8), pk(42.3, 8), pk(43.4, 8), pk(44.5, 8)
LIBROWS = [  # key, smiles, polarity, precursor, mono, peaks
    (sk(X1), X1, 1, mono(X1) + H, mono(X1), A),
    (sk(X2), X2, 1, mono(X2) + H, mono(X2), B[:7] + [99.9, 100.9]),
    (sk(G3), G3, 1, mono(G3) + H, mono(G3), C),
    (sk(X5), X5, 1, mono(X5) + H, mono(X5), D),
    (sk(XP), XP, 1, mono(XP) + H + 0.03, mono(XP), E),
    (sk(XM), XM, 1, mono(XM) + H + 0.004, mono(XM) + 0.004, A),
    (sk(X9), X9, 1, mono(X9) + H, mono(X9), pk(45.6, 5)),
    ('ZZZZZZZZZZZZZZ', 'CCCCCCCCCCCCO', 1, 500.0, 499.0, pk(46.7, 12)),
]
x3lib = (sk('OCC(O)C(O)CO'), 'OCC(O)C(O)CO', 1, mono('OCC(O)C(O)CO') + H, mono('OCC(O)C(O)CO'), pk(47.8, 6) + pk(80.05, 6))
LIBROWS.append(x3lib)
LIBROWS.sort(key=lambda r: r[3])
d = os.path.join(work, 'xlib'); os.makedirs(d)
cnt = np.array([len(r[5]) for r in LIBROWS]); off = np.zeros(len(LIBROWS) + 1, np.int64); off[1:] = np.cumsum(cnt)
for n, a in (('keys', np.array([r[0] for r in LIBROWS], dtype='S14')), ('pol', np.array([r[2] for r in LIBROWS], np.int8)),
             ('pmz', np.array([r[3] for r in LIBROWS], np.float64)), ('mono', np.array([r[4] for r in LIBROWS], np.float64)), ('off', off),
             ('mz', np.concatenate([np.asarray(r[5], np.float32) for r in LIBROWS])), ('it', np.ones(int(cnt.sum()), np.float32))):
    np.save(os.path.join(d, n + '.npy'), a)
with open(os.path.join(d, 'key_smiles.tsv'), 'w') as h:
    for r in LIBROWS: h.write(r[0] + '\t' + r[1] + '\n')
def row(m, mz, pmz): return dict(molecule_id=m, adduct='[M+H]+', precursor_mz=pmz, ms2_mzs=np.array(mz, float), ms2_normalized_intensities=np.ones(len(mz)))
rows = [row('x1', A, mono(X1) + H), row('x2', B, mono(X2) + H), row('x3', pk(47.8, 6) + [70.0, 71.0], mono('OCC(O)C(O)CO') + H), row('x4', A, mono(X1) + H),
        row('x5', D, mono(X5) + H), row('x6', C, mono(G3) + H), row('x7', E, mono(XP) + H), row('x8', A, mono(XM) + H), row('x9', pk(45.6, 5) + [90.0, 91.0, 92.0], mono(X9) + H)]
pd.DataFrame(rows).to_parquet(os.path.join(work, 'test.parquet'))
if boom:
    def _boom(*a, **k): raise ValueError('injected')
    ns['_xl_select'] = _boom
g = dict(IS_RERUN=not commit, NB_T0=time.time() - 3600, LIB_MAX={'x4': 0.95}, COMP=work, XL_DIR=os.path.join(work, 'missing' if nolib else 'xlib'))
if commit and (boom or nolib): g['XI_SOFT'] = True
audit = ns['_xl_run'](work=work, g=g)
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
if commit:
    assert open(os.path.join(work, 'submission.csv')).read() == before, 'commit must not touch submission.csv'
    after = pd.read_csv(os.path.join(work, 'xl_dryrun.csv'), dtype=str, keep_default_na=False)
changed = {m for m, x in zip(after.molecule_id, after.smiles) if x.split(';') != L}
assert changed == expect, (changed, expect, audit.get('reason'), audit.get('stats'), audit.get('fired'))
want = {'x1': (0, X1), 'x2': (1, X2), 'x6': (0, G3)}
for m, x in zip(after.molecule_id, after.smiles):
    if m in changed:
        o = x.split(';'); i, s = want[m]
        assert o[i] == s and len(set(o)) == len(o), (m, o)
        if m == 'x6': assert sorted(o) == sorted(L), o
        else: assert len(o) == len(L) + 1 and [t for t in o if t != s] == L, o
if boom or nolib:
    assert audit['fallback_unchanged'] and not changed, audit
print('case', sys.argv[2:], 'changed', sorted(changed), 'stats', dict(audit.get('stats') or {}), 'PASS')
