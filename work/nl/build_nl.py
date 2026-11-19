"""NL1: the public 0.495 notebook (taeyangg4) with ONE change in its D-L1 network cell: library edges at modified-cosine
tau 0.5 (was 0.6) and K = 20 fixed known-structure nodes per query (was 5); budget 2700 s (was 1800). Rank 1 stays locked
to the plain N-1c leader. rp3 bench (hosen42/casmi26-nb1-net-rp3): deployed +0.0025, this +0.0049 MRR over the pipeline.
Markdown cells dropped and JSON written compact to stay under Kaggle's 1 MB push limit. usage: python build_nl.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
name = "NL1_net_tau05_k20"
nb = json.load(open(os.path.join(PROJ, "work/tp/t0.ipynb")))
ci = [i for i, c in enumerate(nb["cells"]) if "".join(c["source"]).startswith("_NNET_NOTEBOOK = True")]; assert len(ci) == 1
s = "".join(nb["cells"][ci[0]]["source"])
for a, b in [("_NNET_LIB_K = 5 ", "_NNET_LIB_K = 20 "), ("_NNET_CAP_S = 1800.0", "_NNET_CAP_S = 2700.0"),
             ("    raw = library_raw_edges(spectra, library, deadline)\n", "    raw = library_raw_edges(spectra, library, deadline, tau=0.5)   # NL1 (hosen42): 0.6 -> 0.5\n"),
             ('_NNET_VERSION = "L1-1.1.0"', '_NNET_VERSION = "L1-1.1.0-nl1"')]:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
compile(s, "netcell", "exec")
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
