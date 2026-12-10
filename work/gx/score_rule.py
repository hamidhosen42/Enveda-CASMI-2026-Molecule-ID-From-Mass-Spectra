"""Same test with the ranker's raw top-1 score only (what the notebook can rebuild from analog_cands.json)."""
import numpy as np,pandas as pd
Q=pd.read_parquet('experiment/runs/GX/analog_top1.parquet').set_index('qkey')
D=pd.read_parquet('experiment/runs/GX/dis.parquet')
import json
P=json.load(open('experiment/runs/FP1/fp1_panel.json')); D['k']=[k for k in P if k in Q.index]; D['s']=D.k.map(Q.s)
rng=np.random.default_rng(0)
for g in('np','hold'):
    E=D[(D.g==g)&(D.direct<.8)]
    print(g,len(E))
    for q in(5,10,15,20,25,30,40,50):
        t=np.quantile(E.s,1-q/100); e=E[E.s>=t]; d=e[e.dis]
        x1=np.where((E.s>=t)&E.dis,E.d1,0); x2=np.where((E.s>=t)&E.dis,E.d2,0)
        ci=lambda x:np.percentile(rng.choice(x,(3000,len(x))).mean(1),[2.5,97.5]).round(4)
        print('  top%2d%% s>=%.2f dis %d: analog ok %d leader ok %d | rank1 dMRR %+.4f %s | rank2 dMRR %+.4f %s | truth absent: top1 ok %d/%d'%(q,t,len(d),d.a_ok.sum(),d.l_ok.sum(),x1.mean(),ci(x1),x2.mean(),ci(x2),e.a_ok.sum(),len(e)))
