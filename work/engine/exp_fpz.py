"""Which FPNet set should score the PubChem-only channel? v2 (engine default) vs v6 vs v2+v6.
Base engine lists and lib_max come from out/c{1,2,3}.pkl; only the PubChem f.z changes. Reuses out/pc_windows.pkl.
usage: python exp_fpz.py
"""
import os, sys, glob, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
import exp_np
sys.path.insert(0, HERE)
import numpy as np, pandas as pd, pyarrow.parquet as pq
import pc_channel as PCC
from pc_eval import canon, rr, NBITS

X = os.path.join(exp_np.PROJ, "external", "datasets")
SLOTS = list(range(4, 25, 2))


def logits_for(models, te):
    import pv, pv_fp, casmi_engine as E
    out = {}
    for mid, sub in te.groupby("molecule_id", sort=True):
        specs = []
        for r in sub.itertuples():
            a = np.asarray(r.ms2_mzs, np.float32); b = np.asarray(r.ms2_normalized_intensities, np.float32)
            k = a <= float(r.precursor_mz) + 2.0; a, b = a[k], b[k]
            specs.append((a, b / b.max() if len(b) and b.max() > 0 else b))
        modes = np.where(sub.ionization_mode.astype(str).values == "positive", 1.0, -1.0)
        ces = np.array([E.parse_ce(v) for v in sub.collision_energy_ev.values], np.float32)
        z = pv_fp.molecule_logits(models, specs, sub.precursor_mz.values.astype(np.float32), list(sub.adduct.astype(str)),
                                  list(sub.instrument_type.astype(str)), ces, modes)
        out[mid] = None if z is None else z.astype(np.float32)
    return out


if __name__ == "__main__":
    import pv_fp
    from multiprocessing import Pool as MPool
    cols = ["inchikey14", "ms2_mzs", "ms2_normalized_intensities", "precursor_mz", "adduct", "ionization_mode",
            "instrument_type", "collision_energy_ev"]
    te = pq.read_table(os.path.join(exp_np.PROJ, "data", "train.parquet"), columns=cols,
                       filters=[("ingest_lib", "=", "enveda-np-examples")]).to_pandas()
    te = te[te.adduct.isin(exp_np.TEST_ADDUCTS)].copy(); te["molecule_id"] = te.inchikey14
    sets = {"v2": sorted(glob.glob(X + "/prvsiyan__casmi26-fp-models-v2/fp_*.pt")),
            "v6": sorted(glob.glob(X + "/prvsiyan__casmi26-fp-models-v6/fp_*.pt"))}
    Z = {}
    for name, paths in sets.items():
        s, m, nb = pv_fp.load_fp_models(paths, "cpu")
        print(name, "models", len(s), "single +", len(m), "merged, nbits", nb, flush=True)
        Z[name] = logits_for((s, m, "cpu"), te)
    Z["v2+v6"] = {k: (Z["v2"][k] + Z["v6"][k]) / 2 if Z["v2"][k] is not None and Z["v6"][k] is not None else None for k in Z["v2"]}
    win = pickle.load(open(os.path.join(HERE, "out", "pc_windows.pkl"), "rb"))
    rows = []
    for mode in ("c1", "c2", "c3"):
        run = pickle.load(open(os.path.join(HERE, "out", f"{mode}.pkl"), "rb"))
        res, mids = run["res"], sorted(run["res"])
        tk = {m: canon(s) for m, s in run["truth"].items()}
        base = {m: run["base"][m].split(";") for m in mids}
        pcs = {name: {m: (PCC.score_window(win[m][0], win[m][1], z[m], run["pool_keys"], NBITS) if m in win and z.get(m) is not None
                          else ([], [], [])) for m in mids} for name, z in Z.items()}
        flat = sorted({s for m in mids for s in base[m]} | {s for P in pcs.values() for m in mids for s in P[m][0]})
        with MPool(10) as mp:
            ck = dict(zip(flat, mp.map(canon, flat, chunksize=64)))
        b = np.mean([rr([ck[s] for s in base[m]], tk[m]) for m in mids])
        for name, P in pcs.items():
            probe = np.mean([rr([ck[s] for s in P[m][0]], tk[m]) for m in mids])
            merged = []
            for m in mids:
                f, _ = PCC.gated(base[m], [ck[s] for s in base[m]], res[m]["lib_max"], P[m][0], P[m][1],
                                 [ck[s] for s in P[m][0]], np.nan, 0.9, 1e18, SLOTS, SLOTS)
                merged.append(rr([ck[s] for s in f], tk[m]))
            rows.append(dict(model=name, mode=mode, probe=probe, d_merged=float(np.mean(merged)) - b))
    df = pd.DataFrame(rows)
    print(df.pivot_table(index="model", columns="mode", values=["probe", "d_merged"]).round(4).to_string())
    d = df.pivot_table(index="model", columns="mode", values="d_merged")
    for w in (0.05, 0.10, 0.17):
        d[f"dLB w_pc={w}"] = 0.16 * d.c1 + 0.22 * d.c3 + w * d.c2
    print(d.round(4).to_string())
