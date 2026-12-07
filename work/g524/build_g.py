"""G variants on the public 0.524 notebook (omerfarukmerey, 'Rerank only where it helps', version 377966410).
Only the isomer-fusion knobs of its fusion cell change, plus optional FCLC (forward consensus leader correction,
copied from panyizhouhahaha's 0.523 notebook, version 378158185). STRAT and everything else stay as published.
usage: python build_g.py NAME LAM KEEP1(0/1) FCLC(0/1)
"""
import copy, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
name, lam, keep1, fclc = sys.argv[1], float(sys.argv[2]), sys.argv[3] == '1', sys.argv[4] == '1'
cells = lambda nb: [''.join(c['source']) for c in nb['cells']]
o = json.load(open(os.path.join(ROOT, 'external/nb_0524/omer524.ipynb')))
p = json.load(open(os.path.join(ROOT, 'external/nb_0524/pany523_fuse75.ipynb')))
oc, pc = cells(o), cells(p)
FI = next(i for i, c in enumerate(oc) if c.startswith('# ===== Forward MS/MS Isomer Fusion v2'))
s = oc[FI]
OLD = ("                _order = _gl_fuse.rerank_multi(_top25, None, _base_scores, _fms,\n"
       "                                               [_ice_m if isinstance(_ice_m, dict) else {}, _gl_m if isinstance(_gl_m, dict) else {}],\n"
       "                                               [0.5, 0.5], top_n=25, min_covered=2)\n"
       "                _reordered = [_top25[i] for i in _order]\n")
assert s.count(OLD) == 1
NEW = ("                _sdl = [_ice_m if isinstance(_ice_m, dict) else {}, _gl_m if isinstance(_gl_m, dict) else {}]\n"
       "                if G_KEEP1 and len(_top25) > 2:\n"
       "                    _rest = _top25[1:]\n"
       "                    _order = _gl_fuse.rerank_multi(_rest, None, [1.0 / (i + 2) for i in range(len(_rest))], _fms[1:], _sdl,\n"
       "                                                   [G_LAM, G_LAM], top_n=len(_rest), min_covered=2)\n"
       "                    _reordered = [_top25[0]] + [_rest[i] for i in _order]\n"
       "                else:\n"
       "                    _order = _gl_fuse.rerank_multi(_top25, None, _base_scores, _fms, _sdl, [G_LAM, G_LAM], top_n=25, min_covered=2)\n"
       "                    _reordered = [_top25[i] for i in _order]\n")
s = s.replace(OLD, NEW)
HDR = "ICEGL_GL_POLICY = 'AS355'   # 'H1N1' | 'N1' | 'AS355' (= exp355 GL input)\n"
assert s.count(HDR) == 1
s = s.replace(HDR, HDR + f"G_LAM, G_KEEP1 = {lam}, {keep1}   # {name}: fusion weights (both ICE and GL) and rank-1 lock\n")
nb = copy.deepcopy(o)
nb['cells'][FI]['source'] = s
if fclc:
    fc = next(i for i, c in enumerate(pc) if c.startswith('# NEW: Forward consensus leader correction (FCLC)'))
    nb['cells'].insert(FI + 1, copy.deepcopy(p['cells'][fc]))
desc = f'fusion lam {lam}/{lam}, KEEP1 {"on" if keep1 else "off"}, FCLC {"on" if fclc else "off"}'
nb['cells'][0]['source'] = (f'## {name}: public 0.524 notebook (omerfarukmerey, STRAT) with {desc}\n\n'
                            'Fusion weights chosen on our leak-free FP1 panel (hosen42/casmi26-fp1-panel). FCLC cell, if on, '
                            'is copied from panyizhouhahaha\'s 0.523 notebook. Credit to both authors and the V66AG lineage.\n\n'
                            + ''.join(nb['cells'][0]['source']))
out = os.path.join(ROOT, f'experiment/{name}_g524.ipynb')
json.dump(nb, open(out, 'w'), indent=1)
print('written', out, desc)
