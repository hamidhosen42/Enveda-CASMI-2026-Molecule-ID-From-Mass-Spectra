"""Build EL7 = EL4 (team best 0.492) + C3 network-delta analog generation cell after the APEX overlay.
usage: python build_el7.py   -> experiment/EL7_c3gen.ipynb, experiment/sources_EL7_c3gen.json"""
import json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
nb = json.load(open(os.path.join(PROJ, "experiment/EL4_lam35.ipynb")))
assert "APEX OVERLAY" in "".join(nb["cells"][26]["source"]) and "N-1c" in "".join(nb["cells"][25]["source"])
cell = open(os.path.join(HERE, "el7_cell_full.py")).read()
nb["cells"].insert(27, {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": cell.splitlines(True)})
nb["cells"][0]["source"] = ["# EL7_c3gen · hosen42 probe on EL4 (team best 0.492)\n",
    "EL4 + network-delta analog generation for Class-3 molecules (inserted at rank 2, rank 1 untouched), after the APEX overlay.\n"]
json.dump(nb, open(os.path.join(PROJ, "experiment/EL7_c3gen.ipynb"), "w"), indent=1)
shutil.copy(os.path.join(PROJ, "experiment/sources_EL4_lam35.json"), os.path.join(PROJ, "experiment/sources_EL7_c3gen.json"))
print("built EL7, cells", len(nb["cells"]))
