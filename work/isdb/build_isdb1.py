"""ISDB1 (CPU measurement, no submission): how much can the ISDB-LOTUS in-silico library (CFM-ID 4 spectra of 149k LOTUS natural
products; hemantkumarbk/isdb-np-insilico-msms-library, CC BY 4.0, host: "CFM ID 4 is fine", thread 743774) add to XR5?
Labelled side: timsTOF train molecules + cohort C (FPNet fold-0 lists). Test side (no labels): how often the best in-silico match is
outside the XR5 top 25. usage: .venv/bin/python work/isdb/build_isdb1.py  -> experiment/ISDB1.ipynb, ISDB1S_smoke.ipynb, sources"""
import ast, base64, json, lzma, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
AB = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
DEV = set(json.load(open('experiment/runs/ABCV/abcv_scores.json'))['scores'])
COH = {m: dict(keys=a['keys'][:25], truth=a['truth'], group=a['group'], dev=int(m in DEV), fp=[round(float(x), 3) for x in a['fp'][:25]]) for m, a in AB.items()}
SUB = open('experiment/runs/XR5_submit/submission.csv').read()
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
# ---------------- labelled side: train
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
cols = ['inchikey14', 'ingest_lib', 'instrument_type', 'adduct', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities']
tims = pd.read_parquet(TR[0], columns=cols, filters=[('instrument_type', '==', 'timsTOF')])
coh = pd.read_parquet(TR[0], columns=cols, filters=[('inchikey14', 'in', sorted(COH))])
log('train timsTOF rows', len(tims), 'molecules', tims.inchikey14.nunique(), 'libs', tims.groupby('ingest_lib').inchikey14.nunique().to_dict(), '| cohort rows', len(coh))
tr = pd.concat([tims.assign(src='tims'), coh[coh.ingest_lib != 'enveda-180'].assign(src='coh')]).drop_duplicates(subset=['inchikey14', 'adduct', 'precursor_mz', 'ingest_lib', 'instrument_type', 'src'] , keep='first') if False else pd.concat([tims.assign(src='tims'), coh[coh.ingest_lib != 'enveda-180'].assign(src='coh')])
tr = tr[tr.adduct.isin(list(POL))]
ISK = (set(isdb.inchikey14) | set(KF)) - {''}
log('key14 self-test', key14('CCO'), key14('OC1=CC=CC=N1'), 'rdkit', __import__('rdkit').__version__)
def run_set(df, name, cap):
    rows = []; mols = sorted(df.inchikey14.unique()); rng = np.random.default_rng(0)
    if len(mols) > cap: mols = sorted(rng.choice(mols, cap, replace=False))
    g = dict(tuple(df[df.inchikey14.isin(mols)].groupby('inchikey14')))
    for n, m in enumerate(mols):
        d = g[m]; a = d.adduct.value_counts().index[0]; d = d[d.adduct == a]
        pmz = float(np.median(d.precursor_mz)); specs = list(zip(d.ms2_mzs.values, d.ms2_normalized_intensities.values))[:8]
        r = rank_isdb(a, pmz, specs)
        pos = next((i + 1 for i, x in enumerate(r) if same(m, x[0])), 0)
        rows.append(dict(m=m, set=name, lib='|'.join(sorted(set(map(str, d.ingest_lib)))), adduct=a, n_spec=len(specs), n_cand=len(r), truth_in_isdb=int(m in ISK), truth_rank=pos,
                         cos_truth=(r[pos - 1][1] if pos else None), top=[(x[0], round(x[1], 4), x[2]) for x in r[:5]]))
        if n % 500 == 0: log(name, n, '/', len(mols))
    return rows
LAB = run_set(tr[(tr.src == 'tims') & (tr.ingest_lib == 'enveda-np-examples')], 'tims', 40 if SMOKE else 4000) + run_set(tr[tr.src == 'coh'], 'coh', 30 if SMOKE else 600)
def summ(rows, title):
    n = len(rows); cov = [x for x in rows if x['truth_in_isdb']]; inw = [x for x in rows if x['truth_rank']]
    if not n: return
    rk = np.array([x['truth_rank'] for x in inw]) if inw else np.zeros(0)
    log(f'{title}: molecules {n} | truth in library {len(cov)} ({len(cov) / n:.1%}) | truth in 10 ppm window {len(inw)} | median window size {np.median([x["n_cand"] for x in rows]):.0f}'
        + (f' | of those in window: top1 {np.mean(rk == 1):.3f} top3 {np.mean(rk <= 3):.3f} top10 {np.mean(rk <= 10):.3f} MRR {np.mean(1 / rk):.3f}' if len(rk) else ''))
for name in ('tims', 'coh'):
    R = [x for x in LAB if x['set'] == name]; summ(R, name + ' all')
    for lib in sorted({x['lib'] for x in R}):
        if sum(x['lib'] == lib for x in R) >= 20: summ([x for x in R if x['lib'] == lib], f'{name} lib={lib}')
# precision of "the best in-silico match is the truth" by cosine threshold (all labelled molecules that have any candidate)
for name in ('tims', 'coh'):
    R = [x for x in LAB if x['set'] == name and x['top']]
    for thr in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7):
        F = [x for x in R if x['top'][0][1] >= thr]
        if F: log(f'{name} best match cos >= {thr}: fired {len(F)} of {len(R)} | best match is the truth {np.mean([same(x["m"], x["top"][0][0]) for x in F]):.3f}')
# cohort C: FPNet fold-0 top-25 lists (no pipeline stages) + in-silico best match
def rr(keys, t): return next((1.0 / (i + 1) for i, k in enumerate(keys) if k == t), 0.0)
CR = {x['m']: x for x in LAB if x['set'] == 'coh'}
for grp in ('np', 'hold', 'all'):
    M = [m for m in CR if grp == 'all' or COH[m]['group'] == grp]
    if not M: continue
    base = np.mean([rr(COH[m]['keys'], COH[m]['truth']) for m in M])
    log(f'cohort {grp}: n {len(M)} base MRR {base:.4f} | truth outside the list {sum(COH[m]["truth"] not in COH[m]["keys"] for m in M)}')
    for thr in (0.3, 0.4, 0.5, 0.6):
        for pol in ('insert2', 'insert3', 'promote2', 'promote1'):
            d = []; fired = fix = brk = 0
            for m in M:
                keys, t = COH[m]['keys'], COH[m]['truth']; x = CR[m]
                if not x['top'] or x['top'][0][1] < thr: d.append(0.0); continue
                c = next((k for k in keys if same(k, x['top'][0][0]) or k == x['top'][0][0]), None); ck = c or x['top'][0][0]
                is_truth = same(t, x['top'][0][0]) or ck == t
                new = None
                if c is None and pol in ('insert2', 'insert3'):
                    p = 1 if pol == 'insert2' else 2; new = keys[:p] + [t if is_truth else ck] + keys[p:]
                elif c is not None and keys.index(c) > 0 and pol in ('promote2', 'promote1'):
                    p = 1 if pol == 'promote2' else 0
                    if keys.index(c) > p: rest = [k for k in keys if k != c]; new = rest[:p] + [c] + rest[p:]
                if new is None: d.append(0.0); continue
                dd = rr(new[:25], t) - rr(keys, t); d.append(dd); fired += 1; fix += dd > 0; brk += dd < 0
            log(f'  cos >= {thr} {pol:9s}: fired {fired} better {fix} worse {brk} dMRR {np.mean(d):+.4f}')
json.dump(LAB, open('/kaggle/working/isdb1_train.json', 'w'))
# ---------------- test side (no labels): what would change in XR5
te = pd.read_parquet(find('test.parquet')[0])
sub = pd.read_csv(pd.io.common.StringIO(EMB['sub'])); SUBL = {r.molecule_id: str(r.smiles).split(';') for r in sub.itertuples()}
mids = sorted(te.molecule_id.unique()); mids = mids[:25] if SMOKE else mids
log('test molecules', len(mids), 'adduct rows', te.adduct.value_counts().to_dict())
TEST = []; g = dict(tuple(te.groupby('molecule_id')))
for n, m in enumerate(mids):
    d = g[m]; da = d[d.adduct.isin(list(POL))]
    if not len(da): TEST.append(dict(m=m, adduct=str(d.adduct.iloc[0]), skipped=1)); continue
    a = da.adduct.value_counts().index[0]; da = da[da.adduct == a]; pmz = float(np.median(da.precursor_mz))
    r = rank_isdb(a, pmz, list(zip(da.ms2_mzs.values, da.ms2_normalized_intensities.values))[:8])
    lk = [key14(s) for s in SUBL.get(m, [])]
    top = []
    for x in r[:5]:
        pos = next((i + 1 for i, k in enumerate(lk) if k == x[0] or k in ALT.get(x[0], ())), 0)
        top.append(dict(key=x[0], cos=round(x[1], 4), n=x[2], smiles=x[3], xr5_rank=pos, in_pool=(None if POOL is None else int(x[0] in POOL or bool(ALT.get(x[0], set()) & POOL)))))
    lead = next((round(x[1], 4) for x in r if lk and (lk[0] == x[0] or lk[0] in ALT.get(x[0], ()))), None)
    lead_pos = next((i + 1 for i, x in enumerate(r) if lk and (lk[0] == x[0] or lk[0] in ALT.get(x[0], ()))), 0)
    TEST.append(dict(m=m, adduct=a, pmz=pmz, n_cand=len(r), n_list_in_isdb=sum(bool(k) and k in ISK for k in lk), n_keys_ok=sum(bool(k) for k in lk), lead_cos=lead, lead_pos=lead_pos, top=top))
    if n % 100 == 0: log('test', n, '/', len(mids))
json.dump(TEST, open('/kaggle/working/isdb1_test.json', 'w'))
T = [x for x in TEST if not x.get('skipped')]
log('test: scored', len(T), 'skipped (other adducts)', len(TEST) - len(T), '| with any in-silico candidate', sum(x['n_cand'] > 0 for x in T),
    '| median window', float(np.median([x['n_cand'] for x in T])) if T else None, '| lists with >=1 XR5 candidate in the library', sum(x['n_list_in_isdb'] > 0 for x in T))
for thr in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7):
    F = [x for x in T if x['top'] and x['top'][0]['cos'] >= thr]
    r1 = sum(x['top'][0]['xr5_rank'] == 1 for x in F); r2 = sum(x['top'][0]['xr5_rank'] == 2 for x in F); rl = sum(x['top'][0]['xr5_rank'] > 2 for x in F)
    out = [x for x in F if x['top'][0]['xr5_rank'] == 0]
    log(f'test best match cos >= {thr}: {len(F)} molecules | XR5 rank 1: {r1} | rank 2: {r2} | ranks 3-25: {rl} | not in XR5 top 25: {len(out)}'
        + (f' (of these in our candidate pool: {sum(bool(x["top"][0]["in_pool"]) for x in out)})' if POOL is not None else ''))
log('test: XR5 leader is in the library window for', sum(x['lead_pos'] > 0 for x in T), 'molecules | it is the best in-silico match for', sum(x['lead_pos'] == 1 for x in T),
    '| keys ok per list (median)', float(np.median([x['n_keys_ok'] for x in T])) if T else None)
log('ISDB1 DONE')
'''
def make(smoke):
    code = CODE.replace('__SMOKE__', str(smoke)).replace('__B85__', B85); ast.parse(code)
    return {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
            "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
json.dump(make(1), open('experiment/ISDB1S_smoke.ipynb', 'w')); json.dump(make(0), open('experiment/ISDB1.ipynb', 'w'))
json.dump({"datasetDataSources": ["hemantkumarbk/isdb-np-insilico-msms-library", "metric/rdkit-2026-3-3-wheel", "ahmedberatozer/casmi26-v2-pool"],
           "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"]}, open('experiment/sources_ISDB1.json', 'w'))
print('ok isdb1', os.path.getsize('experiment/ISDB1.ipynb'))
