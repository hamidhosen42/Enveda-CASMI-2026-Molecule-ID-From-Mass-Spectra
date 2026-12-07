"""FV variants of v214 (LB 0.522): only the isomer-fusion knobs change, chosen on the leak-free FP1 panel
(experiment/runs/FP1/fp1_grid.json). FV1 = KEEP1 on, lam 1.0/1.0; FV2 = KEEP1 off, lam 1.0/1.0."""
import json, os, copy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
v = json.load(open(os.path.join(ROOT, 'external/nb_0522/v214.ipynb')))
OLD = 'FUSE_KEEP1, FUSE_W_ICE, FUSE_W_GL = True, 0.5, 0.5  # patched'
for name, keep1, note in (('FV1', True, 'KEEP1 on, ICE/GL weights 1.0/1.0 (panel: NP +0.017, hold +0.005 vs v214)'),
                          ('FV2', False, 'KEEP1 off, ICE/GL weights 1.0/1.0 (panel: NP +0.101, hold +0.037 vs v214)')):
    nb = copy.deepcopy(v)
    s = ''.join(nb['cells'][36]['source']); assert s.count(OLD) == 1
    nb['cells'][36]['source'] = s.replace(OLD, f'FUSE_KEEP1, FUSE_W_ICE, FUSE_W_GL = {keep1}, 1.0, 1.0  # {name}: tuned on leak-free FP1 panel')
    nb['cells'][0]['source'] = (f'## {name}: v214 (0.522) with isomer-fusion knobs tuned offline: {note}\n\n'
                                'Panel: hosen42/casmi26-fp1-panel (fpnet_fold0 top-25 + ICEBERG/GLACIER on fold-0 hold + NP molecules). '
                                'Everything else is the public v214 notebook unchanged (credit to its authors).\n\n' + ''.join(nb['cells'][0]['source']))
    json.dump(nb, open(os.path.join(ROOT, f'experiment/{name}_v214_fuse.ipynb'), 'w'), indent=1)
    print('written', name)
