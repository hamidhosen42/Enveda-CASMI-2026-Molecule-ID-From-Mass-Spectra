"""CPU kernel: are FragHub's MetaboAnalyst rows experimental or in-silico? Per source: rows, structures, rows per structure per
polarity (CFM-ID style predictions come as 3 energies per structure), peaks, share of structures new vs train + APEX libraries."""
import json
code = r'''import glob, os, collections
import numpy as np, pandas as pd, pyarrow.parquet as pq
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
known = {k for k in pq.read_table(TR[0], columns=['inchikey14']).column(0).unique().to_pylist() if isinstance(k, str)}
known |= set(pq.read_table(find('ext_meta.parquet')[0], columns=['inchikey14']).column(0).to_pylist())
known |= {str(k)[:14] for k in pq.read_table([q for q in find('spectra.parquet') if 'massbank' in q.lower()][0], columns=['inchikey']).column(0).to_pylist() if isinstance(k, str)}
mp = [p for p in find('meta.parquet') if 'fraghub' in p][0]
d = pd.read_parquet(mp); z = np.load(os.path.join(os.path.dirname(mp), 'peaks.npz')); off = z['offsets']; mz = z['flat_mz']; it = z['flat_it']
d['src'] = d.source.str.replace(r'_(POS|NEG).*', '', regex=True).str.replace(r'\d{8}_', '', regex=True)
d['new'] = ~d.inchikey14.isin(known)
for s, g in sorted(d.groupby('src'), key=lambda t: -len(t[1]))[:14]:
    rps = g.groupby(['inchikey14', 'ionmode']).size()
    i = g.index.values[:3000]
    dec = np.array([np.mean([len(('%.6f' % v).rstrip('0').split('.')[1]) for v in mz[off[k]:off[k + 1]][:20]]) for k in i])
    top = np.array([float(np.sort(it[off[k]:off[k + 1]])[-1]) if off[k + 1] > off[k] else np.nan for k in i])
    eq = np.array([len(np.unique(np.round(it[off[k]:off[k + 1]], 4))) / max(1, off[k + 1] - off[k]) for k in i])
    print(f'{s[:34]:34s} rows {len(g):7d} structures {g.inchikey14.nunique():7d} new {g[g.new].inchikey14.nunique():7d} | rows/structure/pol '
          f'{dict(rps.value_counts().head(4))} | median peaks {int(g.npeaks.median())} | mean m/z decimals {dec.mean():.2f} | distinct-intensity share {np.nanmean(eq):.2f}')
ma = d[d.src.str.contains('Metaboanalyst', case=False)]
print('\nMetaboAnalyst sample (first 3 structures with 3 rows in one polarity):')
for (k, pmode), g in ma.groupby(['inchikey14', 'ionmode']):
    if len(g) != 3: continue
    for r in g.itertuples():
        a, b = off[r.Index], off[r.Index + 1]
        print(' ', k, pmode, round(float(r.precursor_mz), 4), r.npeaks, [round(float(x), 5) for x in mz[a:b][:8]], [round(float(x), 3) for x in it[a:b][:8]])
    k_ = locals().setdefault('_n', 0) + 1; _n = k_
    if _n >= 3: break
'''
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': code}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}, 'nbformat': 4, 'nbformat_minor': 4}
json.dump(nb, open('experiment/XLIB_fhsrc.ipynb', 'w'))
json.dump({"datasetDataSources": ["arsen123/casmi26-fraghub-novel-refs", "taeyangg4/casmi26-extlib-gnps-full", "samartalwar/casmi-2026-spectral-library-massbankharmonized"],
           "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"], "kernelDataSources": []}, open('experiment/sources_XLIBF.json', 'w'))
compile(code, 'c', 'exec'); print('ok')
