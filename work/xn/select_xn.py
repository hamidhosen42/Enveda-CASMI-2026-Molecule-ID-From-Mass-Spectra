"""XN bench selection: GNPS-full extlib structures that are NOT in train.parquet (no model of the public pipeline was
trained on their spectra) but ARE in the pipeline's candidate pool (PubChem; Class-2-like), NP-flagged, 150-1200 Da,
CHNOPS + halogens, with at least one spectrum in a test adduct. Deterministic sha1 order, capped at N.
usage: python -I work/xn/select_xn.py [N=400]  -> work/xn/xn_keys.json"""
import hashlib, json, re, sys
import pandas as pd
N = int(sys.argv[1]) if len(sys.argv) > 1 else 400
e = pd.read_parquet('experiment/runs/lx0/extlib_meta_small.parquet')
tr = set(pd.read_parquet('experiment/runs/lx0/train_keys.parquet').inchikey14)
p = (pd.read_csv('external/datasets/dmitriigluzdov__casmi26-pubchem-popularity-prior/pool_popularity.csv',
                 usecols=['inchikey14', 'pop', 'np_coconut', 'np_lotus', 'np_npatlas', 'monoisotopic_mass', 'formula'])
     .drop_duplicates('inchikey14').set_index('inchikey14'))
ADD = {'[M+H]+', '[M+NH4]+', '[M+H-H2O]+', '[M-H2O+H]+', '[M+H-2H2O]+', '[M-2H2O+H]+', '[M+Na]+', '[M+K]+',
       '[M-H]-', '[M+CH2O2-H]-', '[M+HCOO]-', '[M+FA-H]-', '[M+Cl]-', '[M-H2O-H]-', '[M-H-H2O]-'}
e = e[~e.inchikey14.isin(tr) & e.inchikey14.isin(p.index) & e.adduct.isin(ADD)]
q = p.loc[sorted(set(e.inchikey14))]
ok_el = q.formula.astype(str).map(lambda f: set(re.findall(r'[A-Z][a-z]?', f)) <= {'C', 'H', 'N', 'O', 'P', 'S', 'F', 'Cl', 'Br', 'I'})
q = q[ok_el & q.monoisotopic_mass.between(150, 1200) & ((q.np_coconut == 1) | (q.np_lotus == 1) | (q.np_npatlas == 1))]
keys = sorted(q.index, key=lambda k: hashlib.sha1(('xn|' + k).encode()).hexdigest())[:N]
s = q.loc[keys]
print(f'eligible {len(q)} -> selected {len(keys)} | mass q10/50/90 {s.monoisotopic_mass.quantile([.1, .5, .9]).round(0).tolist()} '
      f'| pop q10/50/90 {s["pop"].quantile([.1, .5, .9]).round(1).tolist()} | spectra {int(e.inchikey14.isin(keys).sum())}')
json.dump(sorted(keys), open('work/xn/xn_keys.json', 'w'))
