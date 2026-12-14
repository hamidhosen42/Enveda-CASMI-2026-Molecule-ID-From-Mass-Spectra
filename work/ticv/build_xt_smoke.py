"""Kaggle GPU smoke of an XT cell: unit cases, then FIORA rule + tims-ICE rule on cohort C (XIW3 order, the TICV query rows) with the real
models; the ICE rule must fire on the lists of work/ticv/t2_expected.json that the FIORA rule did not take (same challenger).
usage: .venv/bin/python work/ticv/build_xt_smoke.py NAME"""
import json, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
NAME = sys.argv[1]
files = {'cell.py': open(f'work/ticv/cell40_{NAME}.py').read(), 'test_ti.py': open('work/ticv/test_ti.py').read(), 'test_fio.py': open('work/fiora/test_fio.py').read(),
         'test_xi.py': open('work/isdb/test_xi.py').read()}
E = json.load(open(sys.argv[2] if len(sys.argv) > 2 else 'work/ticv/t2_expected.json')); EF = json.load(open(sys.argv[3] if len(sys.argv) > 3 else 'work/fiora/fio_expected.json'))
ORDER = json.load(open('work/isdbw/ins_expected.json'))['order']
code = r'''import glob, json, os, subprocess, sys, time
import numpy as np, pandas as pd
T0 = time.time()
def log(*a): print(f'[xts {time.time() - T0:5.0f}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
try:
    import rdkit
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', find('rdkit-2026.3.3-*cp313*.whl')[0]], check=True)
import rdkit, torch; log('python', sys.version.split()[0], 'rdkit', rdkit.__version__, 'cuda', torch.cuda.is_available())
os.makedirs('/kaggle/working/xts', exist_ok=True); os.chdir('/kaggle/working/xts')
FILES = json.loads(__FILES__)
for n, s in FILES.items(): open(n, 'w').write(s)
CASES = [('test_ti.py', 't1,t6'), ('test_ti.py', 't1,t5,t6', '--commit'), ('test_ti.py', '', '--boom'), ('test_ti.py', '', '--commit', '--boom'), ('test_ti.py', '', '--lowmem'),
         __FIOCASES__ ('test_xi.py', 'm1,i1,i8'), ('test_xi.py', 'm1', '--boom')]
ok = 0
for c in CASES:
    r = subprocess.run([sys.executable, c[0], 'cell.py', c[1]] + list(c[2:]), capture_output=True, text=True)
    print(r.stdout.strip()[-160:], r.stderr.strip()[-600:] if r.returncode else '', flush=True)
    ok += (r.returncode == 0 and r.stdout.strip().endswith('PASS'))
log('unit cases passed', ok, 'of', len(CASES)); assert ok == len(CASES)
E = json.loads(__E__); EF = json.loads(__EF__); ORDER = json.loads(__ORDER__)
AB = json.load(open(find('abcv2_scores.json')[0]))['scores']
mols = sorted(ORDER)
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
names = __import__('pyarrow.parquet', fromlist=['x']).ParquetFile(TR[0]).schema_arrow.names
want = ['inchikey14', 'ingest_lib', 'spectrum_id', 'adduct', 'instrument_type', 'precursor_mz', 'collision_energy_orig', 'collision_energy_ev', 'ms2_mzs', 'ms2_normalized_intensities']
coh = pd.read_parquet(TR[0], columns=[c for c in want if c in names], filters=[('inchikey14', 'in', mols)])
coh = coh[coh.ingest_lib != 'enveda-180']
SH = ["[M+H]+", "[M-H]-", "[M+CH2O2-H]-", "[M+Na]+", "[M+NH4]+", "[M+K]+", "[M+Cl]-", "[M]+", "[M-H2O+H]+"]
parts = []
for (m, a), d in coh[coh.adduct.isin(SH)].groupby(['inchikey14', 'adduct']):
    dt = d[d.instrument_type == 'timsTOF']; parts.append((dt if len(dt) else d).head(8))
te = pd.concat(parts).rename(columns={'inchikey14': 'molecule_id'}).drop(columns=['ingest_lib']).reset_index(drop=True)
if 'spectrum_id' not in te: te['spectrum_id'] = [f's{i}' for i in range(len(te))]
if 'collision_energy_orig' not in te: te['collision_energy_orig'] = ''
te['spectrum_id'] = te['spectrum_id'].astype(str); te['collision_energy_orig'] = te['collision_energy_orig'].astype(str)
work = '/kaggle/working/xts/par'; os.makedirs(work, exist_ok=True); te.to_parquet(os.path.join(work, 'test.parquet'))
log('cohort query rows', len(te), 'molecules', te.molecule_id.nunique())
LISTS, S = {}, {n: {} for n in ('_v10_out', '_v9_out', '_cp_out', '_v11_out')}
for m in mols:
    k2s = dict(zip(AB[m]['keys'], AB[m]['smiles'])); LISTS[m] = [k2s[k] for k in ORDER[m]]
    for n, a in (('_v10_out', 'v10'), ('_v9_out', 'v9'), ('_cp_out', 'cp'), ('_v11_out', 'v11')): S[n][m] = AB[m][a]
pd.DataFrame({'molecule_id': mols, 'smiles': [';'.join(LISTS[m]) for m in mols]}).to_csv(os.path.join(work, 'submission.csv'), index=False)
ns = {'__name__': 'c2_test'}
exec(compile(open('cell.py').read(), 'cell.py', 'exec'), ns)
g = dict(IS_RERUN=True, NB_T0=time.time() - 3600, COMP=work, _C2_E160_STATE=S)
t1 = time.time(); fa = ns['_fio_run'](work=work, g=g); log('FIORA rule:', round(time.time() - t1, 1), 's, written', fa.get('written'))
key = ns['_c2_chem']()[1]
k2s_all = {m: dict(zip(AB[m]['keys'], AB[m]['smiles'])) for m in mols}
fexp = {e['mid'] for e in EF['fires']}; fgot = {e['mid'] for e in fa.get('fired', [])}
log('FIORA parity: expected', len(fexp), 'cell', len(fgot), 'missing', sorted(fexp - fgot), 'extra', sorted(fgot - fexp))
t1 = time.time(); ta = ns['_ti_run'](work=work, g=g)
log('ICE rule:', round(time.time() - t1, 1), 's |', json.dumps({k: ta.get(k) for k in ('eligible', 'written', 'stats', 'reason', 'skipped_fiora_lists', 'free_gb')}, default=str))
texp = {e['mid']: e for e in E['fires'] if not e['in_xf3']}
tgot = {e['mid']: e for e in ta.get('fired', [])}
other = [m for m in set(texp) & set(tgot) if tgot[m]['chal'] != k2s_all[m][texp[m]['chal']]]
log('ICE parity: expected', len(texp), 'cell', len(tgot), '| missing', sorted(set(texp) - set(tgot)), '| extra', sorted(set(tgot) - set(texp)), '| other challenger', other)
for m in sorted(set(texp) ^ set(tgot)):
    log('   diff', m, 'expected' if m in texp else 'cell-only', texp.get(m, {}).get('ice_margin'), tgot.get(m, {}).get('ice_margin'))
log('XT SMOKE', 'OK' if not (set(texp) ^ set(tgot)) and not other and fexp == fgot else 'DIFFERENCES (inspect)')
'''
code = code.replace('__FIOCASES__', "('test_fio.py', 'f1,f3,f8', '--xfu'), ('test_fio.py', '', '--boom', '--xfu')," if NAME == 'XTU' else "('test_fio.py', 'f1,f8'), ('test_fio.py', '', '--boom'),")
for k, v in (('__FILES__', files), ('__E__', E), ('__EF__', EF), ('__ORDER__', ORDER)):
    code = code.replace(k, json.dumps(json.dumps(v)))
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': code}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}, 'nbformat': 4, 'nbformat_minor': 4}
json.dump(nb, open(f'experiment/{NAME}S_smoke.ipynb', 'w'))
json.dump({"datasetDataSources": ["metric/rdkit-2026-3-3-wheel", "ahmedberatozer/casmi26-fiora-os-v1", "hjyact/casmi26-timstof-iceberg"],
           "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"], "kernelDataSources": ["hosen42/casmi26-abcv2"], "machineShape": "NvidiaTeslaT4"},
          open(f'experiment/sources_{NAME}S.json', 'w'))
compile(code, 's', 'exec'); print('wrote', f'experiment/{NAME}S_smoke.ipynb', len(code))
