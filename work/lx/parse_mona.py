"""Parse MoNA JSON export zips (streamed, one record per line) into one parquet of MS2 spectra.
usage: python -I parse_mona.py <zip_dir> <out.parquet>"""
import sys, os, glob, json, zipfile, io
import numpy as np, pandas as pd
zdir, out = sys.argv[1], sys.argv[2]
rows = []
for z in sorted(glob.glob(os.path.join(zdir, '*-json.zip'))):
    lib = os.path.basename(z).replace('MoNA-export-', '').replace('-json.zip', '')
    n0 = len(rows)
    with zipfile.ZipFile(z) as zf:
        name = zf.namelist()[0]
        with zf.open(name) as fh:
            for raw in io.TextIOWrapper(fh, encoding='utf-8'):
                raw = raw.strip()
                if not raw.startswith('{'):
                    continue
                try:
                    r = json.loads(raw.rstrip(','))
                except Exception:
                    continue
                md = {}
                for m in r.get('metaData', []):
                    md.setdefault(m.get('name'), m.get('value'))
                if str(md.get('ms level', '')).upper() not in ('MS2', '2'):
                    continue
                c = (r.get('compound') or [{}])[0]
                cm = {}
                for m in c.get('metaData', []):
                    cm.setdefault(m.get('name'), m.get('value'))
                ik = str(cm.get('InChIKey') or '')
                try:
                    pk = [p.split(':') for p in r.get('spectrum', '').split()]
                    mz = np.array([float(a) for a, b in pk], dtype=np.float32); it = np.array([float(b) for a, b in pk], dtype=np.float32)
                except Exception:
                    continue
                if len(mz) == 0 or it.max() <= 0:
                    continue
                try:
                    prec = float(md.get('precursor m/z'))
                except Exception:
                    prec = np.nan
                rows.append(dict(lib=lib, accession=str(md.get('accession') or r.get('id')), inchikey=ik, ik14=ik[:14],
                                 smiles=str(cm.get('SMILES') or ''), formula=str(cm.get('molecular formula') or ''),
                                 precursor_mz=prec, precursor_type=str(md.get('precursor type') or md.get('ion type') or ''),
                                 mode=str(md.get('ionization mode') or ''), instrument_type=str(md.get('instrument type') or ''),
                                 instrument=str(md.get('instrument') or ''), collision_energy=str(md.get('collision energy') or ''),
                                 n_peaks=int(len(mz)), mzs=mz, intensities=(it / it.max()).astype(np.float32)))
    print(lib, len(rows) - n0, flush=True)
df = pd.DataFrame(rows)
df.to_parquet(out, index=False)
print('total', len(df), 'structures', df.ik14.nunique())
