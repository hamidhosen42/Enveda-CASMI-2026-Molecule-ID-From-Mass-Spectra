"""E1 validation suite: identity-disjoint folds + Class-2 proxy + same-formula panel + NP panel.

Outputs (work/validation/out/):
  structures.parquet   one row per training structure: ik14, metric_key, smiles, formula, mass, libs, fold
  folds.parquet        spectrum-level fold assignment (row index in train.parquet -> fold)
  np_panel.csv         250 enveda-np-examples structures (timsTOF + NP); flag: leaked_in_fpnet_full1
  class2_proxy.csv     NP-library structures from fold 0 with test-adduct spectra (queries for Class-2 simulation)
  same_formula_panel.csv  class2_proxy subset whose formula has >= SF_MIN structures in train U COCONUT

usage: python build_suite.py [workers]
"""
import os, sys, time, pickle
from multiprocessing import Pool
import numpy as np, pandas as pd, pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "out")
TRAIN = os.path.join(PROJ, "data", "train.parquet")
COCO = os.path.join(PROJ, "external", "datasets", "prvsiyan__coconut-casmi26-candidates", "coco_meta.pkl")
N_FOLDS, SEED, SF_MIN, C2_MAX = 5, 0, 5, 1500
TEST_ADDUCTS = ["[M+H]+", "[M+NH4]+", "[M-H2O+H]+", "[M-2H2O+H]+", "[M+Na]+", "[M+K]+",
                "[M-H]-", "[M-H2O-H]-", "[M+CH2O2-H]-", "[M+Cl]-"]
NP_LIBS = {"riken", "gnps", "mona", "msdial", "massbank", "spectraverse"}


def keyform(smi):
    """(metric key = InChIKey14 after RDKit tautomer canonicalization, molecular formula)."""
    from rdkit import Chem, RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    from rdkit.Chem.rdMolDescriptors import CalcMolFormula
    RDLogger.DisableLog("rdApp.*")
    g = keyform.__dict__
    if "te" not in g:
        g["te"] = rdMolStandardize.TautomerEnumerator()
    try:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            return None, None
        f = CalcMolFormula(m)
        try:
            m = g["te"].Canonicalize(m)
        except Exception:
            pass
        return Chem.MolToInchiKey(m)[:14], f
    except Exception:
        return None, None


def main(workers):
    os.makedirs(OUT, exist_ok=True); t0 = time.time()
    meta = pq.read_table(TRAIN, columns=["ingest_lib", "inchikey14", "normalized_smiles", "adduct",
                                         "precursor_mz", "instrument_type"]).to_pandas()
    meta["row"] = np.arange(len(meta))
    st = (meta.groupby("inchikey14")
              .agg(smiles=("normalized_smiles", "first"), libs=("ingest_lib", lambda s: "|".join(sorted(set(s)))),
                   n_spec=("row", "size"),
                   n_test_adduct=("adduct", lambda s: int(s.isin(TEST_ADDUCTS).sum())))
              .reset_index().rename(columns={"inchikey14": "ik14"}))
    print(f"structures {len(st):,}  ({time.time()-t0:.0f}s)", flush=True)
    with Pool(workers) as p:
        kf = p.map(keyform, st.smiles.tolist(), chunksize=500)
    st["metric_key"] = [k for k, _ in kf]; st["formula"] = [f for _, f in kf]
    st["metric_key"] = st.metric_key.fillna(st.ik14)
    print(f"metric keys done ({time.time()-t0:.0f}s); keys that differ from ik14: {(st.metric_key != st.ik14).mean():.3%}", flush=True)

    # folds: group = metric key (tautomer-collapsed identity), balanced by primary library
    from sklearn.model_selection import StratifiedGroupKFold
    st["primary_lib"] = st.libs.str.split("|").str[0]
    sgk = StratifiedGroupKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED)
    st["fold"] = -1
    for f, (_, va) in enumerate(sgk.split(st, st.primary_lib, groups=st.metric_key)):
        st.loc[st.index[va], "fold"] = f
    assert (st.groupby("metric_key").fold.nunique() == 1).all(), "metric key split across folds"
    meta = meta.merge(st[["ik14", "fold"]], left_on="inchikey14", right_on="ik14", how="left")
    meta[["row", "fold"]].to_parquet(os.path.join(OUT, "folds.parquet"), index=False)

    # formula crowding in the candidate universe (train U COCONUT)
    cm = pickle.load(open(COCO, "rb"))
    with Pool(workers) as p:
        ckf = p.map(keyform, list(cm["smiles"]), chunksize=500)
    coco_f = pd.Series([f for _, f in ckf if f])
    universe = pd.concat([st.formula.dropna(), coco_f]).value_counts()
    st["n_same_formula"] = st.formula.map(universe).fillna(0).astype(int)
    print(f"formula universe built ({time.time()-t0:.0f}s)", flush=True)
    st.drop(columns=["primary_lib"]).to_parquet(os.path.join(OUT, "structures.parquet"), index=False)

    np_ik = set(meta.loc[meta.ingest_lib == "enveda-np-examples", "inchikey14"])
    npp = st[st.ik14.isin(np_ik)].assign(leaked_in_fpnet_full1=True)
    npp.to_csv(os.path.join(OUT, "np_panel.csv"), index=False)

    c2 = st[(st.fold == 0) & st.libs.str.split("|").map(lambda l: bool(set(l) & NP_LIBS))
            & ~st.libs.str.contains("enveda") & (st.n_test_adduct > 0) & ~st.ik14.isin(np_ik)]
    c2 = c2.sample(min(C2_MAX, len(c2)), random_state=SEED)
    c2.to_csv(os.path.join(OUT, "class2_proxy.csv"), index=False)
    sf = c2[c2.n_same_formula >= SF_MIN]
    sf.to_csv(os.path.join(OUT, "same_formula_panel.csv"), index=False)

    print("\nfold sizes (structures):", st.fold.value_counts().sort_index().to_dict())
    print("np_panel", len(npp), "| class2_proxy", len(c2), "| same_formula_panel", len(sf),
          f"(n_same_formula median {int(sf.n_same_formula.median()) if len(sf) else 0})")
    print("class2_proxy libraries:", c2.libs.str.split("|").explode().value_counts().head(8).to_dict())
    print(f"done {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
