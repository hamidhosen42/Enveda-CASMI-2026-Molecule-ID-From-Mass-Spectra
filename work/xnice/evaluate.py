"""XNICE analysis (PREREG.md). usage: .venv/bin/python work/xnice/evaluate.py"""
import sys,json; import numpy as np,pandas as pd
sys.path[:0]=['external/code_v3','/private/tmp/claude-501/s/755875206587/scratchpad/rk1/shim','external/datasets/v4g_icegl_docs']
import importlib.util
sp=importlib.util.spec_from_file_location('g','external/datasets/v4g_icegl_docs/casmi26-glacier__gl_fuse.py'); G=importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
from casmi import chem
from rdkit import Chem
from rdkit.Chem.rdMolDescriptors import CalcMolFormula
from rdkit.Chem.Scaffolds.MurckoScaffold import MurckoScaffoldSmiles
from multiprocessing import Pool
def order(p,l,keep=True):
    s,f,sd=p['s'],p['f'],[p['ice'],p['gl']]
    if keep: o=G.rerank_multi(s[1:],None,[1/(i+2) for i in range(len(s)-1)],f[1:],sd,[l,l],top_n=len(s)-1); return [0]+[i+1 for i in o]
    return G.rerank_multi(s,None,[1/(i+1) for i in range(len(s))],f,sd,[l,l],top_n=25)
def gate(p,l,d):
    k=order(p,l); c=order(p,l,False)[0]
    if c==0 or p['f'][c]!=p['f'][0]: return k
    for sd in(p['ice'],p['gl']):
        a,b=sd.get(p['s'][c]),sd.get(p['s'][0])
        if a is None or b is None or a-b<d: return k
    return [c]+[x for x in k if x!=c]
def main():
    P=[]; R='experiment/runs/xnice/'
    for tag,d in(('xn','xn_x2'),('c2','npv_c2')):
        I=json.load(open(R+f'xnice_ice_{tag}.json')); g=json.load(open(R+f'xnice_gl_{tag}.json'))
        B=dict(pd.read_csv(f'experiment/runs/{d}/npv_eval__answers__submission_pre_apex_extlib.csv',dtype=str,keep_default_na=False).values); L=pd.read_parquet(f'experiment/runs/{d}/npv_private__labels.parquet')
        al=sorted({x for s in B.values() for x in s.split(';') if x}|set(L.smiles))
        with Pool(9) as po: K=dict(zip(al,po.map(chem.score_key,al,chunksize=32)))
        for r in L.itertuples():
            s=[x for x in B[r.molecule_id].split(';') if x][:25]; ice,gl=[{k:v for k,v in (x.get(tag+':'+r.molecule_id) or {}).items() if v is not None} for x in(I,g)]
            P.append(dict(tag=tag,mx=str(getattr(r,'src_library','np')).startswith('MULTIPLEX'),sc=MurckoScaffoldSmiles(r.smiles) or r.smiles,s=s,f=[CalcMolFormula(Chem.MolFromSmiles(x)) for x in s],ice=ice,gl=gl,pos=next((i for i,x in enumerate(s) if K[x]==K[r.smiles]),-1)))
    cov=[p for p in P if p['ice'] or p['gl']]; print('lists',len(P),'scored',len(cov),'both',sum(bool(p['ice'] and p['gl']) for p in P))
    rr=lambda o,p: 1/(o.index(p['pos'])+1) if p['pos']>=0 else 0.
    rng=np.random.default_rng(0)
    def cmp(name,A,Bf):
        print('##',name)
        for lab,sel in(('XN',lambda p:p['tag']=='xn'),('XN MULTIPLEX',lambda p:p['tag']=='xn' and p['mx']),('XN other',lambda p:p['tag']=='xn' and not p['mx']),('C2 np',lambda p:p['tag']=='c2')):
            q=[p for p in cov if sel(p)]; d=np.array([rr(A(p),p)-rr(Bf(p),p) for p in q]); s=pd.Series(d).groupby([p['sc'] for p in q]).sum().values
            ci=lambda v: np.percentile(rng.choice(v,(4000,len(v))).sum(1),[2.5,97.5]).round(2)
            print('  %-13s n %3d net RR %+.2f mol CI %s scaffold CI %s up %d down %d'%(lab,len(q),d.sum(),ci(d),ci(s),sum(d>1e-9),sum(d<-1e-9)))
    cmp('H1 lam .50 vs .25',lambda p:order(p,.5),lambda p:order(p,.25)); cmp('diag lam 1.0 vs .50',lambda p:order(p,1.),lambda p:order(p,.5)); cmp('diag lam .5 vs none',lambda p:order(p,.5),lambda p:list(range(len(p['s']))))
    for d in(.2,.3): cmp(f'H2 gate {d} vs KEEP1 .50',lambda p:gate(p,.5,d),lambda p:order(p,.5))
    cmp('diag free leader .50 vs KEEP1',lambda p:order(p,.5,False),lambda p:order(p,.5))
if __name__=='__main__': main()
