"""FP1: leak-free isomer-fusion panel (ICE+GL scores on labelled molecules) for offline tuning of v214's fusion knobs.

Queries   : the R4 query set (hosen42/casmi26-r4-analog-full output): fold-0 'hold' identities + the 265 NP-panel
            structures; fpnet_fold0 never saw any of them (dmitriigluzdov/casmi26-fold-safe-fpnet split).
Candidates: every pool structure (ahmedberatozer/casmi26-v2-pool = train U COCONUT) within 10 ppm of the true mass,
            scored by fpnet_fold0 logits (q_logits.npz 'f0') . pool fingerprint; top 25 kept (truth may fall out).
Re-scorers: ICEBERG + GLACIER (dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, MassSpecGym-trained weights,
            MIT) on the same-formula groups of the top 25, exactly as v214's fusion cell builds them (AS355 GL input).
Labels are used only to write `truth` into the output; nothing is fitted here. Tuning happens offline (eval_fp.py).
usage: python build_fp.py [n_hold] [smoke]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
N_HOLD = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
SMOKE = len(sys.argv) > 2 and sys.argv[2] == "smoke"

CODE = r'''
import os, sys, json, time, glob, random, subprocess
import numpy as np, pandas as pd
T0 = time.time()
N_HOLD, SMOKE = %d, %s
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
log = lambda *a: print(f'[fp1 {time.time()-T0:6.0f}s]', *a, flush=True)
OUT = '/kaggle/working'

# ---- queries + fold-0 logits
z = np.load(find('q_logits.npz')[0]); keys = [str(k) for k in z['keys']]; F0 = z['f0']
split = pd.read_parquet(find('casmi26-fold-safe-fpnet/split.parquet')[0])
grp = dict(zip(split.inchikey14, split.fold))
qi = {k: i for i, k in enumerate(keys)}
np_keys = [k for k in keys if grp.get(k) == 'np']
hold_keys = [k for k in keys if grp.get(k) == 'hold']
rng = random.Random(0); rng.shuffle(hold_keys)

# ---- covered spectra (ICE/GL need [M+H]+ / [M+Na]+ positive), full columns from train.parquet
comp = os.path.dirname(find('train.parquet')[0])
want = set(np_keys) | set(hold_keys[:4 * N_HOLD])
tr = pd.read_parquet(os.path.join(comp, 'train.parquet'), filters=[('inchikey14', 'in', list(want))])
tr = tr[(tr.ionization_mode == 'positive') & tr.adduct.isin(['[M+H]+', '[M+Na]+']) & (tr.ingest_lib != 'enveda-180')]
tr = tr.sort_values('base_peak_intensity', ascending=False).groupby('inchikey14').head(4).copy()
tr['molecule_id'] = tr.inchikey14
covered = set(tr.inchikey14)
np_keys = [k for k in np_keys if k in covered]
hold_keys = [k for k in hold_keys if k in covered][:N_HOLD]
if SMOKE:
    np_keys, hold_keys = np_keys[:10], hold_keys[:10]
log('queries np', len(np_keys), 'hold', len(hold_keys))

# ---- pool + fpnet_fold0 scoring
P = os.path.dirname(find('casmi26-v2-pool/pool_meta.parquet')[0])
meta = pd.read_parquet(os.path.join(P, 'pool_meta.parquet'), columns=['mass', 'key', 'smiles', 'formula'])
mass = meta.mass.to_numpy(np.float64); pkey = meta.key.to_numpy(object)
fp = np.load(os.path.join(P, 'pool_fp.npy'), mmap_mode='r'); nbits = len(np.load(os.path.join(P, 'fp_bits.npy')))
assert F0.shape[1] == nbits, (F0.shape, nbits)
k2p = {}
for i, k in enumerate(pkey):
    k2p.setdefault(k, i)
panel = {}
for g, ks in (('np', np_keys), ('hold', hold_keys)):
    for k in ks:
        if k not in k2p:
            continue
        m = mass[k2p[k]]; tol = m * 10e-6
        a, b = np.searchsorted(mass, m - tol, 'left'), np.searchsorted(mass, m + tol, 'right')
        pids = np.arange(a, b)
        bits = np.unpackbits(np.asarray(fp[a:b]), axis=1)[:, :nbits].astype(np.float32)
        s = bits @ F0[qi[k]].astype(np.float32)
        df = pd.DataFrame(dict(pid=pids, key=pkey[pids], s=s)).sort_values('s', ascending=False).drop_duplicates('key')
        top = df.head(25)
        truth_rank = int(np.where(df.key.to_numpy() == k)[0][0]) + 1 if (df.key == k).any() else None
        panel[k] = dict(group=g, truth=k, n_window=int(len(df)), truth_rank_full=truth_rank,
                        keys=top.key.tolist(), smiles=meta.smiles.to_numpy()[top.pid].tolist(),
                        formulas=meta.formula.to_numpy()[top.pid].tolist(), fp=[float(x) for x in top.s])
log('panel', len(panel), 'top1', np.mean([p['keys'][0] == p['truth'] for p in panel.values()]).round(3),
    'in25', np.mean([p['truth'] in p['keys'] for p in panel.values()]).round(3))

# ---- ICE + GL on the same-formula groups (v214 recipe, AS355 GL input)
ice_pkg = str(os.path.dirname(sorted([p for p in glob.glob('/kaggle/input/**/fuse.py', recursive=True) if 'iceberg' in p.lower()], key=len)[0]))
gl_pkg = str(os.path.dirname(sorted([p for p in glob.glob('/kaggle/input/**/gl_runner.py', recursive=True) if 'glacier' in p.lower()], key=len)[0]))
sys.path.insert(0, gl_pkg); sys.path.insert(0, ice_pkg)
import fuse as ice_fuse, gl_fuse
cands = {}
for k in np_keys + hold_keys:          # NP first: the runner stops at its budget
    p = panel.get(k)
    if p:
        c = ice_fuse.ice_candidates(p['smiles'], p['formulas'], top_n=25)
        if c:
            cands[k] = c
items = ice_fuse.build_ice_input(tr, cands, covered_only=True)
log('ice items', len(items), 'cands', sum(len(i['cands']) for i in items), 'spectra', sum(len(i['spectra']) for i in items))
# The dataset's own rdkit 2025.3.6 wheel is cp312; this image runs Python %%d.%%d. Pre-build the runner's site with the
# same rdkit version for this Python (rdkit-wheels/ of the same dataset) and write the runner's marker so it skips install.
import shutil
site = OUT + '/ice_site'
pyv = f'cp{sys.version_info.major}{sys.version_info.minor}'
src = sorted(glob.glob(os.path.join(ice_pkg, 'wheels', '*.whl.ice')) + glob.glob(os.path.join(ice_pkg, 'wheels', '*.whl')))
if not any(pyv in os.path.basename(w) for w in src if 'rdkit' in w):
    rd = [w for w in glob.glob('/kaggle/input/**/rdkit-wheels/rdkit-2025.3.6-%%s-*.whl' %% pyv, recursive=True)]
    assert rd, 'no rdkit 2025.3.6 wheel for ' + pyv
    wdir = site + '/.wheels'; os.makedirs(wdir, exist_ok=True); whl = []
    for w in [w for w in src if 'rdkit' not in os.path.basename(w)] + rd[:1]:
        d = os.path.join(wdir, os.path.basename(w)[:-4] if w.endswith('.ice') else os.path.basename(w)); shutil.copyfile(w, d); whl.append(d)
    r = subprocess.run([sys.executable, '-m', 'pip', 'install', '--no-index', '--no-deps', '--no-compile', '--disable-pip-version-check',
                        '--upgrade', '--target', site] + whl, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    assert r.returncode == 0, r.stdout[-1500:]
    shutil.rmtree(wdir, ignore_errors=True)
    open(site + '/.ice_site_ok', 'w').write('\n'.join(os.path.basename(w) for w in src))
    log('ice site pre-built for', pyv, os.path.basename(rd[0]))
import torch
dev = 'cuda' if torch.cuda.is_available() else 'cpu'
B = 300 if SMOKE else 3600
ice = ice_fuse.run_ice(ice_pkg, items, workdir=OUT + '/ice_work', device=dev, budget_s=B, site=OUT + '/ice_site')
log('ice done', len(ice), sum(v is not None for d in ice.values() for v in d.values()))
gl = gl_fuse.run_gl(gl_pkg, items, workdir=OUT + '/gl_work', device=dev, budget_s=B, site=OUT + '/ice_site',
                    wheels=os.path.join(ice_pkg, 'wheels'))
log('gl done', len(gl), sum(v is not None for d in gl.values() for v in d.values()))
for k, p in panel.items():
    p['ice'] = ice.get(k, {}) or {}; p['gl'] = gl.get(k, {}) or {}
json.dump(panel, open(OUT + '/fp1_panel.json', 'w'))
for w in ('ice_work', 'gl_work'):
    for f in glob.glob(f'{OUT}/{w}/*.meta.json'):
        log(w, open(f).read()[:600])

# ---- quick look (full grid offline): v214 fusion (rank base 1/(i+1), lam .5/.5) with / without KEEP1
def rr(order, truth):
    return next((1.0 / (i + 1) for i, k in enumerate(order) if k == truth), 0.0)
res = {}
for keep1 in (False, True):
    for lam in ((0, 0), (0.5, 0.5)):
        sc = {'np': [], 'hold': []}
        for p in panel.values():
            sm, ks, fm = p['smiles'], p['keys'], p['formulas']
            if keep1 and len(sm) > 2:
                o = gl_fuse.rerank_multi(sm[1:], None, [1.0 / (i + 2) for i in range(len(sm) - 1)], fm[1:], [p['ice'], p['gl']], list(lam), top_n=len(sm) - 1, min_covered=2)
                order = [ks[0]] + [ks[1:][i] for i in o]
            else:
                o = gl_fuse.rerank_multi(sm, None, [1.0 / (i + 1) for i in range(len(sm))], fm, [p['ice'], p['gl']], list(lam), top_n=25, min_covered=2)
                order = [ks[i] for i in o]
            sc[p['group']].append(rr(order, p['truth']))
        res[f'keep1={keep1} lam={lam}'] = {g: (round(float(np.mean(v)), 4), len(v)) for g, v in sc.items()}
log('QUICK', json.dumps(res))
json.dump(res, open(OUT + '/fp1_quick.json', 'w'))
log('DONE')
''' % (N_HOLD, SMOKE)

nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
      "cells": [{"cell_type": "markdown", "metadata": {}, "source":
                 "# FP1: leak-free isomer-fusion panel\nICE+GL scores (MassSpecGym-trained ICEBERG/GLACIER from "
                 "dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, MIT) for fold-0 hold + NP-panel molecules "
                 "with fpnet_fold0 (dmitriigluzdov/casmi26-fold-safe-fpnet) top-25 candidates from "
                 "ahmedberatozer/casmi26-v2-pool. Offline tuning data only; not a submission."},
                {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": CODE}]}
name = "FP1S_smoke.ipynb" if SMOKE else "FP1_panel.ipynb"
json.dump(nb, open(os.path.join(ROOT, "experiment", name), "w"), indent=1)
json.dump({"datasetDataSources": ["dmitriigluzdov/casmi26-fold-safe-fpnet", "ahmedberatozer/casmi26-v2-pool",
                                  "dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets"],
           "kernelDataSources": ["hosen42/casmi26-r4-analog-full"],
           "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"],
           "machineShape": "NvidiaTeslaT4", "enableInternet": False},
          open(os.path.join(ROOT, "experiment", "sources_FP1.json"), "w"))
print("written", name)
