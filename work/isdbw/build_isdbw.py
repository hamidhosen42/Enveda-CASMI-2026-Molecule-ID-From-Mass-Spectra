"""ISDBW (CPU, no submission): (1) parse the ISDB v5 CFM-ID 4 energy-summed MGF files (LOTUS + Wikidata, positive + negative;
n10705013/casmi26-isdb-predicted-spectra = CC0 packaging of Zenodo 14887271, CC BY 4.0) into compact memory-mappable arrays
(/kaggle/working/isdbw/*.npy) for later use as a kernel data source, and (2) compute, for every candidate of the cohort C lists
(FPNet fold-0 top 25), the best cosine to its in-silico spectra (matched by standard InChIKey-14 of the candidate SMILES or by its
metric key), exactly as the ISDB2 kernel did with the LOTUS-only library -> /kaggle/working/isdbw_cohort.json (same layout).
usage: .venv/bin/python work/isdbw/build_isdbw.py [smoke]  -> experiment/ISDBW.ipynb (or ISDBWS_smoke.ipynb), sources"""
import ast, base64, json, lzma, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SMOKE = len(sys.argv) > 1 and sys.argv[1] == 'smoke'
AB = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
DEV = set(json.load(open('experiment/runs/ABCV/abcv_scores.json'))['scores'])
COH = {m: dict(keys=a['keys'][:25], smiles=a['smiles'][:25], truth=a['truth'], group=a['group'], dev=int(m in DEV)) for m, a in AB.items()}
B85 = base64.b85encode(lzma.compress(json.dumps(COH).encode())).decode()
CODE = r'''
import os, sys, glob, json, time, subprocess, base64, lzma
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
SMOKE = __SMOKE__
T0 = time.time()
def log(*a): print(f'[isdbw {time.time() - T0:6.0f}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
OUT = '/kaggle/working/isdbw'; os.makedirs(OUT, exist_ok=True)

def parse(path):
    """-> (keys S14, precursor m/z float32, mz float32, it float32, counts int32) for one MGF file (peaks stored as they are)."""
    from array import array
    keys, pm, cnt, mzs, its = [], array('f'), array('i'), array('f'), array('f')
    k, p_, nb, n = None, 0.0, 0, 0
    lim = 20000 if SMOKE else None
    with open(path, 'r', errors='replace') as h:
        for line in h:
            if line[:1].isdigit():
                p = line.split()
                if len(p) >= 2:
                    mzs.append(float(p[0])); its.append(float(p[1])); nb += 1
                continue
            if line.startswith('BEGIN IONS'):
                k, p_, start = None, 0.0, len(mzs); nb = 0
            elif line.startswith('END IONS'):
                if k and p_ > 0:
                    keys.append(k); pm.append(p_); cnt.append(nb); n += 1
                    if lim and n >= lim: break
                else:
                    del mzs[start:]; del its[start:]
            elif line.startswith('INCHIKEY='):
                k = line[9:23]
            elif line.startswith('PRECURSOR_MZ='):
                try: p_ = float(line[13:])
                except ValueError: p_ = 0.0
    return (np.array(keys, dtype='S14'), np.frombuffer(pm, dtype=np.float32).copy(), np.frombuffer(mzs, dtype=np.float32).copy(),
            np.frombuffer(its, dtype=np.float32).copy(), np.frombuffer(cnt, dtype=np.int32).copy())

files = find('isdb_*_energySum.mgf'); log('files', [os.path.basename(f) for f in files])
assert len(files) == 4, files
with ProcessPoolExecutor(4) as ex:
    parts = list(ex.map(parse, files))
pol = np.concatenate([np.full(len(p[0]), 1 if '_pos_' in f else 0, np.int8) for f, p in zip(files, parts)])
src = np.concatenate([np.full(len(p[0]), 1 if 'wikidata' in f else 0, np.int8) for f, p in zip(files, parts)])
keys = np.concatenate([p[0] for p in parts]); pmz_l = np.concatenate([p[1] for p in parts])
mz = np.concatenate([p[2] for p in parts]); it = np.concatenate([p[3] for p in parts])
cnt = np.concatenate([p[4] for p in parts]); off = np.zeros(len(cnt) + 1, np.int64); off[1:] = np.cumsum(cnt)
del parts
spec_id = np.repeat(np.arange(len(cnt), dtype=np.int64), cnt)
nfrag = np.bincount(spec_id, weights=((mz < pmz_l[spec_id] - 1.5) & (it > 0)).astype(np.float32), minlength=len(cnt)).astype(np.int32)
del spec_id
for n_, a in (('keys', keys), ('pol', pol), ('src', src), ('off', off), ('mz', mz), ('it', it), ('pmz', pmz_l), ('nfrag', nfrag)):
    np.save(os.path.join(OUT, n_ + '.npy'), a)
for f in files:
    sel = (src == (1 if 'wikidata' in f else 0)) & (pol == (1 if '_pos_' in f else 0))
    log(os.path.basename(f), 'spectra', int(sel.sum()), 'peaks', int(cnt[sel].sum()), '| with >= 1 fragment', int((nfrag[sel] >= 1).sum()),
        '| >= 3 fragments', int((nfrag[sel] >= 3).sum()), '| mean fragments', round(float(nfrag[sel].mean()), 1))
ok = nfrag >= 1
log('library spectra', len(keys), '| with >= 1 fragment', int(ok.sum()), '| unique keys (with fragments)', len(np.unique(keys[ok])),
    '| lotus keys', len(np.unique(keys[ok & (src == 0)])), '| wikidata keys', len(np.unique(keys[ok & (src == 1)])),
    '| both', len(np.intersect1d(keys[ok & (src == 0)], keys[ok & (src == 1)])), '| duplicate (key, polarity, source) rows',
    int(len(keys) - len(np.unique(np.char.add(np.char.add(keys, pol.astype('S1')), src.astype('S1'))))))
json.dump(dict(source='Zenodo 14887271 (ISDB v5, CFM-ID 4.4.7, energySum), packaged by n10705013/casmi26-isdb-predicted-spectra',
               licence='CC BY 4.0 (Zenodo); packaging CC0', files=[os.path.basename(f) for f in files], n_spectra=int(len(keys)), n_peaks=int(len(mz))),
          open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)

# ---------------- rdkit + keys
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
ROWS = {}
order = np.argsort(keys, kind='stable'); ks = keys[order]
def rows_of(k, p):
    if not k: return []
    kb = k.encode(); lo = np.searchsorted(ks, kb, 'left'); hi = np.searchsorted(ks, kb, 'right')
    r = order[lo:hi]; return [int(x) for x in r if pol[x] == p]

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
cols = ['inchikey14', 'ingest_lib', 'instrument_type', 'adduct', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities']
coh = pd.read_parquet(TR[0], columns=cols, filters=[('inchikey14', 'in', sorted(COH))])
coh = coh[coh.ingest_lib != 'enveda-180']
log('cohort rows', len(coh), 'molecules', coh.inchikey14.nunique())
mols = sorted(COH); mols = mols[:30] if SMOKE else mols
g = dict(tuple(coh.groupby('inchikey14'))); OUTC = {}; SK = {}
stat = dict(cand=0, cand_lib=0, cand_lib_lotus=0, truth=0, truth_lib=0, truth_lib_lotus=0)
for n, m in enumerate(mols):
    d = g.get(m); rec = dict(group=COH[m]['group'], dev=COH[m]['dev'], adducts={})
    if d is None: OUTC[m] = rec; continue
    for s in COH[m]['smiles']:
        if s not in SK: SK[s] = stdkey(s)
    for a, p in POL.items():
        da = d[d.adduct == a]
        if not len(da): continue
        dt = da[da.instrument_type == 'timsTOF']; use = dt if len(dt) else da
        pmz = float(np.median(use.precursor_mz)); specs = list(zip(use.ms2_mzs.values, use.ms2_normalized_intensities.values))[:8]
        q = merge(specs, pmz); cs, srcs = [], []
        for k, s in zip(COH[m]['keys'], COH[m]['smiles']):
            rr = sorted(set(rows_of(k, p)) | set(rows_of(SK[s], p)))
            b = None; bs = None
            for r in rr:
                if nfrag[r] < 1: continue
                cm = prep(mz[off[r]:off[r + 1]], it[off[r]:off[r + 1]], pmz)
                if len(cm[0]) == 0: continue
                v, nn = cos(q[0], q[1], *cm)
                if b is None or v > b[0]: b = (round(v, 4), nn); bs = int(src[r])
            cs.append(b); srcs.append(bs)
        rec['adducts'][a] = dict(n_spec=len(specs), tims=int(len(dt) > 0), pmz=pmz, n_q_peaks=int(len(q[0])), cand=cs, src=srcs)
    OUTC[m] = rec
    if n % 100 == 0: log('cohort', n, '/', len(mols))
json.dump(OUTC, open('/kaggle/working/isdbw_cohort.json', 'w'))
cov = [np.mean([x is not None for x in r['adducts'][a]['cand']]) for r in OUTC.values() for a in r['adducts']]
covl = [np.mean([s == 0 for s in r['adducts'][a]['src']]) for r in OUTC.values() for a in r['adducts']]
for gname in ('np dev', 'hold dev', 'confirm', 'all'):
    tr = [(r, COH[m]) for m, r in OUTC.items() if r['adducts'] and (gname == 'all' or r['group'] == gname)]
    has = []
    for r, c in tr:
        a = max(r['adducts'], key=lambda x: (r['adducts'][x]['tims'], r['adducts'][x]['n_spec']))
        has.append(c['truth'] in c['keys'] and r['adducts'][a]['cand'][c['keys'].index(c['truth'])] is not None)
    log('group', gname, '| molecules', len(tr), '| truth in list with an in-silico spectrum', round(float(np.mean(has)), 3) if has else None)
log('molecules with a usable adduct', sum(bool(r['adducts']) for r in OUTC.values()), 'of', len(OUTC),
    '| mean share of list candidates with an in-silico spectrum', round(float(np.mean(cov)), 3) if cov else None,
    '| best match from LOTUS', round(float(np.mean(covl)), 3) if covl else None)
log('ISDBW DONE')
'''
code = CODE.replace('__SMOKE__', str(SMOKE)).replace('__B85__', B85); ast.parse(code)
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
      "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
name = 'ISDBWS_smoke' if SMOKE else 'ISDBW'
json.dump(nb, open(f'experiment/{name}.ipynb', 'w'))
json.dump({"datasetDataSources": ["n10705013/casmi26-isdb-predicted-spectra", "metric/rdkit-2026-3-3-wheel"],
           "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"], "kernelDataSources": []}, open('experiment/sources_ISDBW.json', 'w'))
print('ok', name, os.path.getsize(f'experiment/{name}.ipynb'))
