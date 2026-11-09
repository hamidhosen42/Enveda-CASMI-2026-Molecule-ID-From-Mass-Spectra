"""R1 replay panel: labelled queries the pipeline's models never saw, in the hidden-test format.

Structures: the E-C new-library keys (MassBank 2026.03 open records + GNPS CC0 2026-10-22) whose metric key is NOT in
train.parquet, so no model, library or prior of the pipeline was fitted on them (honest class 2 / class 3 cases).
Spectra: the raw records (all peaks, base peak = 1), adduct mapped to the 7 test adducts, precursor within 10 ppm of
the structure's exact mass, >= 5 peaks; at most 5 spectra per molecule ([M+H]+ / [M-H]- first, distinct CE).
Selection: every key in the main pool or COCONUT, then a seeded random fill up to N molecules.

R2 (default): only CHNOPS + halogens, and the molecule's neutral mass matched to the visible test's mass deciles
(equal count per decile; pool / COCONUT keys first inside each decile). R1 (heavier, median 404 Da vs 328) ran the ICE
stage past its 5400 s budget, which the frozen pipeline's final pass rejects.

usage: python build_replay.py [N=300] [TAG=R2]
 -> work/rp/panel/replay_test.parquet + replay_sample_submission.csv   (the Kaggle dataset; no structures in it)
 -> work/rp/out/truth.parquet                            (local only: molecule_id -> key, smiles, flags)
"""
import os, re, sys, hashlib
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
LIBS = os.path.join(PROJ, "external", "libs")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
TAG = sys.argv[2] if len(sys.argv) > 2 else "R2"
PANEL, OUT = os.path.join(HERE, "panel"), os.path.join(HERE, "out")
os.makedirs(PANEL, exist_ok=True); os.makedirs(OUT, exist_ok=True)

ADDUCT = {"[M+H]+": "[M+H]+", "M+H": "[M+H]+", "[M+H]1+": "[M+H]+",
          "[M-H]-": "[M-H]-", "M-H": "[M-H]-", "[M-H]1-": "[M-H]-",
          "[M+Na]+": "[M+Na]+", "M+Na": "[M+Na]+",
          "[M+NH4]+": "[M+NH4]+", "M+NH4": "[M+NH4]+",
          "[M+K]+": "[M+K]+", "M+K": "[M+K]+",
          "[M+Cl]-": "[M+Cl]-", "M+Cl": "[M+Cl]-",
          "[M+FA]-": "[M+CH2O2-H]-", "M+FA": "[M+CH2O2-H]-", "[M+HCOO]-": "[M+CH2O2-H]-", "M+HCOO": "[M+CH2O2-H]-",
          "[M+FA-H]-": "[M+CH2O2-H]-", "M+FA-H": "[M+CH2O2-H]-", "[M+CH2O2-H]-": "[M+CH2O2-H]-"}
DELTA = {"[M+H]+": 1.007276, "[M-H]-": -1.007276, "[M+Na]+": 22.989218, "[M+NH4]+": 18.033823,
         "[M+K]+": 38.963158, "[M+Cl]-": 34.969402, "[M+CH2O2-H]-": 44.998201}
MODE = {a: ("positive" if a.endswith("+") else "negative") for a in DELTA}


def ce_ev(s):
    """'40', '20 eV', '10-40 eV' -> [floats]; '%', 'NCE', 'nominal', ramps in % -> None."""
    if s is None or (isinstance(s, float) and np.isnan(s)):
        return None, "", "unknown"
    s = str(s).strip()
    if not s or "%" in s or "nce" in s.lower() or "nominal" in s.lower():
        return None, s, ("NCE" if s else "unknown")
    v = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
    if not v or not re.fullmatch(r"[\d.\s,\-eVv()HCDhcdramp]*", s):
        return None, s, "unknown"
    return v, s, "eV"


def exact_mass(smi):
    from rdkit import Chem, RDLogger
    from rdkit.Chem.Descriptors import ExactMolWt
    from rdkit.Chem.MolStandardize import rdMolStandardize
    RDLogger.DisableLog("rdApp.*")
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return np.nan
    m = rdMolStandardize.FragmentParent(m)
    if Chem.GetFormalCharge(m) != 0:
        return np.nan
    return ExactMolWt(m)


def main():
    refs = pd.read_parquet(os.path.join(OUT, "..", "..", "ec", "out", "refs.parquet"),
                           columns=["src", "ref_id", "key", "smiles_canonical", "in_train"])
    new = refs[~refs.in_train]
    want = set(new.ref_id.astype(str))
    mb = pd.read_parquet(os.path.join(LIBS, "massbank_open_spectra.parquet"),
                         columns=["accession", "precursor_type", "precursor_mz", "ion_mode", "collision_energy", "instrument_type", "mz", "intensity"])
    mb = mb[mb.accession.astype(str).isin(want)]
    mb = pd.DataFrame(dict(src="massbank", ref_id=mb.accession.astype(str), adduct_raw=mb.precursor_type.astype(str), prec=mb.precursor_mz.astype(float),
                           ce=mb.collision_energy, instrument=mb.instrument_type.astype(str), mz=mb.mz, it=mb.intensity))
    g = pd.read_parquet(os.path.join(LIBS, "gnps_community_spectra.parquet"),
                        columns=["spectrum_id", "adduct", "precursor_mz", "instrument", "mz", "intensity"])
    g = g[g.spectrum_id.astype(str).isin(want)]
    g = pd.DataFrame(dict(src="gnps", ref_id=g.spectrum_id.astype(str), adduct_raw=g.adduct.astype(str),
                          prec=pd.to_numeric(g.precursor_mz, errors="coerce"), ce=None, instrument=g.instrument.astype(str), mz=g.mz, it=g.intensity))
    R = pd.concat([mb, g], ignore_index=True).merge(new[["ref_id", "key", "smiles_canonical"]].drop_duplicates("ref_id"), on="ref_id")
    R["adduct"] = R.adduct_raw.str.strip().map(ADDUCT)
    R = R[R.adduct.notna() & R.prec.notna()].copy()
    em = {s: exact_mass(s) for s in R.smiles_canonical.unique()}
    R["exact"] = R.smiles_canonical.map(em)
    R["ppm"] = (R.prec - (R.exact + R.adduct.map(DELTA))) / R.prec * 1e6
    R = R[R.ppm.abs() <= 10].copy()
    mzs, its = [], []
    for a, b, p in zip(R.mz, R.it, R.prec):
        a = np.asarray(a, np.float64); b = np.asarray(b, np.float64)
        ok = np.isfinite(a) & np.isfinite(b) & (b > 0) & (a > 0)
        a, b = a[ok], b[ok]; o = np.argsort(a); a, b = a[o], b[o]
        mzs.append(a); its.append(b / b.max() if len(b) else b)
    R["mz"], R["it"] = mzs, its
    R = R[R.mz.map(len) >= 5].copy()
    R["ce_ev"], R["ce_orig"], R["ce_units"] = zip(*R.ce.map(ce_ev))
    # every query needs a numeric CE (engine 2 feeds ce/100 to its nets; NaN would void the molecule):
    # NCE -> eV by the usual HCD rule (eV ~ NCE * m/z / 500), unknown -> 30 eV
    def _fill(v, orig, units, prec):
        if v is not None:
            return v
        n = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str(orig))] if units == "NCE" else []
        return [round(x * prec / 500.0, 1) for x in n] if n else [30.0]
    R["ce_ev"] = [_fill(v, o, u, p) for v, o, u, p in zip(R.ce_ev, R.ce_orig, R.ce_units, R.prec)]
    R["pri"] = R.adduct.map({"[M+H]+": 0, "[M-H]-": 0}).fillna(1)
    R["ce_tag"] = R.ce_orig.astype(str)
    R = R.sort_values(["key", "pri", "src", "ref_id"]).drop_duplicates(["key", "adduct", "ce_tag"])
    R = R.groupby("key", group_keys=False).head(5)

    pool = pd.read_parquet(os.path.join(PROJ, "external/datasets/ahmedberatozer__casmi26-v2-pool/pool_meta.parquet"), columns=["key"])
    coco = pd.read_parquet(os.path.join(PROJ, "external/datasets/dariushafshar__casmi26-coconut-scorer-keys-rdkit-2026-03-3/coconut_casmi26_scorer_keys.parquet"),
                           columns=["scorer_inchikey14_rdkit_2026_03_3"])
    in_pool, in_coco = set(pool.key.str[:14]), set(coco.scorer_inchikey14_rdkit_2026_03_3.astype(str))
    keys = pd.DataFrame(dict(key=sorted(R.key.unique())))
    keys["in_pool"] = keys.key.isin(in_pool); keys["in_coconut"] = keys.key.isin(in_coco)
    if TAG == "R1":
        pri = keys[keys.in_pool | keys.in_coconut]
        rest = keys[~(keys.in_pool | keys.in_coconut)].sample(frac=1.0, random_state=0)
        sel = pd.concat([pri, rest]).head(N).reset_index(drop=True)
    else:
        smi = R.drop_duplicates("key").set_index("key").smiles_canonical
        keys["nm"] = keys.key.map(R.drop_duplicates("key").set_index("key").exact)
        ok_el = set("C H N O S P F Cl Br I".split())
        from rdkit import Chem
        def _els(s):
            m = Chem.MolFromSmiles(s)
            return m is not None and {a.GetSymbol() for a in m.GetAtoms()} <= ok_el and Chem.GetFormalCharge(m) == 0
        keys = keys[keys.key.map(smi).map(_els)].copy()
        if TAG == "R3":                                    # only queries whose answer the pipeline's candidate pools can hold
            keys = keys[(keys.in_pool | keys.in_coconut) & (keys.nm <= 600)]
            sel = keys.sample(frac=1.0, random_state=0).head(N)[["key", "in_pool", "in_coconut"]].reset_index(drop=True)
            print("R3 keys", len(sel))
        if TAG == "R2":
            ref = pd.read_parquet(os.path.join(PROJ, "data", "test.parquet"), columns=["molecule_id", "precursor_mz", "adduct"])
            ref_nm = (ref.precursor_mz - ref.adduct.map(DELTA)).groupby(ref.molecule_id).median()
            edges = np.quantile(ref_nm, np.linspace(0, 1, 11)); edges[0], edges[-1] = edges[0] - 1, edges[-1] + 1
            keys["bin"] = pd.cut(keys.nm, edges, labels=False)
            keys = keys[keys.bin.notna()].sample(frac=1.0, random_state=0)
            keys["p"] = ~(keys.in_pool | keys.in_coconut)
            keys = keys.sort_values(["bin", "p"], kind="stable")
            print("available per mass decile", keys.groupby("bin").size().to_dict())
            sel = keys.groupby("bin", group_keys=False).head(int(np.ceil(N / 10)))
            sel = sel.sample(frac=1.0, random_state=2).head(N)[["key", "in_pool", "in_coconut"]].reset_index(drop=True)
    rng = np.random.default_rng(20261107)
    sel["molecule_id"] = ["r_" + hashlib.md5(f"{k}{rng.random()}".encode()).hexdigest()[:6] for k in sel.key]
    assert sel.molecule_id.is_unique
    R = R.merge(sel[["key", "molecule_id"]], on="key")
    R["spectrum_id"] = ["s_" + hashlib.md5(f"{r}{rng.random()}".encode()).hexdigest()[:8] for r in R.ref_id]
    R = R.sample(frac=1.0, random_state=1).sort_values("molecule_id", kind="stable")
    test = pd.DataFrame(dict(molecule_id=R.molecule_id.values, spectrum_id=R.spectrum_id.values,
                             ms2_mzs=[np.asarray(x, np.float64) for x in R.mz], ms2_normalized_intensities=[np.asarray(x, np.float64) for x in R.it],
                             base_peak_intensity=np.nan, adduct=R.adduct.values, ionization_mode=R.adduct.map(MODE).values,
                             instrument_type=R.instrument.values, precursor_mz=R.prec.values.astype(np.float64),
                             collision_energy_orig=R.ce_orig.astype(str).values,
                             collision_energy_ev=[np.asarray(v, np.float64) for v in R.ce_ev],
                             collision_energy_orig_units=R.ce_units.values))
    ref = pd.read_parquet(os.path.join(PROJ, "data", "test.parquet"))
    test = test[ref.columns]
    test.to_parquet(os.path.join(PANEL, "replay_test.parquet"), index=False)
    ids = test.molecule_id.drop_duplicates().tolist()
    pd.DataFrame(dict(molecule_id=ids, smiles=";".join(["CCO"] * 25))).to_csv(os.path.join(PANEL, "replay_sample_submission.csv"), index=False)
    truth = sel.merge(R.groupby("molecule_id").agg(n_spec=("spectrum_id", "size"), src=("src", "first"),
                                                     adducts=("adduct", lambda s: ",".join(sorted(set(s)))),
                                                     instrument=("instrument", "first"), smiles=("smiles_canonical", "first")).reset_index(), on="molecule_id")
    truth.to_parquet(os.path.join(OUT, "truth.parquet"), index=False)
    print("molecules", len(ids), "| spectra", len(test), "| per molecule", test.groupby("molecule_id").size().describe().round(2).to_dict())
    print("in pool", int(truth.in_pool.sum()), "| in COCONUT", int(truth.in_coconut.sum()), "| src", truth.src.value_counts().to_dict())
    print(test.adduct.value_counts().to_dict()); print(test.collision_energy_orig_units.value_counts().to_dict())
    print(truth.instrument.value_counts().head(8).to_dict())
    import json, datetime
    sha = hashlib.sha256(open(os.path.join(PANEL, "replay_test.parquet"), "rb").read()).hexdigest()
    json.dump(dict(panel=f"{TAG}_newlib_not_in_train" + {"R1": "", "R2": "_massmatched", "R3": "_pool_le600"}[TAG], molecules=len(ids), test_sha256=sha,
                   built=datetime.date.today().isoformat(), ce="NCE->eV (NCE*mz/500), unknown->30 eV"),
              open(os.path.join(PANEL, "REPLAY.json"), "w"), indent=1)
    nm = (test.precursor_mz - test.adduct.map(DELTA)).groupby(test.molecule_id).median()
    print("panel mass q", nm.quantile([.1, .25, .5, .75, .9]).round(0).tolist(), "| sha", sha[:16])


if __name__ == "__main__":
    main()
