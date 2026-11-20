"""AP1: the public 0.495 notebook (taeyangg4) with ONE change in its APEX extlib cell: direct rank-1 cosine TAU 0.80 -> 0.85.
Motivation (NPV-C2, 2026-11-20): when the truth has no reference in the extlib, APEX promoted a wrong library neighbour
to rank 1 for 18 of 19 promotions. Markdown dropped, compact JSON (Kaggle 1 MB push limit). usage: python build_ap.py [NAME TAU LIB_TAU]  (default AP1 0.85 0.90)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
name, TAU, LIBT = (sys.argv[1], sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else ("AP1_apex_tau085", "0.85", "0.90")
nb = json.load(open(os.path.join(PROJ, "work/tp/t0.ipynb")))
ci = [i for i, c in enumerate(nb["cells"]) if "[apex-extlib] SUCCESS" in "".join(c["source"])]; assert len(ci) == 1
s = "".join(nb["cells"][ci[0]]["source"])
for a, v, base in [("    TAU = 0.80          #", TAU, "0.80"), ("    LIB_TAU = 0.90      #", LIBT, "0.90")]:
    assert s.count(a) == 1, a
    if v != base:
        s = s.replace(a, a.replace(base, v) + f" {name} (hosen42): {base} -> {v} |")
compile(s, "apexcell", "exec")
nb["cells"][ci[0]]["source"] = s.splitlines(True)
nb["cells"] = [c for c in nb["cells"] if c["cell_type"] == "code"]
for c in nb["cells"]:
    c["outputs"] = []; c["execution_count"] = None
out = os.path.join(PROJ, "experiment", name + ".ipynb")
json.dump(nb, open(out, "w"), separators=(",", ":"))
m = json.load(open(os.path.join(PROJ, "work/tp/t0.meta.json")))
json.dump({k: m[k] for k in ("datasetDataSources", "kernelDataSources", "competitionDataSources", "machineShape")},
          open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
print("built", out, os.path.getsize(out))
