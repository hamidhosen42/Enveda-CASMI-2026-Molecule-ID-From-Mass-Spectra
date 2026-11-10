"""EF: single-change probes on the team's own verified 0.487 notebook (hosen42/casmi26-v589-alex0484-extlib-87ae7d v5,
LB 0.487 on 2026-11-09). Our zz3 v43 copy (EE0) differs from it in four blocks and scored ~0.483 with every edit, so
each zz3 block is added to v589 on its own to find which ones help:
  EF1 dual-mode   zz3's dual-mode neutral-mass guard cell (rank 1 > 4 ppm off a pos/neg-confirmed mass -> best of ranks 2-5 < 2 ppm)
  EF2 lotus       zz3's LOTUS np_map augmentation (+ qwertykeypadapple/casmi26-lotus-candidates)
  EF3 promos      zz3's library-leader promotion + calibrated NP promotion block in the final layer
  EF4 extlib      zz3's ExtLib gates: TAU 0.80 -> 0.825, LIB_TAU 0.90 -> 0.825
usage: python build_ef.py <v589.ipynb> <v589 meta.json>
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
V589, META = sys.argv[1], sys.argv[2]
ZZ3 = json.load(open(os.path.join(PROJ, "experiment", "EE0_base.ipynb")))
meta = json.load(open(META))
z21 = "".join(ZZ3["cells"][21]["source"]); z25 = "".join(ZZ3["cells"][25]["source"])
assert "_dual_mode_mass_guard" in z25


def between(s, a, b):
    i = s.index(a); j = s.index(b, i); return s[i:j]


LOTUS = between(z21, "    # Augment np_map with LOTUS", "    return pop_map, spec_map, np_map")
PROMO = between(z21, "        # 1. MSI Level-1 Library Leader Promotion", "        if PIN_OLD_LEADER and p[0] != v[0]")
REORD = "            if rest != old_rest:\n                counts['ranks_reordered'] += 1\n"

VARS = {
    "EF1_dualmode": ("dual-mode neutral-mass guard (zz3 cell) appended after the ExtLib overlay", [], "append25", []),
    "EF2_lotus": ("LOTUS np_map augmentation (zz3)",
                  [(21, "    return pop_map, spec_map, np_map", LOTUS + "    return pop_map, spec_map, np_map")], None,
                  ["qwertykeypadapple/casmi26-lotus-candidates"]),
    "EF3_promos": ("library-leader + calibrated NP rank-1 promotions in the final layer (zz3, NP_PROMO_MARGIN 0.048)",
                   [(21, REORD + "            \n        if PIN_OLD_LEADER", REORD + "\n" + PROMO.replace(
                       "globals().get('NP_PROMO_MARGIN', 0.048)", "0.048") + "        if PIN_OLD_LEADER")], None, []),
    "EF4_extlib825": ("ExtLib gates TAU 0.80 -> 0.825 and LIB_TAU 0.90 -> 0.825 (zz3 values)",
                      [(24, "    TAU = 0.80 ", "    TAU = 0.825"), (24, "    LIB_TAU = 0.90 ", "    LIB_TAU = 0.825")], None, []),
}
for name, (what, subs, extra, add_src) in VARS.items():
    nb = json.load(open(V589))
    for ci, old, new in subs:
        s = "".join(nb["cells"][ci]["source"])
        assert s.count(old) == 1, (name, ci, old[:60], s.count(old))
        nb["cells"][ci]["source"] = s.replace(old, new).splitlines(keepends=True)
    if extra == "append25":
        nb["cells"].insert(25, dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=z25.splitlines(keepends=True)))
        assert "_apex_extlib_overlay()" in "".join(nb["cells"][24]["source"])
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
    print("wrote", name)
