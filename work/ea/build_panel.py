"""E-A same-formula isomer panels (queries = training structures, candidates = same-formula COCONUT structures).

P-NP : the 250 enveda-np-examples structures (timsTOF natural products, the closest thing to the hidden test);
       query spectra = their enveda-np-examples spectra only.
P-VAL: structures in sanpier's held-out validation split (its best_validation_model never saw them) that are in
       COCONUT, with >= 5 same-formula COCONUT isomers; query spectra = all their train spectra with a test adduct.
Candidates: up to N_CAND same-formula COCONUT structures (scorer key, dedup), the truth always included.
Every candidate comes from COCONUT, so "is a library/train compound" cannot leak the answer.

usage: python build_panel.py  -> work/ea/out/{panel.parquet, spectra.parquet}
"""
import os
import numpy as np, pandas as pd, pyarrow.dataset as ds

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
N_CAND, N_VAL, MIN_ISO, SEED = 50, int(os.environ.get("N_VAL", 1500)), 5, 0
TEST_ADDUCTS = ["[M+H]+", "[M+NH4]+", "[M-H2O+H]+", "[M-2H2O+H]+", "[M+Na]+", "[M+K]+",
                "[M-H]-", "[M-H2O-H]-", "[M+CH2O2-H]-", "[M+Cl]-"]
rng = np.random.default_rng(SEED)

coco = pd.read_parquet(os.path.join(PROJ, "external/datasets/dariushafshar__casmi26-coconut-scorer-keys-rdkit-2026-03-3/"
                                          "coconut_casmi26_scorer_keys.parquet"),
                       columns=["canonical_smiles", "scorer_inchikey14_rdkit_2026_03_3", "formula", "status"])
coco = coco[coco.status == "ok"].rename(columns={"canonical_smiles": "smiles", "scorer_inchikey14_rdkit_2026_03_3": "key"})
coco = coco.drop_duplicates("key")
by_formula = {f: g for f, g in coco.groupby("formula")}
print("COCONUT keys", len(coco), "formulas", len(by_formula), flush=True)

st = pd.read_parquet(os.path.join(PROJ, "work/validation/out/structures.parquet"))
npp = pd.read_csv(os.path.join(PROJ, "work/validation/out/np_panel.csv"))
man = pd.read_parquet(os.path.join(PROJ, "external/datasets/sanpier__casmi-spectrum-model-v1/casmi_spectrum_model_v1/"
                                         "spectrum_split_manifest.parquet"), columns=["key", "split"])
val_keys = set(man.key[man.split == "validation"])

ck = set(coco.key)
q_np = npp[["ik14", "metric_key", "smiles", "formula"]].assign(panel="NP")
cand = st[st.metric_key.isin(val_keys) & st.metric_key.isin(ck) & (st.n_test_adduct > 0)].copy()
cand["n_iso"] = cand.formula.map(lambda f: len(by_formula.get(f, ())))
cand = cand[(cand.n_iso > MIN_ISO) & ~cand.metric_key.isin(set(npp.metric_key))]
q_val = cand.sample(min(N_VAL, len(cand)), random_state=SEED)[["ik14", "metric_key", "smiles", "formula"]].assign(panel="VAL")
Q = pd.concat([q_np, q_val], ignore_index=True)
Q["qid"] = np.arange(len(Q))
# truth SMILES in COCONUT's own notation (same writer as the decoys, so SMILES style cannot leak the answer)
Q["smiles"] = Q.metric_key.map(dict(zip(coco.key, coco.smiles))).fillna(Q.smiles)
print("queries", Q.panel.value_counts().to_dict(), flush=True)

rows = []
for q in Q.itertuples(index=False):
    g = by_formula.get(q.formula)
    pool = g[g.key != q.metric_key] if g is not None else coco.iloc[:0]
    if len(pool) > N_CAND - 1:
        pool = pool.iloc[rng.choice(len(pool), N_CAND - 1, replace=False)]
    rows.append(pd.DataFrame(dict(qid=q.qid, smiles=[q.smiles] + pool.smiles.tolist(),
                                  key=[q.metric_key] + pool.key.tolist(), label=[1] + [0] * len(pool))))
P = pd.concat(rows, ignore_index=True).merge(Q[["qid", "panel", "ik14", "formula"]], on="qid")
P = P[P.groupby("qid").label.transform("size") >= 2]
P.to_parquet(os.path.join(OUT, "panel.parquet"), index=False)
print("panel rows", len(P), "queries", P.qid.nunique(), "median cands", int(P.groupby("qid").size().median()), flush=True)

# spectra of the queries
t = ds.dataset(os.path.join(PROJ, "data/train.parquet"))
cols = ["inchikey14", "ingest_lib", "instrument_type", "adduct", "ionization_mode", "precursor_mz", "collision_energy_ev",
        "ms2_mzs", "ms2_normalized_intensities"]
S = t.to_table(columns=cols, filter=ds.field("inchikey14").isin(list(set(Q.ik14)))).to_pandas()
S = S[S.adduct.isin(TEST_ADDUCTS)]
np_ik = set(q_np.ik14)
S = S[~S.inchikey14.isin(np_ik) | (S.ingest_lib == "enveda-np-examples")]
S.to_parquet(os.path.join(OUT, "spectra.parquet"), index=False)
print("spectra", len(S), "| per query median", int(S.groupby("inchikey14").size().median()), flush=True)
