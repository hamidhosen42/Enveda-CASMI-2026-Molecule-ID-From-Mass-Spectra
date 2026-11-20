"""LG-n: public 0.495 notebook (taeyangg4) + hosen42 library-neighbour generation cell (work/lg/lg_cell.py) appended
after the P5 tail. usage: python build_lg.py NAME K POS MARGIN MAXINS"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
name, K, POS, MARGIN, MAXINS = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
g = open(os.path.join(PROJ, "work/c3/gen_feas.py")).read()
gen = ("import itertools\nfrom rdkit import Chem, RDLogger\nfrom rdkit.Chem import AllChem, Descriptors\nRDLogger.DisableLog('rdApp.*')\n"
       + g[g.index("PPM = 10.0"):g.index("def main():")])
assert "'''" not in gen
cell = open(os.path.join(HERE, "lg_cell.py")).read()
cell = (cell.replace("__GENCODE__", gen).replace("__K__", str(K)).replace("__POS__", str(POS))
        .replace("__MARGIN__", repr(MARGIN)).replace("__MAXINS__", str(MAXINS)))
compile(cell, "lgcell", "exec")
nb = json.load(open(os.path.join(PROJ, "work/tp/t0.ipynb")))
nb["cells"] = [c for c in nb["cells"] if c["cell_type"] == "code"]
for c in nb["cells"]:
    c["outputs"] = []; c["execution_count"] = None
nb["cells"].append(dict(cell_type="code", metadata={}, outputs=[], execution_count=None, source=cell.splitlines(True)))
out = os.path.join(PROJ, "experiment", name + ".ipynb")
json.dump(nb, open(out, "w"), separators=(",", ":"))
m = json.load(open(os.path.join(PROJ, "work/tp/t0.meta.json")))
json.dump({k: m[k] for k in ("datasetDataSources", "kernelDataSources", "competitionDataSources", "machineShape")},
          open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
print("built", out, os.path.getsize(out))
