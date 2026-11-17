"""X1: Class-1 library matching benchmark on train (no model needed for cosine / entropy).

Queries: enveda-np-examples spectra (timsTOF NPs). References: every other train spectrum with the same ionization mode
and adduct and precursor within PPM. For each query identity we rank reference STRUCTURES by their best spectrum
similarity (max over the identity's query spectra x the structure's reference spectra) and record the truth's rank and
the top score, per similarity. Also saves the candidate spectra so neural similarities (DreaMS, MS2DeepScore) can be
computed elsewhere. usage: python bench.py
"""
import os, time, pickle, numpy as np, pandas as pd, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
PPM, TOL = 10.0, 0.01


def clean(mz, it, prec, top=150):
    mz = np.asarray(mz, float); it = np.asarray(it, float)
    k = (mz > 0) & (it > 0) & (mz < prec - 1.0)          # drop precursor region (unknown-ion noise, as in entropy paper)
    mz, it = mz[k], it[k]
    if len(mz) > top:
        o = np.argsort(-it)[:top]; mz, it = mz[o], it[o]
    o = np.argsort(mz); mz, it = mz[o], it[o]
    if len(it) and it.max() > 0:
        k = it >= 0.01 * it.max(); mz, it = mz[k], it[k]     # 1% noise floor
    return mz, it


def match(a, b):
    """Greedy one-to-one peak matching within TOL (by product of intensities)."""
    (ma, ia), (mb, ib) = a, b; pairs = []
    j0 = 0
    for i in range(len(ma)):
        while j0 < len(mb) and mb[j0] < ma[i] - TOL: j0 += 1
        j = j0
        while j < len(mb) and mb[j] <= ma[i] + TOL:
            pairs.append((ia[i] * ib[j], i, j)); j += 1
    pairs.sort(reverse=True); ui, uj, out = set(), set(), []
    for _, i, j in pairs:
        if i in ui or j in uj: continue
        ui.add(i); uj.add(j); out.append((i, j))
    return out


def cosine(a, b):
    wa, wb = np.sqrt(a[1]), np.sqrt(b[1]); m = match(a, b)
    if not m: return 0.0, 0
    s = sum(wa[i] * wb[j] for i, j in m) / (np.linalg.norm(wa) * np.linalg.norm(wb) + 1e-12)
    return float(s), len(m)


def _ent(p):
    p = p[p > 0]; return float(-(p * np.log(p)).sum())


def _weight(it):
    p = it / it.sum(); S = _ent(p)
    if S < 3:
        w = 0.25 + S * 0.25; p = it ** w; p = p / p.sum()
    return p


def entropy_sim(a, b):
    """Unweighted->weighted spectral entropy similarity (Li et al., Nat Methods 2021), peaks matched within TOL."""
    pa, pb = _weight(a[1]), _weight(b[1]); m = match(a, b)
    if not m: return 0.0
    ia = [i for i, _ in m]; ib = [j for _, j in m]
    mix_only_a = np.delete(pa, ia) / 2; mix_only_b = np.delete(pb, ib) / 2
    mixed = np.concatenate([(pa[ia] + pb[ib]) / 2, mix_only_a, mix_only_b])
    Sab = _ent(mixed); Sa = _ent(pa / 2 * 2) ; Sb = _ent(pb)
    # standard form: 1 - (2*S_AB - S_A - S_B)/ln(4) with S over half-weighted vectors
    return float(1 - (2 * Sab - _ent(pa) - _ent(pb)) / np.log(4))


def main():
    t0 = time.time()
    cols = ["ingest_lib", "inchikey14", "normalized_smiles", "ionization_mode", "instrument_type", "adduct", "precursor_mz",
            "ms2_mzs", "ms2_normalized_intensities", "collision_energy_ev"]
    T = pq.read_table(os.path.join(PROJ, "data/train.parquet"), columns=cols).to_pandas()
    Q = T[T.ingest_lib == "enveda-np-examples"].reset_index(drop=True)
    R = T[T.ingest_lib != "enveda-np-examples"].reset_index(drop=True); del T
    R = R.sort_values("precursor_mz").reset_index(drop=True); pr = R.precursor_mz.values
    print("queries", len(Q), Q.inchikey14.nunique(), "refs", len(R), f"{time.time()-t0:.0f}s", flush=True)
    res, cand_store = [], {}
    for k, g in Q.groupby("inchikey14"):
        qs = [(r.ionization_mode, r.adduct, r.precursor_mz, clean(r.ms2_mzs, r.ms2_normalized_intensities, r.precursor_mz)) for r in g.itertuples()]
        best = {}  # structure key -> dict(cos, ent, n, libs)
        for mode, ad, p, qsp in qs:
            if len(qsp[0]) < 3: continue
            lo, hi = np.searchsorted(pr, p * (1 - PPM / 1e6)), np.searchsorted(pr, p * (1 + PPM / 1e6), "right")
            W = R.iloc[lo:hi]; W = W[(W.ionization_mode == mode) & (W.adduct == ad)]
            for r in W.itertuples():
                rsp = clean(r.ms2_mzs, r.ms2_normalized_intensities, r.precursor_mz)
                if len(rsp[0]) < 3: continue
                c, n = cosine(qsp, rsp); e = entropy_sim(qsp, rsp)
                b = best.setdefault(r.inchikey14, dict(cos=0.0, ent=0.0, n=0, libs=set(), smi=r.normalized_smiles, timstof=0))
                if c > b["cos"]: b["cos"], b["n"] = c, n
                b["ent"] = max(b["ent"], e); b["libs"].add(r.ingest_lib)
                b["timstof"] = max(b["timstof"], int("tims" in str(r.instrument_type).lower() or r.ingest_lib == "enveda-180"))
        row = dict(key=k, n_struct=len(best), truth_in=k in best)
        for sim in ("cos", "ent"):
            order = sorted(best, key=lambda s: -best[s][sim])
            row[sim + "_rank"] = order.index(k) + 1 if k in best else 0
            row[sim + "_top"] = best[order[0]][sim] if order else 0.0
            row[sim + "_truth"] = best[k][sim] if k in best else 0.0
            row[sim + "_2nd_wrong"] = max([best[s][sim] for s in best if s != k], default=0.0)
        row["truth_libs"] = ",".join(sorted(best[k]["libs"])) if k in best else ""
        row["truth_timstof"] = best[k]["timstof"] if k in best else 0
        res.append(row)
        if len(res) % 25 == 0: print(len(res), f"{time.time()-t0:.0f}s", flush=True)
    df = pd.DataFrame(res); df.to_csv(os.path.join(HERE, "bench.csv"), index=False)
    s = df[df.truth_in]
    print(f"\nids {len(df)} | truth has a reference spectrum (Class-1-like) {len(s)}")
    for sim in ("cos", "ent"):
        print(f"{sim}: top1 {np.mean(s[sim+'_rank']==1):.3f}  MRR {np.mean(1/s[sim+'_rank']):.3f}")
        for th in (0.6, 0.7, 0.8, 0.85, 0.9):
            hit = df[df[sim + "_top"] >= th]; ok = hit[hit[sim + "_rank"] == 1]
            print(f"   top score >= {th}: fires {len(hit)}  precision {len(ok)/max(1,len(hit)):.3f}  recall(of class1) {len(ok)/max(1,len(s)):.3f}")
    print("truth refs with timsTOF/enveda-180:", int(s.truth_timstof.sum()))


if __name__ == "__main__":
    main()
