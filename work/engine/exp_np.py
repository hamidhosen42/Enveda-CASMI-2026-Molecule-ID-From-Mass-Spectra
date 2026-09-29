"""Run the 0.341 engine on enveda-np-examples as a mock hidden test.

mode c1: the true structures keep their spectra in the other libraries (Class 1).
mode c2: the true structures are removed from the library and the candidate pool (Class 2 -> only PubChem can find them).
mode c3: the true structures stay in the pool but lose all library spectra (Class 2 reachable through COCONUT/train).
Queries never match their own enveda-np-examples rows. Saves per-molecule engine output for the PubChem experiments.

usage: python exp_np.py <c1|c2|c3> <out.pkl> [limit]
"""
import os, sys, time, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
X = os.path.join(PROJ, "external", "datasets")
os.environ["CASMI_LOCAL"] = "1"
os.environ["CASMI_ROOTS"] = os.pathsep.join([os.path.join(PROJ, "data")] + [os.path.join(X, d) for d in (
    "prvsiyan__casmi26-fp-models-v2", "prvsiyan__casmi26-ranker-features", "megayak__casmi26-simulated-ranker-rows",
    "prvsiyan__chebi-lipidmaps-casmi26", "prvsiyan__coconut-casmi26-candidates",
    "thedevastator__open-source-natural-product-annotations")])
sys.path.insert(0, HERE)
import numpy as np, pandas as pd, pyarrow.parquet as pq

TEST_ADDUCTS = ["[M+H]+", "[M+NH4]+", "[M-H2O+H]+", "[M-2H2O+H]+", "[M+Na]+", "[M+K]+",
                "[M-H]-", "[M-H2O-H]-", "[M+CH2O2-H]-", "[M+Cl]-"]


def main(mode, out, limit=0, workers=10):
    import casmi_engine as E, pv_fp
    T0 = time.time()
    train = os.path.join(PROJ, "data", "train.parquet")
    meta = pq.read_table(train, columns=["ingest_lib", "inchikey14"]).to_pandas()
    is_np = (meta.ingest_lib == "enveda-np-examples").values
    hold = set(meta.inchikey14[is_np])
    L = E.load_library(train); E.log(f"library {len(L['prec']):,}")
    P = E.build_pool(L, workers)
    if mode == "c2":
        keep = ~np.isin(P["keys"], list(hold))
        for k in ("fp", "mass", "keys", "smiles"):
            P[k] = P[k][keep]
        P["k2i"] = pd.Series(np.arange(len(P["keys"])), index=P["keys"]); P["k2i"] = P["k2i"][~P["k2i"].index.duplicated()]
        E.log(f"c2: removed {int((~keep).sum())} held-out structures from the pool")
    E.POOL = P
    L["row_p"] = P["k2i"].reindex(L["ik"]).fillna(-1).values.astype(np.int64)
    L["row_p"][is_np] = -1
    if mode in ("c2", "c3"):          # c3: truth keeps its pool entry but loses every library spectrum
        L["row_p"][np.isin(L["ik"], list(hold))] = -1
    E.log(f"library rows usable: {(L['row_p'] >= 0).sum():,}")
    del L["ik"], L["smi"]
    I = E.build_index(L)
    single, merged, _ = pv_fp.load_fp_models(sorted(__import__("glob").glob(
        os.path.join(X, "prvsiyan__casmi26-fp-models-v2", "fp_*.pt"))), "cpu")
    cols = ["inchikey14", "normalized_smiles", "ms2_mzs", "ms2_normalized_intensities", "precursor_mz", "adduct",
            "ionization_mode", "instrument_type", "collision_energy_ev", "ingest_lib"]
    te = pq.read_table(train, columns=cols, filters=[("ingest_lib", "=", "enveda-np-examples")]).to_pandas()
    te = te[te.adduct.isin(TEST_ADDUCTS)].copy()
    te["molecule_id"] = te.inchikey14
    truth = te.drop_duplicates("molecule_id").set_index("molecule_id").normalized_smiles.to_dict()
    if limit:
        ks = sorted(te.molecule_id.unique())[:limit]; te = te[te.molecule_id.isin(ks)]
    E.log(f"queries: {len(te):,} spectra / {te.molecule_id.nunique()} molecules")
    mols, recs = E.compute_channels(L, I, (single, merged, "cpu"), te)
    del L, I
    E.compute_frag(recs, workers)
    ours, blocks = E.fit_rankers(E.find("sim_rank_rows_nofp.npz"))
    s_ours = E.score_molecules(recs, ours, blocks, use_fp=False); del ours
    pvr, _ = E.fit_pv_rankers(E.find("rank_train.npz"))
    s_pv = E.score_molecules(recs, pvr, ["base"], use_fp=True); del pvr
    blend = E.blend_scores(s_pv, s_ours, 0.88)
    sample = os.path.join(HERE, "_sample_np.csv")
    pd.DataFrame({"molecule_id": [m for m, _ in mols], "smiles": "CCO"}).to_csv(sample, index=False)
    subs = E.make_submissions(mols, recs, {"blend": blend}, sample, workers)
    res = {}
    for r in recs:
        mid = r["mid"]
        if not len(r["cand"]):
            res[mid] = dict(target=r.get("target"), zlog=None, lib_max=0.0, best_pool_fz=np.nan); continue
        z = r["zlog"]
        bp = float((E.pool_fps(r["cand"]).astype(np.float32) @ z).max()) if z is not None else np.nan
        res[mid] = dict(target=r["target"], zlog=z, lib_max=float(r["lib"].max()) if len(r["lib"]) else 0.0,
                        best_pool_fz=bp)
    base = subs["blend"].set_index("molecule_id").smiles.to_dict()
    pickle.dump(dict(mode=mode, base=base, res=res, truth=truth, pool_keys=set(P["keys"].tolist())), open(out, "wb"))
    E.log(f"saved {out}  total {time.time()-T0:.0f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0)
