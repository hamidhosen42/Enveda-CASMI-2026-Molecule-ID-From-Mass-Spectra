import json,base64,lzma,random; import pandas as pd
nb=json.load(open('experiment/CASMI_GOLD_01_04_CPU_Validation.ipynb')); cells='\n'.join(''.join(nb['cells'][i]['source']) for i in(4,6,8))
q=pd.read_parquet('experiment/runs/R4_full/q_spectra.parquet',columns=['inchikey14','ingest_lib'])
d=pd.read_parquet('experiment/runs/R4_full/r4_dataset.parquet',columns=['qkey','is_np','label']); ok=d.groupby('qkey').agg(n=('is_np','first'),l=('label','max'))
NP=set(ok.index[ok.n==1])|set(q.inchikey14[q.ingest_lib=='enveda-np-examples']); hold=sorted(set(q.inchikey14)-NP); random.Random(1).shuffle(hold)
g=q.groupby('inchikey14').groups; tr={k:('np',[int(x) for x in g[k]]) for k in sorted(NP) if k in g}; tr.update({k:('hold',[int(x) for x in g[k]]) for k in hold[:1500]})
ADD=['[M+H]+','[M+NH4]+','[M-H2O+H]+','[M-2H2O+H]+','[M+Na]+','[M+K]+','[M-H]-','[M-H2O-H]-','[M+CH2O2-H]-','[M+Cl]-']
Q=pd.read_parquet('experiment/runs/rg1/rg1__queries.parquet');S=pd.read_parquet('experiment/runs/rg1/rg1__query_spectra.parquet'); L=[]
for tag,dd,st in(('xn','xn_x2','T2'),('c2','npv_c2','T1')):
    B=dict(pd.read_csv(f'experiment/runs/{dd}/npv_eval__answers__submission_pre_apex_extlib.csv',dtype=str,keep_default_na=False).values); qk=Q[Q.set==st].groupby('key14').qid.apply(list).to_dict()
    for r in pd.read_parquet(f'experiment/runs/{dd}/npv_private__labels.parquet').itertuples():
        sp=[]
        for x in S[S.qid.isin(qk.get(r.inchikey14,[]))].itertuples():
            p=sorted(zip(x.it,x.mz),reverse=True)[:40]; p.sort(key=lambda z:z[1]); sp.append([ADD[int(x.adduct_ix)],float(x.prec),[round(float(m),4) for i,m in p],[round(float(i),4) for i,m in p]])
        L.append(dict(mid=tag+':'+r.molecule_id,truth=r.smiles,base=[y for y in B[r.molecule_id].split(';') if y][:25],sp=sp))
print('np',sum(v[0]=='np' for v in tr.values()),'hold',sum(v[0]=='hold' for v in tr.values()),'lists',len(L),'with spectra',sum(bool(x['sp']) for x in L))
enc=lambda b: base64.b85encode(lzma.compress(b)).decode()
F={'/kaggle/working/gold_cells.py':cells.encode(),'/kaggle/working/gold_main.py':open('work/gold/kernel_main.py','rb').read(),'/kaggle/working/gold_queries.json':json.dumps(dict(train_rows=tr,lists=L)).encode()}
for n in('analog_core.py','analog_gen.py','frag_rescore.py'): F['/kaggle/working/analog_src/'+n]=open('experiment/runs/R4_full/'+n,'rb').read()
code="""import glob,os,subprocess,sys,base64,lzma
os.makedirs('/kaggle/working/analog_src',exist_ok=True)
try: import rdkit
except ImportError:
    v=f'cp{sys.version_info.major}{sys.version_info.minor}'; subprocess.run([sys.executable,'-m','pip','install','--no-index','--no-deps',sorted(glob.glob(f'/kaggle/input/**/rdkit-2026.3.3-{v}-*.whl',recursive=True))[0]],check=True)
for n,p in FILES.items(): open(n,'wb').write(lzma.decompress(base64.b85decode(p)))
r=subprocess.run([sys.executable,'/kaggle/working/gold_main.py'],env=dict(os.environ,GOLD_N='24')); assert r.returncode==0,'smoke'
print('SMOKE OK',flush=True); r=subprocess.run([sys.executable,'/kaggle/working/gold_main.py']); assert r.returncode==0
for n in FILES: os.remove(n)
"""
src='FILES='+repr({n:enc(b) for n,b in F.items()})+'\n'+code; print('KB',len(src)//1024)
import ast; ast.parse(src); ast.parse(F['/kaggle/working/gold_main.py'])
json.dump({"nbformat":4,"nbformat_minor":5,"metadata":{"kernelspec":{"name":"python3","display_name":"Python 3","language":"python"}},"cells":[{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":src}]},open('experiment/GOLD12_cpu.ipynb','w'))
json.dump({"datasetDataSources":["metric/rdkit-2026-3-3-wheel"],"kernelDataSources":[],"competitionDataSources":["enveda-CASMI26-molecule-id-mass-spectra"]},open('experiment/sources_GOLD12.json','w'))
