"""ISDB2 (CPU measurement, no submission; per-candidate in-silico cosine on cohort C lists): how much can the ISDB-LOTUS in-silico library (CFM-ID 4 spectra of 149k LOTUS natural
products; hemantkumarbk/isdb-np-insilico-msms-library, CC BY 4.0, host: "CFM ID 4 is fine", thread 743774) add to XR5?
Labelled side: timsTOF train molecules + cohort C (FPNet fold-0 lists). Test side (no labels): how often the best in-silico match is
outside the XR5 top 25. usage: .venv/bin/python work/isdb/build_isdb1.py  -> experiment/ISDB1.ipynb, ISDB1S_smoke.ipynb, sources"""
import ast, base64, json, lzma, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
AB = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
DEV = set(json.load(open('experiment/runs/ABCV/abcv_scores.json'))['scores'])
COH = {m: dict(keys=a['keys'][:25], truth=a['truth'], group=a['group'], dev=int(m in DEV), fp=[round(float(x), 3) for x in a['fp'][:25]]) for m, a in AB.items()}
SUB = ''
B85 = base64.b85encode(lzma.compress(json.dumps(dict(coh=COH, sub=SUB)).encode())).decode()
CODE = r'''
import os, sys, glob, json, time, subprocess, base64, lzma
import numpy as np, pandas as pd
SMOKE = __SMOKE__
T0 = time.time()
def log(*a): print(f'[isdb {time.time() - T0:6.0f}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
try:
    import rdkit
except Exception:
    tag = f'cp{sys.version_info.major}{sys.version_info.minor}'
    whl = [w for w in find('rdkit-2026.3.3-*.whl') if tag in w]; assert whl, 'no rdkit wheel'
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
from rdkit import Chem, RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize
RDLogger.DisableLog('rdApp.*')
_TE = rdMolStandardize.TautomerEnumerator(); _KC = {}
def key14(smi):
    if smi not in _KC:
        try:
            m = Chem.MolFromSmiles(smi); _KC[smi] = Chem.MolToInchiKey(_TE.Canonicalize(m))[:14] if m is not None else ''
        except Exception as e:
            _KC[smi] = ''
            if len(_KC) < 4: print('key14 error', repr(e)[:300], repr(smi)[:80], flush=True)
    return _KC[smi]
EMB = json.loads(lzma.decompress(base64.b85decode('__B85__')).decode()); COH = EMB['coh']
# ---------------- library
isdb = pd.read_parquet(find('isdb_spectra.parquet')[0], columns=['inchikey14', 'inchikey_file', 'polarity', 'mz', 'intensity', 'smiles_canonical',
                                                                   'in_coconut', 'in_pubchem_raw', 'in_pubchem_canon'])
isdb['kf'] = isdb.inchikey_file.str[:14]
log('isdb rows', len(isdb), 'keys', isdb.inchikey14.nunique(), 'not in coconut', int((~isdb.in_coconut).sum()),
    'not in coconut and not in pubchem', int((~isdb.in_coconut & ~isdb.in_pubchem_raw & ~isdb.in_pubchem_canon).sum()))
SP = {}
for i, (k, p) in enumerate(zip(isdb.inchikey14.values, isdb.polarity.values)): SP.setdefault((k, p), []).append(i)
MZ, IT, KF, SMI = isdb.mz.values, isdb.intensity.values, isdb.kf.values, isdb.smiles_canonical.values
ALT = {}   # canonical key -> set of file keys (train keys match either)
for k, f in zip(isdb.inchikey14.values, KF): ALT.setdefault(k, set()).add(f)
pidx = pd.read_parquet(find('precursor_index.parquet')[0], columns=['mz', 'adduct', 'inchikey14'])
PI = {a: (d.mz.to_numpy(), d.inchikey14.to_numpy()) for a, d in pidx.groupby('adduct')}
log('precursor index', len(pidx), 'adducts', list(PI))
POOL = None
pm = find('pool_meta.parquet')
if pm:
    POOL = set(pd.read_parquet(pm[0], columns=['key']).key.astype(str).str[:14]); log('pool keys', len(POOL))
def window(adduct, pmz, ppm=10.0):
    if adduct not in PI: return []
    mz, ks = PI[adduct]; t = pmz * ppm * 1e-6
    return list(dict.fromkeys(ks[np.searchsorted(mz, pmz - t):np.searchsorted(mz, pmz + t)]))
def prep(mz, it, pmz):
    mz = np.asarray(mz, float); it = np.asarray(it, float); ok = (mz < pmz - 1.5) & (it > 0)
    mz, it = mz[ok], it[ok]
    if len(mz) == 0: return mz, it
    it = np.sqrt(it / it.max()); o = np.argsort(mz); return mz[o], it[o]
def merge(specs, pmz):   # sum of base-peak-normalised spectra on a 0.005 Da grid (the library sums three collision energies)
    acc = {}
    for mz, it in specs:
        mz = np.asarray(mz, float); it = np.asarray(it, float)
        if len(mz) == 0 or it.max() <= 0: continue
        for b, v in zip(np.round(mz / 0.005).astype(np.int64), it / it.max()): acc[b] = acc.get(b, 0.0) + float(v)
    if not acc: return np.zeros(0), np.zeros(0)
    b = np.array(sorted(acc)); return prep(b * 0.005, np.array([acc[x] for x in b]), pmz)
def cos(qmz, qi, cmz, ci, tol=0.01):
    if len(qmz) == 0 or len(cmz) == 0: return 0.0, 0
    j = np.clip(np.searchsorted(cmz, qmz), 1, len(cmz) - 1)
    j = np.where(np.abs(cmz[j - 1] - qmz) <= np.abs(cmz[j] - qmz), j - 1, j)
    ok = np.abs(cmz[j] - qmz) <= tol
    if not ok.any(): return 0.0, 0
    best = {}
    for jj, p in zip(j[ok], (qi * ci[j])[ok]):
        if p > best.get(jj, 0.0): best[jj] = p
    return float(sum(best.values()) / (np.linalg.norm(qi) * np.linalg.norm(ci) + 1e-12)), len(best)
POL = {'[M+H]+': 'pos', '[M-H]-': 'neg'}
def rank_isdb(adduct, pmz, specs):
    """In-silico candidates in the 10 ppm precursor window, by cosine. -> list of (key, cos, n_match, smiles)"""
    q = merge(specs, pmz); out = []
    for k in window(adduct, pmz):
        b = (0.0, 0, '')
        for i in SP.get((k, POL[adduct]), []):
            c = prep(MZ[i], IT[i], pmz); s, n = cos(q[0], q[1], c[0], c[1])
            if s > b[0]: b = (s, n, SMI[i])
            elif not b[2]: b = (b[0], b[1], SMI[i])
        out.append((k, b[0], b[1], b[2]))
    out.sort(key=lambda x: -x[1]); return out
def same(truth, k): return k == truth or truth in ALT.get(k, ())

def same(truth, k): return k == truth or truth in ALT.get(k, ())
F2K = {}
for k, fs in ALT.items():
    for f in fs: F2K.setdefault(f, set()).add(k)
def rows_of(c, pol):      # library spectra of a candidate given by its canonical or file key
    out = list(SP.get((c, pol), []))
    for k in F2K.get(c, ()):
        if k != c: out += SP.get((k, pol), [])
    return out
if POOL is not None:
    ik = set(isdb.inchikey14) - {''}
    inpool = sum(1 for k in ik if k in POOL or bool(ALT.get(k, set()) & POOL))
    log('isdb keys', len(ik), 'in our pool', inpool, 'not in our pool', len(ik) - inpool)
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
cols = ['inchikey14', 'ingest_lib', 'instrument_type', 'adduct', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities']
coh = pd.read_parquet(TR[0], columns=cols, filters=[('inchikey14', 'in', sorted(COH))])
coh = coh[coh.ingest_lib != 'enveda-180']
log('cohort rows', len(coh), 'molecules', coh.inchikey14.nunique(), 'instruments', coh.instrument_type.value_counts().to_dict())
mols = sorted(COH); mols = mols[:30] if SMOKE else mols
g = dict(tuple(coh.groupby('inchikey14'))); OUT = {}
for n, m in enumerate(mols):
    d = g.get(m); rec = dict(group=COH[m]['group'], dev=COH[m]['dev'], adducts={})
    if d is None: OUT[m] = rec; continue
    rec['all_adducts'] = d.adduct.value_counts().to_dict(); rec['tims_rows'] = int((d.instrument_type == 'timsTOF').sum())
    for a, pol in POL.items():
        da = d[d.adduct == a]
        if not len(da): continue
        dt = da[da.instrument_type == 'timsTOF']; use = dt if len(dt) else da
        pmz = float(np.median(use.precursor_mz)); specs = list(zip(use.ms2_mzs.values, use.ms2_normalized_intensities.values))[:8]
        q = merge(specs, pmz); cs = []
        for c in COH[m]['keys']:
            b = None
            for i in rows_of(c, pol):
                s, k = cos(q[0], q[1], *prep(MZ[i], IT[i], pmz))
                if b is None or s > b[0]: b = (round(s, 4), k)
            cs.append(b)
        w = rank_isdb(a, pmz, specs)
        rec['adducts'][a] = dict(n_spec=len(specs), tims=int(len(dt) > 0), pmz=pmz, n_q_peaks=int(len(q[0])), cand=cs, n_window=len(w),
                                 window=[(x[0], round(x[1], 4), x[2], x[3], int(any(x[0] == c or c in ALT.get(x[0], ()) for c in COH[m]['keys']))) for x in w[:10]])
    OUT[m] = rec
    if n % 100 == 0: log('cohort', n, '/', len(mols))
json.dump(OUT, open('/kaggle/working/isdb2_cohort.json', 'w'))
cov = [np.mean([x is not None for x in r['adducts'][a]['cand']]) for r in OUT.values() for a in r['adducts']]
log('molecules with a usable adduct', sum(bool(r['adducts']) for r in OUT.values()), 'of', len(OUT), '| mean share of list candidates with an in-silico spectrum', round(float(np.mean(cov)), 3) if cov else None)
log('ISDB2 DONE')
'''
def make(smoke):
    code = CODE.replace('__SMOKE__', str(smoke)).replace('__B85__', B85); ast.parse(code)
    return {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
            "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
json.dump(make(1), open('experiment/ISDB2S_smoke.ipynb', 'w')); json.dump(make(0), open('experiment/ISDB2.ipynb', 'w'))
json.dump({"datasetDataSources": ["hemantkumarbk/isdb-np-insilico-msms-library", "metric/rdkit-2026-3-3-wheel", "ahmedberatozer/casmi26-v2-pool"],
           "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"]}, open('experiment/sources_ISDB2.json', 'w'))
print('ok isdb1', os.path.getsize('experiment/ISDB2.ipynb'))
