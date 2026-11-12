"""EG: neural-side single-change probes on the team's verified 0.487 notebook (v589 v5). EF1-EF5 showed every zz3
post-processing block is neutral on the LB; the only remaining big difference to the 0.483 zz3 copy is the second neural
model, so the neural ensemble is where the LB moves.
  EG1 w46      ensemble public/v80 0.5/0.5 -> 0.4/0.6
  EG2 w2575    ensemble public/v80 0.5/0.5 -> 0.25/0.75
  EG3 v80only  ensemble -> v80 only (0/1)
  EG4 triple   + bgunshui scorer-v2 as a third member: public 0.4 / v80 0.4 / v2 0.2 (OURS pinned to v80)
  EG5 wtop35   CUSTOM rank-1 neural weight w_top 0.25 -> 0.35 (w_mid 0.75 unchanged)
usage: python build_eg.py <v589.ipynb> <v589 meta.json>
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
V589, META = sys.argv[1], sys.argv[2]
meta = json.load(open(META))
NC = 15  # neural cell (raw v589 numbering)
CFG = 5

W_OLD = ["_a['neural_score'] = 0.5 * _z(_a['neural_score'].fillna(0.0)) + 0.5 * _z(_b['neural_score'].fillna(0.0))",
         "_a['neural_cos'] = 0.5 * _a['neural_cos'] + 0.5 * _b['neural_cos'].fillna(0.0)",
         "_a['neural_fp'] = 0.5 * _a['neural_fp'] + 0.5 * _b['neural_fp'].fillna(0.0)",
         "_a['neural_std'] = 0.5 * _a['neural_std'] + 0.5 * _b['neural_std'].fillna(0.0)"]


def weights(wa, wb):
    return [(o, o.replace("0.5 * _z(_a", f"{wa} * _z(_a").replace("0.5 * _z(_b", f"{wb} * _z(_b")
             .replace("= 0.5 * _a[", f"= {wa} * _a[").replace("+ 0.5 * _b[", f"+ {wb} * _b[")) for o in W_OLD] + \
           [(NC, "print('ENSEMBLE neural = 0.5*z(public) + 0.5*z(ours)', flush=True)",
             f"print('ENSEMBLE neural = {wa}*z(public) + {wb}*z(ours)', flush=True)")]


# EG4: pin OURS to v80, score bgunshui v2 as a third bundle, 0.4/0.4/0.2 z-blend (falls back to 0.5/0.5 if v2 fails)
TRIPLE = [
    (NC, "        if 'casmi-spectrum-model-v1' in str(_p) or 'kit_staged' in str(_p):\n            continue\n",
         "        if 'casmi-spectrum-model-v1' in str(_p) or 'kit_staged' in str(_p) or 'scorer-v2-model' in str(_p):\n            continue\n"),
    (NC, "OURS_BUNDLE = _swap_to_ours(PUB_BUNDLE)\n", r'''OURS_BUNDLE = _swap_to_ours(PUB_BUNDLE)
# ── EG4 (hosen42): third neural member = bgunshui scorer-v2 (sanpier code + public config + v2 weights) ──
def _eg_v2_bundle(base_bundle):
    import shutil as _s
    from pathlib import Path as _P
    _h = sorted((p for p in _P('/kaggle/input').rglob('final_model.pt') if 'scorer-v2-model' in str(p)), key=lambda p: len(str(p)))
    if not _h:
        print('EG4: scorer-v2 not attached; triple disabled'); return None
    _dst = _P('/kaggle/working/v2_bundle'); _dst.mkdir(parents=True, exist_ok=True)
    for _n in ('model.py', 'features.py', 'config.json'):
        _s.copy2(_P(base_bundle) / _n, _dst / _n)
    _s.copy2(_h[0], _dst / 'final_model.pt')
    print('EG4 V2 BUNDLE READY from', _h[0].parent, flush=True)
    return str(_dst)
V2_BUNDLE = _eg_v2_bundle(PUB_BUNDLE)
'''),
    (NC, "        shutil.copyfile(ROOT / 'neural_candidate_features.parquet', ROOT / 'neural_ours.parquet')\n",
         "        shutil.copyfile(ROOT / 'neural_candidate_features.parquet', ROOT / 'neural_ours.parquet')\n"
         "        _c = None\n"
         "        if V2_BUNDLE is not None:\n"
         "            BUNDLE = V2_BUNDLE\n"
         "            try:\n"
         "                if score_final_lists():\n"
         "                    shutil.copyfile(ROOT / 'neural_candidate_features.parquet', ROOT / 'neural_v2.parquet')\n"
         "                    _c = 1\n"
         "            except Exception as _e:\n"
         "                print('EG4: v2 scoring failed, falling back to 0.5/0.5:', _e, flush=True)\n"
         "            BUNDLE = OURS_BUNDLE\n"),
    (NC, "        _b = _pd.read_parquet(ROOT / 'neural_ours.parquet').set_index(['molecule_id', 'smiles']).reindex(_a.index)\n",
         "        _b = _pd.read_parquet(ROOT / 'neural_ours.parquet').set_index(['molecule_id', 'smiles']).reindex(_a.index)\n"
         "        if _c is not None:\n"
         "            _c = _pd.read_parquet(ROOT / 'neural_v2.parquet').set_index(['molecule_id', 'smiles']).reindex(_a.index)\n"),
    (NC, W_OLD[0], "_a['neural_score'] = (0.4 * _z(_a['neural_score'].fillna(0.0)) + 0.4 * _z(_b['neural_score'].fillna(0.0)) + 0.2 * _z(_c['neural_score'].fillna(0.0))) if _c is not None else (0.5 * _z(_a['neural_score'].fillna(0.0)) + 0.5 * _z(_b['neural_score'].fillna(0.0)))"),
    (NC, "        print('ENSEMBLE neural = 0.5*z(public) + 0.5*z(ours)', flush=True)",
         "        print('ENSEMBLE neural =', '0.4*z(public) + 0.4*z(v80) + 0.2*z(v2)' if _c is not None else '0.5*z(public) + 0.5*z(ours)', flush=True)"),
]

VARS = {
    "EG1_w46": ("neural ensemble public/v80 0.5/0.5 -> 0.4/0.6", [], weights(0.4, 0.6), []),
    "EG2_w2575": ("neural ensemble public/v80 0.5/0.5 -> 0.25/0.75", [], weights(0.25, 0.75), []),
    "EG3_v80only": ("neural = v80 only (ensemble 0.0/1.0)", [], weights(0.0, 1.0), []),
    "EG4_triple": ("third neural member bgunshui scorer-v2: public 0.4 / v80 0.4 / v2 0.2", [], TRIPLE, ["bgunshui/casmi26-scorer-v2-model"]),
    "EG5_wtop35": ("CUSTOM w_top 0.25 -> 0.35 (rank-1 neural weight)", [],
                   [(CFG, "CUSTOM = dict(w_top=0.25, w_mid=0.75, rescue=0)", "CUSTOM = dict(w_top=0.35, w_mid=0.75, rescue=0)")], []),
}
for name, (what, _unused, subs, add_src) in VARS.items():
    nb = json.load(open(V589))
    for sub in subs:
        ci, old, new = (NC,) + sub if len(sub) == 2 else sub
        s = "".join(nb["cells"][ci]["source"])
        assert s.count(old) == 1, (name, ci, old[:70], s.count(old))
        nb["cells"][ci]["source"] = s.replace(old, new).splitlines(keepends=True)
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] == "code":
            compile("".join(c["source"]), f"{name}_cell{i}", "exec")
    nb["cells"].insert(0, dict(cell_type="markdown", metadata={}, source=[
        f"# {name} · hosen42 probe on our verified 0.487 notebook\n\n",
        f"Base: hosen42/casmi26-v589-alex0484-extlib-87ae7d v5 (LB 0.487). Only change: {what}.\n"]))
    json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1, ensure_ascii=False)
    json.dump(dict(datasetDataSources=meta["datasetDataSources"] + add_src, kernelDataSources=meta["kernelDataSources"],
                   competitionDataSources=meta["competitionDataSources"], machineShape="NvidiaTeslaT4"),
              open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
    print("wrote", name, len(subs), "edits")
