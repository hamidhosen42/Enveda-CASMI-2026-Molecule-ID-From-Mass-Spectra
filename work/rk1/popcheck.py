"""Is the popularity signal real or a dataset artifact? (diagnostic, post hoc)"""
import pandas as pd,numpy as np,sys
sys.path.insert(0,'work/rk1'); import rk1_eval as R
from rdkit import Chem,RDLogger; RDLogger.DisableLog('rdApp.*')
c=['inchikey14','pop','substances_approx','n_depositors','n_vendors','src_spectral_library','src_natural_product','np_coconut','log1p_pubmed','log1p_patents']
P=pd.read_csv('external/datasets/dmitriigluzdov__casmi26-pubchem-popularity-prior/pool_popularity.csv',usecols=c).drop_duplicates('inchikey14').set_index('inchikey14')
X=R.X; X['ik']=[Chem.MolToInchiKey(Chem.MolFromSmiles(s))[:14] for s in X.smiles]; X=X.join(P,on='ik'); X['mx']=X.lib.str.startswith('MULTIPLEX')
pos=X[X.groupby(['panel','mid']).y.transform('sum')>0]
print(pos.groupby(['panel','mx','y'])[c[1:]].mean().round(2).T.to_string())
w=pos[pos.y==1].groupby(['panel','mx']).src_spectral_library.mean(); print(w)
# scaffold-level bootstrap + popularity with spectral-library-flag candidates neutralised
A,Y=R.A,R.Y; i=R.F.index('d_lpop')
d=np.zeros(len(Y)); f=R.folds(R.SCAF,5,np.random.default_rng(0))
for k in range(5):
    t=f==k; d[t]=R.gain(A[t]@R.fit(A[~t],Y[~t],8,0),Y[t],.5)[0]
s=pd.Series(d).groupby(R.SCAF).sum().values; print('net %.2f scaffold CI'%d.sum(),np.percentile(np.random.default_rng(0).choice(s,(5000,len(s))).sum(1),[2.5,97.5]).round(2))
