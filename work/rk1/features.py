"""RK1 per-candidate features for ranks 1-3 of the real pipeline lists (CPU). usage: python -I features.py PROJ SHIM"""
import sys
PROJ,SHIM=sys.argv[1:3]; sys.path[:0]=[SHIM,PROJ+'/external/code_v3']
import numpy as np,pandas as pd,torch,warnings; warnings.filterwarnings('ignore')
from multiprocessing import get_context
from casmi import chem,frag as F,fpnet
from rdkit import Chem,RDLogger; RDLogger.DisableLog('rdApp.*')
from rdkit.Chem.rdMolDescriptors import CalcMolFormula
from rdkit.Chem.Scaffolds.MurckoScaffold import MurckoScaffoldSmiles
STG=['submission_e006_control','submission_baseline0465','submission_public0466','submission_before_mass_lead']
def ik(s):
    m=Chem.MolFromSmiles(s); return Chem.MolToInchiKey(m)[:14] if m else ''
def one(a):
    s,pk=a; m=Chem.MolFromSmiles(s)
    try: fr=F.frag_features(F.fragments_for_smiles(s),pk)
    except Exception: fr=np.full(5,np.nan)
    return fr,chem.raw_fingerprint(s),chem.score_key(s),CalcMolFormula(m),ik(s)
def main():
    torch.set_num_threads(8); D=PROJ+'/external/datasets/dmitriigluzdov__casmi26-fold-safe-fpnet/'
    BITS=np.load(D+'fp_bits.npy'); ck=torch.load(D+'fpnet_fold0.pt',map_location='cpu',weights_only=True)
    M=fpnet.FPNet(ck['nbits'],d=ck['d'],layers=ck['layers'],heads=ck.get('heads',8)); M.load_state_dict(ck['model']); M.eval()
    Q=pd.read_parquet(PROJ+'/experiment/runs/rg1/rg1__queries.parquet'); S=pd.read_parquet(PROJ+'/experiment/runs/rg1/rg1__query_spectra.parquet'); S=S[S.qid.isin(Q[Q.set!='TR'].qid)]
    pop=pd.read_csv(PROJ+'/external/datasets/dmitriigluzdov__casmi26-pubchem-popularity-prior/pool_popularity.csv',usecols=['inchikey14','pop']).drop_duplicates('inchikey14').set_index('inchikey14')['pop'].to_dict()
    nsp=dict(zip(Q.qid,Q.n_spec)); rows=[]
    for tag,d,st in(('xn','xn_x2','T2'),('c2','npv_c2','T1')):
        rd=lambda f:{m:[x for x in s.split(';') if x] for m,s in pd.read_csv(f'{PROJ}/experiment/runs/{d}/npv_eval__answers__{f}.csv',dtype=str,keep_default_na=False).values}
        B=rd('submission_pre_apex_extlib'); G={f:rd(f) for f in STG}; L=pd.read_parquet(f'{PROJ}/experiment/runs/{d}/npv_private__labels.parquet'); qk=Q[Q.set==st].groupby('key14').qid.apply(list).to_dict()
        jobs=[];idx=[]
        for r in L.itertuples():
            q=qk.get(r.inchikey14,[]); s=S[S.qid.isin(q)]; pk=[];it=[]
            for x in s.itertuples():
                ad=chem.ADDUCT_LIST[int(x.adduct_ix)]; mz=np.asarray(x.mz,float); i=np.asarray(x.it,float); pk.append((mz,i/i.max(),ad)); a,b=fpnet.prep_peaks(mz,i,float(x.prec))
                it.append(dict(mz=a,it=b,prec=float(x.prec),adduct_ix=int(x.adduct_ix),ce=0.,ce_known=0.,n_merged=min(int(nsp[x.qid]),8),mode=1. if ad.endswith('+') else -1.))
            z=None
            if it:
                with torch.no_grad(): z=M(*fpnet.collate(it,'cpu'))[0].float().numpy().mean(0)
            for k,c in enumerate(B[r.molecule_id][:3]): jobs.append((c,pk)); idx.append((r,k,c,z))
        with get_context('spawn').Pool(9) as p: R=p.map(one,jobs,chunksize=4)
        kc={}
        def K(x):
            if x not in kc: kc[x]=ik(x)
            return kc[x]
        T={r.molecule_id:chem.score_key(r.smiles) for r in L.itertuples()}; SR={(f,m):{K(x):i+1 for i,x in reversed(list(enumerate(v)))} for f in STG for m,v in G[f].items()}
        for (r,k,c,z),(fr,fp,sk,fm,key) in zip(idx,R):
            o=dict(panel=tag,mid=r.molecule_id,rank=k+1,y=int(sk==T[r.molecule_id] or key==r.inchikey14),lib=str(getattr(r,"src_library","np")),scaf=MurckoScaffoldSmiles(r.smiles) or r.smiles,formula=fm,lpop=np.log1p(max(pop.get(key,0) or 0,0)),fp0=float(fp[BITS].astype(float)@z) if fp is not None and z is not None else np.nan,smiles=c)
            o.update({'fr%d'%i:v for i,v in enumerate(fr)} if z is not None else {}); o.update({'s%d'%i:SR[f,r.molecule_id].get(key,40) for i,f in enumerate(STG)}); rows.append(o)
        print(tag,len(L),'no spectra',sum(1 for r in L.itertuples() if r.inchikey14 not in qk),flush=True)
    X=pd.DataFrame(rows); X.to_parquet(PROJ+'/experiment/runs/rk1_features.parquet'); print(X.groupby(['panel','rank']).y.mean(),X.isna().sum()[lambda v:v>0],X.drop(columns='smiles').head(3).T)
if __name__=='__main__': main()
