"""ISDBR (CPU, no submission): in-silico RETRIEVAL on cohort C. For every cohort molecule and adduct ([M+H]+ / [M-H]-), score the query
against ALL ISDB v5 (LOTUS + Wikidata, CFM-ID 4) spectra of the same polarity whose precursor m/z is within TOL of the query's, i.e.
every isomer the library holds, not only the FPNet top-25 candidates. Purpose: test whether a strong library hit that is NOT in the
top-25 list can be inserted at rank 2-3 (candidate insertion from the in-silico library). Library arrays come from our kernel output
hosen42/casmi26-isdbw (built by build_isdbw.py; Zenodo 14887271, CC BY 4.0). Query side = cohort train spectra, as in ISDBW.
Output /kaggle/working/isdbr_cohort.json: per molecule {group, dev, truth_std, list_std[25], adducts: {a: {pmz, n_q_peaks, n_iso_spec,
n_iso_keys, top: [[std_key, cos, n_match, src], ... up to TOPN unique keys], truth_rank, truth_cos}}}.
usage: .venv/bin/python work/isdbw/build_isdbr.py [smoke]  -> experiment/ISDBR.ipynb (ISDBRS_smoke.ipynb), experiment/sources_ISDBR.json"""
import ast, base64, json, lzma, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SMOKE = len(sys.argv) > 1 and sys.argv[1] == 'smoke'
AB = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
DEV = set(json.load(open('experiment/runs/ABCV/abcv_scores.json'))['scores'])
COH = {m: dict(keys=a['keys'][:25], smiles=a['smiles'][:25], truth=a['truth'], group=a['group'], dev=int(m in DEV)) for m, a in AB.items()}
B85 = base64.b85encode(lzma.compress(json.dumps(COH).encode())).decode()
CODE = r'''
import os, sys, glob, json, time, subprocess, base64, lzma
import numpy as np, pandas as pd, pyarrow.parquet as pq
SMOKE = __SMOKE__; TOL = 0.01; TOPN = 15
T0 = time.time()
def log(*a): print(f'[isdbr {time.time() - T0:6.0f}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
D = os.path.dirname(find('isdbw/keys.npy')[0]); log('library dir', D)
L = {n: np.load(os.path.join(D, n + '.npy'), mmap_mode='r') for n in ('keys', 'pol', 'src', 'off', 'mz', 'it', 'pmz', 'nfrag')}
keys = np.asarray(L['keys']); pol = np.asarray(L['pol']); src = np.asarray(L['src']); off = np.asarray(L['off'])
pmzl = np.asarray(L['pmz']).astype(np.float64); nfrag = np.asarray(L['nfrag']); mz, it = L['mz'], L['it']
log('library spectra', len(keys))
IDX = {}
for p in (0, 1):
    r = np.where((pol == p) & (nfrag >= 1))[0]; o = np.argsort(pmzl[r], kind='stable'); IDX[p] = (r[o], pmzl[r[o]])

try:
    import rdkit
except Exception:
    tag = f'cp{sys.version_info.major}{sys.version_info.minor}'
    whl = [w for w in find('rdkit-2026.3.3-*.whl') if tag in w]; assert whl, 'no rdkit wheel'
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
from rdkit import Chem, RDLogger
RDLogger.DisableLog('rdApp.*')
def stdkey(smi):
    try:
        m = Chem.MolFromSmiles(smi); return Chem.MolToInchiKey(m)[:14] if m is not None else ''
    except Exception:
        return ''

def prep(mz_, it_, pmz):
    mz_ = np.asarray(mz_, float); it_ = np.asarray(it_, float); ok = (mz_ < pmz - 1.5) & (it_ > 0)
    mz_, it_ = mz_[ok], it_[ok]
    if len(mz_) == 0: return mz_, it_
    it_ = np.sqrt(it_ / it_.max()); o = np.argsort(mz_); return mz_[o], it_[o]
def merge(specs, pmz):
    acc = {}
    for m_, i_ in specs:
        m_ = np.asarray(m_, float); i_ = np.asarray(i_, float)
        if len(m_) == 0 or i_.max() <= 0: continue
        for b, v in zip(np.round(m_ / 0.005).astype(np.int64), i_ / i_.max()): acc[b] = acc.get(b, 0.0) + float(v)
    if not acc: return np.zeros(0), np.zeros(0)
    b = np.array(sorted(acc)); return prep(b * 0.005, np.array([acc[x] for x in b]), pmz)
def cos(qmz, qi, cmz, ci, tol=0.01):
    if len(qmz) == 0 or len(cmz) == 0: return 0.0, 0
    if len(cmz) == 1:
        j = np.zeros(len(qmz), dtype=int)
    else:
        j = np.clip(np.searchsorted(cmz, qmz), 1, len(cmz) - 1)
        j = np.where(np.abs(cmz[j - 1] - qmz) <= np.abs(cmz[j] - qmz), j - 1, j)
    ok = np.abs(cmz[j] - qmz) <= tol
    if not ok.any(): return 0.0, 0
    best = {}
    for jj, p in zip(j[ok], (qi * ci[j])[ok]):
        if p > best.get(jj, 0.0): best[jj] = p
    return float(sum(best.values()) / (np.linalg.norm(qi) * np.linalg.norm(ci) + 1e-12)), len(best)
POL = {'[M+H]+': 1, '[M-H]-': 0}

COH = json.loads(lzma.decompress(base64.b85decode('__B85__')).decode())
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
names = pq.read_schema(TR[0]).names; SMI = next((c for c in ('smiles', 'SMILES', 'canonical_smiles') if c in names), None)
log('train columns', names)
cols = ['inchikey14', 'ingest_lib', 'instrument_type', 'adduct', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities'] + ([SMI] if SMI else [])
coh = pd.read_parquet(TR[0], columns=cols, filters=[('inchikey14', 'in', sorted(COH))])
coh = coh[coh.ingest_lib != 'enveda-180']
log('cohort rows', len(coh), 'molecules', coh.inchikey14.nunique())
mols = sorted(COH); mols = mols[:30] if SMOKE else mols
g = dict(tuple(coh.groupby('inchikey14'))); OUT = {}; SK = {}; nsp = []
for n, m in enumerate(mols):
    d = g.get(m); c = COH[m]
    for s in c['smiles']:
        if s not in SK: SK[s] = stdkey(s)
    tstd = ''
    if c['truth'] in c['keys']: tstd = SK[c['smiles'][c['keys'].index(c['truth'])]]
    elif d is not None and SMI: tstd = stdkey(str(d[SMI].iloc[0]))
    rec = dict(group=c['group'], dev=c['dev'], truth_std=tstd, list_std=[SK[s] for s in c['smiles']], adducts={})
    if d is None: OUT[m] = rec; continue
    for a, p in POL.items():
        da = d[d.adduct == a]
        if not len(da): continue
        dt = da[da.instrument_type == 'timsTOF']; use = dt if len(dt) else da
        pmz = float(np.median(use.precursor_mz)); specs = list(zip(use.ms2_mzs.values, use.ms2_normalized_intensities.values))[:8]
        q = merge(specs, pmz)
        rows, pm = IDX[p]; lo = np.searchsorted(pm, pmz - TOL, 'left'); hi = np.searchsorted(pm, pmz + TOL, 'right')
        best = {}
        for r in rows[lo:hi]:
            cm = prep(mz[off[r]:off[r + 1]], it[off[r]:off[r + 1]], pmz)
            if len(cm[0]) == 0: continue
            v, nn = cos(q[0], q[1], *cm); k = keys[r].decode()
            if k not in best or v > best[k][0]: best[k] = (round(v, 4), nn, int(src[r]))
        nsp.append(hi - lo)
        rk = sorted(best, key=lambda k: -best[k][0])
        tr = (rk.index(tstd) + 1) if tstd in best else None
        rec['adducts'][a] = dict(n_spec=len(specs), tims=int(len(dt) > 0), pmz=pmz, n_q_peaks=int(len(q[0])), n_iso_spec=int(hi - lo),
                                 n_iso_keys=len(best), top=[[k, *best[k]] for k in rk[:TOPN]], truth_rank=tr,
                                 truth_cos=(best[tstd][0] if tstd in best else None))
    OUT[m] = rec
    if n % 50 == 0: log('cohort', n, '/', len(mols), '| median isomer spectra so far', float(np.median(nsp)) if nsp else None)
json.dump(OUT, open('/kaggle/working/isdbr_cohort.json', 'w'))
tr1 = []; inlib = []
for m, r in OUT.items():
    if not r['adducts']: continue
    a = max(r['adducts'], key=lambda x: (r['adducts'][x]['tims'], r['adducts'][x]['n_spec'])); x = r['adducts'][a]
    inlib.append(x['truth_rank'] is not None); tr1.append(x['truth_rank'] == 1)
log('molecules', len(inlib), '| truth among library isomers', round(float(np.mean(inlib)), 3), '| truth = top library hit', round(float(np.mean(tr1)), 3),
    '| isomer spectra per query: median', float(np.median(nsp)), 'max', int(max(nsp)))
log('ISDBR DONE')
'''
code = CODE.replace('__SMOKE__', str(SMOKE)).replace('__B85__', B85); ast.parse(code)
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
      "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
name = 'ISDBRS_smoke' if SMOKE else 'ISDBR'
json.dump(nb, open(f'experiment/{name}.ipynb', 'w'))
json.dump({"datasetDataSources": ["metric/rdkit-2026-3-3-wheel"], "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"],
           "kernelDataSources": ["hosen42/casmi26-isdbw"]}, open('experiment/sources_ISDBR.json', 'w'))
print('ok', name, os.path.getsize(f'experiment/{name}.ipynb'))
