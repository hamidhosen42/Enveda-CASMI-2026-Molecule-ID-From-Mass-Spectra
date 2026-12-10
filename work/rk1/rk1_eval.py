"""RK1 selector evaluation per PREREG.md. usage: python rk1_eval.py"""
import numpy as np,pandas as pd
from scipy.optimize import minimize
X=pd.read_parquet('experiment/runs/rk1_features.parquet'); SC=[f's{i}' for i in range(4)]
g=X.groupby(['panel','mid'])
for c in SC: X['l'+c]=np.log(X[c].clip(upper=40))
for c in('fp0','lpop','fr0','fr2','fr4','ls0','ls1','ls2','ls3'): X['d_'+c]=(X[c]-X.groupby(['panel','mid'])[c].transform('mean')).fillna(0.)
X['r2']=(X['rank']==2)*1.; X['r3']=(X['rank']==3)*1.; X['samef']=(X.formula==X.groupby(['panel','mid']).formula.transform('first'))*1.
F=['r2','r3','samef']+['d_'+c for c in('fp0','lpop','fr0','fr2','fr4','ls0','ls1','ls2','ls3')]
def arr(p):
    Z=X[X.panel==p].sort_values(['mid','rank']); n=len(Z)//3; m=Z.mid.values.reshape(n,3)
    assert (m==m[:,:1]).all()
    return Z[F].values.reshape(n,3,len(F)),Z.y.values.reshape(n,3),Z.scaf.values.reshape(n,3)[:,0],Z.lib.values.reshape(n,3)[:,0]
A,Y,SCAF,LIB=arr('xn'); Y=Y*(np.cumsum(Y,1)==1)
def fit(A,Y,l2,base):
    k=Y.sum(1)>0; a=A[k]; y=Y[k]; sd=a.std((0,1))+1e-6; a=a/sd
    def f(w):
        u=a@w; u=u-u.max(1,keepdims=True); p=np.exp(u); p/=p.sum(1,keepdims=True)
        return -np.log(p[y>0]+1e-12).sum()+l2*(w[2:]**2).sum(),-((y-p)[...,None]*a).sum((0,1))+2*l2*np.r_[0,0,w[2:]]
    return minimize(f,np.zeros(len(F)),jac=True,method='L-BFGS-B').x/sd
RR=1/np.arange(1,4)
def gain(U,Y,t):
    """per-list change in reciprocal rank when the best of ranks 2-3 beats rank 1 by > t"""
    j=U[:,1:].argmax(1)+1; s=U[np.arange(len(U)),j]-U[:,0]>t; d=np.zeros(len(U)); pos=np.where(Y.sum(1)>0,Y.argmax(1),-1)
    for i in np.where(s)[0]:
        o=[j[i]]+[q for q in range(3) if q!=j[i]]
        if pos[i]>=0: d[i]=RR[o.index(pos[i])]-RR[pos[i]]
    w=s&(Y[np.arange(len(U)),j]>0); l=s&(Y[:,0]>0)
    return d,s,w,l
L2=(.5,2,8,32); TH=(0,.25,.5,1,1.5,2,9)
def folds(gr,k,rng):
    u=np.unique(gr); f=dict(zip(u,rng.integers(0,k,len(u)))); return np.array([f[x] for x in gr])
def choose(A,Y,G,rng):
    f=folds(G,3,rng); best=(-1e9,)
    for l in L2:
        U=np.zeros(Y.shape)
        for k in range(3): 
            if (f==k).any(): U[f==k]=A[f==k]@fit(A[f!=k],Y[f!=k],l,0)
        for t in TH: best=max(best,(gain(U,Y,t)[0].sum(),l,t))
    return best[1:]
if __name__=='__main__':
    print('lists',len(Y),'rank1/2/3 truth',Y.sum(0),'scaffolds',len(set(SCAF)))
    D=[];W=[];L=[];NS=[]
    for rep in range(20):
        rng=np.random.default_rng(rep); f=folds(SCAF,5,rng); d=np.zeros(len(Y)); w=d.copy();lo=d.copy();s=d.copy()
        for k in range(5):
            te=f==k; l,t=choose(A[~te],Y[~te],SCAF[~te],rng); r=gain(A[te]@fit(A[~te],Y[~te],l,0),Y[te],t); d[te],s[te],w[te],lo[te]=r
        D.append(d);W.append(w);L.append(lo);NS.append(s)
    m=np.mean(D,0); rng=np.random.default_rng(1); ci=np.percentile(rng.choice(m,(5000,len(m))).sum(1),[2.5,97.5])
    print('OOF net RR %.2f CI %s | per-repeat %s'%(m.sum(),ci.round(2),np.sum(D,1).round(1))); print('swaps %.1f gains %.1f losses %.1f'%(np.sum(NS,1).mean(),np.sum(W,1).mean(),np.sum(L,1).mean()))
    nm=~np.char.startswith(LIB.astype(str),'MULTIPLEX'); print('non-MULTIPLEX n',nm.sum(),'net %.2f'%m[nm].sum())
    # fixed-margin diagnostics (not decision)
    f=folds(SCAF,5,np.random.default_rng(99)); U=np.zeros(Y.shape)
    for k in range(5): U[f==k]=A[f==k]@fit(A[f!=k],Y[f!=k],2,0)
    for t in TH[:-1]: r=gain(U,Y,t); print('  diag margin',t,'swaps',r[1].sum(),'gain',r[2].sum(),'loss',r[3].sum(),'net %.2f'%r[0].sum())
    l,t=choose(A,Y,SCAF,np.random.default_rng(7)); w=fit(A,Y,l,0); print('final L2,margin',l,t,dict(zip(F,w.round(3))))
    A2,Y2,_,_=arr('c2'); Y2=Y2*(np.cumsum(Y2,1)==1)
    for tt in(t,0,.5,1): r=gain(A2@w,Y2,tt); print('C2 margin',tt,'n',len(Y2),'rank truth',Y2.sum(0),'swaps',r[1].sum(),'gain',r[2].sum(),'loss',r[3].sum(),'net %.2f'%r[0].sum())
    print('single-feature diag (swap when best of 2-3 beats leader by the top-quantile gap):')
    for i,n in enumerate(F[3:],3):
        for sg in(1,-1):
            V=sg*A[:,:,i]; gp=V[:,1:].max(1)-V[:,0]
            for q in(.7,.85,.95):
                r=gain(V,Y,max(np.quantile(gp,q),1e-9)); print('  ',n,sg,q,'swaps',r[1].sum(),'+%d -%d net %.2f'%(r[2].sum(),r[3].sum(),r[0].sum())) if r[0].sum()>0 else None
