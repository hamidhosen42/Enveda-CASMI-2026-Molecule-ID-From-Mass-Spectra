"""Score the PubChem-only channel on the np-examples simulations and grid-search the gated merge.

usage: python pc_eval.py out/c1.pkl out/c2.pkl out/c3.pkl
Window fingerprints are computed once (they do not depend on the mode) and cached in out/pc_windows.pkl.
"""
import os, sys, time, pickle, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
import exp_np  # sets CASMI_LOCAL / CASMI_ROOTS for this process and its workers
sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import pc_channel as PCC

PROJ = exp_np.PROJ
NBITS = 6930


def canon(smi):
    import casmi_engine as E
    return E.canon_key(smi)


def rr(lst_keys, truth_key):
    for i, k in enumerate(lst_keys[:25], 1):
        if k == truth_key:
            return 1.0 / i
    return 0.0


def main(paths, workers=10):
    from multiprocessing import Pool as MPool
    T0 = time.time()
    runs = {p: pickle.load(open(p, "rb")) for p in paths}
    any_run = next(iter(runs.values()))
    mids = sorted(any_run["res"])
    n = PCC.open_store([os.path.join(PROJ, "external", "datasets", "prvsiyan__pubchem-npformula-massindex")])
    print(f"PubChem store: {n:,} structures")
    cache_p = os.path.join(HERE, "out", "pc_windows.pkl")
    win = pickle.load(open(cache_p, "rb")) if os.path.exists(cache_p) else {}
    todo = [m for m in mids if m not in win and any_run["res"][m]["zlog"] is not None]
    with MPool(workers) as mp:
        for i, m in enumerate(todo):
            smis = PCC.window_smiles(any_run["res"][m]["target"])
            feats = mp.map(PCC.fp_key, smis, chunksize=64)
            win[m] = (smis, feats)
            if (i + 1) % 25 == 0:
                print(f"  windows {i+1}/{len(todo)}  {time.time()-T0:.0f}s", flush=True)
                pickle.dump(win, open(cache_p, "wb"))
    pickle.dump(win, open(cache_p, "wb"))
    sizes = [len(win[m][0]) for m in win]
    print(f"window sizes: median {np.median(sizes):.0f}, p90 {np.percentile(sizes, 90):.0f}, max {max(sizes)}")

    truth_key = {m: canon(s) for m, s in any_run["truth"].items()}
    # which truths exist in the PubChem window at all (plain ik14 vs canonical may differ; check both)
    in_pc = {}
    for m in win:
        keys = {f[1] for f in win[m][1] if f is not None}
        in_pc[m] = truth_key.get(m) in keys or m in keys
    print(f"truth present in PubChem window: {np.mean([in_pc[m] for m in win]):.3f} of {len(win)} molecules")

    out_rows = []
    for p, run in runs.items():
        mode = run["mode"]; res = run["res"]; pool_keys = run["pool_keys"]
        base = {m: run["base"][m].split(";") for m in mids}
        with MPool(workers) as mp:
            flat = sorted({s for m in mids for s in base[m]})
            bk = dict(zip(flat, mp.map(canon, flat, chunksize=64)))
        pc = {}
        for m in mids:
            r = res[m]
            if m not in win or r["zlog"] is None:
                pc[m] = ([], [], []); continue
            s, fz, _ = PCC.score_window(win[m][0], win[m][1], r["zlog"], pool_keys, NBITS)
            pc[m] = (s, fz, None)
        flat = sorted({s for m in mids for s in pc[m][0]})
        with MPool(workers) as mp:
            pk = dict(zip(flat, mp.map(canon, flat, chunksize=64)))
        base_rr = np.mean([rr([bk[s] for s in base[m]], truth_key[m]) for m in mids])
        probe_rr = np.mean([rr([pk[s] for s in pc[m][0]], truth_key[m]) for m in mids])
        rel = np.array([pc[m][1][0] - res[m]["best_pool_fz"] for m in mids if pc[m][1] and np.isfinite(res[m]["best_pool_fz"])])
        print(f"\n[{mode}] base MRR {base_rr:.4f} | PubChem-only probe MRR {probe_rr:.4f} | "
              f"rel(fz_pc1 - best_pool) quantiles {np.percentile(rel, [10, 25, 50, 75, 90]).round(1).tolist()}")
        out_rows.append(dict(mode=mode, cfg="base", mrr=base_rr))
        out_rows.append(dict(mode=mode, cfg="probe", mrr=probe_rr))
        slot_sets = {"agg2-10/gentle4-20": ([2, 4, 6, 8, 10], [4, 8, 12, 16, 20]),
                     "agg3-11/gentle6-24": ([3, 5, 7, 9, 11], [6, 10, 14, 18, 22]),
                     "tail-only": ([11, 13, 15, 17, 19], [16, 18, 20, 22, 24]),
                     "agg2-6/gentle10-25": ([2, 4, 6], [10, 15, 20, 25])}
        for tau, relq, (sname, (sa, sg)) in itertools.product([0.6, 0.7, 0.8, 0.9, 1.01], [None, 50, 75, 90],
                                                              slot_sets.items()):
            rth = 1e18 if relq is None else float(np.percentile(rel, relq))
            vals, stats = [], {}
            for m in mids:
                bkeys = [bk[s] for s in base[m]]
                pcs, pfz, _ = pc[m]
                final, st = PCC.gated(base[m], bkeys, res[m]["lib_max"], pcs, pfz, [pk[s] for s in pcs],
                                      res[m]["best_pool_fz"], tau, rth, sa, sg)
                stats[st] = stats.get(st, 0) + 1
                fk = [bk.get(s) or pk.get(s) for s in final]
                vals.append(rr(fk, truth_key[m]))
            out_rows.append(dict(mode=mode, cfg=f"tau={tau} relq={relq} {sname}", mrr=float(np.mean(vals)), **stats))
    df = pd.DataFrame(out_rows)
    df.to_csv(os.path.join(HERE, "out", "pc_eval.csv"), index=False)
    piv = df.pivot_table(index="cfg", columns="mode", values="mrr")
    base_row = piv.loc["base"]
    d = (piv - base_row)
    # expected public-LB change: class-1 weight 0.16, pool-reachable class-2 weight 0.22 (prvsiyan calibration),
    # PubChem-only weight left as a free parameter w_pc; report at w_pc = 0.10.
    if {"c1", "c2", "c3"} <= set(piv.columns):
        d["dLB(w_pc=0.10)"] = 0.16 * d["c1"] + 0.22 * d["c3"] + 0.10 * d["c2"]
        d = d.sort_values("dLB(w_pc=0.10)", ascending=False)
    pd.set_option("display.width", 200)
    print("\nMRR change vs base (per mode) — top configs:\n", d.head(15).round(4).to_string())
    print(f"\ndone {time.time()-T0:.0f}s")


if __name__ == "__main__":
    main(sys.argv[1:])
