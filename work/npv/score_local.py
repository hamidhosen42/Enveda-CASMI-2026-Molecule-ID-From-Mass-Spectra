"""Score NPV answer files locally: python -I work/npv/score_local.py labels.parquet a.csv [b.csv ...] -> MRR table + ranks."""
import sys
import numpy as np, pandas as pd
from rdkit import Chem, RDLogger
RDLogger.DisableLog('rdApp.*')
lab = pd.read_parquet(sys.argv[1]); truth = dict(zip(lab.molecule_id, lab.inchikey14))
cache = {}
def k(s):
    if s not in cache:
        m = Chem.MolFromSmiles(s); cache[s] = Chem.MolToInchiKey(m)[:14] if m is not None else ''
    return cache[s]
out = {}
for f in sys.argv[2:]:
    d = pd.read_csv(f, dtype=str, keep_default_na=False); rk = {}
    for m, s in zip(d.molecule_id, d.smiles):
        if m not in truth: continue
        r = 0
        for i, c in enumerate([x for x in s.split(';') if x][:25], 1):
            if k(c) == truth[m]: r = i; break
        rk[m] = r
    r = np.array([rk.get(m, 0) for m in truth]); out[f] = r
    print(f'{f.split("/")[-1]:32s} n={len(rk)} MRR={np.where(r>0,1/np.maximum(r,1),0).mean():.4f} top1={(r==1).mean():.3f} '
          f'top3={((r>=1)&(r<=3)).mean():.3f} top10={((r>=1)&(r<=10)).mean():.3f} rec25={(r>=1).mean():.3f}')
pd.DataFrame(out, index=list(truth)).to_csv(sys.argv[2].rsplit('/', 1)[0] + '/ranks_local.csv')
