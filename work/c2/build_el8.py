"""EJ: both halves of the neural ensemble -> our full-data NN3 models (deployment candidates; nothing is submitted here).

v589/EH neural = 0.5 z(sanpier v1, 16 ep) + 0.5 z(v80, 52 ep). NN3 = the NN2 recipes refit on every identity:
  nn3a_w192 (160 ep, width 192) -> public half, nn3b_w256 (120 ep, width 256, 8 heads) -> ours half.
Offline (work/c2, leak-free NN2 twins of these models; engine proxy = FPNet fold0 f.z + 0.1 PubChem pop):
  real truth popularity (np-examples, Class-1-like): pipeline weights 0.25/0.75: v589 pair 0.781 | NN2 blend 0.783
  undocumented truth (Class-2-like counterfactual):  v589 pair 0.453 | NN2 blend 0.459 | NN2 at 1.0/1.0 0.497
  fp_score_weight 2 -> 16: neural alone +0.008..+0.015.
  EJ1_nn3        NN3 in both halves, nothing else
  EJ2_nn3_w50    EJ1 + consensus weights w_top 0.25 -> 0.50, w_mid 0.75 -> 1.00
  EJ3_nn3_fpw16  EJ1 + fp_score_weight 2 -> 16 in both NN3 bundles
usage: python build_ej.py <base EH notebook .ipynb> <base sources .json>   (the three EJ variants, NN3)
       python build_ej.py <base> <sources> <name> <dataset> <pub file:sha:cfg> <ours file:sha:cfg> [fp_score_weight]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
BASE, SRC = sys.argv[1], sys.argv[2]
DS = "hosen42/casmi26-nn3-models"
ANCHOR = "OURS_BUNDLE = _swap_to_ours(PUB_BUNDLE)\n"
MODELS = [("PUB_BUNDLE", "nn3a_w192.pt", "617cc29ac8ae7f31", "nn3a_w192_config.json"),
          ("OURS_BUNDLE", "nn3b_w256.pt", "28e178ec74f48a36", "nn3b_w256_config.json")]
INSERT = r'''# ── EJ (hosen42): both halves of the neural ensemble -> our full-data NN3 models (sanpier recipe, longer/wider) ──
import hashlib as _hl3, shutil as _s3, glob as _g3, torch as _t3, json as _js3, importlib.util as _iu3
_EJ_CODE = PUB_BUNDLE    # code files (model.py, features.py, inference.py, ...) come from the public sanpier bundle
for _i, (_var, _ckn, _sha, _cfn) in enumerate(%(models)r):
    _ck = sorted(_g3.glob('/kaggle/input/**/' + _ckn, recursive=True), key=len)
    _cf = sorted(_g3.glob('/kaggle/input/**/' + _cfn, recursive=True), key=len)
    assert _ck and _cf, 'attach %(ds)s'
    assert _hl3.sha256(open(_ck[0], 'rb').read()).hexdigest().startswith(_sha), 'NN checkpoint differs: ' + _ckn
    _cfg3 = _js3.loads(Path(_cf[0]).read_text()); _cfg3['fp_score_weight'] = %(fpw)r
    _nd = Path('/kaggle/working/ej_bundle_%%d' %% _i); _nd.mkdir(parents=True, exist_ok=True)
    for _f in Path(_EJ_CODE).iterdir():
        if _f.is_file() and _f.suffix != '.pt':
            _s3.copy2(_f, _nd / _f.name)
    _s3.copy2(_ck[0], _nd / 'final_model.pt')
    (_nd / 'config.json').write_text(_js3.dumps(_cfg3, indent=1))
    _sd = _t3.load(_nd / 'final_model.pt', map_location='cpu', weights_only=True)['state_dict']
    _sp3 = _iu3.spec_from_file_location('_ej_nn_model_%%d' %% _i, _nd / 'model.py'); _mm = _iu3.module_from_spec(_sp3); _sp3.loader.exec_module(_mm)
    _mm.SpectrumCandidateModel(_cfg3).load_state_dict(_sd)   # strict: config matches weights
    print('EJ NN BUNDLE', _nd, '| from', _ck[0], '| replaces', globals()[_var], '| fp_score_weight', _cfg3['fp_score_weight'], flush=True)
    globals()[_var] = str(_nd)
'''
CFG_OLD = "CUSTOM = dict(w_top=0.25, w_mid=0.75, rescue=0)"
VARS = {
    "EJ1_nn3": (2.0, None, "both neural halves -> NN3 (nn3a_w192 public half, nn3b_w256 ours half)"),
    "EJ2_nn3_w50": (2.0, "CUSTOM = dict(w_top=0.50, w_mid=1.00, rescue=0)", "EJ1 + consensus w_top 0.50 / w_mid 1.00"),
    "EJ3_nn3_fpw16": (16.0, None, "EJ1 + fp_score_weight 16 in both NN3 bundles"),
}
def build(base_path, src_path, name, ds, models, fpw, cfg_new, what):
    base = json.load(open(base_path)); src = json.load(open(src_path))
    nb = json.loads(json.dumps(base))
    hits = [c for c in nb["cells"] if c["cell_type"] == "code" and ANCHOR in "".join(c["source"])]
    assert len(hits) == 1
    s = "".join(hits[0]["source"]); assert s.count(ANCHOR) == 1
    hits[0]["source"] = s.replace(ANCHOR, ANCHOR + INSERT % dict(models=models, ds=ds, fpw=fpw)).splitlines(keepends=True)
    if cfg_new:
        ch = [c for c in nb["cells"] if c["cell_type"] == "code" and CFG_OLD in "".join(c["source"])]
        assert len(ch) == 1
        ch[0]["source"] = "".join(ch[0]["source"]).replace(CFG_OLD, cfg_new).splitlines(keepends=True)
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] == "code":
            compile("".join(c["source"]), f"{name}_cell{i}", "exec")
    nb["cells"][0]["source"] = [f"# {name} · hosen42 deployment candidate\n\n", f"Base: {os.path.basename(base_path)}. Change: {what}.\n"]
    json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1, ensure_ascii=False)
    s2 = dict(src); s2["datasetDataSources"] = src["datasetDataSources"] + ([ds] if ds not in src["datasetDataSources"] else [])
    json.dump(s2, open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
    print("wrote", name, "|", what)


if len(sys.argv) > 3:   # custom: <base> <sources> <name> <dataset> <pub file:sha:cfg> <ours file:sha:cfg> [fp_score_weight]
    NAME, DS2 = sys.argv[3], sys.argv[4]
    MODS = [(var,) + tuple(spec.split(":")) for var, spec in (("PUB_BUNDLE", sys.argv[5]), ("OURS_BUNDLE", sys.argv[6])) if spec != "-"]   # "-" keeps that half
    FPW = float(sys.argv[7]) if len(sys.argv) > 7 else 2.0
    build(BASE, SRC, NAME, DS2, MODS, FPW, None,
          "neural " + " + ".join(f"{m[0]} -> {m[1]}" for m in MODS) + f", fp_score_weight {FPW}")
else:
    for name, (fpw, cfg_new, what) in VARS.items():
        build(BASE, SRC, name, DS, MODELS, fpw, cfg_new, what)
