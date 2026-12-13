"""CPU kernel: how many XLIB structures (kernel output hosen42/casmi26-xlib) are NOT already in the APEX libraries XR5 reads
(taeyangg4/casmi26-extlib-gnps-full ext_meta.parquet, samartalwar massbankharmonized spectra.parquet), per source and polarity."""
import json
code = r'''import glob, os, json, collections
import numpy as np, pandas as pd, pyarrow.parquet as pq
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
for p in find('*'):
    if os.path.isfile(p) and os.path.getsize(p) > 1e6: print(round(os.path.getsize(p) / 1e6, 1), 'MB', p)
apex = set()
for p in find('ext_meta.parquet') + [q for q in find('spectra.parquet') if 'massbank' in q.lower()]:
    f = pq.ParquetFile(p); cols = f.schema_arrow.names; print(p, f.metadata.num_rows, cols[:30])
    kc = [c for c in cols if c.lower() in ('inchikey14', 'ik14', 'inchikey_14')] or [c for c in cols if 'inchikey' in c.lower()]
    if not kc: print('  no key column'); continue
    k = pq.read_table(p, columns=[kc[0]]).column(0).to_pylist()
    ks = {str(x)[:14] for x in k if isinstance(x, str) and len(x) >= 14}
    print('  key column', kc[0], 'structures', len(ks)); apex |= ks
print('APEX structures', len(apex))
d = os.path.dirname(find('keys.npy')[0]); keys = np.load(os.path.join(d, 'keys.npy')); src = np.load(os.path.join(d, 'src.npy')); pol = np.load(os.path.join(d, 'pol.npy'))
man = json.load(open(os.path.join(d, 'manifest.json'))); srcn = man['sources']
ks = np.array([k.decode() for k in keys]); new = np.array([k not in apex for k in ks])
print('XLIB rows', len(ks), 'structures', len(set(ks)), '| rows new vs APEX', int(new.sum()), 'structures new vs APEX', len(set(ks[new])))
c = collections.Counter(); cs = collections.defaultdict(set)
for k, s, p, n in zip(ks, src, pol, new):
    name = srcn[s].split(':')[0]; c[(name, 'new' if n else 'in_apex', 'pos' if p == 1 else 'neg')] += 1
    if n: cs[name].add(k)
for k_, v in sorted(c.items()): print('  ', k_, v)
print('new structures by source', {k: len(v) for k, v in cs.items()})
json.dump(sorted(set(ks[new])), open('/kaggle/working/xlib_new_vs_apex.json', 'w'))
'''
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': code}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}, 'nbformat': 4, 'nbformat_minor': 4}
json.dump(nb, open('experiment/XLIB_cov.ipynb', 'w'))
json.dump({"datasetDataSources": ["taeyangg4/casmi26-extlib-gnps-full", "samartalwar/casmi-2026-spectral-library-massbankharmonized"],
           "competitionDataSources": [], "kernelDataSources": ["hosen42/casmi26-xlib"]}, open('experiment/sources_XLIBC.json', 'w'))
compile(code, 'c', 'exec'); print('ok')
