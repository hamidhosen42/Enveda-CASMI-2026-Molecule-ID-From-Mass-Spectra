"""Add a gated rank-1 release to the 6P KEEP1 fusion of a jnliang-family notebook (input already lam-scaled by build_x.py).
After the KEEP1 reorder, the free (rank-1 unlocked) fusion's leader replaces the old leader only when: list not
library-protected (library_max < _LIB_GUARD), both ICEBERG and GLACIER scored, same non-empty formula, and BOTH raw scores
prefer the challenger by >= GATE_D. Old leader then goes to rank 2. FP1 panel (leak-free): see work/fusion_panel/eval_fp_gate.py.
usage: python3 work/g524/build_gate.py IN.ipynb OUT.ipynb GATE_D"""
import base64, json, re, sys, zlib
src, out, d = sys.argv[1], sys.argv[2], float(sys.argv[3])
nb = json.load(open(src))
cells = [c for c in nb['cells'] if c['cell_type'] == 'code']
tgt = [c for c in cells if '_E160_CELL35_Z' in ''.join(c['source'])]; assert len(tgt) == 1
s = ''.join(tgt[0]['source'])
z = re.search(r"_E160_CELL35_Z = '([^']+)'", s).group(1)
body = zlib.decompress(base64.b64decode(z)).decode('utf-8')
anchor = """            else:
                _reord = list(_top25)
            assert len(_reord) == len(_top25) and sorted(_reord) == sorted(_top25)
"""
assert body.count(anchor) == 1
gate = f"""            # ours (gated leader release, GATE_D={d}): free 6P leader replaces the KEEP1 leader only on ICE+GL consensus
            try:
                if len(_top25) > 2 and _mid not in _lib_protected_mids and _has_i and _has_g:
                    _free = _gl_fuse.rerank_multi(_top25, None, [1.0 / (i + 1) for i in range(len(_top25))], _fms, _sdicts, _lams, top_n=len(_top25), min_covered=2)
                    _ci, _l0 = _free[0], _top25[0]
                    _c0 = _top25[_ci]
                    if _c0 != _l0 and _fms[_ci] and _fms[_ci] == _fms[0]:
                        _sc = [_id.get(_c0), _id.get(_l0), _gd.get(_c0), _gd.get(_l0)]
                        if all(isinstance(_x, (int, float)) and _ig_math.isfinite(_x) for _x in _sc) and _sc[0] - _sc[1] >= {d} and _sc[2] - _sc[3] >= {d}:
                            _reord = [_c0] + [_k for _k in _reord if _k != _c0]
                            _audit['n_gate_r1'] = _audit.get('n_gate_r1', 0) + 1
            except Exception as _gate_e:
                _audit['gate_err'] = repr(_gate_e)[:200]
"""
body = body.replace(anchor, anchor.replace("            assert len(_reord)", gate + "            assert len(_reord)"))
compile(body, 'x', 'exec')
z2 = base64.b64encode(zlib.compress(body.encode('utf-8'), 9)).decode()
tgt[0]['source'] = s.replace(z, z2).replace('# Cell 36', f'# Cell 36 (+gated leader release d={d})', 1)
json.dump(nb, open(out, 'w'), indent=1); print('wrote', out)
