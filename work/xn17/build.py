"""XR5N = XR5 (LB 0.532) + cosmorin's Iter17 neon17 cell verbatim (public CC0 checkpoints), placed after C2 like the original.
Also NEONS_smoke (Kaggle CPU): runs the neon17 function on the 12 visible-test lists of our XR4 commit run (KEEP1 must hold)."""
import json,ast,csv
cell=''.join(json.load(open('external/scan_20261210/cosmorin/nb.ipynb'))['cells'][41]['source'])
nb=json.load(open('experiment/XR5.ipynb')); C=nb['cells']
assert '_C2_E160_STATE' in ''.join(C[40]['source']) and '000-v66ag-proof' in ''.join(C[41]['source'])
import lzma,base64,hashlib
_b=cell.encode(); _z=base64.b85encode(lzma.compress(_b,preset=9|lzma.PRESET_EXTREME)).decode()
assert lzma.decompress(base64.b85decode(_z))==_b
C.insert(41,{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":
  "# XR5N: cosmorin/how-to-reach-silver-casmi26-0-532-reproduction cell 41, verbatim (Iter17 neon17 ranks 2-25 KEEP1 fusion),\n"
  "# stored losslessly (lzma+b85, sha256-checked) to fit the 1 MB kernel-source limit.\n"
  "import base64 as _xn_b64, lzma as _xn_lz, hashlib as _xn_hash\n"
  f"_xn_body = _xn_lz.decompress(_xn_b64.b85decode({_z!r}))\n"
  f"assert _xn_hash.sha256(_xn_body).hexdigest() == {hashlib.sha256(_b).hexdigest()!r}\n"
  "exec(compile(_xn_body, 'cosmorin_cell_41', 'exec'), globals())\n"})
for c in C:
    if c['cell_type']=='code': ast.parse(''.join(c['source']))
json.dump(nb,open('experiment/XR5N.ipynb','w'),separators=(',',':'))  # compact: stay under Kaggle's 1 MB source limit
s=json.load(open('experiment/sources_XR5.json')); s['datasetDataSources']=s['datasetDataSources']+['cosmorin/casmi26-neon-3neural-scorers']; json.dump(s,open('experiment/sources_XR5N.json','w'))
rows=[r for r in csv.DictReader(open('experiment/runs/XR4_GPU/baseline_submission.csv')) if len(set(r['smiles'].split(';')))>=10]
smoke=f"""import glob,os,subprocess,sys,io
try: import rdkit
except ImportError:
    v=f'cp{{sys.version_info.major}}{{sys.version_info.minor}}'; subprocess.run([sys.executable,'-m','pip','install','--no-index','--no-deps',sorted(glob.glob(f'/kaggle/input/**/rdkit-2026.3.3-{{v}}-*.whl',recursive=True))[0]],check=True)
import pandas as pd
CELL={cell.replace('NEON17_ON = True','NEON17_ON = False',1)!r}
exec(CELL)
from pathlib import Path
COMP=Path(os.path.dirname(sorted(glob.glob('/kaggle/input/**/test.parquet',recursive=True),key=len)[0]))
W=Path('/kaggle/working/neon_smoke'); W.mkdir(exist_ok=True)
pd.DataFrame({json.dumps([(r['molecule_id'],r['smiles']) for r in rows])!r}.__class__ and __import__('json').loads({json.dumps([[r['molecule_id'],r['smiles']] for r in rows])!r}),columns=['molecule_id','smiles']).to_csv(W/'submission.csv',index=False)
before=pd.read_csv(W/'submission.csv',dtype=str)
a=run_neon17_e160_12arch_fdb_fusion(work_dir=W,sub_path=W/'submission.csv',jn4_cache=None,test_parquet=COMP/'test.parquet',assets_root=Path('/kaggle/input'),alpha_jn=NEON17_ALPHA_JN,w_log=NEON17_W_LOG,rrf_alpha=NEON17_RRF_ALPHA,lib_shield_tau=NEON17_LIB_SHIELD_TAU,device='cpu',lib_shield_override={{}})
after=pd.read_csv(W/'submission.csv',dtype=str)
print('AUDIT',{{k:a.get(k) for k in ('status','models_used','all_eight_self_ok','reranked','top5_changed','r1_moved','graph_fail','fp_stats','model_seconds','seconds')}})
assert a.get('status')=='written', a
assert all(x.split(';')[0]==y.split(';')[0] for x,y in zip(before.smiles,after.smiles)), 'KEEP1'
assert all(sorted(x.split(';'))==sorted(y.split(';')) for x,y in zip(before.smiles,after.smiles)), 'set changed'
print('SMOKE OK rows',len(after),'changed',sum(x!=y for x,y in zip(before.smiles,after.smiles)))
"""
ast.parse(smoke)
json.dump({"nbformat":4,"nbformat_minor":5,"metadata":{"kernelspec":{"name":"python3","display_name":"Python 3","language":"python"}},"cells":[{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":smoke}]},open('experiment/NEONS_smoke.ipynb','w'))
m=json.load(open('external/scan_20261210/cosmorin/meta.json'))
json.dump({"datasetDataSources":m['datasetDataSources'],"kernelDataSources":m['kernelDataSources'],"competitionDataSources":m['competitionDataSources']},open('experiment/sources_NEONS.json','w'))
print('ok',len(C),len(rows))
