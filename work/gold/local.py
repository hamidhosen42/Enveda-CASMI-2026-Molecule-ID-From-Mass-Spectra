import sys,json,collections,random; import numpy as np,pandas as pd
sys.path.insert(0,'experiment/runs/R4_full'); sys.path[:0]=['external/code_v3','/private/tmp/claude-501/s/755875206587/scratchpad/rk1/shim']
from rdkit import RDLogger; RDLogger.DisableLog('rdApp.*')
nb=json.load(open('experiment/CASMI_GOLD_01_04_CPU_Validation.ipynb')); src=[''.join(c['source']) for c in nb['cells']]
exec(src[4]); exec(src[6]); exec(src[8])
from casmi import chem
import analog_gen as ag
from multiprocessing import Pool
def kk(s):
    try: return s,key(s),chem.score_key(s)
    except Exception as e: return s,'ERR:'+type(e).__name__,None
def sub(s):
    m=Chem.MolFromSmiles(s)
    if m is None: return []
    out=[]; ik=lambda x: Chem.MolToInchiKey(Chem.MolFromSmiles(x))[:14]
    own={n:{ik(x) for x in ag.apply_edit(s,n)} for n in('+OH','+Me(c)','+Me(O)')}
    for p,site,sym in local_edits(s): out.append((sym,ik(p) in set().union(*own.values())))
    return out
if __name__=='__main__':
    P={}
    for tag,d in(('xn','xn_x2'),('c2','npv_c2')):
        B=dict(pd.read_csv(f'experiment/runs/{d}/npv_eval__answers__submission_pre_apex_extlib.csv',dtype=str,keep_default_na=False).values); L=pd.read_parquet(f'experiment/runs/{d}/npv_private__labels.parquet'); P[tag]=(B,L)
    al=sorted({x for B,L in P.values() for s in B.values() for x in s.split(';') if x}|{x for B,L in P.values() for x in L.smiles})
    with Pool(10) as po: R=po.map(kk,al,chunksize=32)
    K={s:(a,b) for s,a,b in R}; print('canonicalization: n',len(R),'GOLD key == pipeline score_key',sum(a==b for _,a,b in R),'errors',sum(a.startswith('ERR') for _,a,_ in R))
    par={}
    for tag,(B,L) in P.items():
        dup=big=0
        for s in B.values():
            x=[K[y][0] for y in s.split(';') if y][:25]; dup+=len(set(x))<len(x)
        print(tag,'lists',len(B),'with duplicate GOLD keys (notebook raises ValueError)',dup)
        c=collections.Counter()
        for r in L.itertuples():
            ks=[K[y][1] for y in B[r.molecule_id].split(';') if y][:25]; t=K[r.smiles][1]; pos=ks.index(t) if t in ks else -1
            ad=set(r.adducts.split('|')); pos2=len([a for a in ad if a.endswith('+')])>=2; ap=all(a.endswith('+') for a in ad)
            c['n']+=1; c['r1']+=pos==0; c['r2-3']+=pos in(1,2); c['absent']+=pos<0; c['>=2 adducts']+=len(ad)>=2; c['>=2 ads & all pos']+=len(ad)>=2 and ap
            c['G3 oracle wins (any list, >=2 adducts, truth r2-3)']+=len(ad)>=2 and pos in(1,2); c['G3 oracle wins (all-pos)']+=len(ad)>=2 and ap and pos in(1,2)
            c['[M+H]+ & all pos & absent (G1/G2 room)']+=pos<0 and ap and '[M+H]+' in ad
        print(tag,dict(c))
    t=pd.read_parquet('data/test.parquet'); g=t.groupby('molecule_id').agg(a=('adduct',lambda x:set(x)),m=('ionization_mode',lambda x:set(x)))
    print('public test.parquet mols',len(g),'>=2 adducts',sum(len(a)>=2 for a in g.a),'>=2 adducts all positive',sum(len(a)>=2 and m=={'positive'} for a,m in zip(g.a,g.m)))
    d=pd.read_parquet('experiment/runs/R4_full/r4_dataset.parquet',columns=['qid','qkey','ik14','label','path','min_steps','is_np','direct'])
    for n in(0,1):
        e=d[d.is_np==n]; p=e[e.label==1]; one=p[p.path.isin(['+OH','+Me(c)','+Me(O)'])]
        print('R4','NP' if n else 'hold','queries with c31 candidates',e.qid.nunique(),'truth in c31 pool',len(p),'of them reachable by a GOLD edit (one step, upper bound)',len(one), 'direct<.8:',(one.direct<.8).sum(),dict(one.path.value_counts()))
    sm=[s for B,L in P.values() for s in L.smiles]
    with Pool(10) as po: o=[x for y in po.map(sub,sm,chunksize=8) for x in y]
    c=collections.Counter(o); print('GOLD products already made by c31 from the same parent:',{k:(c[(k,True)],c[(k,False)]) for k in 'OCF'})
