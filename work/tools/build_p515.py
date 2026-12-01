"""Build P515 (exact copy of public 0.515 dennis6886/casmi26-parent-spectrum-reranking) + 2 single-knob variants.
User 2026-12-01: 3 submissions approved today."""
import json, copy
SRC = 'external/public_nb_0512_0515/0.515__dennis6886__casmi26-parent-spectrum-reranking.ipynb'
meta = json.load(open('external/public_nb_0512_0515/_meta_dennis515.json'))
base = json.load(open(SRC))
for c in base['cells']:
    if c['cell_type'] == 'code': c['outputs'] = []; c['execution_count'] = None
def text(c): return ''.join(c['source'])
def replace_once(nb, old, new):
    hits = [c for c in nb['cells'] if c['cell_type'] == 'code' and old in text(c)]
    assert len(hits) == 1 and text(hits[0]).count(old) == 1, (old, len(hits))
    s = text(hits[0]).replace(old, new); hits[0]['source'] = s.splitlines(keepends=True)
V = {
 'P515': [],
 'P515NPF50': [('_NPF_LAM, _NPF_GAMMA, _NPF_CLIP = 0.35, 1.5, 2.0', '_NPF_LAM, _NPF_GAMMA, _NPF_CLIP = 0.50, 1.5, 2.0')],
 'P515OV2': [('order=evidence_order(rows,masses.get(mid),mode,1.35)', 'order=evidence_order(rows,masses.get(mid),mode,2.0)')],
}
src = dict(datasetDataSources=meta['datasetDataSources'], kernelDataSources=meta['kernelDataSources'],
           competitionDataSources=meta['competitionDataSources'], machineShape='NvidiaTeslaT4', enableInternet=False)
for name, edits in V.items():
    nb = copy.deepcopy(base)
    for o, n in edits: replace_once(nb, o, n)
    p = f'experiment/{name}.ipynb'
    s = json.dumps(nb, ensure_ascii=False, separators=(',', ':'))
    open(p, 'w', encoding='utf-8').write(s)
    json.dump(src, open(f'experiment/sources_{name}.json', 'w'))
    print(name, 'chars', len(s), 'bytes', len(s.encode()))
