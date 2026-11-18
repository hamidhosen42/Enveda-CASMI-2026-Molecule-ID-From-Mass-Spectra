"""EA2 panel: fold-0-hold NP queries; candidates = same-formula v2-pool structures, the 30 hardest by the pipeline-like
proxy z(FPNet fold0) + 0.25 pop (+ truth). Writes work/ea2/out/{panel,spectra}.parquet in the EA schema (+ fp, pop)."""
import os, numpy as np, pandas as pd, pyarrow.parquet as pq
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
P = os.path.join(PROJ, "external/datasets/ahmedberatozer__casmi26-v2-pool/")
pm = pd.read_parquet(P + "pool_meta.parquet", columns=["key", "smiles", "formula"]); fp = np.load(P + "pool_fp.npy", mmap_mode="r")
POP = pd.read_csv(os.path.join(PROJ, "external/datasets/dmitriigluzdov__casmi26-pubchem-popularity-prior/pool_popularity.csv"),
                  usecols=["pool_row", "pop"]).sort_values("pool_row")["pop"].values.astype(np.float32)
byf = pm.groupby("formula").indices; k2r = {k: i for i, k in enumerate(pm.key)}
L = np.load(os.path.join(HERE, "ea2_fold0_logits.npz")); NB = 10226
rows = []
for qi, k in enumerate(L["keys"]):
    k = str(k)
    if k not in k2r: continue
    tr = k2r[k]; grp = byf[pm.formula.iat[tr]]
    f = np.unpackbits(fp[grp], axis=1)[:, :NB].astype(np.float32) @ L["fold0"][qi]
    z = (f - f.mean()) / (f.std() + 1e-9); s = z + 0.25 * POP[grp]
    o = [grp[j] for j in np.argsort(-s) if grp[j] != tr][:30]
    for r in [tr] + o:
        j = int(np.where(grp == r)[0][0])
        rows.append(dict(qid=qi, smiles=pm.smiles.iat[r], key=pm.key.iat[r], label=int(r == tr), panel="EA2", ik14=k,
                         formula=pm.formula.iat[tr], fp=float(f[j]), pop=float(POP[r])))
D = pd.DataFrame(rows); D.to_parquet(os.path.join(HERE, "out/panel.parquet"), index=False)
keys = set(D.ik14)
S = pq.read_table(os.path.join(PROJ, "data/train.parquet"), columns=["inchikey14", "ingest_lib", "instrument_type", "adduct", "ionization_mode",
                  "precursor_mz", "collision_energy_ev", "ms2_mzs", "ms2_normalized_intensities"]).to_pandas()
S = S[S.inchikey14.isin(keys) & S.adduct.isin(["[M+H]+", "[M-H]-"]) & (S.ingest_lib != "enveda-np-examples")]
S = S.groupby("inchikey14", group_keys=False).head(8)
S.to_parquet(os.path.join(HERE, "out/spectra.parquet"), index=False)
print("queries", D.qid.nunique(), "rows", len(D), "spectra", len(S))
