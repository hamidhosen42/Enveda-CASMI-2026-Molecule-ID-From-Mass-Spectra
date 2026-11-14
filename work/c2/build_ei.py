"""EI: neural-half swaps on the v589 + N-1c notebook (EH line), to test whether the public LB can judge neural changes.

Offline (work/c2: C2 benchmark = 234 Enveda NPs vs their real pool candidates, neural alone and fused with a leak-free
FPNet engine proxy) says stronger sanpier-recipe models rank NP truths better; the public LB has punished every such
swap (ED7 -0.011, ED8 -0.030, EG1-3 -0.007..-0.020). v589's ensemble is 0.5 z(sanpier v1, 16 ep) + 0.5 z(v80 = the same
recipe, 52 ep + refit). NN1 is the same recipe and seed with the 250 np-examples held out, so ep16 / ep48 are twins.
  EI1 pub16    public half  sanpier v1 -> NN1 ep16   (twin: same recipe and epochs; tests LB noise for a like-for-like swap)
  EI2 ours48   ours half    v80        -> NN1 ep48   (twin of v80)
  EI3 ours80   ours half    v80        -> NN1 ep80   (stronger; offline +)
usage: python build_ei.py <base EH notebook .ipynb> <base sources .json>
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
BASE, SRC = sys.argv[1], sys.argv[2]
ANCHOR = "OURS_BUNDLE = _swap_to_ours(PUB_BUNDLE)\n"
INSERT = r'''# ── EI (hosen42): %(half)s half of the neural ensemble -> %(ck)s (sanpier recipe, np-examples never seen) ──
import hashlib as _hl2, shutil as _s2, glob as _g2, torch as _t2, json as _js2, importlib.util as _iu2
_ck = sorted(_g2.glob('/kaggle/input/**/%(ck)s', recursive=True), key=len)
assert _ck, 'attach %(ds)s'
assert _hl2.sha256(open(_ck[0], 'rb').read()).hexdigest().startswith('%(sha)s'), 'NN checkpoint differs'
_nd = Path('/kaggle/working/ei_bundle'); _nd.mkdir(parents=True, exist_ok=True)
for _f in Path(PUB_BUNDLE).iterdir():
    if _f.is_file() and _f.suffix != '.pt':
        _s2.copy2(_f, _nd / _f.name)
_s2.copy2(_ck[0], _nd / 'final_model.pt')
_sd = _t2.load(_nd / 'final_model.pt', map_location='cpu', weights_only=True)['state_dict']
_sp2 = _iu2.spec_from_file_location('_ei_nn_model', _nd / 'model.py'); _mm = _iu2.module_from_spec(_sp2); _sp2.loader.exec_module(_mm)
_mm.SpectrumCandidateModel(_js2.loads((_nd / 'config.json').read_text())).load_state_dict(_sd)   # strict: config matches weights
print('EI NN BUNDLE', _nd, '| from', _ck[0], '| replaces', %(var)s, flush=True)
%(var)s = str(_nd)
'''
VARS = {
    "EI1_pub16": ("public", "PUB_BUNDLE", "nn1_ep016.pt", "2f0ef1d74623eef2", "hosen42/casmi26-nn1-twins",
                  "public half sanpier v1 -> NN1 ep16 (twin)"),
    "EI2_ours48": ("ours", "OURS_BUNDLE", "nn1_ep048.pt", "6687befa80be47d0", "hosen42/casmi26-nn1-twins",
                   "ours half v80 -> NN1 ep48 (twin)"),
    "EI3_ours80": ("ours", "OURS_BUNDLE", "nn1_ep080.pt", "9fbe3ea409df9d1c", "hosen42/casmi26-nn1-ep080",
                   "ours half v80 -> NN1 ep80 (stronger)"),
}
base = json.load(open(BASE)); src = json.load(open(SRC))
for name, (half, var, ck, sha, ds, what) in VARS.items():
    nb = json.loads(json.dumps(base))
    hits = [c for c in nb["cells"] if c["cell_type"] == "code" and ANCHOR in "".join(c["source"])]
    assert len(hits) == 1
    s = "".join(hits[0]["source"]); assert s.count(ANCHOR) == 1
    hits[0]["source"] = s.replace(ANCHOR, ANCHOR + INSERT % dict(half=half, var=var, ck=ck, sha=sha, ds=ds)).splitlines(keepends=True)
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] == "code":
            compile("".join(c["source"]), f"{name}_cell{i}", "exec")
    nb["cells"][0]["source"] = [f"# {name} · hosen42 probe\n\n", f"Base: {os.path.basename(BASE)}. Only change: {what}.\n"]
    json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1, ensure_ascii=False)
    s2 = dict(src); s2["datasetDataSources"] = src["datasetDataSources"] + ([ds] if ds not in src["datasetDataSources"] else [])
    json.dump(s2, open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
    print("wrote", name, "|", what)
