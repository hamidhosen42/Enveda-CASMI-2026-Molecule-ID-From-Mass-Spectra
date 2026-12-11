"""ABCV2: bigger leak-free cohort for neural-only rank-1 swap rules. Like ABCV, but the lists are built in the kernel for EVERY
fold-0 query (hosen42/casmi26-r4-analog-full q_logits.npz: fold-0 'hold' + NP panel, 7,243 keys) that jnliang's Stage-1 CV
checkpoints never saw (cv_excluded list), with FP1's recipe (fpnet_fold0 logits x pool fingerprints, 10 ppm window, top 25).
No ICE/GL (they may have seen these molecules via MassSpecGym). Output abcv2_scores.json (lists + 4 neural scores). Not a submission.
usage: .venv/bin/python work/abcv/build_abcv2.py"""
import ast, json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
exec(open('work/abcv/build_abcv.py').read())           # gives B85, sha (patched e160 scoring body)
os.chdir(os.path.join(os.path.dirname(os.path.abspath('work/abcv/build_abcv2.py')), '..', '..')) if False else None
H2 = r'''
# ABCV2: Stage-1 CV neural scores for every fold-0 query unseen by the CV checkpoints. Offline analysis data only; not a submission.
import base64, glob, hashlib, json, lzma, os, subprocess, sys, time
T0 = time.time(); NB_T0 = T0
SMOKE = __SMOKE__; MAX_MOLS = 1300
log = lambda *a: print(f'[abcv2 {time.time()-T0:6.0f}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
try:
    import rdkit
except ImportError:
    tag = f'cp{sys.version_info.major}{sys.version_info.minor}'
    whl = [w for w in find('rdkit-2026.3.3-*.whl') if tag in w]
    assert whl, 'no rdkit wheel for ' + tag
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
import numpy as np, pandas as pd, torch, rdkit
log('python', sys.version.split()[0], 'rdkit', rdkit.__version__, 'cuda', torch.cuda.is_available())
tc = os.path.dirname(find('cv_excluded_train_inchikey14.csv')[0])
ex = pd.read_csv(os.path.join(tc, 'cv_excluded_train_inchikey14.csv'), dtype=str, keep_default_na=False)
role = dict(zip(ex.inchikey14, ex.cv_holdout_role)); log('cv_excluded', len(ex), ex.cv_holdout_role.value_counts().to_dict())
z = np.load(find('q_logits.npz')[0]); qkeys = [str(k) for k in z['keys']]; F0 = z['f0']; qi = {k: i for i, k in enumerate(qkeys)}
split = pd.read_parquet(find('casmi26-fold-safe-fpnet/split.parquet')[0]); grp = dict(zip(split.inchikey14, split.fold))
cand = [k for k in qkeys if k in role and grp.get(k) in ('np', 'hold')]
log('queries', len(qkeys), 'unseen by CV ckpts and fold-0 FPNet', len(cand), pd.Series([grp[k] for k in cand]).value_counts().to_dict())
comp = os.path.dirname(find('train.parquet')[0])
tr = pd.read_parquet(os.path.join(comp, 'train.parquet'), filters=[('inchikey14', 'in', cand)])
libs = tr.groupby('inchikey14').ingest_lib.agg(lambda s: '|'.join(sorted(set(map(str, s))))).to_dict()
tr = tr[(tr.ionization_mode == 'positive') & tr.adduct.isin(['[M+H]+', '[M+Na]+']) & (tr.ingest_lib != 'enveda-180')]
tr = tr.sort_values('base_peak_intensity', ascending=False).groupby('inchikey14').head(4).copy()
tr['molecule_id'] = tr.inchikey14; have = set(tr.molecule_id)
cand = [k for k in cand if k in have]
P = os.path.dirname(find('casmi26-v2-pool/pool_meta.parquet')[0])
meta = pd.read_parquet(os.path.join(P, 'pool_meta.parquet'), columns=['mass', 'key', 'smiles', 'formula'])
mass = meta.mass.to_numpy(np.float64); pkey = meta.key.to_numpy(object)
assert (np.diff(mass) >= 0).all(), 'pool not mass-sorted'
fp = np.load(os.path.join(P, 'pool_fp.npy'), mmap_mode='r'); nbits = len(np.load(os.path.join(P, 'fp_bits.npy')))
assert F0.shape[1] == nbits, (F0.shape, nbits)
k2p = {}
for i, k in enumerate(pkey):
    k2p.setdefault(k, i)
panel = {}
for k in cand:
    if k not in k2p:
        continue
    m = mass[k2p[k]]; tol = m * 10e-6
    a, b = np.searchsorted(mass, m - tol, 'left'), np.searchsorted(mass, m + tol, 'right')
    pids = np.arange(a, b)
    bits = np.unpackbits(np.asarray(fp[a:b]), axis=1)[:, :nbits].astype(np.float32)
    s = bits @ F0[qi[k]].astype(np.float32)
    df = pd.DataFrame(dict(pid=pids, key=pkey[pids], s=s)).sort_values('s', ascending=False).drop_duplicates('key')
    top = df.head(25)
    if len(top) < 2:
        continue
    panel[k] = dict(group=grp[k], role=role[k], libs=libs.get(k, ''), truth=k, n_window=int(len(df)),
                    truth_rank_full=(int(np.where(df.key.to_numpy() == k)[0][0]) + 1 if (df.key == k).any() else None),
                    keys=top.key.tolist(), smiles=meta.smiles.to_numpy()[top.pid].tolist(), formulas=meta.formula.to_numpy()[top.pid].tolist(),
                    fp=[float(x) for x in top.s])
keys = sorted(panel, key=lambda k: (panel[k]['group'] != 'np', k))[:(SMOKE or MAX_MOLS)]
log('panel', len(panel), 'scoring', len(keys), 'top1', round(float(np.mean([panel[k]['keys'][0] == k for k in keys])), 3),
    'in25', round(float(np.mean([k in panel[k]['keys'] for k in keys])), 3))
test_cols = [c for c in ('molecule_id', 'ms2_mzs', 'ms2_normalized_intensities', 'base_peak_intensity', 'adduct', 'ionization_mode',
                         'instrument_type', 'precursor_mz', 'collision_energy_orig', 'collision_energy_ev', 'collision_energy_orig_units') if c in tr.columns]
ROOT = '/kaggle/working/abcv_work'; COMP = '/kaggle/working/abcv_comp'
os.makedirs(ROOT, exist_ok=True); os.makedirs(COMP, exist_ok=True)
tr[tr.molecule_id.isin(keys)][test_cols].to_parquet(os.path.join(COMP, 'test.parquet'), index=False)
pd.DataFrame({'molecule_id': keys, 'smiles': [';'.join(panel[k]['smiles']) for k in keys]}).to_csv(os.path.join(ROOT, 'submission.csv'), index=False)
nspec = tr[tr.molecule_id.isin(keys)].groupby('molecule_id').size().to_dict()
IS_RERUN = True
_body = lzma.decompress(base64.b85decode('__B85__')).decode()
assert hashlib.sha256(_body.encode()).hexdigest() == '__SHA__'
exec(compile(_body, 'e160_cv_scoring.py', 'exec'), globals())
S = globals()['_C2_E160_STATE']; A = S.get('_audit') or {}
log('e160 audit', json.dumps(A)[:1200])
assert A.get('status') == 'cv_scored', A.get('status')
assert all('best' in str(p) for p in [*A['ckpts']['v10'], A['ckpts']['v9'], A['ckpts']['cp'], A['ckpts']['v7g'], *A['ckpts']['v11']]), A['ckpts']
out = {k: dict(panel[k], n_spectra=int(nspec.get(k, 0)), **{n: (S.get(f'_{n}_out') or {}).get(k) for n in ('v10', 'v9', 'cp', 'v11')}) for k in keys}
cov = {n: sum(bool(v[n]) for v in out.values()) for n in ('v10', 'v9', 'cp', 'v11')}
log('scored molecules per model', cov)
json.dump(dict(audit=A, n=len(keys), scores=out), open('/kaggle/working/abcv2_scores.json', 'w'))
if not SMOKE:
    assert min(cov.values()) >= 0.9 * len(keys), cov
import shutil; shutil.rmtree(COMP, ignore_errors=True); shutil.rmtree(ROOT, ignore_errors=True)
log('ABCV2 DONE', len(keys))
'''
def make2(smoke):
    code = H2.replace('__SMOKE__', str(smoke)).replace('__B85__', B85).replace('__SHA__', sha)
    ast.parse(code)
    return {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
            "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
json.dump(make2(0), open('experiment/ABCV2.ipynb', 'w')); json.dump(make2(5), open('experiment/ABCV2S_smoke.ipynb', 'w'))
src = json.load(open('experiment/sources_ABCV.json')); src['kernelDataSources'] = ['hosen42/casmi26-r4-analog-full']
json.dump(src, open('experiment/sources_ABCV2.json', 'w'))
print('ok abcv2', os.path.getsize('experiment/ABCV2.ipynb'))
