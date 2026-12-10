"""GX7 offline check: how often is the analog channel's top-1 right, and can a query-level confidence find the cases
where it is right often enough to be inserted at rank 2 (or rank 1)?
Queries: R4 set (fold-0 hold identities + NP panel), self excluded from the library, fold-0 FPNet features only.
hold: 5-fold OOF by molecule. np: ranker fitted on hold only. Queries whose truth is not among the candidates COUNT as wrong."""
import json, numpy as np, pandas as pd, lightgbm as lgb
R='experiment/runs/R4_full/'; rep=json.load(open(R+'report_r4.json'))
F=pd.read_parquet(R+'r4_dataset.parquet'); F['path_code']=F.path_code.astype('category')
txt=open(R+'analog_ranker_r4.txt').read(); fe=[l for l in txt.splitlines() if l.startswith('feature_names=')][0].split('=')[1].split()
assert not [c for c in fe if c.startswith('fp_ab')], 'leaky features'
F=F.sort_values('qid').reset_index(drop=True); pos=F.groupby('qid').label.transform('max')
P=dict(objective='lambdarank',learning_rate=.05,num_leaves=31,min_data_in_leaf=40,feature_fraction=.8,bagging_fraction=.8,bagging_freq=1,lambda_l2=1.,verbose=-1,seed=42,lambdarank_truncation_level=25)
def fit(d):
    return lgb.train(P,lgb.Dataset(d[fe],d.label,group=d.groupby('qid',sort=False).size().to_numpy(),categorical_feature=['path_code']),300)
F['s']=np.nan; h=F.is_np==0
for k in range(5):
    m=fit(F[h&(F.fold!=k)&(pos==1)]); ix=h&(F.fold==k); F.loc[ix,'s']=m.predict(F.loc[ix,fe])
m=fit(F[h&(pos==1)]); F.loc[~h,'s']=m.predict(F.loc[~h,fe])
F['r']=F.groupby('qid').s.rank(ascending=False,method='first')
T=F[F.r==1].set_index('qid'); T2=F[F.r==2].set_index('qid').s
Q=T[['ik14','qkey','is_np','fold','label','s','direct','n_cands','max_sc','frag','frag_rank','fp_f0_z','fp_f0_rank','n_nb','min_steps','n_alt','max_nm','sum_sc','q_best_sc']].copy()
Q['gap']=(T.s-T2).fillna(9); Q['soft']=F.groupby('qid').s.apply(lambda x:1/np.exp(x-x.max()).sum()); Q['has']=F.groupby('qid').label.max()
Q.to_parquet('experiment/runs/GX/analog_top1.parquet')
for n,d in(('hold',Q[Q.is_np==0]),('np',Q[Q.is_np==1])):
    for sub,e in(('all',d),('direct<0.8',d[d.direct<.8])):
        print(n,sub,'queries',len(e),'truth among cands %.3f'%e.has.mean(),'top1 right %.3f'%e.label.mean(),'top2-5 %.3f'%F[F.qid.isin(e.index)&F.r.between(2,5)].label.sum().__truediv__(len(e)))
# confidence model on hold (5-fold), tested on hold OOF and np
cf=['s','direct','n_cands','max_sc','frag','frag_rank','fp_f0_z','fp_f0_rank','n_nb','min_steps','n_alt','max_nm','sum_sc','q_best_sc','gap','soft']
C=dict(objective='binary',learning_rate=.03,num_leaves=8,min_data_in_leaf=60,feature_fraction=.8,bagging_fraction=.8,bagging_freq=1,verbose=-1,seed=0)
H=Q[Q.is_np==0]; Q['p']=np.nan
for k in range(5):
    b=lgb.train(C,lgb.Dataset(H[H.fold!=k][cf],H[H.fold!=k].label),250); ix=H.index[H.fold==k]; Q.loc[ix,'p']=b.predict(H.loc[ix,cf])
b=lgb.train(C,lgb.Dataset(H[cf],H.label),250); ix=Q.index[Q.is_np==1]; Q.loc[ix,'p']=b.predict(Q.loc[ix,cf])
from sklearn.metrics import roc_auc_score as auc
for n,d in(('hold',Q[(Q.is_np==0)&(Q.direct<.8)]),('np',Q[(Q.is_np==1)&(Q.direct<.8)])):
    print('\n',n,'direct<0.8 n',len(d),'AUC: ranker score %.3f gap %.3f soft %.3f conf %.3f'%tuple(auc(d.label,d[c]) for c in('s','gap','soft','p')))
    for c in('s','p'):
        o=d.sort_values(c,ascending=False)
        print('  by',c,' '.join('top%d%%: %.2f'%(q,o.label.head(max(1,int(len(o)*q/100))).mean()) for q in(5,10,20,30,50,100)))
    Q.to_parquet('experiment/runs/GX/analog_top1.parquet')
    for t in(.3,.4,.5,.6,.7,.8):
        e=d[d.p>=t]; print('  p>=%.1f n %d (%.0f%%) right %.2f'%(t,len(e),100*len(e)/len(d),e.label.mean() if len(e) else 0))
