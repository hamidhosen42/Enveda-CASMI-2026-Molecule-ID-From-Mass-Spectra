"""Extend the FP1 grid beyond lam 1.0: symmetric ICE/GL lam (KEEP1) vs the 1.0/1.0 point (= X2/X531's ICE/GL setting).
usage: .venv/bin/python work/fusion_panel/eval_fp_scale.py experiment/runs/FP1/fp1_panel.json"""
import importlib.util, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("eval_fp_mod", os.path.join(HERE, "eval_fp.py"))
src = open(os.path.join(HERE, "eval_fp.py")).read().split("grp = np.array")[0]   # helpers only, no grid run
ns = {"__file__": os.path.join(HERE, "eval_fp.py")}
sys.argv = sys.argv[:2]
exec(compile(src, "eval_fp_helpers", "exec"), ns)
mols, order_of, rr, boot = ns["mols"], ns["order_of"], ns["rr"], ns["boot"]
grp = np.array([p["group"] for p in mols])
ref = np.array([rr(order_of(p, 1.0, 1.0, True), p["truth"]) for p in mols])
print(f"ref lam 1.0/1.0 KEEP1: np {ref[grp=='np'].mean():.4f} hold {ref[grp=='hold'].mean():.4f}")
for lam in (0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 5.0):
    v = np.array([rr(order_of(p, lam, lam, True), p["truth"]) for p in mols])
    out = []
    for g in ("np", "hold"):
        m = grp == g; mu, lo, hi = boot(v[m] - ref[m])
        out.append(f"{g} {v[m].mean():.4f} d {mu:+.4f} [{lo:+.4f},{hi:+.4f}]")
    print(f"lam {lam:4.2f} | " + " | ".join(out))
