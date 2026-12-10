import sys,json,collections; import numpy as np,pandas as pd
sys.path[:0]=['work/xnice']; import evaluate as E
from rdkit import Chem; from rdkit.Chem.rdMolDescriptors import CalcMolFormula
from multiprocessing import Pool
def main():
    R='experiment/runs/xnice/'; rng=np.random.default_rng(0)
    for tag,d in(('xn','xn_x2'),('c2','npv_c2')):
        I=json.load(open(R+f'xnice_ice_{tag}.json')); G=json.load(open(R+f'xnice_gl_{tag}.json')); B=dict(pd.read_csv(f'experiment/runs/{d}/npv_eval__answers__submission_pre_apex_extlib.csv',dtype=str,keep_default_na=False).values); L=pd.read_parquet(f'experiment/runs/{d}/npv_private__labels.parquet')
        al=sorted({x for s in B.values() for x in s.split(';') if x}|set(L.smiles))
        with Pool(9) as po: K=dict(zip(al,po.map(E.chem.score_key,al,chunksize=32)))
        v={n:np.array([x for m in S.values() for x in m.values() if x is not None]) for n,S in(('ice',I),('gl',G))}
        print('==',tag,{n:(len(x),np.percentile(x,[0,5,50,95,100]).round(3).tolist()) for n,x in v.items()})
        acc=collections.defaultdict(list); gap=collections.defaultdict(list); ch=0
        for r in L.itertuples():
            s=[x for x in B[r.molecule_id].split(';') if x][:25]; f=[CalcMolFormula(Chem.MolFromSmiles(x)) for x in s]; t=[x for x in s if K[x]==K[r.smiles]]
            grp=[x for x,y in zip(s,f) if y==f[0]]; top={}
            for n,S in(('ice',I),('gl',G)):
                m=S.get(tag+':'+r.molecule_id) or {}; a=m.get(s[0]); best=[m[x] for x in grp[1:] if m.get(x) is not None]
                if a is not None and best: gap[n].append(max(best)-a)
                top[n]={x:m[x]-a for x in grp[1:] if a is not None and m.get(x) is not None}
                if t:
                    tg=[x for x,y in zip(s,f) if y==CalcMolFormula(Chem.MolFromSmiles(t[0]))]; z=[(m[x],x==t[0]) for x in tg if m.get(x) is not None]
                    if len(z)>=2 and any(y for _,y in z): acc[n].append((max(z)[1],1/len(z),tg[0]==t[0],sum(a>q for (q,y0) in z if not y0 for a in[next(p for p,y in z if y)])/(len(z)-1)))
            ch+=any(min(top['ice'][x],top['gl'][x])>=.2 for x in top['ice'] if x in top['gl'])
        for n in acc: a=np.array(acc[n],float); print('  ',n,'groups',len(a),'scorer picks truth %.3f random %.3f pipeline first %.3f truth beats rival pairwise %.3f'%tuple([*a.mean(0)]))
        for n in gap: print('  ',n,'best rival minus leader: quantiles',np.percentile(gap[n],[50,90,95,99,100]).round(3),'>=.2',(np.array(gap[n])>=.2).sum())
        print('   lists where some rival beats leader by .2 in BOTH:',ch)
if __name__=='__main__': main()
