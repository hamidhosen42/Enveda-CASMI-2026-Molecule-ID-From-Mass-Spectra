"""Kaggle CPU smoke for XIW3I (XIW3 + in-silico candidate insertion), no submission:
  1. unit cases: work/isdbw/test_ins.py (8 cases: rerun, commit dry run, injected error, library / SMILES table missing) and
     work/isdb/test_xi.py (4 cases: the XIW3 part of the same cell is unchanged)
  2. parity on cohort C with the REAL ISDB v5 library, the REAL SMILES table, train spectra and rdkit: _ins_run on the XIW3-ordered
     lists must select exactly the molecules and library keys of work/isdbw/ins_expected.json (11 'unknown' molecules may differ),
     resolve SMILES whose standard key equals the selected key, and write X at rank 3 with every other entry in order.
usage: .venv/bin/python work/isdbw/build_ins_smoke.py [cell name, default XIW3I] -> experiment/XIW3IS_smoke.ipynb, experiment/sources_XIW3IS.json"""
import ast, json, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CELL = sys.argv[1] if len(sys.argv) > 1 else 'XIW3I'
files = {'test_ins.py': open('work/isdbw/test_ins.py').read(), 'test_xi.py': open('work/isdb/test_xi.py').read(),
         'cell.py': open(f'work/isdbw/cell40_{CELL}.py').read()}
E = json.load(open('work/isdbw/ins_expected.json'))
code = f'''import glob, json, os, subprocess, sys, time
import numpy as np, pandas as pd
T0 = time.time()
def log(*a): print(f'[inss {{time.time() - T0:5.0f}}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
whl = find('rdkit-2026.3.3-*cp313*.whl'); log('wheel', whl[:1])
try:
    import rdkit
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
import rdkit; log('python', sys.version.split()[0], 'rdkit', rdkit.__version__)
os.makedirs('/kaggle/working/ins', exist_ok=True); os.chdir('/kaggle/working/ins')
FILES = json.loads({json.dumps(json.dumps(files))})
for n, s in FILES.items(): open(n, 'w').write(s)
CASES = [('test_ins.py', 'n1,n6,n10'), ('test_ins.py', 'n1,n4,n6,n10', '--commit'), ('test_ins.py', '', '--boom'), ('test_ins.py', '', '--nolib'),
         ('test_ins.py', '', '--nosmi'), ('test_ins.py', '', '--commit', '--boom'), ('test_ins.py', '', '--commit', '--nolib'), ('test_ins.py', '', '--commit', '--nosmi'),
         ('test_xi.py', 'm1,i1,i8'), ('test_xi.py', 'm1,i1,i5,i8', '--commit'), ('test_xi.py', 'm1', '--boom'), ('test_xi.py', 'm1', '--nolib')]
ok = 0
for c in CASES:
    r = subprocess.run([sys.executable, c[0], 'cell.py', c[1]] + list(c[2:]), capture_output=True, text=True)
    print(r.stdout.strip()[-300:], r.stderr.strip()[-800:] if r.returncode else '', flush=True)
    ok += (r.returncode == 0 and r.stdout.strip().endswith('PASS'))
log('unit cases passed', ok, 'of', len(CASES)); assert ok == len(CASES)

# ---------------- parity on cohort C
E = json.loads({json.dumps(json.dumps(E))})
AB = json.load(open(find('abcv2_scores.json')[0]))['scores']
mols = sorted(AB)
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
cols = ['inchikey14', 'ingest_lib', 'instrument_type', 'adduct', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities']
coh = pd.read_parquet(TR[0], columns=cols, filters=[('inchikey14', 'in', mols)])
coh = coh[coh.ingest_lib != 'enveda-180']
log('cohort rows', len(coh), 'molecules', coh.inchikey14.nunique())
rows = []
for m, d in coh.groupby('inchikey14'):
    best = None
    for a in ('[M+H]+', '[M-H]-'):                       # the offline choice: timsTOF rows first, then the adduct with more spectra (ties: [M+H]+)
        da = d[d.adduct == a]
        if not len(da): continue
        dt = da[da.instrument_type == 'timsTOF']; use = dt if len(dt) else da
        k = (int(len(dt) > 0), min(len(use), 8))
        if best is None or k > best[0]: best = (k, a, use)
    if best is None: continue
    _, a, use = best; pmz = float(np.median(use.precursor_mz))
    for mz, it in list(zip(use.ms2_mzs.values, use.ms2_normalized_intensities.values))[:8]:
        rows.append(dict(molecule_id=m, adduct=a, precursor_mz=pmz, ms2_mzs=mz, ms2_normalized_intensities=it))
work = '/kaggle/working/ins/par'; os.makedirs(work, exist_ok=True)
pd.DataFrame(rows).to_parquet(os.path.join(work, 'test.parquet'))
LISTS = {{}}
for m in mols:
    k2s = dict(zip(AB[m]['keys'][:25], AB[m]['smiles'][:25])); LISTS[m] = [k2s[k] for k in E['order'][m]]
pd.DataFrame({{'molecule_id': mols, 'smiles': [';'.join(LISTS[m]) for m in mols]}}).to_csv(os.path.join(work, 'submission.csv'), index=False)
ns = {{'__name__': 'c2_test'}}
exec(compile(open('cell.py').read(), 'cell.py', 'exec'), ns)
t1 = time.time()
audit = ns['_ins_run'](work=work, g=dict(IS_RERUN=True, NB_T0=time.time() - 3600, COMP=work))
log('insertion on the cohort:', round(time.time() - t1, 1), 's |', json.dumps({{k: audit.get(k) for k in ('eligible', 'written', 'stats', 'reason')}}, default=str))
got = {{e[0]: e[1:] for e in audit.get('eligible_list', [])}}
exp = E['fires']; unk = set(E['unknown'])
miss = sorted(set(exp) - set(got)); extra = sorted(set(got) - set(exp) - unk); diff = sorted(m for m in set(exp) & set(got) if exp[m][0] != got[m][0])
log('expected', len(exp), '| cell', len(got), '| missing', miss, '| extra', extra, '| other key', diff, '| unknown that fired', sorted(set(got) & unk),
    '| max |cos diff|', max([abs(exp[m][1] - got[m][1]) for m in set(exp) & set(got)] or [0.0]),
    '| max |inbest diff|', max([abs(exp[m][3] - got[m][3]) for m in set(exp) & set(got)] or [0.0]))
fired = {{e['mid']: e for e in audit.get('fired', [])}}
from rdkit import Chem
for m, e in fired.items():
    assert Chem.MolToInchiKey(Chem.MolFromSmiles(e['smiles']))[:14] == e['key'], (m, e)
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
ch = 0
for m, a in zip(after.molecule_id, after.smiles):
    L0 = LISTS[m]; s = a.split(';')
    if s == L0: continue
    ch += 1; x = fired[m]['smiles']
    assert s[2] == x and s[:2] == L0[:2] and s[3:] == L0[2:len(s) - 1] and len(s) == min(len(L0) + 1, 25), m
log('written', len(fired), '| rows changed', ch, '| eligible without a usable SMILES', len(got) - len(fired))
json.dump(dict(got=got, exp=exp, audit={{k: v for k, v in audit.items()}}), open('/kaggle/working/ins_smoke.json', 'w'), default=str)
assert not miss and not extra and not diff and ch == len(fired), 'parity failed'
log('INS SMOKE OK')
'''
ast.parse(code)
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
      "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
json.dump(nb, open('experiment/XIW3IS_smoke.ipynb', 'w'))
json.dump({"datasetDataSources": ["metric/rdkit-2026-3-3-wheel"], "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"],
           "kernelDataSources": ["hosen42/casmi26-abcv2", "hosen42/casmi26-isdbw", "hosen42/casmi26-isdbw-smi"]}, open('experiment/sources_XIW3IS.json', 'w'))
print('ok XIW3IS_smoke', os.path.getsize('experiment/XIW3IS_smoke.ipynb'))
