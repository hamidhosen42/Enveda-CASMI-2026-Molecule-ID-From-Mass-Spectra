# ── NPV bench prelude (work/npv/npv_prelude.py) ─────────────────────────────────────────────────────────────────
# Pseudo-test = enveda-np-examples (timsTOF natural products, processed like the hidden test). The labels go to
# /kaggle/working/npv_private (no pipeline code reads it); the pipeline sees npv_comp/{train,test}.parquet only.
#   c1: train minus the enveda-np-examples rows            (other libraries keep these structures -> Class 1)
#   c2: train minus every row of these structures, and APEX drops their external references   (-> Class 2)
NPV_REGIME, NPV_NMAX = '__REGIME__', __NMAX__
import os, time, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pyarrow.compute as pc

_npv_t0 = time.time()
_npv_src = next(p for p in (Path('/kaggle/input/competitions/enveda-CASMI26-molecule-id-mass-spectra'),
                            Path('/kaggle/input/enveda-CASMI26-molecule-id-mass-spectra'),
                            Path('/kaggle/input/enveda-casmi26-molecule-id-mass-spectra'))
                if (p / 'train.parquet').is_file())
NPV_DIR = Path('/kaggle/working/npv_comp'); NPV_DIR.mkdir(parents=True, exist_ok=True)
NPV_PRIV = Path('/kaggle/working/npv_private'); NPV_PRIV.mkdir(parents=True, exist_ok=True)
_NPV_LIB = 'enveda-np-examples'
_TEST_ADDUCTS = {'[M+H]+', '[M+NH4]+', '[M-H2O+H]+', '[M-2H2O+H]+', '[M+Na]+', '[M+K]+',
                 '[M-H]-', '[M-H2O-H]-', '[M+CH2O2-H]-', '[M+Cl]-'}

# pass 0: which structures are held out
_k = pq.read_table(_npv_src / 'train.parquet', columns=['ingest_lib', 'inchikey14']).to_pandas()
_np_keys = sorted(set(_k.loc[_k.ingest_lib == _NPV_LIB, 'inchikey14'].dropna().astype(str)))
if NPV_NMAX:
    _np_keys = sorted(_np_keys, key=lambda k: hashlib.sha1(('npv|' + k).encode()).hexdigest())[:NPV_NMAX]
NPV_HELD = set(_np_keys) if NPV_REGIME == 'c2' else set()
print(f'[npv] regime {NPV_REGIME} | held-out structures {len(_np_keys)} | train rows {len(_k):,} | '
      f'rows of held structures {int(_k.inchikey14.isin(set(_np_keys)).sum()):,}', flush=True)
del _k

# pass 1: stream train once -> filtered train for the pipeline + the np-example rows for the pseudo-test
_pf = pq.ParquetFile(_npv_src / 'train.parquet')
_names = _pf.schema_arrow.names
_i_lib, _i_key = _names.index('ingest_lib'), _names.index('inchikey14')
_drop_keys = pa.array(sorted(set(_np_keys)), type=pa.string())
_np_parts, _kept, _dropped = [], 0, 0
with pq.ParquetWriter(NPV_DIR / 'train.parquet', _pf.schema_arrow) as _w:
    for _b in _pf.iter_batches(batch_size=100_000):
        _is_np = pc.fill_null(pc.equal(_b.column(_i_lib), _NPV_LIB), False)
        _held = pc.fill_null(pc.is_in(_b.column(_i_key).cast(pa.string()), value_set=_drop_keys), False)
        _sel = pc.and_(_is_np, _held)
        if pc.any(_sel).as_py():
            _np_parts.append(_b.filter(_sel))
        _drop = _held if NPV_REGIME == 'c2' else _is_np        # c1 drops ALL np-example rows (also capped-out ones)
        _keep = pc.invert(_drop)
        _kb = _b.filter(_keep)
        _kept += _kb.num_rows; _dropped += _b.num_rows - _kb.num_rows
        if _kb.num_rows:
            _w.write_batch(_kb)
print(f'[npv] filtered train: kept {_kept:,} dropped {_dropped:,} ({time.time() - _npv_t0:.0f} s)', flush=True)

# pseudo-test, cleaned like the hidden test
_d = pa.Table.from_batches(_np_parts).to_pandas()
_n0 = len(_d)
_d = _d[_d.adduct.isin(_TEST_ADDUCTS)]
if 'precursor_error_ppm' in _d:
    _d = _d[_d.precursor_error_ppm.isna() | (_d.precursor_error_ppm.abs() <= 20.0)]
if 'base_peak_intensity' in _d:
    _d = _d[_d.base_peak_intensity.isna() | (_d.base_peak_intensity >= 1000)]
_mzs, _its, _ok = [], [], []
for _mz, _it, _p in zip(_d.ms2_mzs, _d.ms2_normalized_intensities, _d.precursor_mz):
    _mz = np.asarray(_mz, dtype=np.float64); _it = np.asarray(_it, dtype=np.float64)
    _m = (_mz <= float(_p) + 2.0) & (_it > 0)
    _mz, _it = _mz[_m], _it[_m]
    _ok.append(len(_mz) > 0)
    _mzs.append(_mz); _its.append(_it / _it.max() if len(_it) else _it)
_d = _d.assign(ms2_mzs=_mzs, ms2_normalized_intensities=_its)[np.array(_ok, dtype=bool)].copy()
_ids, _seen = {}, set()
for _key in sorted(_d.inchikey14.astype(str).unique()):
    _h = hashlib.sha1(('npv|' + _key).encode()).hexdigest(); _n = 6
    while 'm_' + _h[:_n] in _seen:
        _n += 1
    _ids[_key] = 'm_' + _h[:_n]; _seen.add(_ids[_key])
_d['molecule_id'] = _d.inchikey14.astype(str).map(_ids)
_d = _d.sort_values(['molecule_id', 'precursor_mz']).reset_index(drop=True)
_d['spectrum_id'] = [f'npv_{i:05d}' for i in range(len(_d))]
_d['instrument_type'] = 'timsTOF'
_tschema = pq.read_schema(_npv_src / 'test.parquet')
_tt = pa.Table.from_pandas(_d[_tschema.names], preserve_index=False)
try:
    _tt = _tt.cast(_tschema)
except Exception as _e:
    print('[npv] test schema cast skipped:', repr(_e)[:200])
pq.write_table(_tt, NPV_DIR / 'test.parquet')
_filler = pd.read_csv(_npv_src / 'sample_submission.csv', dtype=str).smiles.iloc[0]
pd.DataFrame({'molecule_id': sorted(_ids.values()), 'smiles': _filler}).to_csv(NPV_DIR / 'sample_submission.csv', index=False)
_lab = (_d.groupby('molecule_id')
          .agg(inchikey14=('inchikey14', 'first'), inchikey=('inchikey', 'first'), smiles=('normalized_smiles', 'first'),
               formula=('molecular_formula', 'first'), n_spectra=('spectrum_id', 'size'),
               adducts=('adduct', lambda s: '|'.join(sorted(set(map(str, s))))),
               modes=('ionization_mode', lambda s: '|'.join(sorted(set(map(str, s))))))
          .reset_index())
_lab.to_parquet(NPV_PRIV / 'labels.parquet', index=False)
json.dump(dict(regime=NPV_REGIME, nmax=NPV_NMAX, held_structures=len(_np_keys), np_rows=_n0, test_spectra=len(_d),
               test_molecules=int(_d.molecule_id.nunique()), train_kept=_kept, train_dropped=_dropped,
               seconds=round(time.time() - _npv_t0, 1)), open(NPV_PRIV / 'manifest.json', 'w'), indent=1)
print(f'[npv] pseudo-test: {len(_d)} spectra / {_d.molecule_id.nunique()} molecules (np rows {_n0}); '
      f'adducts {_d.adduct.value_counts().to_dict()} | {time.time() - _npv_t0:.0f} s', flush=True)
del _d, _tt, _np_parts, _mzs, _its
os.environ['NPV_COMP'] = str(NPV_DIR)


def _npv_glob(inp, name):
    """train/test lookup for the post-pipeline cells: the NPV copies while the bench is active."""
    if os.environ.get('NPV_COMP'):
        return [Path(os.environ['NPV_COMP']) / name]
    return list(Path(inp).rglob(name))


def _npv_filter_refs(refs):
    """APEX external references: in c2 drop the held-out structures (Source A key, else RDKit key of the SMILES)."""
    if not NPV_HELD:
        print(f'[npv] APEX references kept: {len(refs)}', flush=True)
        return refs
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog('rdApp.*')
    cache = {}

    def k14(r):
        if r[4]:
            return str(r[4])[:14]
        smi = r[5]
        if smi not in cache:
            try:
                m = Chem.MolFromSmiles(smi)
                cache[smi] = Chem.MolToInchiKey(m)[:14] if m is not None else ''
            except Exception:
                cache[smi] = ''
        return cache[smi]

    out = [r for r in refs if k14(r) not in NPV_HELD]
    print(f'[npv] APEX references {len(refs)} -> {len(out)} (held-out structures removed)', flush=True)
    return out
