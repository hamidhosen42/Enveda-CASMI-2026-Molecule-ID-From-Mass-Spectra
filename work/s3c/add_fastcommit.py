"""Insert XR5's fast-commit cell (cell 3) into S3C at the same place (after the IS_RERUN/COMP cells, which are identical)."""
import json,ast,copy
x=json.load(open('experiment/XR5.ipynb')); s=json.load(open('experiment/S3C.ipynb'))
for i in (1,2): assert ''.join(x['cells'][i]['source'])==''.join(s['cells'][i]['source']), i
fc=copy.deepcopy(x['cells'][3]); assert '[fastcommit] sample submission written' in ''.join(fc['source'])
s['cells'].insert(3,fc)
for c in s['cells']:
    if c['cell_type']=='code': ast.parse(''.join(c['source']))
json.dump(s,open('experiment/S3C.ipynb','w'),indent=1); print('ok',len(s['cells']))
