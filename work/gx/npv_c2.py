import pandas as pd,numpy as np,glob
from rdkit import Chem,RDLogger; RDLogger.DisableLog('rdApp.*')
c={}
def k(s):
    if s not in c:
        m=Chem.MolFromSmiles(s); c[s]=Chem.MolToInchiKey(m)[:14] if m else ''
    return c[s]
d='experiment/runs/npv_c2/'; lab=pd.read_parquet(d+'npv_private__labels.parquet'); tr=dict(zip(lab.molecule_id,lab.inchikey14))
Q=pd.read_parquet('experiment/runs/GX/analog_top1.parquet'); Q=Q[Q.is_np==1].set_index('qkey')
for f in('npv_eval__answers__submission_baseline0465.csv','npv_eval__answers__submission_pre_apex_extlib.csv','npv_eval__answers__submission.csv'):
    S=pd.read_csv(d+f,dtype=str,keep_default_na=False)
    for T in(1,1.5,2):
        n=ao=lo=0;b=0;tot=0
        for m,x in zip(S.molecule_id,S.smiles):
            t=tr.get(m)
            if t not in Q.index: continue
            a=Q.loc[t];L=[k(s) for s in x.split(';') if s]; tot+=1;b+=L[0]==t
            if a.direct<.8 and a.s>=T and a.ik14 in L[1:]: n+=1;ao+=a.ik14==t;lo+=L[0]==t
        print(f[18:],'lists',tot,'leader acc %.3f'%(b/tot),'T',T,'swaps',n,'analog right',ao,'leader right',lo)
