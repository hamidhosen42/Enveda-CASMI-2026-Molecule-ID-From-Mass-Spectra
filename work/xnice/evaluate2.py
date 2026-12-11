"""XNICE full-panel vs complete-case report (same rules as evaluate.py, thresholds unchanged). Missing ICE/GL scores are never 0:
the live fusion (gl_fuse.rerank_multi) gives an unscored candidate z = 0 inside its formula group; lists with no score stay as they are."""
import sys,json; import numpy as np,pandas as pd
sys.path[:0]=['work/xnice']; import evaluate as E
from collections import Counter
from multiprocessing import Pool
def main():
    R='experiment/runs/xnice/'; P=[]
    for tag,d in(('xn','xn_x2'),('c2','npv_c2')):
        I=json.load(open(R+f'xnice_ice_{tag}.json')); G=json.load(open(R+f'xnice_gl_{tag}.json'))
        B=dict(pd.read_csv(f'experiment/runs/{d}/npv_eval__answers__submission_pre_apex_extlib.csv',dtype=str,keep_default_na=False).values); L=pd.read_parquet(f'experiment/runs/{d}/npv_private__labels.parquet')
        al=sorted({x for s in B.values() for x in s.split(';') if x}|set(L.smiles))
        with Pool(9) as po: K=dict(zip(al,po.map(E.chem.score_key,al,chunksize=32)))
        for r in L.itertuples():
            s=[x for x in B[r.molecule_id].split(';') if x][:25]; ice,gl=[{k:v for k,v in (x.get(tag+':'+r.molecule_id) or {}).items() if v is not None} for x in(I,G)]
            f=[E.CalcMolFormula(E.Chem.MolFromSmiles(x)) for x in s]; c=Counter(f); grp=[x for x,y in zip(s,f) if c[y]>=2]
            P.append(dict(tag=tag,mx=str(getattr(r,'src_library','np')).startswith('MULTIPLEX'),sc=E.MurckoScaffoldSmiles(r.smiles) or r.smiles,s=s,f=f,ice=ice,gl=gl,
                          pos=next((i for i,x in enumerate(s) if K[x]==K[r.smiles]),-1),complete=bool(grp) and all(x in ice and x in gl for x in grp),scored=bool(ice or gl)))
    rr=lambda o,p: 1/(o.index(p['pos'])+1) if p['pos']>=0 else 0.
    rng=np.random.default_rng(0)
    def ci(v,g):
        s=pd.Series(v).groupby(g).sum().values
        return np.percentile(rng.choice(s,(4000,len(s))).sum(1),[2.5,97.5]).round(2) if len(s) else [0,0]
    def rep(name,A,Bf):
        print('##',name)
        for lab,sel in(('XN',lambda p:p['tag']=='xn'),('XN non-MULTIPLEX',lambda p:p['tag']=='xn' and not p['mx']),('C2 NP',lambda p:p['tag']=='c2')):
            for cc,f2 in(('full panel',lambda p:True),('complete-case',lambda p:p['complete'])):
                q=[p for p in P if sel(p) and f2(p)]
                if not q: print('  %-17s %-13s n 0'%(lab,cc)); continue
                b=np.array([rr(Bf(p),p) if p['scored'] else rr(list(range(len(p['s']))),p) for p in q]); a=np.array([rr(A(p),p) if p['scored'] else rr(list(range(len(p['s']))),p) for p in q]); d=a-b
                print('  %-17s %-13s n %3d MRR %.4f -> %.4f net RR %+.2f scaffold CI %s gains %d (%.2f) losses %d (%.2f)'%(lab,cc,len(q),b.mean(),a.mean(),d.sum(),ci(d,[p['sc'] for p in q]),(d>0).sum(),d[d>0].sum(),(d<0).sum(),-d[d<0].sum()))
    for t in('xn','c2'):
        q=[p for p in P if p['tag']==t]; print(t,'lists',len(q),'any score',sum(p['scored'] for p in q),'complete-case',sum(p['complete'] for p in q),'ICE missing on some group member',sum(p['scored'] and not p['complete'] for p in q))
    rep('H1 lam .50 (x2) vs .25 (x1)',lambda p:E.order(p,.5),lambda p:E.order(p,.25))
    rep('diag x4 (1.0) vs x2 (.50)',lambda p:E.order(p,1.),lambda p:E.order(p,.5))
    for g in(.2,.3): rep(f'H2 gate {g} vs KEEP1 x2',lambda p:E.gate(p,.5,g),lambda p:E.order(p,.5))
if __name__=='__main__': main()
