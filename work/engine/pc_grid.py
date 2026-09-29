"""Finer grid over gentle-only slot patterns, reusing out/pc_windows.pkl. usage: python pc_grid.py"""
import os, sys, pickle, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
import exp_np  # noqa: F401  (env for workers)
sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import pc_channel as PCC
from pc_eval import canon, rr, NBITS

SLOTS = {"4,8,12,16,20": [4, 8, 12, 16, 20], "3,6,9,12,15,18,21,24": [3, 6, 9, 12, 15, 18, 21, 24],
         "5,10,15,20,25": [5, 10, 15, 20, 25], "4,7,10,13,16,19,22,25": [4, 7, 10, 13, 16, 19, 22, 25],
         "6,8,10,...,24": list(range(6, 25, 2)), "3,8,13,18,23": [3, 8, 13, 18, 23], "2,6,10,14,18,22": [2, 6, 10, 14, 18, 22],
         "4,6,8,...,24": list(range(4, 25, 2))}


def main(workers=10):
    from multiprocessing import Pool as MPool
    win = pickle.load(open(os.path.join(HERE, "out", "pc_windows.pkl"), "rb"))
    rows = []
    for mode in ("c1", "c2", "c3"):
        run = pickle.load(open(os.path.join(HERE, "out", f"{mode}.pkl"), "rb"))
        res, mids = run["res"], sorted(run["res"])
        tk = {m: canon(s) for m, s in run["truth"].items()}
        base = {m: run["base"][m].split(";") for m in mids}
        pc = {m: (PCC.score_window(win[m][0], win[m][1], res[m]["zlog"], run["pool_keys"], NBITS)
                  if m in win and res[m]["zlog"] is not None else ([], [], [])) for m in mids}
        flat = sorted({s for m in mids for s in base[m]} | {s for m in mids for s in pc[m][0]})
        with MPool(workers) as mp:
            ck = dict(zip(flat, mp.map(canon, flat, chunksize=64)))
        b = np.mean([rr([ck[s] for s in base[m]], tk[m]) for m in mids])
        for tau, (name, sl) in itertools.product([0.8, 0.9, 1.01], SLOTS.items()):
            v = []
            for m in mids:
                pcs, pfz, _ = pc[m]
                f, _ = PCC.gated(base[m], [ck[s] for s in base[m]], res[m]["lib_max"], pcs, pfz, [ck[s] for s in pcs],
                                 res[m]["best_pool_fz"], tau, 1e18, sl, sl)
                v.append(rr([ck[s] for s in f], tk[m]))
            rows.append(dict(mode=mode, tau=tau, slots=name, d=float(np.mean(v)) - b))
    df = pd.DataFrame(rows).pivot_table(index=["tau", "slots"], columns="mode", values="d")
    for w in (0.05, 0.10, 0.17):
        df[f"dLB w_pc={w}"] = 0.16 * df.c1 + 0.22 * df.c3 + w * df.c2
    pd.set_option("display.width", 200)
    print(df.sort_values("dLB w_pc=0.1", ascending=False).round(4).to_string())


if __name__ == "__main__":
    main()
