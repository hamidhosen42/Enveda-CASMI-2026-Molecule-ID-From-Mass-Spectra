"""MoNA NP libraries vs train.parquet / extlib structure coverage. usage: python -I overlap.py"""
import pandas as pd
m = pd.read_parquet('external/mona_raw/mona_np_ms2.parquet', columns=['lib', 'ik14', 'mode', 'precursor_type', 'instrument_type'])
m = m[m.ik14.str.len() == 14]
tr = pd.read_parquet('experiment/runs/lx0/train_keys.parquet')
trk = set(tr.inchikey14.astype(str))
ext = set()
try:
    e = pd.read_parquet('experiment/runs/lx0/extlib_meta_small.parquet'); ext = set(e.inchikey14.astype(str))
except Exception as ex:
    print('no extlib keys', ex)
print('train structures', len(trk), '| extlib structures', len(ext), '| extlib not in train', len(ext - trk))
rows = []
for lib, g in m.groupby('lib'):
    k = set(g.ik14)
    new = k - trk; new2 = new - ext
    rows.append(dict(lib=lib, spectra=len(g), structures=len(k), not_in_train=len(new), not_in_train_or_extlib=len(new2),
                     spectra_new=int(g.ik14.isin(new2).sum())))
allk = set(m.ik14)
r = pd.DataFrame(rows).sort_values('not_in_train_or_extlib', ascending=False)
print(r.to_string(index=False))
new_all = allk - trk - ext
print('ALL: structures', len(allk), 'new vs train+extlib', len(new_all), 'spectra on new', int(m.ik14.isin(new_all).sum()))
pd.Series(sorted(new_all)).to_csv('work/lx/mona_new_ik14.csv', index=False, header=['ik14'])
