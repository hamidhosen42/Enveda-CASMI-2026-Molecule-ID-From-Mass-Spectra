"""Build the XLIB kernel (CPU): extra experimental reference spectra for a rank-1 library overlay (forum hint 1, 12-13).

Sources (public Kaggle datasets, licence as stated on each dataset page / per row):
  yehudaitkin/casmi-zenodo-top128-novel-spectra   CC BY 4.0   (Zenodo 10.5281/zenodo.20042904, GNPS + MassSpecGym)
  arsen123/casmi26-fraghub-novel-refs             CC BY 4.0   (FragHub March 2026, Zenodo 18888110, CC BY 4.0)
  sergiomalv/casmi-open-msms-spectra              CC BY-SA 4.0 (MassBank, GNPS2, MultiMS2; per-row licence)
  aryanawasthiteykik/casmi26-gnps-community-cc0   CC0         (GNPS community libraries, NIST14 matches dropped by its author)
  develuse/casmi26-own-extclean-primary           CC BY-SA 4.0 (MassBank 2026.11 + GNPS MULTIPLEX, NIST-free per manifest)
Rows whose source / library name contains nist, isdb, in-silico or predicted are dropped (no NIST, experimental spectra only).

Output /kaggle/working/xlib/: deploy library = spectra of structures whose InChIKey-14 is NOT in train.parquet
  keys.npy S14, pol.npy int8 (1 pos / 0 neg), pmz.npy float64, mono.npy float64 (monoisotopic mass of the structure), src.npy int8,
  off.npy int64, mz.npy / it.npy float32 (base-peak normalised, top 150 peaks >= 0.5 %), key_smiles.tsv, manifest.json
and xlib_cohort.json: for the 516 cohort-C molecules, the best matches over the full library (train structures included, flagged), to
measure the false-fire rate (novel structures only: every hit is wrong by construction) and the cross-instrument hit rate.
usage: python work/xlib/build_xlib.py -> experiment/XLIB.ipynb, experiment/sources_XLIB.json
"""
import json
ORDER = sorted(json.load(open('work/isdbw/ins_expected.json'))['order'])
code = r'''import glob, json, os, re, subprocess, sys, time, collections
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
T0 = time.time()
def log(*a): print(f'[xlib {time.time() - T0:5.0f}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
try:
    import rdkit
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', find('rdkit-2026.3.3-*cp313*.whl')[0]], check=True)
from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors
RDLogger.DisableLog('rdApp.*')
COHORT = set(json.loads(__COHORT__))
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
TRAIN = {k for k in pq.read_table(TR[0], columns=['inchikey14']).column(0).unique().to_pylist() if isinstance(k, str)}
log('train structures', len(TRAIN), 'cohort', len(COHORT))
APEX = set(pq.read_table(find('ext_meta.parquet')[0], columns=['inchikey14']).column(0).to_pylist())
APEX |= {str(k)[:14] for k in pq.read_table([q for q in find('spectra.parquet') if 'massbank' in q.lower()][0], columns=['inchikey']).column(0).to_pylist() if isinstance(k, str)}
log('APEX library structures (XR5 already searches them at its c17 stage):', len(APEX))
TRAIN = TRAIN | APEX            # deploy library = structures in neither train.parquet nor the APEX libraries (cohort structures are kept for the measurement)
BAD = re.compile(r'nist|isdb|in[-_ ]?silico|predict|metaboanalyst', re.I)   # FragHub's MetaboAnalyst rows are rule-based in-silico spectra (checked 12-13: templated intensities, identical fragments across adducts)
TOPK, FLOOR, MINPK = 150, 0.005, 4

def clean(mz, it):
    mz = np.asarray(mz, np.float64); it = np.asarray(it, np.float64)
    if mz.ndim != 1 or len(mz) != len(it) or len(mz) < MINPK: return None
    ok = np.isfinite(mz) & np.isfinite(it) & (it > 0) & (mz > 0)
    mz, it = mz[ok], it[ok]
    if len(mz) < MINPK: return None
    it = it / it.max(); ok = it >= FLOOR; mz, it = mz[ok], it[ok]
    if len(mz) > TOPK:
        o = np.argsort(-it)[:TOPK]; mz, it = mz[o], it[o]
    if len(mz) < MINPK: return None
    o = np.argsort(mz)
    return mz[o].astype(np.float32), it[o].astype(np.float32)

REC = dict(key=[], smi=[], pol=[], pmz=[], src=[], lic=[], mz=[], it=[])
STAT = collections.OrderedDict()
def add(name, lic, keys, smis, pols, pmzs, srcs, peaks, lics=None):
    n0 = len(REC['key']); c = collections.Counter()
    for i in range(len(keys)):
        k, s = keys[i], smis[i]
        c['rows'] += 1
        if not isinstance(k, str) or len(k) != 14 or not isinstance(s, str) or not s: c['no_key_or_smiles'] += 1; continue
        if (k in TRAIN) and (k not in COHORT): c['train_structure_skipped'] += 1; continue
        if BAD.search(str(srcs[i])): c['nist_or_insilico_dropped'] += 1; continue
        p = pols[i]
        if p not in (0, 1) or not np.isfinite(pmzs[i]) or pmzs[i] <= 0: c['no_polarity_or_mz'] += 1; continue
        pk = clean(*peaks(i))
        if pk is None: c['too_few_peaks'] += 1; continue
        REC['key'].append(k); REC['smi'].append(s); REC['pol'].append(p); REC['pmz'].append(float(pmzs[i])); REC['src'].append(name + ':' + str(srcs[i]))
        REC['lic'].append(lic if lics is None else str(lics[i])); REC['mz'].append(pk[0]); REC['it'].append(pk[1]); c['kept'] += 1
    STAT[name] = dict(c, kept_structures=len(set(REC['key'][n0:])), licence=lic); log(name, STAT[name])
def polof(a):
    a = str(a).strip().lower()
    if a in ('positive', 'pos', '+', 'p'): return 1
    if a in ('negative', 'neg', '-', 'n'): return 0
    return 1 if a.endswith('+') else (0 if a.endswith('-') else -1)
def keep_tbl(path, keycol, cols):
    t = pq.read_table(path, columns=cols)
    k = t.column(keycol).cast(pa.string())
    m = pc.or_(pc.invert(pc.is_in(k, value_set=pa.array(sorted(TRAIN)))), pc.is_in(k, value_set=pa.array(sorted(COHORT))))
    t = t.filter(pc.fill_null(m, False)); log(os.path.basename(path), 'rows kept for parsing', t.num_rows)
    return t.to_pandas()

# 1 zenodo top128 novel
d = keep_tbl(find('novel.parquet')[0], 'inchikey14', ['inchikey14', 'smiles', 'precursor_mz', 'adduct', 'mzs', 'intensities', 'source'])
add('zenodo128', 'CC BY 4.0', d.inchikey14.values, d.smiles.values, [polof(a) for a in d.adduct], d.precursor_mz.values, d.source.values,
    lambda i, d=d: (d.mzs.values[i], d.intensities.values[i]))
# 2 fraghub novel refs
mp = [p for p in find('meta.parquet') if 'fraghub' in p][0]
d = pd.read_parquet(mp); z = np.load(os.path.join(os.path.dirname(mp), 'peaks.npz')); fo, fm, fi = z['offsets'], z['flat_mz'], z['flat_it']
log('fraghub sources', dict(d.source.value_counts().head(20)))
add('fraghub', 'CC BY 4.0', d.inchikey14.values, d.smiles.values, [polof(a) for a in d.ionmode], d.precursor_mz.values.astype(float), d.source.values,
    lambda i: (fm[fo[i]:fo[i + 1]], fi[fo[i]:fo[i + 1]]))
del z, fm, fi
# 3 open msms (MassBank, GNPS2, MultiMS2)
d = keep_tbl(find('public_spectra.parquet')[0], 'inchikey14', ['inchikey14', 'smiles', 'ionization_mode', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities', 'source', 'library', 'licence', 'clean'])
d = d[d.clean.astype(bool)].reset_index(drop=True)
add('openmsms', 'per row', d.inchikey14.values, d.smiles.values, [polof(a) for a in d.ionization_mode], d.precursor_mz.values, (d.source.astype(str) + '/' + d.library.astype(str)).values,
    lambda i, d=d: (d.ms2_mzs.values[i], d.ms2_normalized_intensities.values[i]), lics=d.licence.values)
# 4 GNPS community CC0
d = keep_tbl(find('gnps_cc0_trainschema.parquet')[0], 'inchikey14', ['inchikey14', 'normalized_smiles', 'ionization_mode', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities', 'library'])
add('gnpscc0', 'CC0', d.inchikey14.values, d.normalized_smiles.values, [polof(a) for a in d.ionization_mode], d.precursor_mz.values, d.library.values,
    lambda i, d=d: (d.ms2_mzs.values[i], d.ms2_normalized_intensities.values[i]))
# 5 develuse extclean primary (MassBank 2026.11 + GNPS MULTIPLEX)
sp = [p for p in find('spectra.parquet') if 'extclean' in p][0]
d = keep_tbl(sp, 'inchikey14', ['inchikey14', 'smiles', 'ion_mode', 'precursor_mz', 'mz', 'intensity', 'source', 'licence'])
add('extclean', 'per row', d.inchikey14.values, d.smiles.values, [polof(a) for a in d.ion_mode], d.precursor_mz.values, d.source.values,
    lambda i, d=d: (d.mz.values[i], d.intensity.values[i]), lics=d.licence.values)
del d
N = len(REC['key']); log('records', N, 'structures', len(set(REC['key'])))

# monoisotopic mass of each structure (first SMILES of a key); unparsable -> dropped
k2s = {}
for k, s in zip(REC['key'], REC['smi']): k2s.setdefault(k, s)
k2m, k2can = {}, {}
for k, s in k2s.items():
    m = Chem.MolFromSmiles(s)
    if m is None: continue
    try:
        if Chem.MolToInchiKey(m)[:14] != k: k2can[k] = False; continue          # the SMILES must give the row's key
    except Exception: continue
    k2m[k] = float(Descriptors.ExactMolWt(m)); k2can[k] = True
log('structures with a SMILES matching its key', len(k2m), 'of', len(k2s))
keep = np.array([k in k2m for k in REC['key']])
key = np.array(REC['key'], dtype='S14')[keep]; pol = np.array(REC['pol'], np.int8)[keep]; pmz = np.array(REC['pmz'], np.float64)[keep]
srcn = sorted(set(REC['src'])); sidx = {s: i for i, s in enumerate(srcn)}
src = np.array([sidx[s] for s in REC['src']], np.int16)[keep]; lic = np.array(REC['lic'], dtype=object)[keep]
MZ = [x for x, o in zip(REC['mz'], keep) if o]; IT = [x for x, o in zip(REC['it'], keep) if o]
mono = np.array([k2m[k.decode()] for k in key]); intrain = np.array([k.decode() in TRAIN for k in key])
# exact duplicates (same key, polarity, precursor to 0.01, same peak count and first/last m/z) -> keep the first
sig = {}; dup = np.zeros(len(key), bool)
for i in range(len(key)):
    g = (key[i], int(pol[i]), round(float(pmz[i]), 2), len(MZ[i]), float(MZ[i][0]), float(MZ[i][-1]), round(float(IT[i].sum()), 3))
    if g in sig: dup[i] = True
    else: sig[g] = i
log('exact duplicates dropped', int(dup.sum()))
sel = ~dup
key, pol, pmz, src, lic, mono, intrain = key[sel], pol[sel], pmz[sel], src[sel], lic[sel], mono[sel], intrain[sel]
MZ = [x for x, o in zip(MZ, sel) if o]; IT = [x for x, o in zip(IT, sel) if o]
log('library rows', len(key), '| novel rows', int((~intrain).sum()), 'novel structures', len(set(key[~intrain])), '| cohort-structure rows', int(intrain.sum()))

# ---------------- search helpers (the notebook cell uses the same prep / cosine)
def prep(mz, it, pmz_):
    mz = np.asarray(mz, float); it = np.asarray(it, float); ok = (mz < pmz_ - 1.5) & (it > 0)
    mz, it = mz[ok], it[ok]
    if len(mz) == 0: return mz, it
    it = np.sqrt(it / it.max()); o = np.argsort(mz)
    return mz[o], it[o]
def cosn(qmz, qi, cmz, ci, tol=0.01):
    if len(qmz) == 0 or len(cmz) == 0: return 0.0, 0
    j = np.clip(np.searchsorted(cmz, qmz), 1, len(cmz) - 1) if len(cmz) > 1 else np.zeros(len(qmz), dtype=int)
    if len(cmz) > 1: j = np.where(np.abs(cmz[j - 1] - qmz) <= np.abs(cmz[j] - qmz), j - 1, j)
    ok = np.abs(cmz[j] - qmz) <= tol
    if not ok.any(): return 0.0, 0
    best = {}
    for jj, p in zip(j[ok], (qi * ci[j])[ok]):
        if p > best.get(jj, 0.0): best[jj] = p
    return float(sum(best.values()) / (np.linalg.norm(qi) * np.linalg.norm(ci) + 1e-12)), len(best)
SHIFT = {'[M+H]+': 1.007276, '[M+Na]+': 22.989218, '[M+NH4]+': 18.033823, '[M+K]+': 38.963158, '[M-H2O+H]+': -17.003289, '[M-2H2O+H]+': -35.013854, '[M]+': -0.000549,
         '[M-H]-': -1.007276, '[M+Cl]-': 34.969402, '[M+HCOO]-': 44.998204, '[M+CH2O2-H]-': 44.998204, '[M+FA-H]-': 44.998204, '[M-H2O-H]-': -19.017841, '[M+CH3COO]-': 59.013854}
TOL, PPM = 0.01, 15.0
TIMS_ONLY = True
IDX = {}
for p in (0, 1):
    ii = np.where(pol == p)[0]; o = np.argsort(pmz[ii], kind='stable'); IDX[p] = (ii[o], pmz[ii][o])

# ---------------- cohort C: best matches per molecule over the full library
cols = ['inchikey14', 'ingest_lib', 'instrument_type', 'adduct', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities']
coh = pd.read_parquet(TR[0], columns=cols, filters=[('inchikey14', 'in', sorted(COHORT))])
coh = coh[(coh.ingest_lib != 'enveda-180') & coh.adduct.isin(list(SHIFT))]
log('cohort rows with a supported adduct', len(coh), 'molecules', coh.inchikey14.nunique(), dict(coh.adduct.value_counts().head(12)))
OUT = {}; npair = 0
for m, d in coh.groupby('inchikey14'):
    best = {}; nq = 0; tims = 0
    for a, da in d.groupby('adduct'):
        dt = da[da.instrument_type == 'timsTOF']
        if TIMS_ONLY and not len(dt): continue                                # public-library query spectra can be the library's own records
        use = dt if len(dt) else da
        tims += int(len(dt) > 0)
        p = 1 if a.endswith('+') else 0
        ii, pp = IDX[p]
        for r in use.head(8).itertuples():
            q = prep(r.ms2_mzs, r.ms2_normalized_intensities, float(r.precursor_mz))
            if len(q[0]) < MINPK: continue
            nq += 1
            lo, hi = np.searchsorted(pp, r.precursor_mz - TOL), np.searchsorted(pp, r.precursor_mz + TOL, 'right')
            for j in ii[lo:hi]:
                if abs(mono[j] + SHIFT[a] - r.precursor_mz) > PPM * 1e-6 * r.precursor_mz: continue
                c = prep(MZ[j], IT[j], float(r.precursor_mz)); npair += 1
                v, n = cosn(q[0], q[1], c[0], c[1])
                k = key[j].decode(); b = best.get(k)
                if n >= MINPK and (b is None or v > b[0]): best[k] = (round(v, 4), n, srcn[src[j]], bool(intrain[j]), a)
    top = sorted(best.items(), key=lambda kv: -kv[1][0])[:15]
    OUT[m] = dict(n_query=nq, timstof=bool(tims), n_keys=len(best), truth=list(best[m]) if m in best else None, top=[[k] + list(v) for k, v in top])
log('cohort search done: molecules', len(OUT), 'pairs scored', npair)
novel_fp = {t: sum(any((not e[4]) and e[0] != m and e[1] >= t for e in v['top']) for m, v in OUT.items()) for t in (0.6, 0.7, 0.75, 0.8, 0.85, 0.9)}
log('FALSE fires on novel structures (cohort molecules with a novel-structure hit >= t):', novel_fp, 'of', len(OUT), '| timsTOF queries only:', TIMS_ONLY)
for kmin in (4, 6, 8, 10):
    fp = {t: sum(any((not e[4]) and e[0] != m and e[1] >= t and e[2] >= kmin for e in v['top']) for m, v in OUT.items()) for t in (0.7, 0.75, 0.8, 0.85, 0.9)}
    tp = {t: sum(bool(v['truth']) and v['truth'][0] >= t and v['truth'][1] >= kmin for m, v in OUT.items()) for t in (0.7, 0.75, 0.8, 0.85, 0.9)}
    log('kmin', kmin, '| molecules with a FALSE novel hit', fp, '| molecules whose TRUTH matches', tp, '| truth in library', sum(bool(v['truth']) for v in OUT.values()), 'of', len(OUT))
for name, f in (('timsTOF queries', lambda v: v['timstof']), ('other queries', lambda v: not v['timstof'])):
    vs = [(m, v) for m, v in OUT.items() if f(v)]; wt = [(m, v) for m, v in vs if v['truth']]
    for t in (0.7, 0.8, 0.9):
        fire = [(m, v) for m, v in vs if v['top'] and v['top'][0][1] >= t]
        log(name, 'n', len(vs), 'truth in library', len(wt), '| t', t, 'fires', len(fire), 'top hit = truth', sum(v['top'][0][0] == m for m, v in fire))

# ---------------- write the deploy library (novel structures only)
os.makedirs('/kaggle/working/xlib', exist_ok=True); os.chdir('/kaggle/working/xlib')
json.dump(OUT, open('xlib_cohort.json', 'w'))
nv = np.where(~intrain)[0]; o = nv[np.argsort(pmz[nv], kind='stable')]
cnt = np.array([len(MZ[i]) for i in o], np.int64); off = np.zeros(len(o) + 1, np.int64); off[1:] = np.cumsum(cnt)
np.save('keys.npy', key[o]); np.save('pol.npy', pol[o]); np.save('pmz.npy', pmz[o]); np.save('mono.npy', mono[o]); np.save('src.npy', src[o]); np.save('off.npy', off)
np.save('mz.npy', np.concatenate([MZ[i] for i in o])); np.save('it.npy', np.concatenate([IT[i] for i in o]))
ks = sorted({key[i].decode() for i in o})
with open('key_smiles.tsv', 'w') as h:
    for k in ks: h.write(k + '\t' + k2s[k] + '\n')
man = dict(built=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), rows=int(len(o)), structures=len(ks), peaks=int(off[-1]), sources=srcn,
           rows_by_source=dict(collections.Counter(srcn[s].split(':')[0] for s in src[o])), rows_by_licence=dict(collections.Counter(str(x) for x in lic[o])),
           rows_by_polarity=dict(pos=int((pol[o] == 1).sum()), neg=int((pol[o] == 0).sum())), parse=STAT, filters=dict(topk=TOPK, floor=FLOOR, min_peaks=MINPK, dropped_names=BAD.pattern),
           false_fires_cohort=novel_fp, missing_values=dict(key=int((key[o] == b'').sum()), pmz_nan=int(np.isnan(pmz[o]).sum()), mono_nan=int(np.isnan(mono[o]).sum())),
           split_leakage='every structure is absent from train.parquet (InChIKey-14); no competition test data used')
json.dump(man, open('manifest.json', 'w'), indent=1, default=str)
log('XLIB DONE', json.dumps({k: man[k] for k in ('rows', 'structures', 'peaks', 'rows_by_source', 'rows_by_licence', 'rows_by_polarity', 'missing_values')}, default=str))
for f in sorted(os.listdir('.')): print(f, round(os.path.getsize(f) / 1e6, 1), 'MB')
'''.replace('__COHORT__', json.dumps(json.dumps(ORDER)))
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': code}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}, 'nbformat': 4, 'nbformat_minor': 4}
json.dump(nb, open('experiment/XLIB.ipynb', 'w'))
json.dump({"datasetDataSources": ["metric/rdkit-2026-3-3-wheel", "taeyangg4/casmi26-extlib-gnps-full", "samartalwar/casmi-2026-spectral-library-massbankharmonized", "yehudaitkin/casmi-zenodo-top128-novel-spectra", "arsen123/casmi26-fraghub-novel-refs",
                                  "sergiomalv/casmi-open-msms-spectra", "aryanawasthiteykik/casmi26-gnps-community-cc0", "develuse/casmi26-own-extclean-primary"],
           "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"], "kernelDataSources": []}, open('experiment/sources_XLIB.json', 'w'))
compile(code, 'xlib', 'exec'); print('wrote experiment/XLIB.ipynb', len(code), 'chars')
