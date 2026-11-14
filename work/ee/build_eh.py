"""EH: the public 0.488 notebooks (analyticaobscura/casmi-2026, ozertuu/casmi26-from-peaks-to-structures) are v589 plus
one cell, N-1c: a test-set molecular-network rerank (molecules whose spectra match, cosine >= TAU with >= 6 matched
peaks, pull up candidates similar to their neighbours' top-5; weight LAM) placed just before the ExtLib overlay.
EH1 adds that cell verbatim to our verified 0.487 v589 (should reproduce 0.488); EH2-EH5 change one of its two knobs.
  EH1 n1c      LAM 0.25, TAU 0.6 (verbatim)
  EH2 lam40    LAM 0.25 -> 0.40
  EH3 lam15    LAM 0.25 -> 0.15
  EH4 tau50    TAU 0.6 -> 0.5 (more neighbour edges)
  EH5 tau70    TAU 0.6 -> 0.7 (fewer, stronger edges)
  EH6 lam60    LAM 0.25 -> 0.60, EH7 lam80 LAM 0.25 -> 0.80 (LB trend 0.15/0.25/0.40 = 0.487/0.488/0.490)
The N-1c cell is copied as text from the public notebook (not executed locally).
usage: python build_eh.py <v589.ipynb> <v589 meta.json> <analyticaobscura casmi-2026 .ipynb>
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
V589, META, PUB = sys.argv[1:4]
meta = json.load(open(META))
pub = json.load(open(PUB))
n1c = [c for c in pub["cells"] if c["cell_type"] == "code" and "def _n1c(" in "".join(c["source"])]
assert len(n1c) == 1
N1C = "".join(n1c[0]["source"])
SIG = "def _n1c(work='/kaggle/working', inp='/kaggle/input', LAM=0.25, TAU=0.6):"
assert N1C.count(SIG) == 1 and N1C.count("_n1c()") == 1

VARS = {"EH1_n1c": (0.25, 0.6), "EH2_lam40": (0.40, 0.6), "EH3_lam15": (0.15, 0.6),
        "EH4_tau50": (0.25, 0.5), "EH5_tau70": (0.25, 0.7),
        "EH6_lam60": (0.60, 0.6), "EH7_lam80": (0.80, 0.6), "EH8_lam100": (1.00, 0.6)}   # 11-14: LAM 0.15/0.25/0.40 scored 0.487/0.488/0.490
for name, (lam, tau) in VARS.items():
    nb = json.load(open(V589))
    assert "APEX OVERLAY" in "".join(nb["cells"][24]["source"])
    cell = N1C.replace(SIG, f"def _n1c(work='/kaggle/working', inp='/kaggle/input', LAM={lam}, TAU={tau}):")
    nb["cells"].insert(24, dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=cell.splitlines(keepends=True)))
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] == "code":
            compile("".join(c["source"]), f"{name}_cell{i}", "exec")
    nb["cells"].insert(0, dict(cell_type="markdown", metadata={}, source=[
        f"# {name} · hosen42 probe on our verified 0.487 notebook\n\n",
        f"Base: hosen42/casmi26-v589-alex0484-extlib-87ae7d v5 (LB 0.487) + N-1c test-set molecular-network rerank "
        f"(from the public 0.488 notebooks) with LAM={lam}, TAU={tau}.\n"]))
    json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1, ensure_ascii=False)
    json.dump(dict(datasetDataSources=meta["datasetDataSources"], kernelDataSources=meta["kernelDataSources"],
                   competitionDataSources=meta["competitionDataSources"], machineShape="NvidiaTeslaT4"),
              open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
    print("wrote", name, "LAM", lam, "TAU", tau)
