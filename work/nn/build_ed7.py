"""ED7: EB2 with the public half of the neural ensemble (sanpier v1, 16 epochs) replaced by NN1 epoch 80 (same recipe,
80 epochs, enveda-np-examples never seen). The only change: PUB_BUNDLE points at a copy of the sanpier bundle whose
final_model.pt is hosen42/casmi26-nn1-ep080/nn1_ep080.pt (sha 9fbe3ea4...). The pipeline-internal neural (bgunshui v2)
and every other stage are untouched. NP holdout (work/nn/eval_np.py): ep16 0.223 -> ep80 0.373 MRR; 16-epoch model in a
0.5/0.5 z blend costs -0.027 vs ep80 alone.
usage: python build_ed7.py [name] [checkpoint file] [sha prefix] [dataset] [config.json for a non-v1 architecture]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
name = sys.argv[1] if len(sys.argv) > 1 else "ED7_eb2_nn1ep80"
CK = sys.argv[2] if len(sys.argv) > 2 else "nn1_ep080.pt"
SHA = sys.argv[3] if len(sys.argv) > 3 else "9fbe3ea409df9d1c"
DS = sys.argv[4] if len(sys.argv) > 4 else "hosen42/casmi26-nn1-ep080"
CFGP = sys.argv[5] if len(sys.argv) > 5 else ""   # config.json of a model whose architecture differs from sanpier v1 (e.g. width 256)
NEWCFG = json.dumps({k: v for k, v in json.load(open(CFGP)).items() if k != "result"}) if CFGP else ""
nb = json.load(open(os.path.join(PROJ, "experiment", "EB2_0480_massprior_c04.ipynb")))
c = nb["cells"][14]; s = "".join(c["source"])
old = "OURS_BUNDLE = _swap_to_ours(PUB_BUNDLE)\n"
assert s.count(old) == 1
new = old + r'''# ── ED (hosen42): public half of the neural ensemble -> our NN1 checkpoint (same architecture, longer training) ──
import hashlib as _hl2, shutil as _s2, glob as _g2, torch as _t2, json as _js2, importlib.util as _iu2
_ck = sorted(_g2.glob('/kaggle/input/**/%(ck)s', recursive=True), key=len)
assert _ck, 'attach %(ds)s'
assert _hl2.sha256(open(_ck[0], 'rb').read()).hexdigest().startswith('%(sha)s'), 'NN checkpoint differs'
_nd = Path('/kaggle/working/nn_bundle'); _nd.mkdir(parents=True, exist_ok=True)
for _f in Path(PUB_BUNDLE).iterdir():
    if _f.is_file() and _f.suffix != '.pt':
        _s2.copy2(_f, _nd / _f.name)
_s2.copy2(_ck[0], _nd / 'final_model.pt')
_newcfg = %(newcfg)r
if _newcfg:
    (_nd / 'config.json').write_text(_newcfg)
_sd = _t2.load(_nd / 'final_model.pt', map_location='cpu', weights_only=True)['state_dict']
_sp2 = _iu2.spec_from_file_location('_ed_nn_model', _nd / 'model.py'); _mm = _iu2.module_from_spec(_sp2); _sp2.loader.exec_module(_mm)
_mm.SpectrumCandidateModel(_js2.loads((_nd / 'config.json').read_text())).load_state_dict(_sd)   # strict: config matches weights
print('ED NN BUNDLE', _nd, '| from', _ck[0], '| replaces', PUB_BUNDLE, flush=True)
PUB_BUNDLE = str(_nd)
''' % dict(ck=CK, sha=SHA, ds=DS, newcfg=NEWCFG)
c["source"] = s.replace(old, new).splitlines(keepends=True)
nb["cells"][0]["source"] = ("# %s · EB2 + NN1 neural (one change)\n\n**hosen42 experiment.** EB2 (LB 0.481) with the public half of the "
                            "0.5/0.5 neural ensemble (sanpier v1, 16 epochs) replaced by our retrain of the same recipe (`%s`, np-examples never "
                            "seen). Nothing else changes.\n\n---\n\n" % (name, CK)) + "".join(nb["cells"][0]["source"])
json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1, ensure_ascii=False)
src = json.load(open(os.path.join(PROJ, "experiment", "sources_eb.json")))
src["datasetDataSources"] = src["datasetDataSources"] + [DS]
json.dump(src, open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
print("wrote", name)
