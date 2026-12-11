"""ABCV: leak-free score cache for rank-1 swap rules (R-A of the 12-11 gold plan).
On Kaggle: take the FP1 panel (hosen42/casmi26-fp1-panel output: fpnet_fold0 top-25 lists + ICE/GL scores for molecules the
fold-0 FPNet never saw), keep the molecules jnliang's Stage-1 CV checkpoints never saw (cv_excluded_train_inchikey14.csv of
jnliang/casmi26-scorers-training-code), rebuild FP1's spectra selection from train.parquet, and score every top-25 candidate
with V10 / V9 / V7 CrossPhys / V11 using ONLY the Stage-1 CV checkpoints, through the unchanged e160 scoring code of XR5
(steps 1-3; it returns before formula consensus / ICE / GL / fusion). Output: abcv_scores.json. Not a submission.
usage: .venv/bin/python work/abcv/build_abcv.py  -> experiment/ABCV.ipynb, experiment/ABCVS_smoke.ipynb, experiment/sources_ABCV.json
"""
import ast, base64, json, lzma, os, re, zlib
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
nb = json.load(open('experiment/XR5.ipynb'))
s = nb['cells'][37]['source']; s = ''.join(s) if isinstance(s, list) else s
z = re.search(r"_E160_CELL35_Z\s*=\s*\(?\s*((?:b?['\"][A-Za-z0-9+/=]+['\"]\s*)+)", s)
body = zlib.decompress(base64.b64decode(''.join(re.findall(r"['\"]([A-Za-z0-9+/=]+)['\"]", z.group(1))))).decode()
EDITS = [
    ("_ig_glob.glob('/kaggle/input/**/final_v10_fwdfrag.pt', recursive=True)", "_ig_glob.glob('/kaggle/input/**/best_validation_v10_fwdfrag.pt', recursive=True)"),
    ("_v10_ckpts = [_v10_hits[0]] + ([_v10_cv_hits[0]] if _v10_cv_hits else [])", "_v10_ckpts = [_v10_cv_hits[0]]"),
    ("_ig_glob.glob('/kaggle/input/**/final_v9_fwdfrag.pt', recursive=True)", "_ig_glob.glob('/kaggle/input/**/best_validation_v9_fwdfrag.pt', recursive=True)"),
    ("_ig_glob.glob('/kaggle/input/**/final_crossphys.pt', recursive=True)", "_ig_glob.glob('/kaggle/input/**/best_validation_crossphys.pt', recursive=True)"),
    ("_ig_glob.glob('/kaggle/input/**/v7_g_xinst_final/final_model.pt', recursive=True)", "_ig_glob.glob('/kaggle/input/**/v7_g_xinst_best/final_model.pt', recursive=True)"),
    ("_ig_glob.glob('/kaggle/input/**/final_v11_isomercross.pt', recursive=True)", "[]"),
    ("        # 4. Virtual-Aware Spectral Formula Consensus",
     "        _audit['ckpts'] = dict(v10=[str(p) for p in _v10_ckpts], v9=str(_v9_hits[0]), cp=str(_cp_hits[0]), v7g=str(_v7g_hits[0]), v11=[str(p) for p, _ in _v11_ckpts])\n"
     "        _audit['status'] = 'cv_scored'\n        _audit['elapsed_s'] = round(_ig_time.time() - _t0, 2)\n        return\n"
     "        # 4. Virtual-Aware Spectral Formula Consensus"),
]
for old, new in EDITS:
    assert body.count(old) == 1, old[:70]
    body = body.replace(old, new)
assert 'final_v' not in body.split("# 4. Virtual-Aware")[0].replace('v7_g_xinst_best/final_model.pt', ''), 'a final_* checkpoint is still referenced before step 4'
ast.parse(body)
B85 = base64.b85encode(lzma.compress(body.encode())).decode()

HARNESS = r'''
# ABCV: Stage-1 CV neural scores for the leak-free part of the FP1 panel. Offline analysis data only; not a submission.
import base64, glob, hashlib, json, lzma, os, subprocess, sys, time
T0 = time.time(); NB_T0 = T0
SMOKE = __SMOKE__                    # int: only this many molecules (CPU smoke); 0 = all leak-free molecules
SCOPE = '__SCOPE__'                  # 'excl' = molecules unseen by the Stage-1 CV checkpoints; 'all' = whole FP1 panel (leaked ones flagged)
log = lambda *a: print(f'[abcv {time.time()-T0:6.0f}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
try:
    import rdkit
except ImportError:
    tag = f'cp{sys.version_info.major}{sys.version_info.minor}'
    whl = [w for w in find('rdkit-2026.3.3-*.whl') if tag in w]
    assert whl, 'no rdkit wheel for ' + tag
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
import numpy as np, pandas as pd, torch, rdkit
log('python', sys.version.split()[0], 'rdkit', rdkit.__version__, 'torch', torch.__version__, 'cuda', torch.cuda.is_available())

panel = json.load(open(find('fp1_panel.json')[0]))
tc = os.path.dirname(find('cv_excluded_train_inchikey14.csv')[0])
def keyset(name):
    d = pd.read_csv(os.path.join(tc, name), dtype=str, keep_default_na=False)
    col = next(c for c in d.columns if d[c].str.fullmatch(r'[A-Z]{14}').mean() > 0.99)
    log(name, 'rows', len(d), 'columns', list(d.columns), 'key column', col)
    return set(d[col])
excl, timnp, val1k = keyset('cv_excluded_train_inchikey14.csv'), keyset('timnp_cv500_inchikey14.csv'), keyset('val1000_inchikey14.csv')
flags = {k: dict(group=p['group'], cv_unseen=k in excl, timnp=k in timnp, val1000=k in val1k) for k, p in panel.items()}
log('panel', len(panel), 'cv_unseen', sum(f['cv_unseen'] for f in flags.values()), 'timnp', sum(f['timnp'] for f in flags.values()),
    'val1000', sum(f['val1000'] for f in flags.values()), 'np', sum(f['group'] == 'np' for f in flags.values()),
    'np & cv_unseen', sum(f['group'] == 'np' and f['cv_unseen'] for f in flags.values()))
keys = [k for k in panel if len(panel[k]['smiles']) >= 2 and (SCOPE == 'all' or flags[k]['cv_unseen'])]
keys.sort(key=lambda k: (not flags[k]['cv_unseen'], k))
if SMOKE:
    keys = keys[:SMOKE]
assert keys, 'no molecule to score'

# FP1's spectra selection, unchanged (so the panel's ICE/GL scores and these neural scores see the same spectra)
comp = os.path.dirname(find('train.parquet')[0])
tr = pd.read_parquet(os.path.join(comp, 'train.parquet'), filters=[('inchikey14', 'in', keys)])
tr = tr[(tr.ionization_mode == 'positive') & tr.adduct.isin(['[M+H]+', '[M+Na]+']) & (tr.ingest_lib != 'enveda-180')]
tr = tr.sort_values('base_peak_intensity', ascending=False).groupby('inchikey14').head(4).copy()
tr['molecule_id'] = tr.inchikey14
_have = set(tr.molecule_id); keys = [k for k in keys if k in _have]
test_cols = [c for c in ('molecule_id', 'spectrum_id', 'ms2_mzs', 'ms2_normalized_intensities', 'base_peak_intensity', 'adduct', 'ionization_mode',
                         'instrument_type', 'precursor_mz', 'collision_energy_orig', 'collision_energy_ev', 'collision_energy_orig_units') if c in tr.columns]
for need in ('molecule_id', 'ms2_mzs', 'ms2_normalized_intensities', 'adduct', 'ionization_mode', 'precursor_mz', 'collision_energy_ev'):
    assert need in test_cols, need
ROOT = '/kaggle/working/abcv_work'; COMP = '/kaggle/working/abcv_comp'
os.makedirs(ROOT, exist_ok=True); os.makedirs(COMP, exist_ok=True)
tr[tr.molecule_id.isin(keys)][test_cols].to_parquet(os.path.join(COMP, 'test.parquet'), index=False)
pd.DataFrame({'molecule_id': keys, 'smiles': [';'.join(panel[k]['smiles'][:25]) for k in keys]}).to_csv(os.path.join(ROOT, 'submission.csv'), index=False)
log('molecules', len(keys), 'spectra', int(tr.molecule_id.isin(keys).sum()), 'candidates', sum(len(panel[k]['smiles'][:25]) for k in keys), 'test cols', test_cols)

IS_RERUN = True                      # score every list (the commit branch of the e160 code scores 12 only); no file of the answer path exists here
_body = lzma.decompress(base64.b85decode('__B85__')).decode()
assert hashlib.sha256(_body.encode()).hexdigest() == '__SHA__'
exec(compile(_body, 'e160_cv_scoring.py', 'exec'), globals())
S = globals()['_C2_E160_STATE']; A = S.get('_audit') or {}
log('e160 audit', json.dumps(A)[:1500])
assert A.get('status') == 'cv_scored', A.get('status')
assert all('best' in str(p) for p in [*A['ckpts']['v10'], A['ckpts']['v9'], A['ckpts']['cp'], A['ckpts']['v7g'], *A['ckpts']['v11']]), A['ckpts']
out = {}
for k in keys:
    out[k] = dict(flags[k], truth=panel[k]['truth'], **{n: (S.get(f'_{n}_out') or {}).get(k) for n in ('v10', 'v9', 'cp', 'v11')})
cov = {n: sum(bool(v[n]) for v in out.values()) for n in ('v10', 'v9', 'cp', 'v11')}
log('scored molecules per model', cov)
json.dump(dict(audit=A, scope=SCOPE, n=len(keys), scores=out), open('/kaggle/working/abcv_scores.json', 'w'))
if not SMOKE:
    assert min(cov.values()) >= 0.9 * len(keys), cov
import shutil; shutil.rmtree(COMP, ignore_errors=True); shutil.rmtree(ROOT, ignore_errors=True)
log('ABCV DONE', len(keys))
'''
import hashlib
sha = hashlib.sha256(body.encode()).hexdigest()
def make(smoke, scope):
    code = HARNESS.replace('__SMOKE__', str(smoke)).replace('__SCOPE__', scope).replace('__B85__', B85).replace('__SHA__', sha)
    ast.parse(code)
    return {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
            "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
json.dump(make(0, 'excl'), open('experiment/ABCV.ipynb', 'w'))
json.dump(make(0, 'all'), open('experiment/ABCVA.ipynb', 'w'))
json.dump(make(6, 'excl'), open('experiment/ABCVS_smoke.ipynb', 'w'))
src = json.load(open('experiment/sources_XB.json'))
src['datasetDataSources'] = src['datasetDataSources'] + ['jnliang/casmi26-scorers-training-code']
src['kernelDataSources'] = ['hosen42/casmi26-fp1-panel']
json.dump(src, open('experiment/sources_ABCV.json', 'w'))
print('ok', os.path.getsize('experiment/ABCV.ipynb'), 'bytes; body', len(body), 'sha', sha[:12])
