"""APDIAG: APEX coverage diagnostic (CPU, no submission). Loads exactly the references APEX cell 27 loads (extlib Source A,
MassBank Source B), matches every test spectrum within 30 ppm + 0.002 Da with APEX's own cosine (tol 0.015) and also
tol 0.02, and writes every pair with cosine >= 0.6 to /kaggle/working/apdiag/pairs.parquet (molecule, ref structure,
ppm, cosine, matched peaks). Settings (window 10/15/20/30 ppm, K 3/4) are compared offline.
usage: python build_apdiag.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
name = 'APDIAG_apex_coverage'
code = r'''import glob, os, time, json
import numpy as np, pandas as pd
T0 = time.time(); inp = '/kaggle/input'; OUT = '/kaggle/working/apdiag'; os.makedirs(OUT, exist_ok=True)
def log(*a): print(f'[apdiag {time.time()-T0:6.0f}s]', *a, flush=True)
test_paths = sorted(glob.glob(inp + '/**/test.parquet', recursive=True), key=lambda p: ('mass-spectra' not in p.lower(), len(p)))
te = pd.read_parquet(test_paths[0]); log('test', test_paths[0], len(te), te.molecule_id.nunique())
queries = []
for r in te.itertuples(index=False):
    m = np.asarray(r.ms2_mzs, np.float64); it = np.asarray(r.ms2_normalized_intensities, np.float64); prec = float(r.precursor_mz)
    mode = 1 if 'pos' in str(getattr(r, 'ionization_mode', 'positive')).lower() else -1
    ok = (m > 0) & (it > 0) & (m <= prec + 0.5); m, it = m[ok], it[ok]; o = np.argsort(m)
    queries.append((str(r.molecule_id), str(r.adduct), mode, prec, m[o], it[o]))
refs = []
meta_hits = sorted(glob.glob(inp + '/**/ext_meta.parquet', recursive=True), key=len)
mz_hits = sorted(glob.glob(inp + '/**/ext_mz.npy', recursive=True), key=len); in_hits = sorted(glob.glob(inp + '/**/ext_in.npy', recursive=True), key=len)
mass_hits = sorted(glob.glob(inp + '/**/ext_mass.parquet', recursive=True), key=len)
meta_df = pd.read_parquet(meta_hits[0]); mz_all = np.load(mz_hits[0], mmap_mode='r'); in_all = np.load(in_hits[0], mmap_mode='r')
mass_df = pd.read_parquet(mass_hits[0]) if mass_hits else None
if mass_df is not None and 'exact_mass' in mass_df.columns:
    meta_df['exact_mass'] = mass_df['exact_mass'].values
    meta_df = meta_df[meta_df['exact_mass'].notna() & (meta_df['exact_mass'] > 0)].copy()
for idx, row in meta_df.iterrows():
    try:
        mode = 1 if 'pos' in str(row.get('ionization_mode', 'pos')).lower() else -1
        mz_p = np.asarray(mz_all[idx], np.float64); it_p = np.asarray(in_all[idx], np.float64); k = (mz_p > 0) & (it_p > 0)
        if k.sum() < 3: continue
        o = np.argsort(mz_p[k]); refs.append((mode, float(row['precursor_mz']), mz_p[k][o], it_p[k][o], str(row.get('inchikey14', '')), str(row['normalized_smiles']), 'A'))
    except Exception: continue
log('source A', len(refs))
mb_hits = sorted(glob.glob(inp + '/**/spectra.parquet', recursive=True), key=lambda p: ('massbank' not in p.lower(), len(p)))
if mb_hits and 'massbank' in mb_hits[0].lower():
    mb = pd.read_parquet(mb_hits[0], columns=['smiles', 'exact_mass', 'ion_mode', 'mzs', 'intensities', 'is_casmi_subset', 'inchikey'])
    mb = mb[(~mb.is_casmi_subset.astype(bool)) & mb.smiles.notna()]
    for row in mb.itertuples(index=False):
        try:
            mode = 1 if 'pos' in str(row.ion_mode).lower() else -1
            mz_p = np.asarray(row.mzs, np.float64); it_p = np.asarray(row.intensities, np.float64); k = (mz_p > 0) & (it_p > 0)
            if k.sum() < 3: continue
            o = np.argsort(mz_p[k]); refs.append((mode, float(row.exact_mass) + 1.007276 * mode, mz_p[k][o], it_p[k][o], str(row.inchikey)[:14], str(row.smiles), 'B'))
        except Exception: continue
log('refs total', len(refs))
order = np.argsort([r[1] for r in refs], kind='stable'); refs = [refs[i] for i in order]; P = np.array([r[1] for r in refs])
def cosine(qm, qi, rm, ri, tol):
    if len(qm) == 0 or len(rm) == 0: return 0.0, 0
    qa, ra = np.sqrt(qi), np.sqrt(ri); qa = qa / (np.linalg.norm(qa) + 1e-12); ra = ra / (np.linalg.norm(ra) + 1e-12)
    j0 = np.searchsorted(rm, qm - tol, 'left'); j1 = np.searchsorted(rm, qm + tol, 'right')
    pairs = sorted(((qa[i] * ra[j], i, j) for i in range(len(qm)) for j in range(j0[i], j1[i])), reverse=True)
    ui, uj, s, n = set(), set(), 0.0, 0
    for p, i, j in pairs:
        if i in ui or j in uj: continue
        ui.add(i); uj.add(j); s += p; n += 1
    return float(s), n
rows = []
for qi_, (mid, add, mode, prec, qm, qi) in enumerate(queries):
    tol = prec * 30e-6 + 0.002
    lo, hi = np.searchsorted(P, prec - tol, 'left'), np.searchsorted(P, prec + tol, 'right')
    for k in range(lo, hi):
        r = refs[k]
        if r[0] != mode: continue
        c15, n15 = cosine(qm, qi, r[2], r[3], 0.015)
        c20, n20 = cosine(qm, qi, r[2], r[3], 0.02)
        if max(c15, c20) >= 0.6:
            rows.append((mid, add, prec, (r[1] - prec) / prec * 1e6, abs(r[1] - prec), r[4], r[5], r[6], c15, n15, c20, n20))
    if qi_ % 200 == 0: log('queries', qi_, '/', len(queries), '| pairs', len(rows))
D = pd.DataFrame(rows, columns=['molecule_id', 'adduct', 'prec', 'ppm', 'da', 'ref_k14', 'ref_smiles', 'src', 'cos15', 'n15', 'cos20', 'n20'])
D.to_parquet(os.path.join(OUT, 'pairs.parquet'), index=False)
def best(ppm, K, col='cos15', ncol='n15', thr=0.80):
    w = D[(D.da <= D.prec * ppm * 1e-6 + 0.002) & (D[ncol] >= K) & (D[col] >= thr)]
    return set(w.molecule_id)
base = best(10, 4)
summ = dict(molecules=int(te.molecule_id.nunique()), refs=len(refs), pairs=len(D), base_10ppm_K4=len(base))
for ppm in (15, 20, 30):
    s = best(ppm, 4); summ[f'{ppm}ppm_K4'] = len(s); summ[f'{ppm}ppm_K4_new'] = len(s - base)
for K in (3,):
    s = best(10, K); summ['10ppm_K3'] = len(s); summ['10ppm_K3_new'] = len(s - base)
s = best(10, 4, 'cos20', 'n20'); summ['10ppm_tol0.02'] = len(s); summ['10ppm_tol0.02_new'] = len(s - base)
summ['seconds'] = round(time.time() - T0)
json.dump(summ, open(os.path.join(OUT, 'summary.json'), 'w'), indent=1); log(json.dumps(summ))
'''
compile(code, name, 'exec')
nb = dict(cells=[dict(cell_type='markdown', metadata={}, source=['# APEX coverage diagnostic (no submission)\n']),
                 dict(cell_type='code', execution_count=None, metadata={}, outputs=[], source=code.splitlines(True))],
          metadata=dict(kernelspec=dict(display_name='Python 3', language='python', name='python3')), nbformat=4, nbformat_minor=5)
json.dump(nb, open(os.path.join(PROJ, 'experiment', name + '.ipynb'), 'w'), indent=1)
json.dump(dict(datasetDataSources=['taeyangg4/casmi26-extlib-gnps-full', 'samartalwar/casmi-2026-spectral-library-massbankharmonized'],
               kernelDataSources=[], competitionDataSources=['enveda-CASMI26-molecule-id-mass-spectra']),
          open(os.path.join(PROJ, 'experiment', 'sources_' + name + '.json'), 'w'), indent=1)
print('wrote', name)
