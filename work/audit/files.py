import sys,json,urllib.request,urllib.parse
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
def raw(u): return urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/'+u,headers={'Authorization':AUTH_HEADER}),timeout=90).read()
g=lambda u: json.loads(raw(u))
x=g('datasets/view/ishankarnick/casmi26-vt-training-code'); print(x.get('licenseName') or x.get('licenseNameNullable'),(x.get('descriptionNullable') or x.get('description') or '')[:2500]); print([f['name'] for f in g('datasets/list/ishankarnick/casmi26-vt-training-code')['datasetFiles']])
def f(d,n,k=3000):
    try: print('\n#####',d,n); t=raw(f'datasets/download/{d}/'+urllib.parse.quote(n)); print(t[:k].decode('utf8','replace')); return t
    except Exception as e: print('ERR',e)
f('bgunshui/casmi26-scorer-v2-model','README.md'); f('bgunshui/casmi26-scorer-v2-model','config_used.json'); f('ishankarnick/casmi-scorer-x1full','config_used.json')
import re
for d,n in(('jnliang/casmi26-scorer-v10-fwdfrag','v10_fwdfrag_kit.py'),('jnliang/casmi26-scorer-v11-isomercross','v11_isomer_crossphys_kit.py'),('jnliang/casmi26-scorer-v9-fwdfrag','v9_fwdfrag_kit.py'),('jnliang/casmi26-scorer-v7-crossphys','v7_crossphys_kit.py'),('jnliang/casmi26-scorer-v7-xinst','v7_xinst_kit.py')):
    t=f(d,n,0)
    if t: s=t.decode('utf8','replace'); print(len(s),'backward' in s,'optimizer' in s.lower(),re.findall(r'^def (\w+)',s,re.M)[:40],s[:500])
