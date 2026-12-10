"""How likely is XR4 (ICE/GL lam 0.50) to beat the 0.531 clump (lam 0.25) on private? FP1 panel, KEEP1, resampled private sets.
Assumes ~270 private molecules, 31% of lists non-weak (the only ones the fusion touches), FP1 behaviour transfers."""
import os,sys; import numpy as np
src=open('work/fusion_panel/eval_fp.py').read().split("grp = np.array")[0]; ns={'__file__':os.path.abspath('work/fusion_panel/eval_fp.py')}; sys.argv=['x','experiment/runs/FP1/fp1_panel.json']; exec(compile(src,'h','exec'),ns)
M,o,rr=ns['mols'],ns['order_of'],ns['rr']; g=np.array([p['group'] for p in M]); V={l:np.array([rr(o(p,l,l,True),p['truth']) for p in M]) for l in (0,.25,.5,1.)}
rng=np.random.default_rng(0)
for grp in('np','hold'):
    m=g==grp
    for a,b in((.5,.25),(1.,.5)):
        d=(V[a]-V[b])[m]; s=rng.choice(d,(20000,84)).sum(1)/270; pub=rng.choice(d,(20000,40)).sum(1)/130
        print(grp,f'lam {a} vs {b}: per-list {d.mean():+.4f}, changed {np.mean(d!=0):.3f} (up {sum(d>0)} down {sum(d<0)}) | private delta mean {s.mean():+.5f} 5-95% [{np.percentile(s,5):+.4f},{np.percentile(s,95):+.4f}] P>0 {np.mean(s>1e-9):.2f} P=0 {np.mean(abs(s)<=1e-9):.2f} P<0 {np.mean(s<-1e-9):.2f}')
        if a==.5:
            q=abs(pub-.001)<.0005; print('   given public +0.001 (n=%d): P(private>0) %.2f'%(q.sum(),np.mean(s[q]>1e-9)))
