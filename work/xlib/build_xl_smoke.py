"""Kaggle CPU smoke of an XL cell: XL unit cases (synthetic library) + XIW3 cases, then the overlay on cohort C (timsTOF query rows,
lists in XIW3 order) with the REAL library; reports fires and compares them with the library kernel's own search (xlib_cohort.json).
usage: .venv/bin/python work/xlib/build_xl_smoke.py NAME -> experiment/NAMES_smoke.ipynb, experiment/sources_NAMES.json"""
import json, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
NAME = sys.argv[1]
files = {'cell.py': open(f'work/xlib/cell40_{NAME}.py').read(), 'test_xl.py': open('work/xlib/test_xl.py').read(), 'test_xi.py': open('work/isdb/test_xi.py').read()}
ORDER = json.load(open('work/isdbw/ins_expected.json'))['order']
code = f'''import glob, json, os, subprocess, sys, time
import numpy as np, pandas as pd
T0 = time.time()
def log(*a): print(f'[xls {{time.time() - T0:5.0f}}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
try:
    import rdkit
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', find('rdkit-2026.3.3-*cp313*.whl')[0]], check=True)
import rdkit; log('python', sys.version.split()[0], 'rdkit', rdkit.__version__)
os.makedirs('/kaggle/working/xls', exist_ok=True); os.chdir('/kaggle/working/xls')
FILES = json.loads({json.dumps(json.dumps(files))})
for n, s in FILES.items(): open(n, 'w').write(s)
CASES = [('test_xl.py', 'x1,x2,x6'), ('test_xl.py', 'x1,x2,x6', '--commit'), ('test_xl.py', '', '--boom'), ('test_xl.py', '', '--nolib'), ('test_xl.py', '', '--commit', '--boom'),
         ('test_xi.py', 'm1,i1,i8'), ('test_xi.py', 'm1', '--boom')]
ok = 0
for c in CASES:
    r = subprocess.run([sys.executable, c[0], 'cell.py', c[1]] + list(c[2:]), capture_output=True, text=True)
    print(r.stdout.strip()[-200:], r.stderr.strip()[-800:] if r.returncode else '', flush=True)
    ok += (r.returncode == 0 and r.stdout.strip().endswith('PASS'))
log('unit cases passed', ok, 'of', len(CASES)); assert ok == len(CASES)
ORDER = json.loads({json.dumps(json.dumps(ORDER))})
AB = json.load(open(find('abcv2_scores.json')[0]))['scores']
XC = json.load(open(find('xlib_cohort.json')[0]))
mols = sorted(ORDER)
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
coh = pd.read_parquet(TR[0], columns=['inchikey14', 'ingest_lib', 'instrument_type', 'adduct', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities'], filters=[('inchikey14', 'in', mols)])
coh = coh[(coh.ingest_lib != 'enveda-180') & (coh.instrument_type == 'timsTOF')].rename(columns={{'inchikey14': 'molecule_id'}})
log('cohort timsTOF rows', len(coh), 'molecules', coh.molecule_id.nunique())
work = '/kaggle/working/xls/par'; os.makedirs(work, exist_ok=True)
coh[['molecule_id', 'adduct', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities']].to_parquet(os.path.join(work, 'test.parquet'))
LISTS = {{}}
for m in mols:
    k2s = dict(zip(AB[m]['keys'], AB[m]['smiles'])); LISTS[m] = [k2s[k] for k in ORDER[m]]
pd.DataFrame({{'molecule_id': mols, 'smiles': [';'.join(LISTS[m]) for m in mols]}}).to_csv(os.path.join(work, 'submission.csv'), index=False)
ns = {{'__name__': 'c2_test'}}
exec(compile(open('cell.py').read(), 'cell.py', 'exec'), ns)
t1 = time.time()
audit = ns['_xl_run'](work=work, g=dict(IS_RERUN=True, NB_T0=time.time() - 3600, COMP=work))
log('XL on the cohort:', round(time.time() - t1, 1), 's |', json.dumps({{k: audit.get(k) for k in ('eligible', 'written', 'stats', 'reason')}}, default=str))
for e in audit.get('fired', []):
    m = e['mid']; nov = [x for x in XC.get(m, {{}}).get('top', []) if not x[4]]
    log('  fired', m, 'tier', e['tier'], 'cos', e['cos'], 'n', e['n_match'], 'key', e['key'], 'in_list', e['in_list'], '| kernel best novel', nov[:1], '| truth', m)
exp = {{m for m, v in XC.items() if any((not x[4]) and x[1] >= 0.75 and x[2] >= 6 for x in v.get('top', []))}}
got = {{e['mid'] for e in audit.get('fired', [])}} | {{m for m in exp if m in set()}}
log('kernel search: molecules with a novel hit >= 0.75 and >= 6 peaks', sorted(exp), '| cell fired', sorted(got))
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
ch = sum(a.split(';') != LISTS[m] for m, a in zip(after.molecule_id, after.smiles))
log('rows changed', ch, 'written', audit.get('written'), '| every cohort fire is a FALSE fire (cohort truths are not in the library)')
assert ch == (audit.get('written') or 0)
log('XL SMOKE DONE')
'''
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': code}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}, 'nbformat': 4, 'nbformat_minor': 4}
json.dump(nb, open(f'experiment/{NAME}S_smoke.ipynb', 'w'))
json.dump({"datasetDataSources": ["metric/rdkit-2026-3-3-wheel"], "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"],
           "kernelDataSources": ["hosen42/casmi26-abcv2", "hosen42/casmi26-xlib", "hosen42/casmi26-isdbw"]}, open(f'experiment/sources_{NAME}S.json', 'w'))
compile(code, 's', 'exec'); print('wrote', f'experiment/{NAME}S_smoke.ipynb', len(code))
