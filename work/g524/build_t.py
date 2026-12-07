"""STRAT weak-group gate sweep on the public 0.524 notebook (omerfarukmerey, ver 377966410).
usage: build_t.py NAME LIB_TAU   -> experiment/NAME_g524.ipynb (outputs stripped; only the weak-group library gate changes)"""
import json, sys
name, tau = sys.argv[1], float(sys.argv[2])
nb = json.load(open('external/nb_0524/omer524.ipynb'))
hit = 0
for c in nb['cells']:
    if c['cell_type'] == 'code':
        c['outputs'] = []; c['execution_count'] = None
        s = ''.join(c['source'])
        if s.startswith('# ===== Ours: the weak group (helper)'):
            assert s.count("lib_tau=0.825") == 1
            s = s.replace("lib_tau=0.825", f"lib_tau={tau}"); hit += 1
            c['source'] = s.splitlines(True)
assert hit == 1
json.dump(nb, open(f'experiment/{name}_g524.ipynb', 'w'), indent=1)
print(name, tau, 'ok')
