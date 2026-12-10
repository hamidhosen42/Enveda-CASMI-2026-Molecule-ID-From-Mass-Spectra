import pandas as pd,numpy as np,hashlib
from rdkit import Chem,RDLogger; RDLogger.DisableLog('rdApp.*')
c={}
def k(s):
    if s not in c:
        m=Chem.MolFromSmiles(s); c[s]=Chem.MolToInchiKey(m)[:14] if m else ''
    return c[s]
X=pd.read_csv('experiment/runs/xna/xna.csv').set_index('molecule_id'); T=pd.read_csv('experiment/runs/xna/xna_labels.csv').set_index('molecule_id').inchikey14
print('molecules',len(T),'with analog',len(X),'direct<.8',(X.direct<.8).sum(),'top1 right %.3f'%np.mean([X.top[m]==T[m] for m in X.index]))
rng=np.random.default_rng(0); rr=lambda L,t:next((1/(i+1) for i,x in enumerate(L[:25]) if x==t),0.)
for f in('pre_apex_extlib','baseline0465','final'):
    S=pd.read_csv('experiment/runs/xn_x2/npv_eval__answers__submission'+('' if f=='final' else '_'+f)+'.csv',dtype=str,keep_default_na=False); LL={m:[k(s) for s in x.split(';') if s] for m,x in S.values}
    print('\n',f,'leader acc %.3f'%np.mean([LL[m][0]==T[m] for m in T.index]))
    for t in(0,1,1.5,2,2.5):
        d=[];ao=lo=n=0; gc=gg=gn=0
        for m in T.index:
            x=0.
            if m in X.index and X.direct[m]<.8 and X.s[m]>=t:
                L,a=LL[m],X.top[m]
                if a in L[1:]:
                    x=rr([a]+[y for y in L if y!=a],T[m])-rr(L,T[m]); n+=1; ao+=a==T[m]; lo+=L[0]==T[m]
                elif a not in L: gn+=1; gc+=rr([a]+L,T[m])-rr(L,T[m])
                L0=[y for y in L if y!=T[m]]
            d.append(x)
        d=np.array(d); ci=np.percentile(rng.choice(d,(4000,len(d))).sum(1),[2.5,97.5]).round(1)
        print('  T>=%.1f IN-LIST swaps %d analog right %d leader right %d net RR %+.2f %s | NOVEL n %d, rank-1 cost %+.2f'%(t,n,ao,lo,d.sum(),ci,gn,gc))
# novel-truth simulation: same analog answers, truth removed from every list (what a Class 3 molecule looks like)
E=X[X.direct<.8]
for t in(1,1.5,2,2.5): e=E[E.s>=t]; print('truth-absent sim T>=%.1f lists %d analog top1 right %d'%(t,len(e),sum(e.top[m]==T[m] for m in e.index)))
