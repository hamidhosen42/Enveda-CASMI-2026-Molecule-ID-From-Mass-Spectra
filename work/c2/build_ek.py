"""EK: library-gated consensus weights (deployment candidates; nothing is submitted here).

The final neural consensus (consensus.build_variants, CUSTOM w_top 0.25 / w_mid 0.75) uses one weight for every molecule.
Offline (work/c2, engine proxy FPNet fold0 f.z + 0.1 PubChem pop): with documented, library-like truths (np-examples as
they are) a higher neural weight loses (NN2 at 1.0/1.0: 0.725 vs 0.783); with undocumented Class-2-like truths (truth
popularity set to its list's median COCONUT decoy) it wins (v589 pair 0.453 -> 0.468, NN2 blend 0.459 -> 0.497).
The pipeline already tells the two apart: library_max (its best library similarity, exported per molecule) >= LIB_TAU
0.9 means a strong library match. EK raises the neural weights only below that gate; CUSTOM stays as it is above it.
The patch re-executes consensus.build_variants from its own source with one line changed (the module file and its
SHA-256 pin are untouched), and a synthetic self-test runs in the commit as well.
usage: python build_ek.py <base notebook .ipynb> <base sources .json> <name> <w_top> <w_mid> [lib_tau]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
BASE, SRC, NAME, WT, WM = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
TAU = float(sys.argv[6]) if len(sys.argv) > 6 else 0.9
ANCHOR = "OURS_BUNDLE = _swap_to_ours(PUB_BUNDLE)\n"
INSERT = r'''# ── EK (hosen42): library-gated consensus weights. Molecules without a strong library match (pipeline library_max <
# LIB_TAU) are Class-2-like (truth never a train structure, usually little documented): the neural vote weighs more there.
import inspect as _insp, importlib as _il, tempfile as _tf
_cons = _il.import_module('consensus')
_old = "                order = leader_safe_order(g.neural_score.values, cfg['w_top'], cfg['w_mid'], offset)\n"
_new = ("                _gt = GATE if (name in GATE['variants'] and 'library_max' in g and float(g['library_max'].iloc[0]) < GATE['lib_tau']) else None\n"
        "                GATE['gated'][name] = GATE['gated'].get(name, 0) + int(_gt is not None)\n"
        "                order = leader_safe_order(g.neural_score.values, _gt['w_top'] if _gt else cfg['w_top'],\n"
        "                                          _gt['w_mid'] if _gt else cfg['w_mid'], offset)\n")
_src = _insp.getsource(_cons.build_variants)
assert _src.count(_old) == 1, 'consensus.build_variants differs from the audited source'
_cons.GATE = dict(lib_tau=%(tau)r, w_top=%(wt)r, w_mid=%(wm)r, variants=('CUSTOM',), gated={})
exec(compile(_src.replace(_old, _new), _cons.__file__, 'exec'), _cons.__dict__)

def _ek_selftest():
    """Synthetic 2-molecule check: gated molecule -> gate weights, library hit -> CUSTOM weights, V1 untouched."""
    _r = np.random.default_rng(7); rows, base = [], []
    for _m, _lib in (('ek_m1', 0.40), ('ek_m2', 0.95)):
        _sm = [f'C{"C" * j}O' for j in range(12)]; _sc = _r.permutation(12).astype(float)
        base.append((_m, ';'.join(_sm)))
        rows += [dict(molecule_id=_m, smiles=s, baseline_rank=j + 1, processed=True, neural_ok=True,
                      neural_score=v, library_max=_lib) for j, (s, v) in enumerate(zip(_sm, _sc))]
    _d = Path(_tf.mkdtemp(prefix='ek_selftest_'))
    pd.DataFrame(rows).to_parquet(_d / 'ev.parquet', index=False)
    pd.DataFrame(base, columns=['molecule_id', 'smiles']).to_csv(_d / 'base.csv', index=False)
    _pre = {'CUSTOM': dict(w_top=0.25, w_mid=0.75, rescue=0), 'V1': dict(w_top=0.25, w_mid=0.75, rescue=0)}
    _cons.GATE['gated'] = {}
    _cons.build_variants(_d / 'ev.parquet', _d / 'base.csv', _d / 'out', _pre, 3.0)
    _ev = pd.DataFrame(rows); _out = {}
    for _v in ('CUSTOM', 'V1'):
        _out[_v] = dict(pd.read_csv(_d / 'out' / f'submission_{_v}.csv').itertuples(index=False))
        for _m, _g in _ev.groupby('molecule_id', sort=False):
            _gate = _v == 'CUSTOM' and float(_g.library_max.iloc[0]) < _cons.GATE['lib_tau']
            _w = (_cons.GATE['w_top'], _cons.GATE['w_mid']) if _gate else (0.25, 0.75)
            _want = ';'.join(_g.smiles.iloc[_cons.leader_safe_order(_g.neural_score.values, *_w, 3.0)])
            assert _out[_v][_m] == _want, ('EK self-test', _v, _m)
    _diff = _out['CUSTOM']['ek_m1'] != _out['V1']['ek_m1']          # V1 = same weights without the gate
    assert _out['CUSTOM']['ek_m2'] == _out['V1']['ek_m2'], 'library-hit molecule must not change'
    _cnt = _cons.GATE['gated']
    assert _cnt.get('CUSTOM') == 1 and not any(v for k, v in _cnt.items() if k != 'CUSTOM'), _cnt
    _cons.GATE['gated'] = {}
    print('EK self-test ok | gate changes the synthetic order:', _diff, flush=True)
_ek_selftest()
print('EK gated consensus ready', {k: v for k, v in _cons.GATE.items() if k != 'gated'}, flush=True)
'''
REPORT_OLD = "    SUBMITTED = choose_and_submit()\n"
REPORT_NEW = ("    print('EK gated molecules per variant:', __import__('consensus').GATE['gated'], flush=True)\n"
              "    SUBMITTED = choose_and_submit()\n")
nb = json.load(open(BASE)); src = json.load(open(SRC))
hits = [c for c in nb["cells"] if c["cell_type"] == "code" and ANCHOR in "".join(c["source"])]
assert len(hits) == 1
s = "".join(hits[0]["source"]); assert s.count(ANCHOR) == 1 and s.count(REPORT_OLD) == 1
s = s.replace(ANCHOR, ANCHOR + INSERT % dict(tau=TAU, wt=WT, wm=WM)).replace(REPORT_OLD, REPORT_NEW)
hits[0]["source"] = s.splitlines(keepends=True)
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] == "code":
        compile("".join(c["source"]), f"{NAME}_cell{i}", "exec")
head = "".join(nb["cells"][0]["source"]) if nb["cells"][0]["cell_type"] == "markdown" else ""
nb["cells"][0]["source"] = [f"# {NAME} · hosen42 deployment candidate\n\n",
                            f"Base: {os.path.basename(BASE)}. Change: library-gated consensus, molecules with library_max < {TAU} "
                            f"use w_top {WT} / w_mid {WM} (others keep CUSTOM).\n\n", "---\n\n", head]
json.dump(nb, open(os.path.join(PROJ, "experiment", NAME + ".ipynb"), "w"), indent=1, ensure_ascii=False)
json.dump(src, open(os.path.join(PROJ, "experiment", "sources_" + NAME + ".json"), "w"), indent=1)
print("wrote", NAME, "| base", os.path.basename(BASE), "| gate lib_max <", TAU, "->", WT, WM)
