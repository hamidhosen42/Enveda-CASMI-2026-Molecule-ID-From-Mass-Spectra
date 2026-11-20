# ── XN bench prelude (work/xn/xn_prelude.py) ─────────────────────────────────────────────────────────────────────
# Pseudo-test = GNPS-full extlib spectra of structures that are NOT in train.parquet (no public model of this pipeline
# was trained on them) but are in the candidate pool (PubChem) -> Class-2-like with genuinely unseen spectra.
# train.parquet is used unchanged (symlink); APEX drops these structures' references (Source A + MassBank), otherwise
# it would match the test spectra themselves. Labels go to /kaggle/working/npv_private (no pipeline code reads it).
NPV_REGIME, NPV_NMAX = 'x2', 0
XN_KEYS = __XN_KEYS__          # {inchikey14: [monoisotopic mass, pop]}
import os, time, json, hashlib, glob
from pathlib import Path
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

_npv_t0 = time.time()
_npv_src = next(p for p in (Path('/kaggle/input/competitions/enveda-CASMI26-molecule-id-mass-spectra'),
                            Path('/kaggle/input/enveda-CASMI26-molecule-id-mass-spectra'),
                            Path('/kaggle/input/enveda-casmi26-molecule-id-mass-spectra'))
                if (p / 'train.parquet').is_file())
NPV_DIR = Path('/kaggle/working/npv_comp'); NPV_DIR.mkdir(parents=True, exist_ok=True)
NPV_PRIV = Path('/kaggle/working/npv_private'); NPV_PRIV.mkdir(parents=True, exist_ok=True)
if not (NPV_DIR / 'train.parquet').exists():
    os.symlink(_npv_src / 'train.parquet', NPV_DIR / 'train.parquet')
NPV_HELD = set(XN_KEYS)
_ADD = {'[M+H]+': ('[M+H]+', 1.007276), '[M+NH4]+': ('[M+NH4]+', 18.033823),
        '[M+H-H2O]+': ('[M-H2O+H]+', 1.007276 - 18.010565), '[M-H2O+H]+': ('[M-H2O+H]+', 1.007276 - 18.010565),
        '[M+H-2H2O]+': ('[M-2H2O+H]+', 1.007276 - 36.021129), '[M-2H2O+H]+': ('[M-2H2O+H]+', 1.007276 - 36.021129),
        '[M+Na]+': ('[M+Na]+', 22.989218), '[M+K]+': ('[M+K]+', 38.963158),
        '[M-H]-': ('[M-H]-', -1.007276), '[M+CH2O2-H]-': ('[M+CH2O2-H]-', 44.998203), '[M+HCOO]-': ('[M+CH2O2-H]-', 44.998203),
        '[M+FA-H]-': ('[M+CH2O2-H]-', 44.998203), '[M+Cl]-': ('[M+Cl]-', 34.969402),
        '[M-H2O-H]-': ('[M-H2O-H]-', -1.007276 - 18.010565), '[M-H-H2O]-': ('[M-H2O-H]-', -1.007276 - 18.010565)}
_meta_p = sorted(glob.glob('/kaggle/input/**/ext_meta.parquet', recursive=True), key=len)[0]
_d = Path(_meta_p).parent
_meta = pd.read_parquet(_meta_p)
_mz_all = np.load(sorted(glob.glob(str(_d) + '/**/ext_mz.npy', recursive=True) + glob.glob('/kaggle/input/**/ext_mz.npy', recursive=True), key=len)[0], mmap_mode='r')
_in_all = np.load(sorted(glob.glob(str(_d) + '/**/ext_in.npy', recursive=True) + glob.glob('/kaggle/input/**/ext_in.npy', recursive=True), key=len)[0], mmap_mode='r')
_sel = _meta[_meta.inchikey14.astype(str).isin(NPV_HELD) & _meta.adduct.isin(_ADD)]
_rows, _n0 = [], len(_sel)
for _i, _r in _sel.iterrows():
    _ad, _off = _ADD[_r.adduct]
    _M = XN_KEYS[str(_r.inchikey14)][0]
    _prec = float(_r.precursor_mz)
    _ppm = (_prec - (_M + _off)) / (_M + _off) * 1e6
    if not np.isfinite(_ppm) or abs(_ppm) > 20:
        continue
    _mz = np.asarray(_mz_all[_i], dtype=np.float64); _it = np.asarray(_in_all[_i], dtype=np.float64)
    _m = (_mz > 0) & (_it > 0) & (_mz <= _prec + 2.0)
    _mz, _it = _mz[_m], _it[_m]
    if len(_mz) < 3:
        continue
    _it = _it ** 2   # extlib stores sqrt(intensity / max); the test has linear normalised intensities
    _o = np.argsort(_mz); _mz, _it = _mz[_o], _it[_o] / _it.max()
    _mode = 'positive' if _ad.endswith('+') else 'negative'
    _rows.append(dict(inchikey14=str(_r.inchikey14), smiles=str(_r.normalized_smiles), adduct=_ad, ionization_mode=_mode,
                      precursor_mz=_prec, ms2_mzs=_mz, ms2_normalized_intensities=_it, ppm=_ppm,
                      src_instrument=str(_r.instrument_type), src_library=str(_r.get('source_library', ''))))
_d = pd.DataFrame(_rows)
# at most 8 spectra per molecule (test has 1-16); keep adduct diversity first
_d = (_d.assign(_r=_d.groupby(['inchikey14', 'adduct']).cumcount()).sort_values(['inchikey14', '_r'])
        .groupby('inchikey14').head(8).drop(columns='_r'))
_ids, _seen = {}, set()
for _key in sorted(_d.inchikey14.unique()):
    _h = hashlib.sha1(('xn|' + _key).encode()).hexdigest(); _n = 6
    while 'm_' + _h[:_n] in _seen:
        _n += 1
    _ids[_key] = 'm_' + _h[:_n]; _seen.add(_ids[_key])
_d['molecule_id'] = _d.inchikey14.map(_ids)
_d = _d.sort_values(['molecule_id', 'precursor_mz']).reset_index(drop=True)
_d['spectrum_id'] = [f'xn_{i:05d}' for i in range(len(_d))]
_d['instrument_type'] = 'timsTOF'
_d['base_peak_intensity'] = 1.0e4
_d['collision_energy_orig'] = '30'
_d['collision_energy_ev'] = [[30.0] for _ in range(len(_d))]
_d['collision_energy_orig_units'] = 'eV'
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
          .agg(inchikey14=('inchikey14', 'first'), smiles=('smiles', 'first'), n_spectra=('spectrum_id', 'size'),
               adducts=('adduct', lambda s: '|'.join(sorted(set(s)))), modes=('ionization_mode', lambda s: '|'.join(sorted(set(s)))),
               src_instrument=('src_instrument', 'first'), src_library=('src_library', 'first'), ppm_med=('ppm', 'median'))
          .reset_index())
_lab['pop'] = _lab.inchikey14.map(lambda k: XN_KEYS[k][1])
_lab['inchikey'] = _lab.inchikey14
_lab.to_parquet(NPV_PRIV / 'labels.parquet', index=False)
json.dump(dict(regime=NPV_REGIME, held_structures=len(NPV_HELD), ext_rows=_n0, test_spectra=len(_d),
               test_molecules=int(_d.molecule_id.nunique()), seconds=round(time.time() - _npv_t0, 1)),
          open(NPV_PRIV / 'manifest.json', 'w'), indent=1)
print(f'[npv] XN pseudo-test: {len(_d)} spectra / {_d.molecule_id.nunique()} molecules (ext rows {_n0}); '
      f'adducts {_d.adduct.value_counts().to_dict()} | {time.time() - _npv_t0:.0f} s', flush=True)
del _d, _tt, _meta
os.environ['NPV_COMP'] = str(NPV_DIR)


def _npv_glob(inp, name):
    """train/test lookup for the post-pipeline cells: the NPV copies while the bench is active."""
    if os.environ.get('NPV_COMP'):
        return [Path(os.environ['NPV_COMP']) / name]
    return list(Path(inp).rglob(name))


def _npv_filter_refs(refs):
    """APEX external references: drop the held-out structures (Source A key, else RDKit key of the SMILES)."""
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
