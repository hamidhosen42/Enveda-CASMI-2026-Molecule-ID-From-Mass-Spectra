"""Diagnostics only (post hoc, cannot change the preregistered verdict)."""
import sys; sys.path.insert(0,'work/rk1')
import rk1_eval as R, numpy as np
A2,Y2,_,_=R.arr('c2'); Y2=Y2*(np.cumsum(Y2,1)==1); A,Y=R.A,R.Y; nm=~np.char.startswith(R.LIB.astype(str),'MULTIPLEX')
FS=R.F; sets={'all':FS,'no pop':[f for f in FS if f!='d_lpop'],'no frag':[f for f in FS if 'fr' not in f],'no stage':[f for f in FS if 'ls' not in f],'pop only':['r2','r3','d_lpop'],'frag only':['r2','r3','d_fr0','d_fr2','d_fr4'],'stage only':['r2','r3','d_ls0','d_ls1','d_ls2','d_ls3'],'pop+frag':['r2','r3','d_lpop','d_fr0','d_fr2','d_fr4']}
for n,fs in sets.items():
    ix=[FS.index(f) for f in fs]; R.F=fs; a=A[:,:,ix]; d=[];w=[];l=[]
    for rep in range(10):
        f=R.folds(R.SCAF,5,np.random.default_rng(rep)); U=np.zeros(Y.shape)
        for k in range(5): U[f==k]=a[f==k]@R.fit(a[f!=k],Y[f!=k],8,0)
        r=R.gain(U,Y,.5); d.append(r[0]);w.append(r[2]);l.append(r[3])
    d=np.mean(d,0);w=np.mean(w,0);l=np.mean(l,0); c=np.percentile(np.random.default_rng(0).choice(d,(3000,len(d))).sum(1),[2.5,97.5]).round(1); u=R.fit(a,Y,8,0); r2=R.gain(A2[:,:,ix]@u,Y2,.5)
    print('%-11s XN net %+.2f %s (+%.0f -%.0f) | non-MX %+.2f (+%.1f -%.1f) | C2 %+.2f (+%d -%d)'%(n,d.sum(),c,w.sum(),l.sum(),d[nm].sum(),w[nm].sum(),l[nm].sum(),r2[0].sum(),r2[2].sum(),r2[3].sum()))
for lab in sorted(set(R.LIB[nm].astype(str)),key=lambda x:-(R.LIB==x).sum())[:5]: print(lab,(R.LIB==lab).sum(),'truth 1/2/3',Y[R.LIB==lab].sum(0))
i=FS.index('d_lpop'); k=Y.sum(1)>0
for q,m in(('MX',~nm),('nonMX',nm)):
    s=m&k&(Y[:,0]==0); print(q,'leader wrong, truth in 2-3:',s.sum(),'truth more popular than leader',np.mean([A[x,Y[x].argmax(),i]>A[x,0,i] for x in np.where(s)[0]]).round(2)); t=m&(Y[:,0]==1); print('  leader right:',t.sum(),'some rival more popular',np.mean(A[t][:,1:,i].max(1)>A[t][:,0,i]).round(2))
