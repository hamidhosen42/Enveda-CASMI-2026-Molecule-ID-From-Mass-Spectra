"""Does GX-A survive where the LEADER IS CONFIDENT? Fresh lists split by the leader's margin (FPNet z gap rank1-rank2, with
pop), and by whether the analog's path is 1 step. Stronger leaders stand in for the real pipeline's leader."""
import json,numpy as np,pandas as pd,glob
pop=pd.read_csv(glob.glob('external/**/pool_popularity.csv',recursive=True)[0]); pk=pop.inchikey14.astype(str).str[:14].to_numpy(); pv=pop['pop'].fillna(0).to_numpy()
q=pd.read_parquet('experiment/runs/rg1/rg1__queries.parquet');Q=pd.read_parquet('experiment/runs/GX/analog_top1.parquet').set_index('qkey');FP1=set(json.load(open('experiment/runs/FP1/fp1_panel.json')))
q=q[q.key14.isin(Q.index)&~q.key14.isin(FP1)]
c=pd.read_parquet('experiment/runs/rg1/rg1__cands.parquet',filters=[('qid','in',q.qid.tolist())]).merge(q[['qid','key14']],on='qid');c['k']=pk[c.pid]
def test(col,lam,T,tag):
    c['z']=c.groupby('qid')[col].transform(lambda x:(x-x.mean())/(x.std()+1e-9))+lam*pv[c.pid]
    g=c.groupby(['key14','k'],as_index=False).z.mean().sort_values('z',ascending=False);R=[]
    for k,e in g.groupby('key14',sort=False):
        L=e.k.tolist()[:25];z=e.z.to_numpy();a=Q.loc[k]
        if a.direct>=.8: continue
        ok=L[0]==k
        if a.s>=T and a.ik14 in L[1:]: R.append((z[0]-z[L.index(a.ik14)],a.ik14==k,ok,L.index(a.ik14)+1,1.))
        else: R.append((np.nan,0,ok,0,0.))
    D=pd.DataFrame(R,columns='gap aok lok rk f'.split());e=D[D.f==1];print(f'{tag} T={T}: lists {len(D)} leader acc {D.lok.mean():.3f} | swaps {len(e)} analog right {int(e.aok.sum())} leader right {int(e.lok.sum())}')
    for lo,hi in((0,.25),(.25,.5),(.5,1),(1,9)):
        x=e[(e.gap>=lo)&(e.gap<hi)]
        if len(x): print(f'    leader margin {lo}-{hi}: n {len(x)} analog right {int(x.aok.sum())} leader right {int(x.lok.sum())}')
    for lo,hi in((2,2),(3,5),(6,25)):
        x=e[e.rk.between(lo,hi)]
        if len(x): print(f'    analog at rank {lo}-{hi}: n {len(x)} analog right {int(x.aok.sum())} leader right {int(x.lok.sum())}')
for T in(1.5,2):
    test('fp0',.1,T,'clean leader (fold0+pop)'); test('fp_all',0,T,'STRONG LEAKY leader (5 FPNets that saw the truth)')
