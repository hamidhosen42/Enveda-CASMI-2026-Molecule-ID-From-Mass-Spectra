"""E-C reference library: MassBank 2026.03 (open records) + GNPS community libraries 2026-10-22 (CC0).

Keeps ESI MS2 spectra with a precursor m/z, ion mode and a parsable structure; peaks <= precursor + 0.5, top 100 by
intensity, base peak = 1. Adds the structure's metric key (InChIKey14 after RDKit tautomer canonicalisation, as in
work/validation/build_suite.py) and flags keys present in train.parquet. At most MAX_PER_KEY spectra per (key, mode).
usage: python build_refs.py -> work/ec/out/refs.parquet
"""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
LIBS = os.path.join(PROJ, "external", "libs")
MAX_PER_KEY, TOPN = 30, 100


def keyform(smi):
    from rdkit import Chem, RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    RDLogger.DisableLog("rdApp.*")
    try:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            return None, None
        m = rdMolStandardize.FragmentParent(m)
        te = rdMolStandardize.TautomerEnumerator()
        te.SetMaxTautomers(200)
        c = te.Canonicalize(m)
        return Chem.MolToInchiKey(c)[:14] or None, Chem.MolToSmiles(m)
    except Exception:
        return None, None


def clean(mz, it, prec):
    mz = np.asarray(mz, np.float64); it = np.asarray(it, np.float64)
    ok = np.isfinite(mz) & np.isfinite(it) & (it > 0) & (mz <= prec + 0.5)
    mz, it = mz[ok], it[ok]
    if len(mz) < 3:
        return None, None
    if len(mz) > TOPN:
        k = np.argsort(-it)[:TOPN]; mz, it = mz[k], it[k]
    o = np.argsort(mz)
    return mz[o].astype(np.float32), (it[o] / it.max()).astype(np.float32)


def load_massbank():
    d = pd.read_parquet(os.path.join(LIBS, "massbank_open_spectra.parquet"))
    d = d[(d.spectrum_type == "MS2") & d.instrument_type.str.contains("ESI", na=False) & d.precursor_mz.notna() & d.smiles.notna()]
    return pd.DataFrame(dict(src="massbank", ref_id=d.accession, smiles=d.smiles, ionmode=np.where(d.ion_mode.str.upper().str.startswith("POS"), 1, -1),
                             prec=d.precursor_mz.astype(float), adduct=d.precursor_type, instrument=d.instrument_type, mz=d.mz, it=d.intensity))


def load_gnps():
    p = os.path.join(LIBS, "gnps_community_spectra.parquet")
    d = pd.read_parquet(p)
    cols = {c.lower(): c for c in d.columns}
    def col(*names):
        for n in names:
            if n in cols:
                return d[cols[n]]
        raise KeyError(names)
    smi = col("smiles", "smiles_string")
    mode = col("ion_mode", "ionmode", "ionization_mode", "polarity").astype(str).str.upper()
    prec = pd.to_numeric(col("precursor_mz", "precursormz", "pepmass"), errors="coerce")
    lvl = col("ms_level", "mslevel").astype(str) if ("ms_level" in cols or "mslevel" in cols) else pd.Series("2", index=d.index)
    ok = smi.notna() & (smi.astype(str).str.len() > 3) & prec.notna() & (prec > 0) & lvl.str.contains("2")
    d = d[ok]
    return pd.DataFrame(dict(src="gnps", ref_id=col("spectrum_id", "spectrumid", "id")[ok].astype(str), smiles=smi[ok].astype(str),
                             ionmode=np.where(mode[ok].str.startswith("POS"), 1, -1), prec=prec[ok].astype(float),
                             adduct=col("adduct", "precursor_type")[ok].astype(str) if ("adduct" in cols or "precursor_type" in cols) else "",
                             instrument=col("instrument", "instrument_type")[ok].astype(str) if ("instrument" in cols or "instrument_type" in cols) else "",
                             mz=col("mz", "mzs", "peaks_mz")[ok], it=col("intensity", "intensities", "peaks_intensity")[ok]))


if __name__ == "__main__":
    parts = [load_massbank()]
    if os.path.exists(os.path.join(LIBS, "gnps_community_spectra.parquet")):
        parts.append(load_gnps())
    R = pd.concat(parts, ignore_index=True)
    print("raw", R.src.value_counts().to_dict(), flush=True)
    u = R.smiles.unique().tolist()
    with Pool(os.cpu_count() - 1) as pool:
        km = dict(zip(u, pool.map(keyform, u, chunksize=500)))
    R["key"] = R.smiles.map(lambda s: km[s][0]); R["smiles_canonical"] = R.smiles.map(lambda s: km[s][1])
    R = R[R.key.notna()]
    cm = [clean(a, b, p) for a, b, p in zip(R.mz, R.it, R.prec)]
    R["mz"] = [c[0] for c in cm]; R["it"] = [c[1] for c in cm]
    R = R[R.mz.notna()]
    R = R.groupby(["key", "ionmode"], group_keys=False).head(MAX_PER_KEY)
    st = pd.read_parquet(os.path.join(PROJ, "work/validation/out/structures.parquet"), columns=["ik14", "metric_key"])
    train_keys = set(st.metric_key) | set(st.ik14)
    R["in_train"] = R.key.isin(train_keys)
    R = R.drop(columns=["smiles"]).reset_index(drop=True)
    R.to_parquet(os.path.join(OUT, "refs.parquet"), index=False)
    print("refs", len(R), "| keys", R.key.nunique(), "| keys not in train", R.loc[~R.in_train, "key"].nunique(),
          "| spectra not in train", int((~R.in_train).sum()), "|", R.src.value_counts().to_dict())
