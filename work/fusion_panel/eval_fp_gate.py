"""FP1 panel: KEEP1 vs gated leader release. Order = KEEP1 fusion of ranks 2-25 (lam L/L), then the free (no-KEEP1) fusion's
rank 1 is accepted only if it passes a gate: both ICE and GL score the challenger above the leader by >= margin d (raw score
difference), same formula. Reference = KEEP1 at the same lam. Paired bootstrap per group.
usage: .venv/bin/python work/fusion_panel/eval_fp_gate.py experiment/runs/FP1/fp1_panel.json"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "eval_fp.py")).read().split("grp = np.array")[0]
ns = {"__file__": os.path.join(HERE, "eval_fp.py")}; sys.argv = sys.argv[:2]
exec(compile(src, "eval_fp_helpers", "exec"), ns)
mols, order_of, rr, boot = ns["mols"], ns["order_of"], ns["rr"], ns["boot"]
grp = np.array([p["group"] for p in mols])

def gated(p, L, d, need_both=True):
    k1 = order_of(p, L, L, True)
    free = order_of(p, L, L, False)
    if free[0] == k1[0]:
        return k1
    sm = dict(zip(p["keys"], p["smiles"])); fm = dict(zip(p["keys"], p["formulas"]))
    c, l = free[0], k1[0]
    if fm[c] != fm[l]:
        return k1
    votes = []
    for sd in (p["ice"], p["gl"]):
        a, b = sd.get(sm[c]), sd.get(sm[l])
        votes.append(None if a is None or b is None else (a - b >= d))
    ok = all(v is True for v in votes) if need_both else any(v is True for v in votes) and not any(v is False for v in votes)
    if not ok:
        return k1
    return [c] + [k for k in k1 if k != c]

for L in (0.5, 1.0, 2.0):
    ref = np.array([rr(order_of(p, L, L, True), p["truth"]) for p in mols])
    print(f"== lam {L}: KEEP1 ref np {ref[grp=='np'].mean():.4f} hold {ref[grp=='hold'].mean():.4f}")
    for d, both in [(0.0, True), (0.05, True), (0.1, True), (0.2, True), (0.0, False), (None, None)]:
        if d is None:
            v = np.array([rr(order_of(p, L, L, False), p["truth"]) for p in mols]); name = "free (no KEEP1)"
        else:
            v = np.array([rr(gated(p, L, d, both), p["truth"]) for p in mols]); name = f"gate d={d} {'both' if both else 'one, none against'}"
        out = []
        for g in ("np", "hold"):
            m = grp == g; mu, lo, hi = boot(v[m] - ref[m]); out.append(f"{g} d {mu:+.4f} [{lo:+.4f},{hi:+.4f}]")
        nch = sum(a != b for a, b in zip(v, ref))
        print(f"  {name:28s} | " + " | ".join(out) + f" | changed rr {nch}")
