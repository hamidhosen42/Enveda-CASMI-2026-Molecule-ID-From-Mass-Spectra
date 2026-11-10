"""EE: single-change probes on the public 0.487 notebook (zz3t3rn41/casmi26-peaks-to-structures-v2 v43, Apache-2.0,
identical to heon29's 0.487 repro). Goal: >= 0.488 (top 50). One change per notebook:
  EE1 v7 triple       heon29/casmi26-zz3-v42-v7-triple-20261110 verbatim (adds bgunshui scorer-v7, 0.4/0.3/0.3)
  EE2 extlib tau 0.80 ExtLib rank-1 promotion cosine 0.825 -> 0.80 (more library promotions; protection gate unchanged)
  EE3 neural 65/35    neural ensemble 0.5 z(public sanpier v1) + 0.5 z(v2) -> 0.65 / 0.35 (our ED7/ED8 finding:
                      the LB prefers the weakly trained public model)
  EE4 lead-off 4 ppm  timsTOF mass rank-1 rule MASS_LEAD_OFF 5.0 -> 4.0 ppm
usage: python build_ee.py <pub_dir with the pulled notebooks>
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
PUB = sys.argv[1]
BASE = os.path.join(PUB, "casmi26-zz3-v42-0-487-repro-20261109.ipynb")
V7 = os.path.join(PUB, "casmi26-zz3-v42-v7-triple-20261110.ipynb")
SRC = ["samartalwar/casmi-2026-spectral-library-massbankharmonized", "sanpier/casmi-spectrum-model-v1",
       "dmitriigluzdov/casmi26-fold-safe-fpnet", "dmitriigluzdov/casmi26-natural-product-knowledge-table",
       "dmitriigluzdov/casmi26-natural-product-panel-benchmark", "dmitriigluzdov/casmi26-pubchem-popularity-prior",
       "dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets", "bgunshui/casmi26-scorer-v2-model",
       "takumuhata/casmi26-extlib", "sanpier/catalogue-experiment-saner", "qwertykeypadapple/casmi26-lotus-candidates",
       "metric/rdkit-2026-3-3-wheel"]
NEUR = [("_a['neural_score'] = 0.5 * _z(_a['neural_score'].fillna(0.0)) + 0.5 * _z(_b['neural_score'].fillna(0.0))",
         "_a['neural_score'] = 0.65 * _z(_a['neural_score'].fillna(0.0)) + 0.35 * _z(_b['neural_score'].fillna(0.0))"),
        ("_a['neural_cos'] = 0.5 * _a['neural_cos'] + 0.5 * _b['neural_cos'].fillna(0.0)",
         "_a['neural_cos'] = 0.65 * _a['neural_cos'] + 0.35 * _b['neural_cos'].fillna(0.0)"),
        ("_a['neural_fp'] = 0.5 * _a['neural_fp'] + 0.5 * _b['neural_fp'].fillna(0.0)",
         "_a['neural_fp'] = 0.65 * _a['neural_fp'] + 0.35 * _b['neural_fp'].fillna(0.0)"),
        ("_a['neural_std'] = 0.5 * _a['neural_std'] + 0.5 * _b['neural_std'].fillna(0.0)",
         "_a['neural_std'] = 0.65 * _a['neural_std'] + 0.35 * _b['neural_std'].fillna(0.0)")]
VARS = {
    "EE1_v7triple": (V7, [], SRC[:8] + ["takumuhata/casmi26-extlib", "bgunshui/casmi26-scorer-v7-model"] + SRC[9:],
                     "heon29's v7 triple, verbatim"),
    "EE2_extlib080": (BASE, [("EXTLIB_TAU = 0.825", "EXTLIB_TAU = 0.80")], SRC, "ExtLib promotion cosine 0.825 -> 0.80"),
    "EE3_neur65": (BASE, NEUR, SRC, "neural ensemble public/v2 0.5/0.5 -> 0.65/0.35"),
    "EE4_leadoff4": (BASE, [("MASS_LEAD_OFF, MASS_LIB_TAU = 5.0, 0.9", "MASS_LEAD_OFF, MASS_LIB_TAU = 4.0, 0.9")], SRC,
                     "mass rank-1 rule MASS_LEAD_OFF 5.0 -> 4.0 ppm"),
}
for name, (base, subs, src, what) in VARS.items():
    nb = json.load(open(base))
    for old, new in subs:
        hits = [c for c in nb["cells"] if c["cell_type"] == "code" and old in "".join(c["source"])]
        assert len(hits) == 1 and "".join(hits[0]["source"]).count(old) == 1, (name, old)
        hits[0]["source"] = "".join(hits[0]["source"]).replace(old, new).splitlines(keepends=True)
    nb["cells"].insert(0, dict(cell_type="markdown", metadata={}, source=[
        f"# {name} · hosen42 probe on the public 0.487 notebook\n\n",
        f"Base: zz3t3rn41/casmi26-peaks-to-structures-v2 v43 (Apache-2.0). Only change: {what}.\n"]))
    json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1, ensure_ascii=False)
    json.dump(dict(datasetDataSources=src, competitionDataSources=["enveda-CASMI26-molecule-id-mass-spectra"],
                   machineShape="NvidiaTeslaT4"), open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
    print("wrote", name, len(subs), "patches")
