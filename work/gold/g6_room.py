"""GOLD-06 room: where analog truth is at rank 2-5, is the top-1 a site isomer (same edit path) or a different edit/parent?"""
import pandas as pd,lightgbm as lgb,numpy as np
D=pd.read_parquet('experiment/runs/R4_full/r4_dataset.parquet'); D['path_code']=D.path_code.astype('category')
FE=["n_nb","max_sc","sum_sc","min_rank","max_nm","min_steps","n_alt","frag","frag_rank","frag_gap","n_cands","path_code","q_best_sc","sc_gap","atoms","fp_f0_z","fp_f0_rank"]
pr=dict(objective='lambdarank',learning_rate=.05,num_leaves=31,min_data_in_leaf=40,feature_fraction=.8,bagging_fraction=.8,bagging_freq=1,lambda_l2=1.,verbose=-1,seed=0,lambdarank_truncation_level=25)
def fit(d): d=d[d.qid.isin(d.qid[d.label==1])].sort_values('qid'); return lgb.train(pr,lgb.Dataset(d[FE],d.label,group=d.groupby('qid',sort=False).size().values,categorical_feature=['path_code']),300)
H=D[D.is_np==0].copy(); N=D[D.is_np==1].copy(); H['p']=np.nan
for f in range(5): H.loc[H.fold==f,'p']=fit(H[H.fold!=f]).predict(H.loc[H.fold==f,FE])
N['p']=fit(H).predict(N[FE])
for lab,E in(('NP',N),('hold',H)):
    E['r']=E.groupby('qid').p.rank(ascending=False,method='first'); t=E[(E.label==1)&E.r.between(2,5)].merge(E[E.r==1],on='qid',suffixes=('','1'))
    same=(t.path==t.path1)&(t.max_sc.round(5)==t.max_sc1.round(5))&(t.min_rank==t.min_rank1)
    live=(t.direct<.8)&(t.p1>=-.5)
    print(lab,'truth at analog rank 2-5',len(t),'| top-1 is a site isomer (same parent evidence, same edit)',same.sum(),'| of those single-step',(same&(t.min_steps==1)).sum(),'| live gate (direct<.8,pred>=-.5)',(same&live).sum(),'| higher frag than top-1 (feature already used)',(t.frag>t.frag1).sum(),'lower',(t.frag<t.frag1).sum(),'tie',(t.frag==t.frag1).sum())
    t1=E[E.r==1]; print('   top-1 right',(t1.label==1).sum(),'| of them live gate',((t1.label==1)&(t1.direct<.8)&(t1.p>=-.5)).sum())
