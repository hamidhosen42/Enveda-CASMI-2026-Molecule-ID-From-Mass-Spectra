"""Kaggle CPU smoke for the XI C2 cell (in-silico rank-1 rule i):
  1. unit cases of work/isdb/test_xi.py (rerun, commit dry run, rule error, library missing) and the XR5 arm-a case of work/xc/test_xc.py
  2. parity on cohort C with the REAL in-silico library, train spectra and rdkit: the cell (cap none, arm a off) must fire on exactly
     the lists and challengers that work/isdb/eval_isdb2.py rule A fires on offline (work/isdb/xi_expected_fires.json).
usage: .venv/bin/python work/isdb/build_xi_smoke.py [cell name, default XIT1] [n cohort molecules, 0 = all] [expected-fires name, default: FPNet order + xi_expected_fires.json]
With an expected-fires name, the cohort lists are given in the fused order stored in work/isdb/xi_expected_NAME.json (needed for maxrank)."""
import ast, json, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CELL = sys.argv[1] if len(sys.argv) > 1 else 'XIT1'
NMOL = int(sys.argv[2]) if len(sys.argv) > 2 else 0
EXPN = sys.argv[3] if len(sys.argv) > 3 else None
files = {'test_xi.py': open('work/isdb/test_xi.py').read(), 'test_xc.py': open('work/xc/test_xc.py').read(), 'cell.py': open(f'work/isdb/cell40_{CELL}.py').read()}
if EXPN:
    _e = json.load(open(f'work/isdb/xi_expected_{EXPN}.json')); EXP, ORDER = _e['fires'], _e['order']
else:
    EXP, ORDER = json.load(open('work/isdb/xi_expected_fires.json')), None
import re as _re
_mr = _re.search(r'^C2_I_MAXRANK = (\S+)', files['cell.py'], _re.M)
MAXRANK = None if (_mr is None or _mr.group(1) == 'None') else int(_mr.group(1))
R8 = '' if (MAXRANK is not None and MAXRANK < 3) else ',i8'            # i8's challenger sits at rank 3
OUT = sys.argv[4] if len(sys.argv) > 4 else 'XIS_smoke'
code = f'''import glob, json, os, subprocess, sys, time
import numpy as np, pandas as pd
T0 = time.time()
def log(*a): print(f'[xis {{time.time() - T0:5.0f}}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
whl = find('rdkit-2026.3.3-*cp313*.whl'); log('wheel', whl[:1])
try:
    import rdkit
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
import rdkit; log('python', sys.version.split()[0], 'rdkit', rdkit.__version__)
os.makedirs('/kaggle/working/xi', exist_ok=True); os.chdir('/kaggle/working/xi')
FILES = json.loads({json.dumps(json.dumps(files))})
for n, s in FILES.items(): open(n, 'w').write(s)
CASES = [('test_xi.py', 'm1,i1{R8}'), ('test_xi.py', 'm1,i1,i5{R8}', '--commit'), ('test_xi.py', 'm1', '--boom'), ('test_xi.py', 'm1', '--nolib'),
         ('test_xi.py', 'm1', '--commit', '--nolib'), ('test_xc.py', 'm1')]
ok = 0
for c in CASES:
    r = subprocess.run([sys.executable, c[0], 'cell.py', c[1]] + list(c[2:]), capture_output=True, text=True)
    print(r.stdout.strip()[-400:], r.stderr.strip()[-800:] if r.returncode else '', flush=True)
    ok += (r.returncode == 0 and r.stdout.strip().endswith('PASS'))
log('unit cases passed', ok, 'of', len(CASES)); assert ok == len(CASES)

# ---------------- parity on cohort C
EXP = json.loads({json.dumps(json.dumps(EXP))}); NMOL = {NMOL}
ORDER = json.loads({json.dumps(json.dumps(ORDER))})
AB = json.load(open(find('abcv2_scores.json')[0]))['scores']
mols = sorted(AB); mols = mols[:NMOL] if NMOL else mols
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
work = '/kaggle/working/xi/par'; os.makedirs(work, exist_ok=True)
pd.DataFrame(rows).to_parquet(os.path.join(work, 'test.parquet'))
LISTS = {{m: (ORDER[m] if ORDER else AB[m]['smiles'][:25]) for m in mols}}
log('list order', 'fused (from the expected-fires file)' if ORDER else 'FPNet')
pd.DataFrame({{'molecule_id': mols, 'smiles': [';'.join(LISTS[m]) for m in mols]}}).to_csv(os.path.join(work, 'submission.csv'), index=False)
state = {{'_' + n + '_out': {{m: AB[m][n] for m in mols}} for n in ('v10', 'v9', 'cp', 'v11')}}
state.update(_ice_out={{}}, _gl_out={{}}, _audit={{'status': 'applied'}})
ns = {{'__name__': 'c2_test'}}
exec(compile(open('cell.py').read(), 'cell.py', 'exec'), ns)
ns['C2_CAP'] = 0                                          # arm a off: every list is left to rule i
t1 = time.time()
audit = ns['_c2_run'](work=work, g=dict(IS_RERUN=True, NB_T0=time.time() - 3600, _C2_E160_STATE=state, COMP=work))
log('rule i on the cohort:', round(time.time() - t1, 1), 's |', json.dumps({{k: audit.get(k) for k in ('fired_i', 'i_stats', 'reason')}}, default=str))
formula, key = ns['_c2_chem']()
got = {{e['mid']: [key(e['chal']), e['metric'], e['rank']] for e in audit.get('fired', []) if str(e.get('branch', '')).startswith('i')}}
exp = {{m: v for m, v in EXP.items() if m in set(mols)}}
miss = sorted(set(exp) - set(got)); extra = sorted(set(got) - set(exp)); diff = sorted(m for m in set(exp) & set(got) if exp[m][0] != got[m][0])
log('expected fires', len(exp), '| cell fires', len(got), '| missing', miss[:10], '| extra', extra[:10], '| other challenger', diff[:10],
    '| max |cos diff|', max([abs(exp[m][1] - got[m][1]) for m in set(exp) & set(got)] or [0.0]))
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
ch = sum(a != ';'.join(LISTS[m]) for m, a in zip(after.molecule_id, after.smiles))
log('rows changed in the file', ch)
json.dump(dict(got=got, exp=exp, audit={{k: v for k, v in audit.items() if k != 'fired'}}), open('/kaggle/working/xi_smoke.json', 'w'), default=str)
assert not miss and not extra and not diff and ch == len(got), 'parity failed'
log('XI SMOKE OK')
'''
ast.parse(code)
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
      "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
json.dump(nb, open(f'experiment/{OUT}.ipynb', 'w'))
W = 'XI_ISDBW_DIR' in files['cell.py']                              # the cell reads the ISDB v5 npy library (LOTUS + Wikidata)
json.dump({"datasetDataSources": ["metric/rdkit-2026-3-3-wheel"] + ([] if W else ["hemantkumarbk/isdb-np-insilico-msms-library"]),
           "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"],
           "kernelDataSources": ["hosen42/casmi26-abcv2"] + (["hosen42/casmi26-isdbw"] if W else [])},
          open('experiment/sources_XIWS.json' if W else 'experiment/sources_XIS.json', 'w'))
print('ok', OUT, 'library', 'isdbw' if W else 'lotus', 'maxrank', MAXRANK, 'unit expectation', 'm1,i1' + R8, os.path.getsize(f'experiment/{OUT}.ipynb'))
