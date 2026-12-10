"""Fresh-data test of rule GX1 (fixed before looking): analog top-1 score >= T, direct < 0.80, analog top-1 already in the
leader's top 25 but not rank 1 -> promote to rank 1. Primary T = 2.0 (raw r4). Queries that were in FP1 are EXCLUDED."""
import json,sys,numpy as np,pandas as pd,glob
pop=pd.read_csv(glob.glob('external/**/pool_popularity.csv',recursive=True)[0]); kc=[c for c in pop.columns if 'ik' in c.lower() or 'key' in c.lower()][0]
pk=pop[kc].astype(str).str[:14].to_numpy(); popv=pop['pop'].fillna(0).to_numpy(); print('pool',len(pk),kc,list(pop.columns)[:8])
q=pd.read_parquet('experiment/runs/rg1/rg1__queries.parquet'); chk=q[q.truth_in_window]; print('row alignment truth_pid->key %.4f'%(pk[chk.truth_pid]==chk.key14).mean())
Q=pd.read_parquet('experiment/runs/GX/analog_top1.parquet').set_index('qkey'); FP1=set(json.load(open('experiment/runs/FP1/fp1_panel.json')))
q=q[q.key14.isin(Q.index)&~q.key14.isin(FP1)]
c=pd.read_parquet('experiment/runs/rg1/rg1__cands.parquet',columns=['qid','pid','fp0'],filters=[('qid','in',q.qid.tolist())]).merge(q[['qid','key14']],on='qid')
c['z']=c.groupby('qid').fp0.transform(lambda x:(x-x.mean())/(x.std()+1e-9)); c['pop']=popv[c.pid]; c['k']=pk[c.pid]
rng=np.random.default_rng(0)
for lam in(0,.1):
    c['sc']=c.z+lam*c['pop']; g=c.groupby(['key14','k'],as_index=False).sc.mean().sort_values('sc',ascending=False)
    R=[]
    for k,e in g.groupby('key14',sort=False):
        L=e.k.tolist()[:25]; a=Q.loc[k]; rr=lambda X:next((1/(i+1) for i,x in enumerate(X) if x==k),0.)
        inl=a.ik14 in L[1:]; R.append((a.direct,a.s,a.is_np,inl,a.ik14==L[0],a.ik14==k,L[0]==k,rr([a.ik14]+[x for x in L if x!=a.ik14])-rr(L),rr(L),a.ik14 in L))
    D=pd.DataFrame(R,columns='direct s np inl agree aok lok d base anyl'.split()); E=D[D.direct<.8]
    print('\nleader = FPNet fold0 z +',lam,'* popularity | fresh lists',len(E),'top1 %.3f MRR %.3f'%(E.lok.mean(),E.base.mean()))
    for T in(0,1,1.5,2,2.5,3):
        e=E[(E.s>=T)&E.inl]; n=E[(E.s>=T)&~E.anyl]
        if len(e)<2: continue
        ci=np.percentile(rng.choice(e.d,(4000,len(e))).sum(1),[2.5,97.5]).round(1)
        print('  T>=%.1f IN-LIST swaps %d: analog right %d leader right %d neither %d net RR %+.1f %s || NOT in list %d: analog right %d leader right %d'%(T,len(e),e.aok.sum(),e.lok.sum(),(~e.aok&~e.lok).sum(),e.d.sum(),ci,len(n),n.aok.sum(),n.lok.sum()))
