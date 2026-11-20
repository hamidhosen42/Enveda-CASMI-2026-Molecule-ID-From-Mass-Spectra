"""Split NPV ranks by how popular the truth is relative to the other listed candidates (post-hoc Class-2 proxy).
python -I work/npv/pop_split.py <run_dir>   (run_dir has npv_eval__ranks.parquet, npv_eval__labels.csv, npv_eval__answers__submission_reference.csv)"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from rdkit import Chem, RDLogger
RDLogger.DisableLog('rdApp.*')
D = Path(sys.argv[1])
pool = pd.read_csv('external/datasets/dmitriigluzdov__casmi26-pubchem-popularity-prior/pool_popularity.csv',
                   usecols=['inchikey14', 'pop', 'src_spectral_library']).drop_duplicates('inchikey14').set_index('inchikey14')
lab = pd.read_csv(D / 'npv_eval__labels.csv', dtype=str).set_index('molecule_id')
ref = pd.read_csv(D / 'npv_eval__answers__submission_reference.csv', dtype=str, keep_default_na=False).set_index('molecule_id')
def k(s):
    m = Chem.MolFromSmiles(s); return Chem.MolToInchiKey(m)[:14] if m is not None else ''
rows = []
for mid, t in lab.inchikey14.items():
    keys = [k(s) for s in ref.loc[mid, 'smiles'].split(';')[:25]]
    tp = pool['pop'].get(t, np.nan); others = [pool['pop'].get(x, np.nan) for x in keys if x != t]
    om = np.nanmax(others) if np.isfinite(others).any() else np.nan
    rows.append(dict(molecule_id=mid, truth_pop=tp, max_other_pop=om, truth_in_pool=t in pool.index,
                     truth_speclib=pool['src_spectral_library'].get(t, np.nan),
                     pop_top=bool(np.isfinite(tp) and (not np.isfinite(om) or tp >= om))))
P = pd.DataFrame(rows).set_index('molecule_id')
print('truth in pool', int(P.truth_in_pool.sum()), '/', len(P), '| truth most popular in list', int(P.pop_top.sum()),
      '| truth src_spectral_library=1', int((P.truth_speclib == 1).sum()))
print('truth pop median', P.truth_pop.median(), ' other-max median', P.max_other_pop.median())
R = pd.read_parquet(D / 'npv_eval__ranks.parquet').pivot(index='molecule_id', columns='file', values='rank')
seq = ['submission_reference.csv', 'submission_e006_control.csv', 'submission_baseline0465.csv', 'submission_public0466.csv',
       'submission_control_V2.csv', 'submission_before_mass_lead.csv', 'submission_pre_n035net.csv',
       'submission_pre_apex_extlib.csv', 'submission.csv']
mrr = lambda r: float(np.where(r > 0, 1 / np.maximum(r, 1), 0).mean())
subsets = {'all': P.index, 'pop_top': P.index[P.pop_top], 'not_pop_top': P.index[~P.pop_top],
           'speclib0': P.index[P.truth_speclib != 1]}
print(pd.DataFrame({n: [mrr(R.loc[ix, f].values) for f in seq] for n, ix in subsets.items()}, index=seq).round(4)
      .assign(**{}).to_string())
print({n: len(ix) for n, ix in subsets.items()})
P.to_csv(D / 'pop_split.csv')
