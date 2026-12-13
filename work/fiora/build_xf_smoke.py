"""Kaggle CPU smoke of the XF cell: unit cases (FIORA rule with a table scorer + XIW3's own cases), then cohort parity with the REAL
FIORA model: the cell must fire on exactly the lists of work/fiora/fio_expected.json (same challenger, same margin).
usage: .venv/bin/python work/fiora/build_xf_smoke.py [NAME=XF3] -> experiment/NAMES_smoke.ipynb, experiment/sources_NAMES.json"""
import json, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
NAME = sys.argv[1] if len(sys.argv) > 1 else 'XF3'
files = {'cell.py': open(f'work/fiora/cell40_{NAME}.py').read(), 'test_fio.py': open('work/fiora/test_fio.py').read(), 'test_xi.py': open('work/isdb/test_xi.py').read()}
E = json.load(open('work/fiora/fio_expected.json' if NAME == 'XF3' else f'work/fiora/fio_expected_{NAME}.json'))
ORDER = json.load(open('work/isdbw/ins_expected.json'))['order']
code = f'''import glob, json, os, subprocess, sys, time
import numpy as np, pandas as pd
T0 = time.time()
def log(*a): print(f'[xfs {{time.time() - T0:5.0f}}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
whl = find('rdkit-2026.3.3-*cp313*.whl')
try:
    import rdkit
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
import rdkit, torch; log('python', sys.version.split()[0], 'rdkit', rdkit.__version__, 'torch', torch.__version__, 'cuda', torch.cuda.is_available())
os.makedirs('/kaggle/working/xfs', exist_ok=True); os.chdir('/kaggle/working/xfs')
FILES = json.loads({json.dumps(json.dumps(files))})
for n, s in FILES.items(): open(n, 'w').write(s)
CASES = __FIOCASES__ + [
         ('test_xi.py', 'm1,i1,i8'), ('test_xi.py', 'm1,i1,i5,i8', '--commit'), ('test_xi.py', 'm1', '--boom'), ('test_xi.py', 'm1', '--nolib')]
ok = 0
for c in CASES:
    r = subprocess.run([sys.executable, c[0], 'cell.py', c[1]] + list(c[2:]), capture_output=True, text=True)
    print(r.stdout.strip()[-200:], r.stderr.strip()[-800:] if r.returncode else '', flush=True)
    ok += (r.returncode == 0 and r.stdout.strip().endswith('PASS'))
log('unit cases passed', ok, 'of', len(CASES)); assert ok == len(CASES)

# ---------------- parity on cohort C with the real model
E = json.loads({json.dumps(json.dumps(E))}); ORDER = json.loads({json.dumps(json.dumps(ORDER))})
AB = json.load(open(find('abcv2_scores.json')[0]))['scores']
mols = sorted(ORDER)
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
cols = ['inchikey14', 'ingest_lib', 'instrument_type', 'adduct', 'precursor_mz', 'collision_energy_ev', 'ms2_mzs', 'ms2_normalized_intensities']
coh = pd.read_parquet(TR[0], columns=cols, filters=[('inchikey14', 'in', mols)])
coh = coh[coh.ingest_lib != 'enveda-180'].rename(columns={{'inchikey14': 'molecule_id'}}).drop(columns=['ingest_lib'])
log('cohort rows', len(coh), 'molecules', coh.molecule_id.nunique())
work = '/kaggle/working/xfs/par'; os.makedirs(work, exist_ok=True)
coh.to_parquet(os.path.join(work, 'test.parquet'))                      # every row: the cell itself must make the offline choice of spectra
LISTS, S = {{}}, {{n: {{}} for n in ('_v10_out', '_v9_out', '_cp_out', '_v11_out')}}
for m in mols:
    k2s = dict(zip(AB[m]['keys'], AB[m]['smiles'])); LISTS[m] = [k2s[k] for k in ORDER[m]]
    for n, a in (('_v10_out', 'v10'), ('_v9_out', 'v9'), ('_cp_out', 'cp'), ('_v11_out', 'v11')): S[n][m] = AB[m][a]
pd.DataFrame({{'molecule_id': mols, 'smiles': [';'.join(LISTS[m]) for m in mols]}}).to_csv(os.path.join(work, 'submission.csv'), index=False)
ns = {{'__name__': 'c2_test'}}
exec(compile(open('cell.py').read(), 'cell.py', 'exec'), ns)
t1 = time.time()
audit = ns['_fio_run'](work=work, g=dict(IS_RERUN=True, NB_T0=time.time() - 3600, COMP=work, _C2_E160_STATE=S))
log('FIORA rule on the cohort:', round(time.time() - t1, 1), 's |', json.dumps({{k: audit.get(k) for k in ('eligible', 'written', 'stats', 'reason')}}, default=str))
key = ns['_c2_chem']()[1]
got = {{e['mid']: e for e in audit.get('fired', [])}}; exp = {{e['mid']: e for e in E['fires']}}
k2s_all = {{m: dict(zip(AB[m]['keys'], AB[m]['smiles'])) for m in exp}}
miss, extra = sorted(set(exp) - set(got)), sorted(set(got) - set(exp))
other = [m for m in set(exp) & set(got) if got[m]['chal'] != k2s_all[m][exp[m]['chal']] or got[m]['lead'] != k2s_all[m][exp[m]['lead']]]
dmax = max([abs(got[m]['margin'] - exp[m]['margin']) for m in set(exp) & set(got)] or [0.0])
log('parity: expected', len(exp), 'cell', len(got), '| missing', miss, '| extra', extra, '| other challenger', other, '| max margin diff', round(dmax, 6))
after = pd.read_csv(os.path.join(work, 'submission.csv'), dtype=str, keep_default_na=False)
ch = 0
for m, a in zip(after.molecule_id, after.smiles):
    o = a.split(';')
    if o != LISTS[m]:
        ch += 1; assert m in got and o[0] == got[m]['chal'] and o[1] == got[m]['lead'] and sorted(o) == sorted(LISTS[m]), m
log('rows changed', ch, 'written', audit.get('written'))
assert not miss and not extra and not other and dmax < 1e-4 and ch == len(got) == audit.get('written'), 'PARITY FAILED'
est = (audit['stats'].get('score_s') or 0) + (audit['stats'].get('setup_s') or 0)
log('XF SMOKE OK | setup+score', est, 's for', audit['stats'].get('prefiltered'), 'prefiltered lists of', len(mols))
'''
FC = ([('test_fio.py', 'f1,f2', '--xfg'), ('test_fio.py', 'f1,f2,f5', '--commit', '--xfg'), ('test_fio.py', '', '--boom', '--xfg'), ('test_fio.py', '', '--commit', '--boom', '--xfg')]
      if NAME == 'XFG' else [('test_fio.py', 'f1,f3,f8', '--xf2w'), ('test_fio.py', 'f1,f3,f5,f8', '--commit', '--xf2w'), ('test_fio.py', '', '--boom', '--xf2w'), ('test_fio.py', '', '--commit', '--boom', '--xf2w')]
      if NAME == 'XF2W' else [('test_fio.py', 'f1,f8'), ('test_fio.py', 'f1,f5,f8', '--commit'), ('test_fio.py', '', '--boom'), ('test_fio.py', '', '--commit', '--boom')])
code = code.replace('__FIOCASES__', repr(FC))
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': code}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}, 'nbformat': 4, 'nbformat_minor': 4}
json.dump(nb, open(f'experiment/{NAME}S_smoke.ipynb', 'w'))
json.dump({"datasetDataSources": ["metric/rdkit-2026-3-3-wheel", "ahmedberatozer/casmi26-fiora-os-v1"], "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"],
           "kernelDataSources": ["hosen42/casmi26-abcv2"]}, open(f'experiment/sources_{NAME}S.json', 'w'))
compile(code, 'smoke', 'exec'); print('wrote', f'experiment/{NAME}S_smoke.ipynb', len(code), 'chars')
