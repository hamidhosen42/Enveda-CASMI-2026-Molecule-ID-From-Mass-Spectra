"""Offline grid over v214's isomer-fusion knobs on the FP1 panel (fp1_panel.json from the FP1 Kaggle run).

Reference = v214 setting: rank base, lam_ice = lam_gl = 0.5, KEEP1 on. Every variant is compared to it with a paired
bootstrap over molecules (MRR@25 difference, 95% CI), separately for NP-panel and fold-0 hold molecules.
Nothing is fitted on the panel except the choice among the listed variants; report all of them.
usage: .venv/bin/python work/fusion_panel/eval_fp.py experiment/runs/FP1/fp1_panel.json
"""
import importlib.util
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
spec = importlib.util.spec_from_file_location("gl_fuse", os.path.join(ROOT, "external/datasets/v4g_icegl_docs/casmi26-glacier__gl_fuse.py"))
gl_fuse = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gl_fuse)

panel = json.load(open(sys.argv[1]))
mols = list(panel.values())


def order_of(p, li, lg, keep1, base="rank"):
    sm, ks, fm = p["smiles"], p["keys"], p["formulas"]
    sd = [p["ice"], p["gl"]]
    if base == "rank":
        sc = [1.0 / (i + 1) for i in range(len(sm))]
    else:                                                    # fpnet score itself (diagnostic only: pipeline has no such score)
        sc = list(p["fp"])
    if keep1 and len(sm) > 2:
        sc1 = [1.0 / (i + 2) for i in range(len(sm) - 1)] if base == "rank" else sc[1:]
        o = gl_fuse.rerank_multi(sm[1:], None, sc1, fm[1:], sd, [li, lg], top_n=len(sm) - 1, min_covered=2)
        return [ks[0]] + [ks[1:][i] for i in o]
    o = gl_fuse.rerank_multi(sm, None, sc, fm, sd, [li, lg], top_n=25, min_covered=2)
    return [ks[i] for i in o]


def rr(order, t):
    return next((1.0 / (i + 1) for i, k in enumerate(order) if k == t), 0.0)


def boot(d, n=4000, seed=0):
    r = np.random.default_rng(seed)
    b = r.choice(d, (n, len(d))).mean(1)
    return float(d.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


grp = np.array([p["group"] for p in mols])
covered = np.array([bool(p["ice"]) or bool(p["gl"]) for p in mols])
truth_in = np.array([p["truth"] in p["keys"] for p in mols])
print(f"molecules {len(mols)} (np {sum(grp == 'np')}, hold {sum(grp == 'hold')}); with ICE/GL scores {covered.sum()}; "
      f"truth in top25 {truth_in.mean():.3f}; base top1 np {np.mean([p['keys'][0] == p['truth'] for p in mols if p['group'] == 'np']):.3f} "
      f"hold {np.mean([p['keys'][0] == p['truth'] for p in mols if p['group'] == 'hold']):.3f}")

ref = np.array([rr(order_of(p, 0.5, 0.5, True), p["truth"]) for p in mols])
rows = []
lams = [0.0, 0.25, 0.5, 0.75, 1.0]
for li, lg, keep1 in itertools.product(lams, lams, (True, False)):
    v = np.array([rr(order_of(p, li, lg, keep1), p["truth"]) for p in mols])
    row = dict(lam_ice=li, lam_gl=lg, keep1=keep1)
    for g in ("np", "hold", "all"):
        m = np.ones(len(mols), bool) if g == "all" else grp == g
        d = v[m] - ref[m]
        mu, lo, hi = boot(d)
        row[g] = dict(mrr=round(float(v[m].mean()), 4), delta=round(mu, 4), ci=[round(lo, 4), round(hi, 4)])
    rows.append(row)
rows.sort(key=lambda r: -r["all"]["delta"])
print(f"reference v214 (0.5/0.5 KEEP1): np {ref[grp == 'np'].mean():.4f}  hold {ref[grp == 'hold'].mean():.4f}  all {ref.mean():.4f}")
print(f"{'ice':>5} {'gl':>5} {'keep1':>6} | {'np mrr':>7} {'d':>7} {'ci':>17} | {'hold mrr':>8} {'d':>7} {'ci':>17}")
for r in rows:
    print(f"{r['lam_ice']:5.2f} {r['lam_gl']:5.2f} {str(r['keep1']):>6} | {r['np']['mrr']:7.4f} {r['np']['delta']:+7.4f} "
          f"{str(r['np']['ci']):>17} | {r['hold']['mrr']:8.4f} {r['hold']['delta']:+7.4f} {str(r['hold']['ci']):>17}")
out = os.path.join(os.path.dirname(sys.argv[1]), "fp1_grid.json")
json.dump(dict(reference=dict(np=float(ref[grp == 'np'].mean()), hold=float(ref[grp == 'hold'].mean())), rows=rows), open(out, "w"), indent=1)
print("wrote", out)
