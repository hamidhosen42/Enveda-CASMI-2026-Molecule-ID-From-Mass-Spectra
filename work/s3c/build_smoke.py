"""S3C = S3 (C1 + own R4, LB 0.520) with bgunshui/casmi26-scorer-v2-model removed (work/xr5/build_xr5.py, same edit as XR4->XR5).
Builds experiment/sources_S3C.json and a Kaggle CPU smoke (experiment/S3CS_smoke.ipynb) that, on the S3C inputs:
 1) ast-parses every S3C cell and embedded body; 2) runs the base-ensemble model discovery (_seed_folders) and requires v80 first;
 3) resolves every VT scorer glob and requires x1full present, scorer-v2 absent; 4) requires no jnliang/cosmorin/scorer-v2 input."""
import json,re,lzma,base64,zlib,ast,sys,urllib.request
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
m=json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/kernels/pull?userName=hosen42&kernelSlug=casmi26-s3-c1-r4',headers={'Authorization':AUTH_HEADER}),timeout=60))['metadata']
ds=[d for d in m['datasetDataSources'] if d!='bgunshui/casmi26-scorer-v2-model']; assert len(ds)==len(m['datasetDataSources'])-1
src={"datasetDataSources":ds,"kernelDataSources":m['kernelDataSources'],"competitionDataSources":m['competitionDataSources'],"machineShape":"NvidiaTeslaT4","enableInternet":False}
json.dump(src,open('experiment/sources_S3C.json','w'),indent=1)
nb=json.load(open('experiment/S3C.ipynb')); bodies=[]
for c in nb['cells']:
    if c['cell_type']!='code': continue
    s=''.join(c['source']); ast.parse(s); bodies.append(s)
    for z in re.findall(r"b85decode\('([^']+)'\)",s):
        try: b=lzma.decompress(base64.b85decode(z)).decode()
        except Exception: continue
        try: ast.parse(b); bodies.append(b)
        except SyntaxError: pass
J='\n'.join(bodies)
vt=re.search(r"\[\['casmi-scorer-x1full/\*\*/final_model\.pt', 0\.5\],[^\n]*",J).group(0); print('VT list:',vt[:200])
disc=J[J.find('def _seed_folders'):J.find('def _swap_to_ours')]; assert 'scorer-train-v80' in disc
smoke=f'''import glob,os
from pathlib import Path
{disc}
f=_seed_folders(Path('/kaggle/input')); print('seed folders:',[str(x) for x in f])
assert f and 'casmi26-scorer-train-v80' in str(f[0]), f
VT={vt.rstrip(", ")!r}
pats=re.findall(r"'([^']+final_model\\.pt)'",VT) if False else None
import re
pats=re.findall(r"'([^']+\\.pt)'",VT); print('VT patterns:',pats)
for p in pats:
    h=glob.glob('/kaggle/input/**/'+p,recursive=True); print(p,'->',h[:2]); assert h, p
allp=[str(p) for p in Path('/kaggle/input').rglob('*')][:2000000]
bad=[p for p in allp if re.search(r'scorer-v2-model|jnliang|cosmorin|neon-3neural|fwdfrag|xinst',p)]
print('forbidden inputs:',bad[:5]); assert not bad
print('S3C SMOKE OK')
'''
ast.parse(smoke)
json.dump({"nbformat":4,"nbformat_minor":5,"metadata":{"kernelspec":{"name":"python3","display_name":"Python 3","language":"python"}},"cells":[{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":smoke}]},open('experiment/S3CS_smoke.ipynb','w'))
print('ok bodies',len(bodies),'sources',len(ds))
