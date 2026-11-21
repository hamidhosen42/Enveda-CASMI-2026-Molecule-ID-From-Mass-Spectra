"""Novel-structure audit of GNPS2 library MGFs vs train, GNPS-full extlib and MassBank (APEX refs) and the pool.
usage: python -I gnps2_overlap.py <mgf> [...]"""
import sys, collections
import pandas as pd
tr = set(pd.read_parquet('experiment/runs/lx0/train_keys.parquet').inchikey14)
ex = set(pd.read_parquet('experiment/runs/lx0/extlib_meta_small.parquet').inchikey14)
mb = set(pd.read_parquet('experiment/runs/lx0/massbank_structs.parquet').inchikey.astype(str).str[:14])
pool = set(pd.read_csv('external/datasets/dmitriigluzdov__casmi26-pubchem-popularity-prior/pool_popularity.csv', usecols=['inchikey14']).inchikey14)
from rdkit import Chem, RDLogger; RDLogger.DisableLog('rdApp.*')
from rdkit.Chem.MolStandardize import rdMolStandardize
T = rdMolStandardize.TautomerEnumerator()
def k14(smi, aux):
    m = Chem.MolFromSmiles(smi) if smi and smi not in ('N/A', ' ') else None
    if m is not None:
        try: return Chem.MolToInchiKey(T.Canonicalize(m))[:14]
        except Exception: pass
    return aux[:14] if len(aux) >= 14 and aux != 'N/A' else ''
for f in sys.argv[1:]:
    keys, c, meta = collections.Counter(), collections.Counter(), collections.Counter()
    cur = {}
    for line in open(f, errors='replace'):
        line = line.strip()
        if line == 'BEGIN IONS': cur = {}
        elif line == 'END IONS':
            k = k14(cur.get('SMILES', ''), cur.get('INCHIAUX', ''))
            c['spectra'] += 1
            if not k: c['no_structure'] += 1; continue
            keys[k] += 1
            meta[(cur.get('SOURCE_INSTRUMENT', '?'), cur.get('IONMODE', '?'), cur.get('ADDUCT', '?'), cur.get('LIBRARYQUALITY', '?'))] += 1
        elif '=' in line: a, b = line.split('=', 1); cur[a] = b
    K = set(keys); known = tr | ex | mb
    new = K - known
    print(f.split('/')[-1], dict(c), '| unique k14', len(K), '| in train', len(K & tr), '| in extlib', len(K & ex), '| in massbank', len(K & mb),
          '| NEW vs train+extlib+massbank', len(new), '| new & in pool', len(new & pool), '| new spectra', sum(keys[k] for k in new))
    print('   top meta', meta.most_common(6))
