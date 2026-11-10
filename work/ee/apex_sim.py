"""Offline replica of the public 0.487 notebook's APEX ExtLib rank-1 overlay (cell 24), with and without a neutral-mass gate.
The original builds a neutral mass for each query (adduct aware) and never uses it, and gives ExtLib refs a neutral mass of
precursor - 1.007 whatever their adduct. The gate compares the query's adduct-derived neutral mass with the ref
structure's monoisotopic mass (from its formula) and skips refs that disagree.
usage: python apex_sim.py <spectra.parquet with molecule_id, ms2_mzs, ms2_normalized_intensities, precursor_mz,
                          ionization_mode, adduct> [truth.csv molecule_id,inchikey14] [out.csv]
"""
import re, sys
import numpy as np, pandas as pd

PROJ = __file__.rsplit("/work/", 1)[0]
EXT = PROJ + "/external/datasets/takumuhata__casmi26-extlib/"
MB = PROJ + "/external/datasets/samartalwar__casmi-2026-spectral-library-massbankharmonized/spectra.parquet"
TAU, K_PEAKS, PPM_GATE = 0.825, 4, 10.0
AD = {"[M+H]+": 1.007276, "[M-H]-": -1.007276, "[M+Na]+": 22.989218, "[M+NH4]+": 18.033823, "[M+K]+": 38.963158,
      "[M+Cl]-": 34.969402, "[M+CH2O2-H]-": 44.998201, "[M+HCOO]-": 44.998201, "[M-H2O+H]+": -17.002740,
      "[M+H-H2O]+": -17.002740}
MONO = dict(C=12.0, H=1.0078250319, N=14.0030740052, O=15.9949146221, S=31.97207069, P=30.97376151, F=18.99840320,
            Cl=34.96885271, Br=78.9183376, I=126.904468, Si=27.9769265, Na=22.98976966, K=38.9637069, B=11.0093055,
            Se=79.9165218)


def formula_mass(f):
    try:
        return sum(MONO[e] * (int(n) if n else 1) for e, n in re.findall(r"([A-Z][a-z]?)(\d*)", str(f)))
    except KeyError:
        return np.nan


def load_refs():
    refs = []
    meta = pd.read_parquet(EXT + "ext_meta.parquet")
    mz_all, in_all = np.load(EXT + "ext_mz.npy", mmap_mode="r"), np.load(EXT + "ext_in.npy", mmap_mode="r")
    fm = meta.formula.map(formula_mass).values
    for i, r in enumerate(meta.itertuples(index=False)):
        mode = 1 if "pos" in str(r.ionization_mode).lower() else -1
        mz_p, it_p = np.asarray(mz_all[i], float), np.asarray(in_all[i], float)
        ok = (mz_p > 0) & (it_p > 0); mz_p, it_p = mz_p[ok], it_p[ok]
        if len(mz_p) < 3:
            continue
        o = np.argsort(mz_p)
        refs.append((mode, float(r.precursor_mz), mz_p[o], it_p[o], str(r.inchikey14), str(r.normalized_smiles), fm[i], "A:" + str(r.adduct)))
    mb = pd.read_parquet(MB, columns=["smiles", "inchikey", "exact_mass", "ion_mode", "mzs", "intensities", "is_casmi_subset", "adduct"])
    mb = mb[(~mb.is_casmi_subset.astype(bool)) & mb.smiles.notna()]
    for r in mb.itertuples(index=False):
        try:
            mode = 1 if "pos" in str(r.ion_mode).lower() else -1
            nm = float(r.exact_mass)
            mz_p, it_p = np.asarray(r.mzs, float), np.asarray(r.intensities, float)
            ok = (mz_p > 0) & (it_p > 0); mz_p, it_p = mz_p[ok], it_p[ok]
            if len(mz_p) < 3:
                continue
            o = np.argsort(mz_p)
            refs.append((mode, nm + 1.007276 * mode, mz_p[o], it_p[o], str(r.inchikey)[:14], str(r.smiles), nm, "B:" + str(r.adduct)))
        except Exception:
            continue
    order = np.argsort([r[1] for r in refs], kind="stable")
    refs = [refs[i] for i in order]
    return refs, np.array([r[1] for r in refs])


def cosine(qm, qi, rm, ri, tol=0.015):
    qa, ra = np.sqrt(qi), np.sqrt(ri)
    qa = qa / (np.linalg.norm(qa) + 1e-12); ra = ra / (np.linalg.norm(ra) + 1e-12)
    j0, j1 = np.searchsorted(rm, qm - tol, "left"), np.searchsorted(rm, qm + tol, "right")
    pairs = sorted(((qa[i] * ra[j], i, j) for i in range(len(qm)) for j in range(j0[i], j1[i])), reverse=True)
    ui, uj, s, n = set(), set(), 0.0, 0
    for p, i, j in pairs:
        if i in ui or j in uj:
            continue
        ui.add(i); uj.add(j); s += p; n += 1
    return float(s), n


def main():
    sp = pd.read_parquet(sys.argv[1])
    truth = pd.read_csv(sys.argv[2]).set_index("molecule_id").inchikey14.to_dict() if len(sys.argv) > 2 and sys.argv[2] != "-" else {}
    refs, prec = load_refs(); print("refs", len(refs), flush=True)
    best = {}  # mid -> {'orig': (cos,k,smi,key,nm,ad,qad,ppm), 'gate': (...)}
    for r in sp.itertuples(index=False):
        mid = str(r.molecule_id)
        m, it = np.asarray(r.ms2_mzs, float), np.asarray(r.ms2_normalized_intensities, float)
        p = float(r.precursor_mz); mode = 1 if "pos" in str(r.ionization_mode).lower() else -1
        ok = (m > 0) & (it > 0) & (m <= p + 0.5); m, it = m[ok], it[ok]; o = np.argsort(m); m, it = m[o], it[o]
        ad = str(r.adduct); qnm = p - AD[ad] if ad in AD else np.nan
        tol = p * 10e-6 + 0.002
        b = best.setdefault(mid, {"orig": (0.0,), "gate": (0.0,)})
        for ri in range(np.searchsorted(prec, p - tol, "left"), np.searchsorted(prec, p + tol, "right")):
            ref = refs[ri]
            if ref[0] != mode:
                continue
            c, k = cosine(m, it, ref[2], ref[3])
            if k < K_PEAKS:
                continue
            ppm = abs(qnm - ref[6]) / ref[6] * 1e6 if np.isfinite(qnm) and np.isfinite(ref[6]) and ref[6] > 0 else np.nan
            rec = (c, k, ref[5], ref[4], ref[6], ref[7], ad, ppm)
            if c > b["orig"][0]:
                b["orig"] = rec
            if c > b["gate"][0] and not (ppm > PPM_GATE):
                b["gate"] = rec
    rows = []
    for mid, b in best.items():
        o, g = b["orig"], b["gate"]
        po, pg = o[0] >= TAU, g[0] >= TAU
        rows.append(dict(molecule_id=mid, orig_promote=po, orig_key=o[3] if po else "", orig_cos=o[0], orig_ref_adduct=o[5] if po else "",
                         orig_q_adduct=o[6] if po else "", orig_ppm=o[7] if po else np.nan,
                         gate_promote=pg, gate_key=g[3] if pg else "", gate_cos=g[0],
                         truth=truth.get(mid, "")))
    df = pd.DataFrame(rows)
    df["changed"] = (df.orig_promote != df.gate_promote) | (df.orig_key != df.gate_key)
    print("molecules", len(df), "| promoted orig", int(df.orig_promote.sum()), "| promoted gated", int(df.gate_promote.sum()),
          "| changed by gate", int(df.changed.sum()))
    print("orig promotions with mass mismatch >%g ppm:" % PPM_GATE, int((df.orig_promote & (df.orig_ppm > PPM_GATE)).sum()))
    if truth:
        for col in ("orig", "gate"):
            pr = df[df[col + "_promote"]]
            print(col, "promotions", len(pr), "correct", int((pr[col + "_key"] == pr.truth).sum()))
        ch = df[df.changed]
        print("changed molecules: orig correct", int((ch.orig_key == ch.truth).sum()), "| gate correct", int((ch.gate_key == ch.truth).sum()))
    print(df[df.changed].drop(columns=["truth"] if not truth else []).to_string(max_colwidth=20))
    if len(sys.argv) > 3:
        df.to_csv(sys.argv[3], index=False)


if __name__ == "__main__":
    main()
