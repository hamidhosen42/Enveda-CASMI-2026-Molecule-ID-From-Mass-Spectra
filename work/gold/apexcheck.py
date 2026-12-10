import sys; import numpy as np,pandas as pd
sys.path[:0]=['external/code_v3','/private/tmp/claude-501/s/755875206587/scratchpad/rk1/shim']
from casmi import chem
m={}
from rdkit import RDLogger; RDLogger.DisableLog("rdApp.*")
from multiprocessing import Pool
def k(s):
    if s not in m: m[s]=chem.score_key(s)
    return m[s]
if __name__=='__main__':
  for d in('xn_x2','npv_c2'):
      rd=lambda n: dict(pd.read_csv(f'experiment/runs/{d}/npv_eval__answers__{n}.csv',dtype=str,keep_default_na=False).iloc[:,:2].values)
      A,B=rd('submission_pre_apex_extlib'),rd('submission'); L=pd.read_parquet(f'experiment/runs/{d}/npv_private__labels.parquet'); o=[]
      with Pool(10) as po: al=sorted({x for T in(A,B) for v in T.values() for x in v.split(';') if x}|set(L.smiles)); m.update(zip(al,po.map(chem.score_key,al,chunksize=64)))
      for r in L.itertuples():
          a=[k(x) for x in A[r.molecule_id].split(';') if x]; b=[k(x) for x in B[r.molecule_id].split(';') if x]; t=k(r.smiles); ra=a.index(t)+1 if t in a else 0; rb=b.index(t)+1 if t in b else 0
          o.append(dict(g=str(getattr(r,'src_library','NP'))[:9],lead=a[0]!=b[0],chg=a!=b,newlead_in_old=b[0] in a,d=(1/rb if rb else 0)-(1/ra if ra else 0),broke=ra==1 and rb!=1,made=rb==1 and ra!=1,ra=ra))
      o=pd.DataFrame(o); print(d); print(o.groupby('g').agg(n=('d','size'),lead=('lead','sum'),broke=('broke','sum'),made=('made','sum'),net=('d','sum')).sort_values('n',ascending=False).head(12).to_string()); x=o[o.lead]; print('lead changes',len(x),'new leader was already in list',x.newlead_in_old.sum(),'net RR on them',x.d.sum(),'| changed without lead change',(o.chg&~o.lead).sum(),o[o.chg&~o.lead].d.sum())
