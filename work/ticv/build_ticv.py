"""GPU kernel TICV: score cohort C's XIW3-ordered top-10 candidates with the timsTOF fine-tuned ICEBERG (dataset
hjyact/casmi26-timstof-iceberg, MIT; ICEBERG / ms-pred by Goldman et al., MIT), through the dataset's own ice_rerank.py, unchanged.
Output /kaggle/working/ticv/: ice_scores.parquet (per candidate, per checkpoint), sub_{safe|free}_w*.csv (their fusion), cohort_sub.csv.
Leak note: the fine-tune used train.parquet timsTOF spectra (minus the author's rulers); cohort molecules WITH timsTOF spectra may be seen.
usage: python work/ticv/build_ticv.py <n_mol|all> <out_ipynb>"""
import json, sys
n_mol, out = sys.argv[1], sys.argv[2]
ORDER = {m: v[:10] for m, v in json.load(open('work/isdbw/ins_expected.json'))['order'].items()}
code = r'''import glob, json, os, subprocess, sys, time, shutil
import numpy as np, pandas as pd, pyarrow.parquet as pq
T0 = time.time()
def log(*a): print(f'[ticv {time.time() - T0:6.0f}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
N_MOL = __NMOL__; ORDER = json.loads(__ORDER__)
HERE = os.path.dirname([p for p in find('run_ice.py')][0]); R = HERE + '/ice_tree'
assert os.path.isdir(R + '/kag'), R
main = ("einops", "lightning_utilities", "pytorch_lightning", "torchmetrics", "torch_geometric", "psutil", "polars")
wh = sorted(glob.glob(HERE + '/*.whl')); our = [w for w in wh if os.path.basename(w).startswith(main)]; fb = [w for w in wh if w not in our]
OUR, FB = '/tmp/ice_lib', '/tmp/ice_fb'
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', '--target', OUR] + our, check=True)
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', '--target', FB] + fb, check=True)
log('wheels', len(our), len(fb))
AB = json.load(open(find('abcv2_scores.json')[0]))['scores']
mols = sorted(ORDER)
if N_MOL != 'all': mols = mols[::max(1, len(mols) // int(N_MOL))][:int(N_MOL)]
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
names = pq.ParquetFile(TR[0]).schema_arrow.names; log('train columns', names)
want = ['inchikey14', 'ingest_lib', 'spectrum_id', 'adduct', 'instrument_type', 'precursor_mz', 'collision_energy_orig', 'ms2_mzs', 'ms2_normalized_intensities']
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
W = '/kaggle/working/ticv'; os.makedirs(W, exist_ok=True)
tp = '/tmp/ticv_in/casmi26-molecule-cohort/test.parquet'; os.makedirs(os.path.dirname(tp), exist_ok=True); te.to_parquet(tp)
log('cohort query rows', len(te), 'molecules', te.molecule_id.nunique(), dict(te.adduct.value_counts()), 'timsTOF rows', int((te.instrument_type == 'timsTOF').sum()))
sub = pd.DataFrame({'molecule_id': mols, 'smiles': [';'.join(dict(zip(AB[m]['keys'], AB[m]['smiles']))[k] for k in ORDER[m]) for m in mols]})
sub.to_csv(W + '/cohort_sub.csv', index=False)
env = {**os.environ, 'PYTHONPATH': OUR, 'ICE_FALLBACK': FB, 'CASMI_MAIN': R + '/main', 'ICE_TOPN': '10', 'ICE_WEIGHTS': '0.25,0.5,1.0', 'ICE_CKPT': 'tims_ft3,tims_ft2'}
p = subprocess.run([sys.executable, R + '/kag/ice_rerank.py', tp, W + '/cohort_sub.csv', W + '/out'], env=env, capture_output=True, text=True)
print('\n'.join(l for l in (p.stdout + p.stderr).splitlines() if 'ice_rerank' in l or 'Error' in l or 'Traceback' in l or 'error' in l.lower())[-4000:], flush=True)
print(p.stderr[-3000:] if p.returncode else '', flush=True)
assert p.returncode == 0, p.returncode
for f in glob.glob(W + '/out/*.csv') + glob.glob(W + '/out/ice_scores.parquet'): shutil.copy(f, W)
shutil.rmtree(W + '/out', ignore_errors=True)
log('TICV DONE', sorted(os.listdir(W)))
'''.replace('__NMOL__', json.dumps(n_mol)).replace('__ORDER__', json.dumps(json.dumps(ORDER)))
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': code}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}, 'nbformat': 4, 'nbformat_minor': 4}
json.dump(nb, open(out, 'w'))
json.dump({"datasetDataSources": ["hjyact/casmi26-timstof-iceberg"], "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"],
           "kernelDataSources": ["hosen42/casmi26-abcv2"], "machineShape": "NvidiaTeslaT4"}, open('experiment/sources_TICV.json', 'w'))
compile(code, 'ticv', 'exec'); print('wrote', out, len(code))
