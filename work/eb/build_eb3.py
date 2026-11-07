"""EB3: EB2 (team 0.480 + mass prior c-0.4, LB 0.481) with the zz3t3rn41 v30 "tri-force" neural ensemble
0.50*z(sanpier v1) + 0.25*z(bgunshui v2) + 0.25*z(bgunshui v4) on the final lists (zz3 v30 alone: LB 0.481).

usage: python build_eb3.py -> experiment/EB3_eb2_triforce.ipynb, experiment/sources_eb3.json
"""
import copy, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
nb = json.load(open(os.path.join(PROJ, "experiment", "EB2_0480_massprior_c04.ipynb")))
c14 = nb["cells"][14]
s = "".join(c14["source"])
ANCHOR = "BUNDLE = OURS_BUNDLE\nif not NEURAL_OK:\n"
assert s.count(ANCHOR) == 1
TRI = r'''# ── EB3 (hosen42): tri-force neural ensemble, 0.50 public + 0.25 v2 (ours) + 0.25 v4 (zz3t3rn41 v30 recipe) ──
def _stage_v4(base_bundle):
    import shutil as _s, hashlib as _hl
    from pathlib import Path as _P
    hits = sorted((p for p in _P('/kaggle/input').rglob('final_model.pt') if 'scorer-v4-model' in str(p)), key=lambda p: len(str(p)))
    if not hits:
        raise RuntimeError('EB3: bgunshui scorer-v4-model not attached')
    src = hits[0].parent
    sha = _hl.sha256((src / 'final_model.pt').read_bytes()).hexdigest()
    assert sha.startswith('10565a0d8c2c1cc9'), 'EB3: v4 model differs'
    dst = _P('/kaggle/working/bundle_v4'); dst.mkdir(parents=True, exist_ok=True)
    _s.copy2(_P(base_bundle) / 'model.py', dst / 'model.py')
    _s.copy2(_P(base_bundle) / 'features.py', dst / 'features.py')
    _s.copy2(src / 'config_used.json', dst / 'config.json')        # width 256 / heads 8: the v4 architecture
    _s.copy2(src / 'config_used.json', dst / 'config_used.json')
    _s.copy2(src / 'final_model.pt', dst / 'final_model.pt')
    print('V4 BUNDLE READY sha256', sha[:16], 'from', src, flush=True)
    return str(dst)


V4_BUNDLE = _stage_v4(PUB_BUNDLE)
BUNDLE = V4_BUNDLE
if (ROOT / 'neural_ours.parquet').is_file() and score_final_lists():
    shutil.copyfile(ROOT / 'neural_candidate_features.parquet', ROOT / 'neural_v4.parquet')
    import pandas as _pd
    _a = _pd.read_parquet(ROOT / 'neural_public.parquet').set_index(['molecule_id', 'smiles'])
    _b = _pd.read_parquet(ROOT / 'neural_ours.parquet').set_index(['molecule_id', 'smiles']).reindex(_a.index)
    _c = _pd.read_parquet(ROOT / 'neural_v4.parquet').set_index(['molecule_id', 'smiles']).reindex(_a.index)
    def _z(_s):
        _g = _s.groupby(level=0)
        return (_s - _g.transform('mean')) / _g.transform(lambda x: x.std(ddof=0)).clip(lower=1e-6)
    _a['neural_score'] = (0.50 * _z(_a['neural_score'].fillna(0.0)) + 0.25 * _z(_b['neural_score'].fillna(0.0))
                          + 0.25 * _z(_c['neural_score'].fillna(0.0)))
    for _col in ('neural_cos', 'neural_fp', 'neural_std'):
        _a[_col] = 0.50 * _a[_col] + 0.25 * _b[_col].fillna(0.0) + 0.25 * _c[_col].fillna(0.0)
    _a['neural_ok'] = (_a['neural_ok'].astype(bool) & _b['neural_ok'].fillna(False).astype(bool)
                       & _c['neural_ok'].fillna(False).astype(bool))
    _a.reset_index().to_parquet(ROOT / 'neural_candidate_features.parquet', index=False)
    print('TRI-FORCE neural = 0.50*z(public) + 0.25*z(v2 ours) + 0.25*z(v4)', flush=True)
else:
    raise RuntimeError('EB3: tri-force ensemble could not be built')
'''
c14["source"] = s.replace(ANCHOR, TRI + ANCHOR).splitlines(keepends=True)
md = nb["cells"][0]
md["source"] = ("# EB3 · EB2 + tri-force neural ensemble\n\n**hosen42 experiment.** EB2 (0.480 + timsTOF mass prior c −0.4, LB 0.481) "
                "with the final-list neural ensemble 0.50 sanpier v1 + 0.25 bgunshui v2 + 0.25 bgunshui v4 (zz3t3rn41 v30 recipe).\n\n---\n\n"
                + "".join(md["source"]))
json.dump(nb, open(os.path.join(PROJ, "experiment", "EB3_eb2_triforce.ipynb"), "w"), indent=1, ensure_ascii=False)
src = json.load(open(os.path.join(PROJ, "experiment", "sources_eb.json")))
src["datasetDataSources"] = src["datasetDataSources"] + ["bgunshui/casmi26-scorer-v4-model"]
json.dump(src, open(os.path.join(PROJ, "experiment", "sources_eb3.json"), "w"), indent=1)
print("wrote experiment/EB3_eb2_triforce.ipynb", "| sources", len(src["datasetDataSources"]))
