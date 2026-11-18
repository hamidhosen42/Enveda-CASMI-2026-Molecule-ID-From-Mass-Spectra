"""Assemble the EA2 deploy cell (embedded frag_rescore + model) and EL10 = EL4 + that cell after the APEX overlay."""
import json, os, base64, zlib, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
b = lambda s: base64.b64encode(zlib.compress(s.encode(), 9)).decode()
frag = open(os.path.join(PROJ, "work/ea/frag_rescore.py")).read(); model = open(os.path.join(HERE, "ea2_model.txt")).read()
feats = open(os.path.join(HERE, "ea2_feats.json")).read()
head = (f"FRAG_B64 = {b(frag)!r}\nMODEL_B64 = {b(model)!r}   # sha256 {hashlib.sha256(model.encode()).hexdigest()[:16]}\n"
        f"FEATS_JSON = {feats!r}\n")
cell = open(os.path.join(HERE, "el10_cell_template.py")).read()
compile(cell, "ea2_cell", "exec"); open(os.path.join(HERE, "el10_cell.py"), "w").write(cell)
nb = json.load(open(os.path.join(PROJ, "experiment/EL4_lam35.ipynb")))
ia = [i for i, c in enumerate(nb["cells"]) if "APEX OVERLAY" in "".join(c["source"])][0]
nb["cells"].insert(ia + 1, dict(cell_type="code", execution_count=None, metadata={}, outputs=[], source=cell.splitlines(True)))
nb["cells"][0]["source"] = ["# EL10_ea2 · hosen42 probe on EL4 (0.492)\n", "EL4 + EA2 learned isomer reranker on ranks 2-25 (rank 1 fixed, train-set structures frozen, library_max < 0.9), alpha 1.0.\n"]
json.dump(nb, open(os.path.join(PROJ, "experiment/EL10_ea2.ipynb"), "w"), indent=1)
src = json.load(open(os.path.join(PROJ, "experiment/sources_EL4_lam35.json")))
src["datasetDataSources"] += [d for d in ("ahmedberatozer/casmi26-v4b-models", "hosen42/casmi26-ea2-model") if d not in src["datasetDataSources"]]
json.dump(src, open(os.path.join(PROJ, "experiment/sources_EL10_ea2.json"), "w"), indent=1)
print("built EL10 | cell chars", len(cell), "| inserted at", ia + 1)
