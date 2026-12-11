"""Kaggle CPU kernels around jnliang's public training code (jnliang/casmi26-scorers-training-code, CC0):
  JTCI: print every script (read-only inspection, ~1 min)
  JTCP: run the public data prep (prep_scorer_v2_data, prep_mol_graphs, prep_v4_taut_fp, build_timnp_cv500) with timing; outputs kept in /kaggle/working
usage: .venv/bin/python work/jtc/build_jtc.py"""
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
FIND = r'''
import glob, os, subprocess, sys, time
T0 = time.time()
def log(*a): print(f'[jtc {time.time() - T0:7.0f}s]', *a, flush=True)
def find(pat):
    r = sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True)); return r
CODE = os.path.dirname(find('prep_scorer_v2_data.py')[0]); log('code dir', CODE)
'''
inspect = FIND + r'''
for f in sorted(glob.glob(CODE + '/**/*', recursive=True)):
    if os.path.isfile(f): print(f'{os.path.getsize(f):>10} {f}')
for f in sorted(glob.glob(CODE + '/*.py')) + [CODE + '/checkpoint_configs.json']:
    print('\n' + '=' * 30, os.path.basename(f), '=' * 30); print(open(f).read())
for p in ('casmi26-v2-pool/pool_meta.parquet', 'spectrum_split_manifest.parquet', 'molecules.parquet', 'train.parquet', '*v7_g_xinst*/**/*.pt', '**/best_validation*.pt'):
    log('find', p, find(p)[:6])
'''
prep = FIND + r'''
import resource, shutil
whl = find('rdkit-2026.3.3-*cp313*.whl')
try:
    import rdkit
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
import rdkit; log('python', sys.version.split()[0], 'rdkit', rdkit.__version__, 'cpus', os.cpu_count())
TRAIN = find('train.parquet')[0]; POOL = find('casmi26-v2-pool/pool_meta.parquet')[0]
MAN = find('spectrum_split_manifest.parquet')[0]; MOLS = find('molecules.parquet')
MOLS = [m for m in MOLS if 'v80' in m or 'scorer-train' in m] or MOLS
log('inputs', TRAIN, POOL, MAN, MOLS[:2])
OUT = '/kaggle/working/scorer_v2_next_data'; os.makedirs(OUT, exist_ok=True)
def run(name, args):
    t = time.time(); log('RUN', name, ' '.join(args))
    r = subprocess.run([sys.executable, os.path.join(CODE, name)] + args, capture_output=True, text=True, cwd='/kaggle/working')
    log('DONE', name, 'rc', r.returncode, f'{time.time() - t:.0f}s', 'maxrss GB %.1f' % (resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1e6))
    print(r.stdout[-4000:]); print(r.stderr[-4000:]); return r.returncode
for s in ('prep_scorer_v2_data.py', 'prep_mol_graphs.py', 'prep_v4_taut_fp.py', 'build_timnp_cv500.py'):
    subprocess.run([sys.executable, os.path.join(CODE, s), '--help'], cwd='/kaggle/working')
ok = run('prep_scorer_v2_data.py', ['--train', TRAIN, '--pool', POOL, '--v80-manifest', MAN, '--out', OUT]) == 0
ok = ok and run('prep_mol_graphs.py', ['--data', OUT]) == 0
ok = ok and run('build_timnp_cv500.py', ['--data', OUT, '--train', TRAIN, '--eval-out', '/kaggle/working/eval_cache/timnp_cv500']) == 0
ok = ok and run('prep_v4_taut_fp.py', ['--data', OUT, '--v80-mols', MOLS[0]]) == 0
for f in sorted(glob.glob('/kaggle/working/**/*', recursive=True)):
    if os.path.isfile(f): print(f'{os.path.getsize(f) / 1e6:>10.1f} MB {f}')
log('JTC PREP', 'OK' if ok else 'FAILED')
'''
for name, code in (('JTCI', inspect), ('JTCP', prep)):
    nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
          "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
    json.dump(nb, open(f'experiment/{name}.ipynb', 'w'))
src = {"datasetDataSources": ["jnliang/casmi26-scorers-training-code", "dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets", "jnliang/casmi26-scorer-v7-xinst",
                              "metric/rdkit-2026-3-3-wheel"],
       "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"], "kernelDataSources": ["popwenman/casmi26-scorer-train-v80"]}
json.dump(src, open('experiment/sources_JTC.json', 'w'))
print('ok')
