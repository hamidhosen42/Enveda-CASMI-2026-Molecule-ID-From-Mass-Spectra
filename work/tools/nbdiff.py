import json,sys,difflib,hashlib
def cells(p):
    nb=json.load(open(p)); return [''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code']
a,b=cells(sys.argv[1]),cells(sys.argv[2])
ha={hashlib.md5(x.encode()).hexdigest():i for i,x in enumerate(a)}
print(len(a),'vs',len(b),'code cells')
for j,x in enumerate(b):
    h=hashlib.md5(x.encode()).hexdigest()
    if h in ha: continue
    best=max(range(len(a)),key=lambda i:difflib.SequenceMatcher(None,a[i][:3000],x[:3000]).quick_ratio())
    d=[l for l in difflib.unified_diff(a[best].splitlines(),x.splitlines(),lineterm='',n=0) if not l.startswith(('---','+++','@@'))]
    print(f'### B cell {j} (~A {best}) {len(x)} chars, {len(d)} diff lines'); print('\n'.join(l[:200] for l in d[:int(sys.argv[3]) if len(sys.argv)>3 else 40]))
