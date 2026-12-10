import sys,glob,os; import numpy as np,pandas as pd
sys.path[:0]=['external/code_v3','/private/tmp/claude-501/s/755875206587/scratchpad/rk1/shim']
from casmi import chem; from rdkit import RDLogger; RDLogger.DisableLog('rdApp.*')
from multiprocessing import Pool
def k(s):
    try: return s,chem.score_key(s)
    except Exception: return s,None
ST=['baseline_submission','submission_e006_control','submission_public0466','submission_control_V2','submission_before_mass_lead','submission_before_rr8','submission_pre_apex_extlib','submission']
def main():
    Q=pd.read_parquet('experiment/runs/rg1/rg1__queries.parquet'); C=pd.read_parquet('experiment/runs/rg1/rg1__cands.parquet')
    for tag,d,st in(('XN','xn_x2','T2'),('C2','npv_c2','T1')):
        L=pd.read_parquet(f'experiment/runs/{d}/npv_private__labels.parquet'); P=f'experiment/runs/{d}/npv_eval__answers__'
        files={os.path.basename(f)[len('npv_eval__answers__'):-4]:f for f in glob.glob(P+'*.csv')}
        T={n:dict(pd.read_csv(f,dtype=str,keep_default_na=False).iloc[:,:2].values) for n,f in files.items()}
        al=sorted({x for B in T.values() for s in B.values() for x in s.split(';') if x}|set(L.smiles))
        with Pool(10) as po: K=dict(po.map(k,al,chunksize=64))
        def rank(n,r,dd=False):
            x=[K[y] for y in T[n][r.molecule_id].split(';') if y][:25]
            if dd: x=list(dict.fromkeys(x))
            return x.index(K[r.smiles])+1 if K[r.smiles] in x else 0
        print('=====',tag,len(L)); R={n:np.array([rank(n,r) for r in L.itertuples()]) for n in T}
        mrr=lambda v: np.where(v>0,1/np.maximum(v,1),0).mean()
        for n in ST: v=R[n]; w=np.array([rank(n,r,True) for r in L.itertuples()]); print('%-30s MRR %.4f dedup %.4f top1 %.3f top3 %.3f R25 %.3f'%(n,mrr(v),mrr(w),(v==1).mean(),((v>0)&(v<=3)).mean(),(v>0).mean()))
        # pool stage: PubChem mass window + fold-0 FPNet alone
        q=Q[Q.set==st]; t=C[C.qid.isin(q.qid)].groupby(['qid','pid']).fp0.max().reset_index(); t=t.merge(q[['qid','key14']],on='qid').groupby(['key14','pid']).fp0.mean().reset_index()
        tp=q.groupby('key14').truth_pid.first(); t['r']=t.groupby('key14').fp0.rank(ascending=False,method='min'); tr=t[t.pid==t.key14.map(tp)].set_index('key14').r
        fr=np.array([tr.get(x,np.nan) for x in L.inchikey14]); n=len(L); cov=L.inchikey14.isin(set(q.key14)); wn=L.inchikey14.map(t.groupby('key14').size())
        print('FPNet alone: covered',int(cov.sum()),'window median',wn.median(),'truth in window',np.isfinite(fr).sum(),{f'R@{x}':round(float((fr<=x).sum()/cov.sum()),3) for x in(1,5,25,100,500)})
        anyst=np.max(np.stack([v>0 for v in R.values()]),0); 
        for last in('submission_pre_apex_extlib','submission'):
            f=R[last]; loss=1-np.where(f>0,1/np.maximum(f,1),0); cl=np.where(f==1,'ok',np.where((f>1)&(f<=3),'ORDER r2-3',np.where(f>3,'ORDER r4-25',np.where(anyst,'SELECTION lost',np.where(np.isfinite(fr),'POOL-RANK too low','not in pool/unknown')))))
            print(last,'total lost RR %.1f of %d'%(loss.sum(),n)); print(pd.DataFrame(dict(c=cl,l=loss)).groupby('c').l.agg(['size','sum']).assign(mrr=lambda x:x['sum']/n).round(4).to_string())
        m=np.isin(R['submission_pre_apex_extlib'],[0]); print('absent lists: FPNet rank quantiles',np.nanquantile(fr[m],[0,.25,.5,.75,1]) if np.isfinite(fr[m]).any() else None)
        if tag=='XN':
            mx=L.src_library.str.startswith('MULTIPLEX').values; f=R['submission_pre_apex_extlib']
            for lab,s in(('MULTIPLEX',mx),('other',~mx)): print(lab,s.sum(),'MRR %.3f R25 %.3f top1 %.3f'%(mrr(f[s]),(f[s]>0).mean(),(f[s]==1).mean()))
            X=pd.read_csv('experiment/runs/xna/xna.csv').set_index('molecule_id'); tk=dict(zip(L.molecule_id,L.inchikey14)); ab=[r.molecule_id for r,x in zip(L.itertuples(),m) if x]
            print('analog top-1 on XN: lists',len(X),'right',sum(X.top[i]==tk[i] for i in X.index),'| on absent lists',sum(i in X.index and X.top[i]==tk[i] for i in ab),'of',len(ab))
    # analog channel funnel (R4 leave-one-out; NP scored by a model trained on hold only, hold by 5-fold)
    import lightgbm as lgb
    D=pd.read_parquet('experiment/runs/R4_full/r4_dataset.parquet'); qs=pd.read_parquet('experiment/runs/R4_full/q_spectra.parquet',columns=['inchikey14','ingest_lib'])
    FE=["n_nb","max_sc","sum_sc","min_rank","max_nm","min_steps","n_alt","frag","frag_rank","frag_gap","n_cands","path_code","q_best_sc","sc_gap","atoms","fp_f0_z","fp_f0_rank"]; D['path_code']=D.path_code.astype('category')
    pr=dict(objective='lambdarank',learning_rate=.05,num_leaves=31,min_data_in_leaf=40,feature_fraction=.8,bagging_fraction=.8,bagging_freq=1,lambda_l2=1.,verbose=-1,seed=0,lambdarank_truncation_level=25)
    def fit(d): d=d[d.qid.isin(d.qid[d.label==1])].sort_values('qid'); return lgb.train(pr,lgb.Dataset(d[FE],d.label,group=d.groupby('qid',sort=False).size().values,categorical_feature=['path_code']),300)
    H=D[D.is_np==0].copy(); N=D[D.is_np==1].copy(); H['p']=np.nan
    for f in range(5): H.loc[H.fold==f,'p']=fit(H[H.fold!=f]).predict(H.loc[H.fold==f,FE])
    N['p']=fit(H).predict(N[FE]); npk=set(N.qkey)|set(qs.inchikey14[qs.ingest_lib=='enveda-np-examples']); allk=set(qs.inchikey14); tot={'NP':len(allk&npk),'hold':len(allk-npk)}
    for lab,E in(('NP',N),('hold',H)):
        E['r']=E.groupby('qid').p.rank(ascending=False,method='first'); t=E[E.label==1]; top=E[E.r==1]
        for s,g in(('all',lambda x:x),('direct<.8',lambda x:x[x.direct<.8])):
            a,b=g(t),g(top); nq=tot[lab] if s=='all' else g(E).qid.nunique()
            print('analog',lab,s,'queries',nq,'raw recall %.3f'%(len(a)/nq),{f'R@{x}':round(float((a.r<=x).sum()/nq),3) for x in(1,2,5,25,100)},'| top1 pred>=-0.5:',int((b.p>=-.5).sum()),'right',int(((b.p>=-.5)&(b.label==1)).sum()))
if __name__=='__main__': main()
