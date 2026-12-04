"""K1/K2 = C1 (0.521) + leader-locked ICE+GL fusion (FUSE_KEEP1) from the public 0.522 notebook jiyuhao1213/casmi26-v214
(Apache 2.0 Kaggle notebook; credit jiyuhao1213). K1: fusion cell copied verbatim from v214 (GL policy H1N1).
K2: same cell with GL policy AS355 (C1's policy). AN2 cell (after fusion) kept as in C1."""
import copy, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
c1 = json.load(open(f"{ROOT}/experiment/C1_as355_an2.ipynb"))
v = json.load(open(f"{ROOT}/external/nb_0522/v214.ipynb"))
src = lambda c: "".join(c["source"])
fa = [i for i, c in enumerate(c1["cells"]) if "ICEGL_GL_POLICY = " in src(c) and c["cell_type"] == "code"]
fb = [i for i, c in enumerate(v["cells"]) if "ICEGL_GL_POLICY = " in src(c) and c["cell_type"] == "code"]
assert len(fa) == 1 and len(fb) == 1, (fa, fb)
cell = src(v["cells"][fb[0]])
assert "FUSE_KEEP1, FUSE_W_ICE, FUSE_W_GL = True, 0.5, 0.5" in cell and "ICEGL_GL_POLICY = 'H1N1'" in cell
for tag, pol in (("K1", "H1N1"), ("K2", "AS355")):
    nb = copy.deepcopy(c1)
    nb["cells"][fa[0]]["source"] = cell.replace("ICEGL_GL_POLICY = 'H1N1'", f"ICEGL_GL_POLICY = '{pol}'")
    nb["cells"][0]["source"] = (f"## {tag}: C1 (0.521) + leader-locked isomer fusion (FUSE_KEEP1), GL policy {pol}\n\n"
                                "Fusion cell from jiyuhao1213's public casmi26-v214 (0.522), credit. AN2 analog insert as in C1.\n\n"
                                + src(nb["cells"][0]))
    json.dump(nb, open(f"{ROOT}/experiment/{tag}_c1_keep1.ipynb", "w"), indent=1)
    print(tag, "fusion cell", fa[0])
