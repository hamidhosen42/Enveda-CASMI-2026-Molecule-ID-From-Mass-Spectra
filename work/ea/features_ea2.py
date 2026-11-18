"""E-A features for every (query, candidate) row of work/ea/out/panel.parquet.

Groups (prefix):
  fr_*  MetFrag-lite (frag_rescore.py from the 0.480 notebook): explained-intensity share under several settings,
        per cleavage level, plus top-peak coverage
  nn_*  sanpier spectrum<->structure model, best_validation_model.pt (never trained on the P-VAL structures)
  ds_*  candidate descriptors (ring/aromatic/sp3/heteroatom/glycoside/methoxy counts, logP, TPSA)
usage: python features.py [workers] -> work/ea/out/features.parquet
"""
import os, sys, time
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "..", "ea2", "out")
SANPIER = os.path.join(PROJ, "external/datasets/sanpier__casmi-spectrum-model-v1/casmi_spectrum_model_v1")
sys.path.insert(0, HERE)

CFGS = {
    "def": {},                                                         # tuned default: w2 .6, linear, 5 mDa, H -2..+3
    "base": dict(w2=1.0, intensity="sqrt", tol=0.01, h_shifts=tuple(range(-2, 3))),
    "sqrt5": dict(intensity="sqrt"),
    "lin10": dict(tol=0.01),
    "mz1": dict(mz_power=1.0),
}


def spectra_of(S):
    out = []
    for r in S.itertuples(index=False):
        out.append(dict(mz=np.asarray(r.ms2_mzs, np.float64), it=np.asarray(r.ms2_normalized_intensities, np.float64),
                        adduct=r.adduct, prec=float(r.precursor_mz), mode=1 if str(r.ionization_mode).startswith("pos") else -1))
    return out


def frag_job(args):
    qid, smiles, spec = args
    import frag_rescore as F
    cache, feats = {}, {}
    for name, cfg in CFGS.items():
        feats["fr_" + name] = F.score_molecule(spec, smiles, cfg, cache)
    # per-level shares + top-10-peak coverage under the default setting
    c = F.resolve_cfg({})
    preps = [p for p in (F._prep_spectrum(s, c) for s in spec) if p is not None]
    lv_cols = {k: [] for k in ("fr_l0", "fr_l1", "fr_l2", "fr_top10", "fr_nfrag")}
    for smi in smiles:
        lv = F._levels_cached(smi, c, cache)
        if lv is None or not preps:
            for k in lv_cols:
                lv_cols[k].append(np.nan)
            continue
        for j, k in enumerate(("fr_l0", "fr_l1", "fr_l2")):
            w = [0.0, 0.0, 0.0]; w[j] = 1.0
            lv_cols[k].append(float(np.mean([F._score_spectrum(lv, w, p, c["tol"]) for p in preps])))
        tops = []
        for p in preps:
            iw, q, ns, npk = p
            top = np.argsort(-iw)[:10]
            hit = np.zeros(npk, bool)
            for arr in lv:
                if len(arr):
                    a = np.searchsorted(arr, q - c["tol"]); b = np.searchsorted(arr, q + c["tol"], "right")
                    hit |= (b > a).reshape(ns, npk).any(0)
            tops.append(hit[top].mean())
        lv_cols["fr_top10"].append(float(np.mean(tops)))
        lv_cols["fr_nfrag"].append(float(sum(len(a) for a in lv)))
    feats.update(lv_cols)
    return qid, feats


DESC_SMARTS = {"glyco": "[OX2;R]C1OC(CO)C(O)C(O)C1O", "methoxy": "[CH3][OX2][c,C]", "phenol": "c[OH]",
               "carboxyl": "C(=O)[OH]", "ester": "C(=O)O[#6]", "amide": "C(=O)N", "prenyl": "CC(C)=CC"}


def desc_job(smi):
    from rdkit import Chem, RDLogger
    from rdkit.Chem import Descriptors, rdMolDescriptors as R
    RDLogger.DisableLog("rdApp.*")
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return {}
    d = dict(ds_rings=R.CalcNumRings(m), ds_arom=R.CalcNumAromaticRings(m), ds_fsp3=R.CalcFractionCSP3(m),
             ds_hbd=R.CalcNumHBD(m), ds_hba=R.CalcNumHBA(m), ds_rot=R.CalcNumRotatableBonds(m),
             ds_logp=Descriptors.MolLogP(m), ds_tpsa=R.CalcTPSA(m), ds_stereo=len(Chem.FindMolChiralCenters(m, includeUnassigned=True)),
             ds_bridge=R.CalcNumBridgeheadAtoms(m), ds_spiro=R.CalcNumSpiroAtoms(m))
    for k, s in DESC_SMARTS.items():
        d["ds_" + k] = len(m.GetSubstructMatches(Chem.MolFromSmarts(s)))
    return d


def neural(P, S):
    import torch
    sys.path.insert(0, SANPIER)
    from inference import Scorer
    torch.set_num_threads(os.cpu_count())
    sc = Scorer(SANPIER, checkpoint="best_validation_model.pt", device="cpu")
    out = np.full(len(P), np.nan)
    by_ik = {k: g for k, g in S.groupby("inchikey14")}
    for qid, g in P.groupby("qid", sort=False):
        sp = by_ik.get(g.ik14.iloc[0])
        if sp is None:
            continue
        spec = [dict(mzs=np.asarray(r.ms2_mzs), intensities=np.asarray(r.ms2_normalized_intensities), precursor_mz=float(r.precursor_mz),
                     adduct=r.adduct, ionization_mode=r.ionization_mode, collision_energy=r.collision_energy_ev)
                for r in sp.itertuples(index=False)]
        try:
            out[g.index.values] = sc.score_candidates(spec, g.smiles.tolist())
        except Exception as e:
            print("nn fail", qid, e)
    return out


if __name__ == "__main__":
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else max(1, os.cpu_count() - 1)
    P = pd.read_parquet(os.path.join(OUT, "panel.parquet")).reset_index(drop=True)
    S = pd.read_parquet(os.path.join(OUT, "spectra.parquet"))
    by_ik = {k: spectra_of(g) for k, g in S.groupby("inchikey14")}
    t0 = time.time()
    jobs = [(qid, g.smiles.tolist(), by_ik.get(g.ik14.iloc[0], [])) for qid, g in P.groupby("qid", sort=False)]
    F = {}
    with Pool(workers) as pool:
        for n, (qid, feats) in enumerate(pool.imap_unordered(frag_job, jobs, chunksize=4), 1):
            F[qid] = feats
            if n % 200 == 0:
                print(f"frag {n}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    cols = list(next(iter(F.values())).keys())
    for c in cols:
        P[c] = np.concatenate([np.asarray(F[q][c], dtype=float) for q in P.qid.unique()])
    with Pool(workers) as pool:
        D = pd.DataFrame(pool.map(desc_job, P.smiles.tolist(), chunksize=256))
    P = pd.concat([P, D], axis=1)
    print(f"desc done {time.time() - t0:.0f}s", flush=True)
    P["nn_sanpier"] = np.nan   # EA2: neural skipped (leak)
    print(f"neural done {time.time() - t0:.0f}s", flush=True)
    P.to_parquet(os.path.join(OUT, "features.parquet"), index=False)
    print("features", P.shape)
