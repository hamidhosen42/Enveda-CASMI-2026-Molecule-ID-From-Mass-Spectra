"""Build experiment/K1VPS_u509_kmax1_v80_ps.ipynb = K1V with its VT cell replaced by the public 0.512 VT cell (mizeroluckygall,
parent-spectrum evidence PS w 1.0 minm 4). Everything else in K1V is unchanged. usage: build_k1vps.py <0.512 ipynb>"""
import json, sys, copy
src512 = sys.argv[1]
def is_vt(c): return c['cell_type'] == 'code' and 'VIRTUAL NATURAL-PRODUCT TIER' in ''.join(c['source'])
k = json.load(open('experiment/K1V_u509_kmax1_v80.ipynb')); m = json.load(open(src512))
vk = [i for i, c in enumerate(k['cells']) if is_vt(c)]; vm = [c for c in m['cells'] if is_vt(c)]
assert len(vk) == 1 and len(vm) == 1
new = copy.deepcopy(k); cell = ''.join(vm[0]['source'])
assert "'PS': {'w': 1.0, 'minm': 4, 'gate': False}" in cell and "'kmax': 1" in cell and "'c1': 1.5" in cell
new['cells'][vk[0]]['source'] = cell; new['cells'][vk[0]]['outputs'] = []
json.dump(new, open('experiment/K1VPS_u509_kmax1_v80_ps.ipynb', 'w'))
s = json.load(open('experiment/sources_K1V_u509_kmax1_v80.json'))
if 'ishankarnick/casmi26-vtpid' not in s['datasetDataSources']:
    s['datasetDataSources'].append('ishankarnick/casmi26-vtpid')
json.dump(s, open('experiment/sources_K1VPS_u509_kmax1_v80_ps.json', 'w'), indent=1)
print('cell', vk[0], 'replaced; sources', len(s['datasetDataSources']), s.get('kernelDataSources'))
