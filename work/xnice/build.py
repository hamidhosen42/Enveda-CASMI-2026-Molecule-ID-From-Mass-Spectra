"""Build the XNICE CPU notebook (see PREREG.md): ICE/GL scores for the real pipeline lists of XN and npv_c2."""
import sys,json,gzip,base64,ast; import pandas as pd,numpy as np
from rdkit import Chem,RDLogger; from rdkit.Chem.rdMolDescriptors import CalcMolFormula; RDLogger.DisableLog('rdApp.*')
from collections import Counter
import re
src=open('external/code_v3/casmi/chem.py').read(); ADD=['[M+H]+','[M+NH4]+','[M-H2O+H]+','[M-2H2O+H]+','[M+Na]+','[M+K]+','[M-H]-','[M-H2O-H]-','[M+CH2O2-H]-','[M+Cl]-']
Q=pd.read_parquet('experiment/runs/rg1/rg1__queries.parquet');S=pd.read_parquet('experiment/runs/rg1/rg1__query_spectra.parquet')
items=[]
for tag,d,st,ins in(('xn','xn_x2','T2','Orbitrap'),('c2','npv_c2','T1','timsTOF')):
    B=dict(pd.read_csv(f'experiment/runs/{d}/npv_eval__answers__submission_pre_apex_extlib.csv',dtype=str,keep_default_na=False).values); L=pd.read_parquet(f'experiment/runs/{d}/npv_private__labels.parquet'); qk=Q[Q.set==st].groupby('key14').qid.apply(list).to_dict(); n0=len(items)
    for r in L.itertuples():
        sm=[x for x in B[r.molecule_id].split(';') if x][:25]; fm=[CalcMolFormula(Chem.MolFromSmiles(x)) for x in sm]; c=Counter(fm); cands=[s for s,f in zip(sm,fm) if c[f]>=2]
        s=S[S.qid.isin(qk.get(r.inchikey14,[]))&S.adduct_ix.isin([0,4])]
        sp=[dict(mz=[round(float(v),5) for v in x.mz],it=[round(float(v),5) for v in x.it],prec=float(x.prec),adduct=ADD[int(x.adduct_ix)],mode='positive',instrument=ins,ce_ev=None,ce_orig=None,ce_units=None) for x in s.itertuples()]
        if cands and sp: items.append(dict(mid=tag+':'+r.molecule_id,spectra=sp,cands=list(dict.fromkeys(cands))))
    print(tag,len(items)-n0,'mols',sum(len(i['cands']) for i in items[n0:]),'cands')
BL=base64.b64encode(gzip.compress(json.dumps(items).encode(),9)).decode(); print('blob KB',len(BL)//1024)
f=open('work/fusion_panel/build_fp.py').read().replace('%%','%')
site=f[f.index('ice_pkg = str('):f.index('cands = {}\n')]; pre=f[f.index('# The dataset\'s own rdkit'):f.index('import torch\n')]
# extract the package lookup + site pre-build exactly as FP1 ran them
code="import os,sys,json,time,glob,subprocess,gzip,base64\nT0=time.time(); OUT='/kaggle/working'\nlog=lambda *a: print(f'[xnice {time.time()-T0:6.0f}s]',*a,flush=True)\n"+site+pre+f"items=json.loads(gzip.decompress(base64.b64decode('{BL}')))\n"+r"""
log('cpus',os.cpu_count(),'items',len(items))
W=os.path.join(ice_pkg,'wheels')
def go(it,b,tag):
    i=ice_fuse.run_ice(ice_pkg,it,workdir=OUT+'/ice_work',device='cpu',budget_s=b,site=OUT+'/ice_site'); log(tag,'ice',len(i))
    json.dump(i,open(OUT+f'/xnice_ice_{tag}.json','w'))
    g=gl_fuse.run_gl(gl_pkg,it,workdir=OUT+'/gl_work',device='cpu',budget_s=b/2,site=OUT+'/ice_site',wheels=W); log(tag,'gl',len(g))
    json.dump(g,open(OUT+f'/xnice_gl_{tag}.json','w')); return i,g
i,g=go(items[:3],900,'smoke'); assert any(v is not None for d in i.values() for v in d.values()) and any(v is not None for d in g.values() for v in d.values()),'no scores'
go([x for x in items if x['mid'].startswith('xn')],14000,'xn')
go([x for x in items if x['mid'].startswith('c2')],9000,'c2')
for w in('ice_site','ice_work','gl_work'):
    import shutil; shutil.rmtree(OUT+'/'+w,ignore_errors=True)
log('DONE')
"""
ast.parse(code)
json.dump({"nbformat":4,"nbformat_minor":5,"metadata":{"kernelspec":{"name":"python3","display_name":"Python 3","language":"python"}},"cells":[{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":code}]},open('experiment/XNICE.ipynb','w'))
json.dump({"datasetDataSources":["dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets"],"kernelDataSources":[],"competitionDataSources":[]},open('experiment/sources_XNICE.json','w')); print(code[:3200])
