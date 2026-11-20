# LX0: export structure keys of train.parquet / extlib / MassBank harmonized (for library-coverage analysis)
import glob, os, json
import pandas as pd, pyarrow.parquet as pq
tr = glob.glob('/kaggle/input/**/train.parquet', recursive=True)
tr = sorted([p for p in tr if 'mass-spectra' in p.lower()], key=len)[0]
t = pq.read_table(tr, columns=['inchikey14', 'ingest_lib', 'ionization_mode', 'adduct']).to_pandas()
g = t.groupby('inchikey14').agg(n=('ingest_lib', 'size'), libs=('ingest_lib', lambda s: '|'.join(sorted(set(s)))),
                                 modes=('ionization_mode', lambda s: '|'.join(sorted(set(map(str, s)))))).reset_index()
g.to_parquet('/kaggle/working/train_keys.parquet', index=False)
print('train structures', len(g))
em = glob.glob('/kaggle/input/**/ext_meta.parquet', recursive=True)
if em:
    e = pd.read_parquet(sorted(em, key=len)[0])
    print('ext_meta cols', list(e.columns)[:30], len(e))
    keep = [c for c in e.columns if c in ('inchikey14', 'ionization_mode', 'source', 'library', 'precursor_mz', 'adduct', 'instrument_type')]
    e[keep].to_parquet('/kaggle/working/extlib_meta_small.parquet', index=False)
mb = glob.glob('/kaggle/input/**/structures_with_fingerprints.parquet', recursive=True)
if mb:
    m = pq.read_table(sorted(mb, key=len)[0]).to_pandas()
    print('mb struct cols', list(m.columns)[:20], len(m))
    m[[c for c in m.columns if m[c].dtype == object and c.lower() in ('inchikey', 'inchikey14', 'smiles', 'ik14')]].to_parquet('/kaggle/working/massbank_structs.parquet', index=False)
