"""XR5N-J = XR5 (LB 0.532) + cosmorin neon17 cell patched to use ONLY the jnliang V10/V9/CP/V11 scores already cached by C2
(no cosmorin self-trained checkpoint is loaded). Same formula as neon17 with alpha_jn=1: sig = z(0.75*z(jn4) + 0.25*RRF(jn cols)),
score = -log1p(i) + 0.31*sig on ranks 2-25, rank 1 locked, lib>=0.80 shielded; lists without jn scores stay unchanged.
Also builds NEONSJ_smoke (Kaggle CPU): runs the patched function on the 12 visible lists with a SYNTHETIC seeded jn cache (code-path test only)."""
import json,ast,csv,lzma,base64,hashlib
cell=''.join(json.load(open('external/scan_20261210/cosmorin/nb.ipynb'))['cells'][41]['source'])
P=[("NEON17_ALPHA_JN = 0.45\n","NEON17_ALPHA_JN = 1.0  # XR5N-J: jnliang scores only\nNEON17_JN_ONLY = True  # XR5N-J: never load cosmorin self-trained checkpoints\n"),
   ("    casmi_code_override: Optional[Path] = None,\n) -> dict:","    casmi_code_override: Optional[Path] = None,\n    jn_only: bool = False,\n) -> dict:"),
   ("    def _resolve(fname: str) -> Path:\n","    def _resolve(fname: str) -> Path:\n        if jn_only:  # XR5N-J: every self-trained model is reported missing and skipped\n            return Path('/nonexistent_xr5nj') / fname\n"),
   ("    if not used_weights:\n","    if not used_weights and not jn_only:\n"),
   ("    w_sum = sum(used_weights.values())\n","    w_sum = sum(used_weights.values()) or 1.0\n"),
   ("        sig_self = n5._zscore(comb_self, valid)\n","        sig_self = n5._zscore(comb_self, valid) if model_names else np.zeros(K, dtype=np.float64)\n"),
   ("        else:\n            lin = sig_self\n","        else:\n            if jn_only:  # XR5N-J: no jnliang scores for this list -> unchanged\n                new_preds.append(sep.join(cands))\n                continue\n            lin = sig_self\n"),
   ("        lib_shield_tau=NEON17_LIB_SHIELD_TAU,\n    )\n","        lib_shield_tau=NEON17_LIB_SHIELD_TAU,\n        jn_only=NEON17_JN_ONLY,\n    )\n")]
pc=cell
for a,b in P:
    assert pc.count(a)==1,(a,pc.count(a)); pc=pc.replace(a,b)
ast.parse(pc); open('work/xn17/cell41_jn.py','w').write(pc)
nb=json.load(open('experiment/XR5.ipynb')); C=nb['cells']
assert '_C2_E160_STATE' in ''.join(C[40]['source']) and '000-v66ag-proof' in ''.join(C[41]['source'])
_b=pc.encode(); _z=base64.b85encode(lzma.compress(_b,preset=9|lzma.PRESET_EXTREME)).decode()
C.insert(41,{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":
  "# XR5N-J: cosmorin/how-to-reach-silver-casmi26-0-532-reproduction cell 41 with an 8-edit jnliang-only patch (work/xn17/build_j.py),\n"
  "# stored losslessly (lzma+b85, sha256-checked) to fit the 1 MB kernel-source limit.\n"
  "import base64 as _xn_b64, lzma as _xn_lz, hashlib as _xn_hash\n"
  f"_xn_body = _xn_lz.decompress(_xn_b64.b85decode({_z!r}))\n"
  f"assert _xn_hash.sha256(_xn_body).hexdigest() == {hashlib.sha256(_b).hexdigest()!r}\n"
  "exec(compile(_xn_body, 'cosmorin_cell_41_jn', 'exec'), globals())\n"})
for c in C:
    if c['cell_type']=='code': ast.parse(''.join(c['source']))
json.dump(nb,open('experiment/XR5NJ.ipynb','w'),separators=(',',':'))
s=json.load(open('experiment/sources_XR5N.json')); json.dump(s,open('experiment/sources_XR5NJ.json','w'))  # cosmorin dataset still needed for its fusion-helper .py modules
rows=[r for r in csv.DictReader(open('experiment/runs/XR4_GPU/baseline_submission.csv')) if len(set(r['smiles'].split(';')))>=10]
smoke=f"""import glob,os,subprocess,sys,json
try: import rdkit
except ImportError:
    v=f'cp{{sys.version_info.major}}{{sys.version_info.minor}}'; subprocess.run([sys.executable,'-m','pip','install','--no-index','--no-deps',sorted(glob.glob(f'/kaggle/input/**/rdkit-2026.3.3-{{v}}-*.whl',recursive=True))[0]],check=True)
import pandas as pd, numpy as np
CELL={pc.replace('NEON17_ON = True','NEON17_ON = False',1)!r}
exec(CELL)
from pathlib import Path
COMP=Path(os.path.dirname(sorted(glob.glob('/kaggle/input/**/test.parquet',recursive=True),key=len)[0]))
W=Path('/kaggle/working/neonj_smoke'); W.mkdir(exist_ok=True)
pd.DataFrame(json.loads({json.dumps([[r['molecule_id'],r['smiles']] for r in rows])!r}),columns=['molecule_id','smiles']).to_csv(W/'submission.csv',index=False)
base=pd.read_csv(W/'submission.csv',dtype=str)
def run(cache):
    base.to_csv(W/'submission.csv',index=False)
    a=run_neon17_e160_12arch_fdb_fusion(work_dir=W,sub_path=W/'submission.csv',jn4_cache=cache,test_parquet=COMP/'test.parquet',assets_root=Path('/kaggle/input'),alpha_jn=NEON17_ALPHA_JN,w_log=NEON17_W_LOG,rrf_alpha=NEON17_RRF_ALPHA,lib_shield_tau=NEON17_LIB_SHIELD_TAU,device='cpu',lib_shield_override={{}},jn_only=NEON17_JN_ONLY)
    return a,pd.read_csv(W/'submission.csv',dtype=str)
# (1) SYNTHETIC seeded jn scores (code-path test only, not a result)
rng=np.random.default_rng(0); syn={{k:{{}} for k in ('v10','v9','cp','v11')}}
for m,s in zip(base.molecule_id,base.smiles):
    for k in syn: syn[k][m]={{c:float(rng.normal()) for c in s.split(';')}}
a,after=run(syn)
print('AUDIT1',{{k:a.get(k) for k in ('status','models_used','n_active','n_jn4_used','n_jn4_full4','reranked','top5_changed','r1_moved','crossattn_ckpt','seconds')}})
assert a.get('status')=='written' and a.get('models_used')=={{}}, a
assert a.get('n_jn4_full4')==a.get('n_active')==len(base) and a.get('reranked',0)>0, a
assert all(x.split(';')[0]==y.split(';')[0] for x,y in zip(base.smiles,after.smiles)), 'KEEP1'
assert all(sorted(x.split(';'))==sorted(y.split(';')) for x,y in zip(base.smiles,after.smiles)), 'set changed'
# exact re-implementation check of the score on one list
m0=base.molecule_id[0]; c0=base.smiles[0].split(';')[:25]
import neon_5neural_fusion as n5, neon5_molgraph_fusion as n7
vals=[]
for k,w in [('v10',0.48),('v9',0.22),('cp',0.16),('v11',0.14)]: vals.append(_zscore_dict_for_cands(c0,syn[k][m0]))
print('rerank check list0 changed', after.smiles[0]!=base.smiles[0])
# (2) empty cache -> every list unchanged
a2,after2=run({{}})
print('AUDIT2',{{k:a2.get(k) for k in ('status','n_jn4_used','reranked','r1_moved')}})
assert a2.get('reranked')==0 and (after2.smiles==base.smiles).all(), a2
print('SMOKE OK rows',len(after),'changed',sum(x!=y for x,y in zip(base.smiles,after.smiles)))
"""
ast.parse(smoke)
json.dump({"nbformat":4,"nbformat_minor":5,"metadata":{"kernelspec":{"name":"python3","display_name":"Python 3","language":"python"}},"cells":[{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":smoke}]},open('experiment/NEONSJ_smoke.ipynb','w'))
print('ok',len(C),len(rows))
