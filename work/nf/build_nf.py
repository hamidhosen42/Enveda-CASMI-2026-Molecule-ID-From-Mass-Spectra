"""NF1: the public 0.495 notebook (taeyangg4) with ONE change in its FR cell: rank 2 unlocked (_F3_KEEP 2 -> 1, rank 1
still locked) and W 3.0 -> 5.0. The cell's invariant self-test was written for KEEP 2, so it now runs with KEEP 2
temporarily (same asserts) plus KEEP-1 checks. rp3 bench (hosen42/casmi26-nb2-fr-rp3): deployed net+FR keep2 W3 0.5424,
keep1 W5 0.5525. Markdown dropped, compact JSON (1 MB push limit). usage: python build_nf.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
name = "NF1_fr_keep1_w5"
nb = json.load(open(os.path.join(PROJ, "work/tp/t0.ipynb")))
ci = [i for i, c in enumerate(nb["cells"]) if "".join(c["source"]).startswith("# ── H-A-111 s2c")]; assert len(ci) == 1
s = "".join(nb["cells"][ci[0]]["source"])
WRAP = '''

def _f3_selftest(ff=None, nets=None):
    """NF1 (hosen42): the original KEEP-2 invariant checks with _F3_KEEP = 2 for their duration, then KEEP-1 checks."""
    global _F3_KEEP
    _keep = _F3_KEEP
    _F3_KEEP = 2
    try:
        res = _f3_selftest_k2(ff, nets)
    finally:
        _F3_KEEP = _keep
    lst = ['L', 'a', 'b', 'c', 'd', 'e']
    assert _f3_blend(lst, [0.0] * 6, 5.0) == lst and _f3_blend(lst, [float('nan')] * 6, 5.0) == lst
    mv = _f3_blend(lst, [0, -3.0, 3.0, 0, 0, 0], 5.0)
    assert mv[0] == 'L' and mv[1] == 'b' and sorted(mv) == sorted(lst), mv          # rank 2 may now change, rank 1 never
    assert _f3_same(lst, mv) and not _f3_same(lst, ['a', 'L', 'b', 'c', 'd', 'e'])
    assert _f3_blend(['L', 'a'], [0, 9], 5.0) == ['L', 'a']
    res.update(keep=_F3_KEEP, keep1_checks='passed')
    return res
'''
for a, b in [("_F3_W = float('3.0')", "_F3_W = float('5.0')   # NF1 (hosen42): 3.0 -> 5.0"),
             ("_F3_KEEP = 2 ", "_F3_KEEP = 1   # NF1 (hosen42): rank 2 unlocked; "),
             ("_F3_VERSION = '1.0.0'", "_F3_VERSION = '1.0.0-nf1'"),
             ("def _f3_selftest(ff=None, nets=None):", "def _f3_selftest_k2(ff=None, nets=None):"),
             ("# ---- run (everything above is definitions) ----", WRAP + "\n# ---- run (everything above is definitions) ----")]:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
compile(s, "frcell", "exec")
nb["cells"][ci[0]]["source"] = s.splitlines(True)
nb["cells"] = [c for c in nb["cells"] if c["cell_type"] == "code"]
for c in nb["cells"]:
    c["outputs"] = []; c["execution_count"] = None
out = os.path.join(PROJ, "experiment", name + ".ipynb")
json.dump(nb, open(out, "w"), separators=(",", ":"))
m = json.load(open(os.path.join(PROJ, "work/tp/t0.meta.json")))
json.dump({k: m[k] for k in ("datasetDataSources", "kernelDataSources", "competitionDataSources", "machineShape")},
          open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
print("built", out, os.path.getsize(out))
