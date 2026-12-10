"""GOLD-01/02 on real reference spectra (Kaggle CPU). Query structure (and its InChIKey14) is never a reference."""
import sys,os,json,glob,time,itertools,collections; import numpy as np,pandas as pd
sys.path.insert(0,'/kaggle/working/analog_src'); import analog_core as ac
from rdkit import RDLogger; RDLogger.DisableLog('rdApp.*')
from multiprocessing import Pool
T0=time.time(); log=lambda *a: print(f'[gold {time.time()-T0:6.0f}s]',*a,flush=True)
exec(open('/kaggle/working/gold_cells.py').read())          # notebook cells 4, 6, 8 unchanged
_le=local_edits; QM=[None]
def local_edits(p): return [e for e in _le(p) if mass_ok(e[0],QM[0])]   # same result: g1/g2 drop the rest anyway; only saves time
ik=lru_cache(maxsize=None)(ac.ik14)
H=1.00782503207
def frags(smi):
    """fragment mass -> atom sets from 1 or 2 bond cuts (ModiFinder-style in-silico annotation), fewest cuts first."""
    m=Chem.MolFromSmiles(smi); n=m.GetNumAtoms(); am=[Chem.GetPeriodicTable().GetMostCommonIsotopeMass(a.GetAtomicNum())+H*a.GetTotalNumHs() for a in m.GetAtoms()]
    bonds=[(b.GetBeginAtomIdx(),b.GetEndAtomIdx()) for b in m.GetBonds()]; adj=[[] for _ in range(n)]
    for k,(a,b) in enumerate(bonds): adj[a].append((b,k)); adj[b].append((a,k))
    out={}
    def comps(cut,c):
        seen=[0]*n
        for s in {x for k in cut for x in bonds[k]}:
            if seen[s]: continue
            st=[s]; seen[s]=1; at=[]
            while st:
                x=st.pop(); at.append(x)
                for y,k in adj[x]:
                    if k not in cut and not seen[y]: seen[y]=1; st.append(y)
            if 2<=len(at)<n: out.setdefault(tuple(sorted(at)),c)
    for k in range(len(bonds)): comps({k},1)
    if len(bonds)<=70:
        for p in itertools.combinations(range(len(bonds)),2): comps(set(p),2)
    at=list(out); return at,np.array([sum(am[i] for i in a) for a in at]),np.array([out[a] for a in at])
_fc={}
def annotate(smi,mzs):
    if smi not in _fc:
        if len(_fc)>200: _fc.clear()
        _fc[smi]=frags(smi)
    at,ms,ct=_fc[smi]; o=[]
    for z in mzs:
        z=float(z); tol=max(.003,z*1e-5); hit=[]
        if len(ms):
            for h in(-2,-1,0,1):
                for j in np.where(np.abs(ms+PROTON+h*H-z)<=tol)[0]: hit.append((ct[j],at[j]))
        if not hit: continue
        c=min(x[0] for x in hit); s={x[1] for x in hit if x[0]==c}
        o.append(dict(mz=z,atoms=list(next(iter(s))),ambiguous=len(s)>1))
    return o
def one(q):
    try:
        t=q['truth']; sp=q['sp']; qs=[(a,p,*ac.top_peaks(m,i,p)) for a,p,m,i,c in sp]; qs=[x for x in qs if len(x[2])>=3]
        tk=ik(t); ex=SID.get(tk,-1)
        if not qs: return dict(mid=q['mid'],st='no_spec')
        old=ac.TOP_NEIGHBOURS; ac.TOP_NEIGHBOURS=old+8; nb=ac.neighbours(LIB,qs,exclude_struct=ex); ac.TOP_NEIGHBOURS=old
        nb=[x for x in nb if LIB.structs.ik14.iat[x[0]]!=tk][:old]
        r=dict(mid=q['mid'],st='ok',n_nb=len(nb),direct=float(ac.direct_match(LIB,qs,exclude_struct=ex)[0]))
        pool=set() if not nb else set(ac.generate_candidates(LIB,nb).ik14); base={ik(x) for x in q['base']}
        nm=float(np.median([p-ac.ADDUCT_MASS[a] for a,p,m,i,c in sp]))
        Q=dict(molecule_id=q['mid'],base=q['base'],weak=True,library_max=0.,apex_moved=False,neutral_mass=nm)
        QM[0]=Q
        r.update(tk=tk,in_c31=tk in pool,in_base=tk in base,n_base=len(base))
        raw={}
        for rank,(s,sc,n,d) in enumerate(nb):
            for e,site,sym in local_edits(LIB.structs.smiles[s]): raw.setdefault(ik(e),(rank,sym))
        r.update(n_raw=len(raw),raw_rank=raw.get(tk,(None,None))[0],raw_sym=raw.get(tk,(None,None))[1],raw_not_c31=len(set(raw)-pool),raw_not_c31_nonF=sum(v[1]!='F' for k,v in raw.items() if k not in pool))
        # references: strict = same CE, [M+H]+; relaxed = any CE (all CE labels set equal)
        qh=[(p,m,i,c) for a,p,m,i,c in sp if a=='[M+H]+']; a0=LIB.add_codes.get('[M+H]+')
        S={'strict':[],'relax':[]}
        for s,sc,n,d in nb:
            rows=np.where((LIB.struct==s)&(LIB.adduct==a0))[0][:12]; smi=LIB.structs.smiles[s]; done=False; best=None
            for rw in rows:
                mz=LIB.mz[LIB.off[rw]:LIB.off[rw+1]]
                if not done and any(c is not None and c==CE[rw] for _,_,_,c in qh): S['strict'].append(dict(smiles=smi,adduct='[M+H]+',ce=CE[rw],fragments=annotate(smi,mz))); done=True
                if best is None or len(mz)>len(best): best=mz
            if best is not None: S['relax'].append(dict(smiles=smi,adduct='[M+H]+',ce='x',fragments=annotate(smi,best)))
            elif False: pass
        for mode in('strict','relax'):
            Q['spectra']=[dict(adduct='[M+H]+',ce=c if mode=='strict' else 'x',peaks=[[float(x),float(y)] for x,y in zip(m,i)]) for p,m,i,c in qh]
            Q['references']=S[mode]; r['refs_'+mode]=len(S[mode]); r['ann_'+mode]=sum(len([f for f in x['fragments'] if not f['ambiguous']]) for x in S[mode][:4])
            for lab,fn,kw in(('g1',g1,{}),('g1ref12',g1,dict(max_refs=12)),('g1one',g1,dict(max_refs=12,min_refs=1)),('g2',g2,{})):
                if fn is g2 and mode=='strict': continue
                sv=dict(CFG); CFG.update(kw); 
                if fn is g2: Q['references']=[dict(smiles=LIB.structs.smiles[s]) for s,_,_,_ in nb[:1]]
                t1=time.time(); z=fn(Q); CFG.clear(); CFG.update(sv)
                if z is not None: k=ik(z['smiles']); r[lab+'_'+mode]=dict(k=k,ok=k==tk,c31=k in pool,base=k in base,conf=z['confidence'])
                r[lab+'_'+mode+'_s']=time.time()-t1
        return r
    except Exception as e:
        import traceback; return dict(mid=q['mid'],st='error:'+type(e).__name__,tb=traceback.format_exc()[-400:])
def main():
    global LIB,CE,SID
    tp=sorted(glob.glob('/kaggle/input/**/train.parquet',recursive=True),key=len)[0]
    LIB=ac.library_from_parquet(tp); SID={k:i for i,k in enumerate(LIB.structs.ik14)}; log('library',len(LIB.prec),len(LIB.structs))
    tr=pd.read_parquet(tp,columns=['ingest_lib','inchikey14','normalized_smiles','adduct','precursor_mz','collision_energy_ev','ms2_mzs','ms2_normalized_intensities'])
    ce=lambda v: None if v is None or (hasattr(v,'__len__') and len(v)==0) else str(list(v) if hasattr(v,'__len__') else v)
    # rebuild the library's row order to get each reference spectrum's collision energy
    CE=[]
    for l,p,mz,it,c in zip(tr.ingest_lib,tr.precursor_mz,tr.ms2_mzs,tr.ms2_normalized_intensities,tr.collision_energy_ev):
        if l=='enveda-180': continue
        if len(ac.top_peaks(mz,it,p)[0])<3: continue
        CE.append(ce(c))
    assert len(CE)==len(LIB.prec); log('CE known',np.mean([c is not None for c in CE]))
    D=json.load(open('/kaggle/working/gold_queries.json')); Qs=[]
    for k,(tag,rows) in D['train_rows'].items():
        d=tr.loc[rows]; assert (d.inchikey14==k).all(),k
        Qs.append(dict(mid=tag+':'+k,truth=d.normalized_smiles.iloc[0],base=[],sp=[(a,float(p),np.asarray(m,float),np.asarray(i,float),ce(c)) for a,p,m,i,c in zip(d.adduct,d.precursor_mz,d.ms2_mzs,d.ms2_normalized_intensities,d.collision_energy_ev)]))
    for x in D['lists']: Qs.append(dict(mid=x['mid'],truth=x['truth'],base=x['base'],sp=[(a,p,np.array(m),np.array(i),None) for a,p,m,i in x['sp']]))
    for q in Qs: q['sp']=[s for s in q['sp'] if s[0] in ac.ADDUCT_MASS]
    Qs=[q for q in Qs if q['sp']]; del tr; log('queries',len(Qs),collections.Counter(q['mid'].split(':')[0] for q in Qs))
    if os.environ.get('GOLD_N'): Qs=Qs[::max(1,len(Qs)//int(os.environ['GOLD_N']))]
    out=[]
    with Pool(os.cpu_count()) as po:
        for i,r in enumerate(po.imap_unordered(one,Qs,chunksize=1),1):
            out.append(r)
            if i%100==0: log(i,collections.Counter(x['st'] for x in out)); json.dump(out,open('/kaggle/working/gold_out.json','w'),default=str)
    json.dump(out,open('/kaggle/working/gold_out.json','w'),default=str); log('DONE',collections.Counter(x['st'] for x in out)); print([x['tb'] for x in out if 'tb' in x][:3])
main()
