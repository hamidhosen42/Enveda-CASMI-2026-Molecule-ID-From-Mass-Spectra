"""R4 replay panel, built at run time from the competition's own train.parquet (nothing is uploaded).

Queries: train rows of ingest_lib 'enveda-np-examples' (250 timsTOF natural products, the 10 test adducts), the closest
thing to the hidden test. Molecule id = 'n_' + md5(InChIKey14)[:8], so the local truth matches without shipping it.
Positive-mode precursor m/z -0.000548 Da (train is electron-uncorrected in positive mode, the hidden test is not).
The pipeline's train.parquet is rewritten without ANY row of these InChIKey14s (56.8k rows over 9 libraries), so the
spectral library cannot hand back the answer. Models fitted on the full train before the freeze still saw them; the
panel is therefore checked for concordance with known LB pairs before it is trusted for tuning.

build(train_path, out_dir, max_mass=900, write_train=True) -> truth DataFrame (molecule_id, key, smiles, ...)
"""
import hashlib, os
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq

E_MASS = 0.000548
TEST_COLS = ['molecule_id', 'spectrum_id', 'ms2_mzs', 'ms2_normalized_intensities', 'base_peak_intensity', 'adduct', 'ionization_mode',
             'instrument_type', 'precursor_mz', 'collision_energy_orig', 'collision_energy_ev', 'collision_energy_orig_units']


def build(train_path, out_dir, max_mass=900.0, write_train=True):
    os.makedirs(out_dir, exist_ok=True)
    t = pq.read_table(train_path, filters=[('ingest_lib', '=', 'enveda-np-examples')]).to_pandas()
    excl = sorted(t.inchikey14.astype(str).unique())
    t = t[t.precursor_mz.groupby(t.inchikey14).transform('median') <= max_mass].copy()
    pos = t.ionization_mode == 'positive'
    t.loc[pos, 'precursor_mz'] = t.loc[pos, 'precursor_mz'] - E_MASS
    t['molecule_id'] = ['n_' + hashlib.md5(k.encode()).hexdigest()[:8] for k in t.inchikey14.astype(str)]
    t['_r'] = t.groupby('molecule_id').cumcount()
    t['spectrum_id'] = ['s_' + hashlib.md5(f'{m}|{r}'.encode()).hexdigest()[:10] for m, r in zip(t.molecule_id, t._r)]
    t = t.sort_values(['molecule_id', 'spectrum_id'], kind='stable').reset_index(drop=True)
    t[TEST_COLS].to_parquet(os.path.join(out_dir, 'test.parquet'), index=False)
    ids = t.molecule_id.drop_duplicates().tolist()
    pd.DataFrame(dict(molecule_id=ids, smiles=';'.join(['CCO'] * 25))).to_csv(os.path.join(out_dir, 'sample_submission.csv'), index=False)
    if write_train:
        f = pq.ParquetFile(train_path); w = None; kept = dropped = 0
        ex = pa.array(excl)
        for i in range(f.metadata.num_row_groups):
            g = f.read_row_group(i)
            m = pc.invert(pc.is_in(g.column('inchikey14'), value_set=ex))
            g2 = g.filter(m); kept += g2.num_rows; dropped += g.num_rows - g2.num_rows
            if w is None:
                w = pq.ParquetWriter(os.path.join(out_dir, 'train.parquet'), g2.schema)
            w.write_table(g2)
        w.close()
        print('R4 train rewritten: kept', kept, 'dropped', dropped, flush=True)
    truth = (t.groupby('molecule_id').agg(key=('inchikey14', 'first'), smiles=('normalized_smiles', 'first'), n_spec=('spectrum_id', 'size'),
                                          adducts=('adduct', lambda s: ','.join(sorted(set(s)))), nm=('precursor_mz', 'median')).reset_index())
    print('R4 panel: molecules', len(ids), '| spectra', len(t), '| excluded IK14', len(excl), flush=True)
    return truth
