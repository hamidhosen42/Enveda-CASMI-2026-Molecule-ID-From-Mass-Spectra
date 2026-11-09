"""ED8: EB2 with the public half of the neural ensemble (sanpier v1, 16 epochs) replaced by a 0.5/0.5 z-blend of two of our
retrains (np-examples never seen): NN2a final epoch 160 (width 192) and NN2b final epoch 120 (width 256). Final epochs, not
the NP-curve maxima, so the NP holdout numbers below are not selected on themselves.
NP holdout (work/nn/eval_np.py, 250 timsTOF NPs): sanpier ep16 0.223 | NN1 ep80 0.373 (ED7) | a160 0.439 | b120 0.453 |
a160+b120 0.468. The pipeline-internal neural (bgunshui v2) and every other stage are untouched; the public half stays
z-scored and blended 0.5/0.5 with ours exactly as in EB2.
usage: python build_ed8.py [name] [dataset]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
name = sys.argv[1] if len(sys.argv) > 1 else "ED8_eb2_nn2blend"
DS = sys.argv[2] if len(sys.argv) > 2 else "hosen42/casmi26-nn2-models"
RUNS = os.path.join(PROJ, "experiment", "runs", "nn2")
MODELS = [("nn2a_ep160.pt", "aef19c68d20eb886", os.path.join(RUNS, "nn2a_ep160", "config_used.json")),
          ("nn2b_ep120.pt", "aee64ef8c397cbcc", os.path.join(RUNS, "nn2b_w256", "config_used.json"))]
SPECS = [(ck, sha, json.dumps({k: v for k, v in json.load(open(c)).items() if k != "result"})) for ck, sha, c in MODELS]

nb = json.load(open(os.path.join(PROJ, "experiment", "EB2_0480_massprior_c04.ipynb")))
c = nb["cells"][14]; s = "".join(c["source"])

# 1) after the OURS swap: build one bundle per model (sanpier code files + our weights + our config), strict-load check
old1 = "OURS_BUNDLE = _swap_to_ours(PUB_BUNDLE)\n"
assert s.count(old1) == 1
new1 = old1 + r'''# ── ED8 (hosen42): public half of the neural ensemble -> z-blend of our NN2 retrains (np-examples never seen) ──
import hashlib as _hl2, shutil as _s2, glob as _g2, torch as _t2, json as _js2, importlib.util as _iu2
ED_BUNDLES = []
for _i, (_ckn, _sha, _cfgtxt) in enumerate(%(specs)r):
    _ck = sorted(_g2.glob('/kaggle/input/**/' + _ckn, recursive=True), key=len)
    assert _ck, 'attach %(ds)s'
    assert _hl2.sha256(open(_ck[0], 'rb').read()).hexdigest().startswith(_sha), 'NN checkpoint differs: ' + _ckn
    _nd = Path('/kaggle/working/nn_bundle_%%d' %% _i); _nd.mkdir(parents=True, exist_ok=True)
    for _f in Path(PUB_BUNDLE).iterdir():
        if _f.is_file() and _f.suffix != '.pt':
            _s2.copy2(_f, _nd / _f.name)
    _s2.copy2(_ck[0], _nd / 'final_model.pt')
    (_nd / 'config.json').write_text(_cfgtxt)
    _sd = _t2.load(_nd / 'final_model.pt', map_location='cpu', weights_only=True)['state_dict']
    _sp2 = _iu2.spec_from_file_location('_ed_nn_model_%%d' %% _i, _nd / 'model.py'); _mm = _iu2.module_from_spec(_sp2); _sp2.loader.exec_module(_mm)
    _mm.SpectrumCandidateModel(_js2.loads(_cfgtxt)).load_state_dict(_sd)   # strict: config matches weights
    ED_BUNDLES.append(str(_nd)); print('ED NN BUNDLE', _nd, '| from', _ck[0], flush=True)
''' % dict(specs=SPECS, ds=DS)

# 2) the public scoring call: score with each of our bundles and write their z-blend as neural_public.parquet
old2 = ("BUNDLE = PUB_BUNDLE\nNEURAL_OK = score_final_lists()\n"
        "shutil.copyfile(ROOT / 'neural_candidate_features.parquet', ROOT / 'neural_public.parquet')\n")
assert s.count(old2) == 1
new2 = r'''import pandas as _pd2
_parts = []
for _j, _bd in enumerate(ED_BUNDLES):
    BUNDLE = _bd
    NEURAL_OK = score_final_lists()
    if not NEURAL_OK:
        break
    _parts.append(_pd2.read_parquet(ROOT / 'neural_candidate_features.parquet').set_index(['molecule_id', 'smiles']))
    print('ED neural scored with', _bd, '| rows', len(_parts[-1]), flush=True)
if NEURAL_OK:
    def _z2(_s):
        _g = _s.groupby(level=0)
        return (_s - _g.transform('mean')) / _g.transform(lambda x: x.std(ddof=0)).clip(lower=1e-6)
    _a2 = _parts[0].copy(); _o2 = [p.reindex(_a2.index) for p in _parts[1:]]; _w2 = 1.0 / len(_parts)
    _a2['neural_score'] = sum(_w2 * _z2(p['neural_score'].fillna(0.0)) for p in [_a2] + _o2)
    for _col in ('neural_cos', 'neural_fp', 'neural_std'):
        _a2[_col] = sum(_w2 * p[_col].fillna(0.0) for p in [_a2] + _o2)
    for p in _o2:
        _a2['neural_ok'] = _a2['neural_ok'].astype(bool) & p['neural_ok'].fillna(False).astype(bool)
    _a2.reset_index().to_parquet(ROOT / 'neural_public.parquet', index=False)
    shutil.copyfile(ROOT / 'neural_public.parquet', ROOT / 'neural_candidate_features.parquet')
    print('ED public half = z-blend of', len(_parts), 'own models | ok', int(_a2['neural_ok'].sum()), '/', len(_a2), flush=True)
'''
s = s.replace(old1, new1).replace(old2, new2)
c["source"] = s.splitlines(keepends=True)
nb["cells"][0]["source"] = ("# %s · EB2 + NN2 neural blend (one change)\n\n**hosen42 experiment.** EB2 (LB 0.481) with the public half of the "
                            "0.5/0.5 neural ensemble (sanpier v1, 16 epochs) replaced by a z-blend of our two retrains of the same recipe "
                            "(160 epochs width 192, 120 epochs width 256; np-examples never seen). Nothing else changes.\n\n---\n\n" % name) \
    + "".join(nb["cells"][0]["source"])
json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1, ensure_ascii=False)
src = json.load(open(os.path.join(PROJ, "experiment", "sources_eb.json")))
src["datasetDataSources"] = src["datasetDataSources"] + [DS]
json.dump(src, open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
print("wrote", name)
