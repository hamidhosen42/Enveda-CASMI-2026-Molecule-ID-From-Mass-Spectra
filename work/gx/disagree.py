import json,sys,numpy as np,pandas as pd,importlib.util
s=importlib.util.spec_from_file_location('g','external/datasets/v4g_icegl_docs/casmi26-glacier__gl_fuse.py');g=importlib.util.module_from_spec(s);s.loader.exec_module(g)
P=json.load(open('experiment/runs/FP1/fp1_panel.json'));Q=pd.read_parquet('experiment/runs/GX/analog_top1.parquet').set_index('qkey')
rows=[]
for k,p in P.items():
    if k not in Q.index: continue
    q=Q.loc[k]; sm=p['smiles']
    def o(lam): return g.rerank_multi(sm,None,[1/(i+1) for i in range(len(sm))],p['formulas'],[p['ice'],p['gl']],[lam,lam],top_n=25,min_covered=2)
    ks=[p['keys'][i] for i in o(1.0)]
    rr=lambda L:next((1/(i+1) for i,x in enumerate(L[:25]) if x==k),0.)
    a=q.ik14; base=rr(ks); r1=rr([a]+[x for x in ks if x!=a]); r2=rr([ks[0]]+([a] if a!=ks[0] else [])+[x for x in ks[1:] if x!=a])
    # Class-3 simulation: the truth is in no catalogue (removed from the pool list)
    k3=[x for x in ks if x!=k]; c0=0.; c1=rr([a]+[x for x in k3 if x!=a]); c2=rr([k3[0],a]) if k3 else c1
    rows.append((p['group'],q.direct,q.p,a!=ks[0],a==k,ks[0]==k,r1-base,r2-base,c1,c2,a in ks,base))
D=pd.DataFrame(rows,columns='g direct p dis a_ok l_ok d1 d2 c1 c2 inlist base'.split());D.to_parquet('experiment/runs/GX/dis.parquet')
print('panel',len(D),D.g.value_counts().to_dict())
for grp in('np','hold'):
  for nm,E in(('direct<.8',D[(D.g==grp)&(D.direct<.8)]),):
    print('\n',grp,nm,'n',len(E),'base MRR %.3f'%E.base.mean())
    for t in(0,.3,.5,.6,.7,.8,.9):
        e=E[E.p>=t];d=e[e.dis]
        if len(d)<3: continue
        print('  p>=%.1f: lists %d, disagree %d: analog right %d, leader right %d, neither %d | RANK1 net RR %+.1f | RANK2 net RR %+.1f | truth-absent sim: rank1 gain %.1f rank2 gain %.1f of %d lists'%(t,len(e),len(d),d.a_ok.sum(),d.l_ok.sum(),(~d.a_ok&~d.l_ok).sum(),d.d1.sum(),d.d2.sum(),e.c1.sum(),e.c2.sum(),len(e)))
