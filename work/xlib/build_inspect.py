"""CPU kernel: schemas of the extra reference-spectrum datasets (forum hint 1) before building the XLIB library."""
import json
code = r'''import glob, json, os
import numpy as np, pandas as pd, pyarrow.parquet as pq
for p in sorted(glob.glob('/kaggle/input/**/*', recursive=True)):
    if os.path.isfile(p) and 'enveda' not in p.lower(): print(round(os.path.getsize(p) / 1e6, 1), 'MB', p)
def show(p, n=2):
    f = pq.ParquetFile(p); print('\n==', p, '| rows', f.metadata.num_rows); print(f.schema_arrow)
    d = f.read_row_group(0).slice(0, 2000).to_pandas()
    for c in d.columns:
        v = d[c].iloc[0]
        print('  ', c, '|', repr(v)[:150] if not hasattr(v, '__len__') or isinstance(v, str) else (type(v).__name__, len(v), repr(list(v)[:4])[:120]))
    for c in d.columns:
        if d[c].dtype == object and isinstance(d[c].iloc[0], str) and d[c].nunique() <= 60: print('   values', c, dict(d[c].value_counts().head(15)))
    return d
for p in sorted(glob.glob('/kaggle/input/**/*.parquet', recursive=True)):
    if 'enveda' in p.lower() or 'competition' in p.lower(): continue
    try: show(p)
    except Exception as e: print('ERR', p, repr(e)[:300])
for p in sorted(glob.glob('/kaggle/input/**/peaks.npz', recursive=True)):
    z = np.load(p, allow_pickle=False); print('\n==', p); [print('  ', k, z[k].shape, z[k].dtype, z[k][:6]) for k in z.files]
for p in sorted(glob.glob('/kaggle/input/**/*.json', recursive=True)) + sorted(glob.glob('/kaggle/input/**/README.md', recursive=True)):
    if 'enveda' in p.lower(): continue
    print('\n==', p); print(open(p).read()[:2500])
'''
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': code}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}, 'nbformat': 4, 'nbformat_minor': 4}
json.dump(nb, open('experiment/XLIB_inspect.ipynb', 'w'))
json.dump({"datasetDataSources": ["yehudaitkin/casmi-zenodo-top128-novel-spectra", "arsen123/casmi26-fraghub-novel-refs", "sergiomalv/casmi-open-msms-spectra",
                                  "aryanawasthiteykik/casmi26-gnps-community-cc0", "develuse/casmi26-own-extclean-primary"],
           "competitionDataSources": [], "kernelDataSources": []}, open('experiment/sources_XLIBI.json', 'w'))
compile(code, 'x', 'exec'); print('ok')
