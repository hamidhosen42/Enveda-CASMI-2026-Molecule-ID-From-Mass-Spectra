"""analogkit: our own analog channel for CASMI26 (MIT licence, written from scratch for this team).

Idea (generic, from the spectral-networking literature, e.g. GNPS molecular networking / modified cosine,
Watrous et al. 2012; biotransformation-based analog enumeration, e.g. BioTransformer, Djoumbou-Feunang 2019):
a query spectrum whose structure is not in the library often has a library *neighbour* whose spectrum matches
after shifting by the precursor-mass difference. If that difference equals a common natural-product
biotransformation (hydroxylation, methylation, glycosylation, ...), applying the transformation to the
neighbour's structure proposes candidates for the query. A learned ranker orders those candidates.

Inputs: competition train.parquet only (enveda-180 synthetic library excluded). No test labels are used.
Identity everywhere = the metric key (stereo removed, tautomer canonical, InChIKey first block).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem, rdMolDescriptors
from rdkit.Chem.Descriptors import ExactMolWt
from rdkit.Chem.MolStandardize import rdMolStandardize

RDLogger.DisableLog("rdApp.*")

PROTON = 1.007276
ADDUCT_SHIFT = {  # precursor m/z = M + shift (singly charged)
    "[M+H]+": PROTON, "[M+Na]+": 22.989218, "[M+K]+": 38.963158, "[M+NH4]+": 18.033823,
    "[M-H2O+H]+": PROTON - 18.010565, "[M-2H2O+H]+": PROTON - 2 * 18.010565,
    "[M-H]-": -PROTON, "[M-H2O-H]-": -PROTON - 18.010565, "[M+CH2O2-H]-": 46.005479 - PROTON,
    "[M+Cl]-": 34.969402 + 0.000549,
}
N_PEAKS = 30          # peaks kept per spectrum (most intense, below precursor - 0.5)
MZ_TOL = 0.01         # fragment matching tolerance (Da)
PREC_TOL = 0.01       # precursor tolerance when looking up neighbours (Da)
MIN_COS = 0.5         # neighbour acceptance: modified cosine
MIN_MATCHED = 4       # neighbour acceptance: matched peaks
MAX_NB = 8            # neighbour structures kept per query
MAX_PRODUCTS = 300    # cap on products per (neighbour, edit path)

_TAUT = rdMolStandardize.TautomerEnumerator()
_TAUT.SetMaxTautomers(200)
_TAUT.SetMaxTransforms(200)


# ------------------------------------------------------------------ identity
def metric_key(smiles: str) -> str | None:
    """Competition identity: remove stereo, canonical tautomer, InChIKey first block."""
    m = Chem.MolFromSmiles(smiles) if smiles else None
    if m is None:
        return None
    try:
        Chem.RemoveStereochemistry(m)
        m = _TAUT.Canonicalize(m)
        k = Chem.MolToInchiKey(m)
        return k[:14] if k else None
    except Exception:  # noqa: BLE001
        return None


def neutral_mass(smiles: str) -> float:
    m = Chem.MolFromSmiles(smiles) if smiles else None
    return float(ExactMolWt(m)) if m is not None else float("nan")


# ------------------------------------------------------------------ spectra
def clean_peaks(mzs, its, prec):
    """Keep peaks below precursor-0.5, the N_PEAKS most intense; sqrt intensities, unit norm."""
    mz = np.asarray(mzs, np.float64)
    it = np.asarray(its, np.float64)
    ok = (mz < prec - 0.5) & (it > 0)
    mz, it = mz[ok], it[ok]
    if len(mz) > N_PEAKS:
        top = np.argpartition(-it, N_PEAKS)[:N_PEAKS]
        mz, it = mz[top], it[top]
    o = np.argsort(mz)
    mz, it = mz[o], np.sqrt(it[o])
    n = np.linalg.norm(it)
    return mz, (it / n if n > 0 else it)


def modified_cosine(mz_a, it_a, mz_b, it_b, shift, tol=MZ_TOL):
    """Greedy one-to-one peak matching allowing either a direct match or a match shifted by `shift`
    (= prec_a - prec_b). Returns (score, n_matched)."""
    if len(mz_a) == 0 or len(mz_b) == 0:
        return 0.0, 0
    pairs = []
    for off in (0.0, shift):
        j0 = 0
        for i in range(len(mz_a)):
            target = mz_a[i] - off
            while j0 < len(mz_b) and mz_b[j0] < target - tol:
                j0 += 1
            j = j0
            while j < len(mz_b) and mz_b[j] <= target + tol:
                pairs.append((it_a[i] * it_b[j], i, j))
                j += 1
    if not pairs:
        return 0.0, 0
    pairs.sort(key=lambda x: -x[0])
    used_a, used_b, s, n = set(), set(), 0.0, 0
    for p, i, j in pairs:
        if i in used_a or j in used_b:
            continue
        used_a.add(i); used_b.add(j); s += p; n += 1
    return float(s), n


# ------------------------------------------------------------------ biotransformations (own list)
# (name, reaction SMARTS) - each applied at every matching site; reverse edits remove a group.
EDITS_FWD = [
    ("OH_arom", "[cH:1]>>[c:1]O"),
    ("OH_aliph", "[CX4;!H0;!$(C[O,N,S]):1]>>[C:1]O"),
    ("OMe", "[OX2H1:1][#6:2]>>[#6:2][O:1]C"),
    ("NMe", "[NX3;H1,H2;!$(NC=O):1]>>[N:1]C"),
    ("Glc_O", "[OX2H1:1][#6:2]>>[#6:2][O:1]C1OC(CO)C(O)C(O)C1O"),
    ("Pen_O", "[OX2H1:1][#6:2]>>[#6:2][O:1]C1OCC(O)C(O)C1O"),
    ("dHex_O", "[OX2H1:1][#6:2]>>[#6:2][O:1]C1OC(C)C(O)C(O)C1O"),
    ("GlcA_O", "[OX2H1:1][#6:2]>>[#6:2][O:1]C1OC(C(=O)O)C(O)C(O)C1O"),
    ("Ac_O", "[OX2H1:1][#6:2]>>[#6:2][O:1]C(C)=O"),
    ("Mal_O", "[OX2H1:1][#6:2]>>[#6:2][O:1]C(=O)CC(=O)O"),
    ("SO3_O", "[OX2H1:1][#6:2]>>[#6:2][O:1]S(=O)(=O)O"),
    ("Prenyl_c", "[cH:1]>>[c:1]CC=C(C)C"),
    ("Prenyl_O", "[OX2H1:1][c:2]>>[c:2][O:1]CC=C(C)C"),
    ("Glc_C", "[cH:1]>>[c:1]C1OC(CO)C(O)C(O)C1O"),
    ("Caf_O", "[OX2H1:1][#6:2]>>[#6:2][O:1]C(=O)C=Cc1ccc(O)c(O)c1"),
    ("Cou_O", "[OX2H1:1][#6:2]>>[#6:2][O:1]C(=O)C=Cc1ccc(O)cc1"),
    ("Fer_O", "[OX2H1:1][#6:2]>>[#6:2][O:1]C(=O)C=Cc1ccc(O)c(OC)c1"),
    ("Gal_O", "[OX2H1:1][#6:2]>>[#6:2][O:1]C(=O)c1cc(O)c(O)c(O)c1"),
    ("H2O_add", "[C:1]=[C:2]>>[C:1](O)[C:2]"),
    ("H2_red", "[C:1]=[C:2]>>[C:1][C:2]"),
    ("H2_ox", "[CX4;!H0:1][CX4;!H0:2]>>[C:1]=[C:2]"),
]
EDITS_REV = [
    ("-OMe", "[#6:2][OX2:1][CH3]>>[#6:2][O:1]"),
    ("-NMe", "[NX3:1][CH3]>>[N:1]"),
    ("-OH", "[#6:1][OX2H1]>>[#6:1]"),
    ("-Hex_O", "[#6:2][O:1][C;R1]1[O;R1][C;R1](CO)[C;R1](O)[C;R1](O)[C;R1]1O>>[#6:2][O:1]"),
    ("-Pen_O", "[#6:2][O:1][C;R1]1[O;R1][CH2;R1][C;R1](O)[C;R1](O)[C;R1]1O>>[#6:2][O:1]"),
    ("-dHex_O", "[#6:2][O:1][C;R1]1[O;R1][C;R1]([CH3])[C;R1](O)[C;R1](O)[C;R1]1O>>[#6:2][O:1]"),
    ("-Ac_O", "[#6:2][O:1]C(=O)[CH3]>>[#6:2][O:1]"),
    ("-SO3_O", "[#6:2][O:1]S(=O)(=O)[OH]>>[#6:2][O:1]"),
    ("-Prenyl", "[c:1][CH2][CH]=C([CH3])[CH3]>>[c:1]"),
    ("-Caf_O", "[#6:2][O:1]C(=O)[CH]=[CH]c1ccc(O)c(O)c1>>[#6:2][O:1]"),
    ("-Cou_O", "[#6:2][O:1]C(=O)[CH]=[CH]c1[cH][cH]c([OH])[cH][cH]1>>[#6:2][O:1]"),
    ("-Fer_O", "[#6:2][O:1]C(=O)[CH]=[CH]c1ccc(O)c(O[CH3])c1>>[#6:2][O:1]"),
    ("-Gal_O", "[#6:2][O:1]C(=O)c1cc(O)c(O)c(O)c1>>[#6:2][O:1]"),
    ("-GlcA_O", "[#6:2][O:1][C;R1]1[O;R1][C;R1](C(=O)O)[C;R1](O)[C;R1](O)[C;R1]1O>>[#6:2][O:1]"),
    ("-H2O", "[CX4;!H0:1][CX4:2][OX2H1]>>[C:1]=[C:2]"),
]
EDITS = [(n, AllChem.ReactionFromSmarts(s)) for n, s in EDITS_FWD + EDITS_REV]
EDIT_NAMES = [n for n, _ in EDITS]


def _edit_delta(name: str) -> float:
    """Neutral mass change of an edit, measured on a probe molecule."""
    probes = ["OC1=CC=C(C=C1)CC(O)C=CCN", "COc1ccc(CC(O)CCC)cc1O", "CC(=O)OC1C(O)C(O)C(OC2OC(CO)C(O)C(O)C2O)CC1OS(=O)(=O)O",
              "CN(C)CCc1ccccc1", "OC1C(O)C(O)C(OC2OCC(O)C(O)C2O)C(O)C1OC1OC(C)C(O)C(O)C1O",
              "CC(C)=CCc1cc(O)ccc1OC(=O)C=Cc1ccc(O)c(O)c1", "OCC(OC(=O)C=Cc1ccc(O)cc1)COC(=O)C=Cc1ccc(O)c(OC)c1",
              "OCC(OC(=O)c1cc(O)c(O)c(O)c1)CO", "OCCOC1OC(C(=O)O)C(O)C(O)C1O"]
    rxn = dict(EDITS)[name]
    for p in probes:
        m = Chem.MolFromSmiles(p)
        for prods in rxn.RunReactants((m,)):
            q = prods[0]
            try:
                Chem.SanitizeMol(q)
                return round(ExactMolWt(q) - ExactMolWt(m), 5)
            except Exception:  # noqa: BLE001
                continue
    raise ValueError(f"no probe for edit {name}")


EDIT_DELTA = {n: _edit_delta(n) for n in EDIT_NAMES}


def edit_paths(delta: float, tol: float = 0.006, max_steps: int = 2):
    """Edit sequences (length 1..max_steps, order-free) whose summed mass change matches delta."""
    out = [(n,) for n in EDIT_NAMES if abs(EDIT_DELTA[n] - delta) <= tol]
    if max_steps >= 2:
        for i, a in enumerate(EDIT_NAMES):
            for b in EDIT_NAMES[i:]:
                if abs(EDIT_DELTA[a] + EDIT_DELTA[b] - delta) <= tol:
                    out.append((a, b))
    return out


ALL_DELTAS = sorted({round(EDIT_DELTA[a], 4) for a in EDIT_NAMES}
                    | {round(EDIT_DELTA[a] + EDIT_DELTA[b], 4) for i, a in enumerate(EDIT_NAMES) for b in EDIT_NAMES[i:]})


def apply_edit(smiles_set, name):
    rxn = dict(EDITS)[name]
    out = set()
    for s in smiles_set:
        m = Chem.MolFromSmiles(s)
        if m is None:
            continue
        for prods in rxn.RunReactants((m,)):
            q = prods[0]
            try:
                Chem.SanitizeMol(q)
                out.add(Chem.MolToSmiles(q))
            except Exception:  # noqa: BLE001
                continue
            if len(out) >= MAX_PRODUCTS:
                return out
    return out


def generate(smiles: str, path) -> set:
    cur = {smiles}
    for name in path:
        cur = apply_edit(cur, name)
        if not cur:
            break
    return cur


# ------------------------------------------------------------------ fragment explanation (own, 1-bond cleavages)
def fragment_masses(smiles: str):
    """Neutral masses of the two pieces of every acyclic single-bond cleavage + whole molecule."""
    m = Chem.MolFromSmiles(smiles)
    if m is None:
        return None
    m = Chem.AddHs(m)
    pt = Chem.GetPeriodicTable()
    am = np.array([pt.GetMostCommonIsotopeMass(a.GetAtomicNum()) for a in m.GetAtoms()])
    out = {round(float(am.sum()), 4)}
    for b in m.GetBonds():
        if b.IsInRing() or b.GetBondType() != Chem.BondType.SINGLE:
            continue
        if b.GetBeginAtom().GetAtomicNum() == 1 or b.GetEndAtom().GetAtomicNum() == 1:
            continue
        frag = Chem.FragmentOnBonds(m, [b.GetIdx()], addDummies=False)
        for idx in Chem.GetMolFrags(frag, asMols=False, sanitizeFrags=False):
            out.add(round(float(am[list(idx)].sum()), 4))
    return np.array(sorted(out))


def explained_intensity(frag_masses, mz, it, adduct, tol=MZ_TOL):
    """Share of (squared, unit-norm) intensity explained by fragment + carrier with -2..+2 H shifts."""
    if frag_masses is None or len(mz) == 0:
        return float("nan")
    carrier = PROTON if adduct.endswith("+") else -PROTON
    ions = (frag_masses[:, None] + carrier + 1.007825 * np.arange(-2, 3)[None, :]).ravel()
    ions.sort()
    idx = np.searchsorted(ions, mz)
    lo = np.abs(mz - ions[np.clip(idx - 1, 0, len(ions) - 1)])
    hi = np.abs(mz - ions[np.clip(idx, 0, len(ions) - 1)])
    hit = np.minimum(lo, hi) <= tol
    w = it ** 2
    return float(w[hit].sum() / w.sum()) if w.sum() > 0 else float("nan")


# ------------------------------------------------------------------ library
@dataclass
class Library:
    prec: np.ndarray
    sid: np.ndarray          # structure index per spectrum
    adduct: np.ndarray       # adduct string per spectrum
    off: np.ndarray
    mz: np.ndarray
    it: np.ndarray
    structs: pd.DataFrame    # key, smiles, mass, group

    def peaks(self, r):
        return self.mz[self.off[r]:self.off[r + 1]], self.it[self.off[r]:self.off[r + 1]]

    def index(self):
        self.by_add = {}
        for a in np.unique(self.adduct):
            rows = np.where(self.adduct == a)[0]
            rows = rows[np.argsort(self.prec[rows])]
            self.by_add[a] = (rows, self.prec[rows])
        return self


def build_library(df: pd.DataFrame) -> Library:
    """df columns: smiles, adduct, precursor_mz, ms2_mzs, ms2_normalized_intensities (one row per spectrum)."""
    keys, smis, prec, sid, add, off, mzl, itl = {}, [], [], [], [], [0], [], []
    kcache = {}
    for r in df.itertuples(index=False):
        if r.adduct not in ADDUCT_SHIFT:
            continue
        k = kcache.get(r.smiles)
        if k is None:
            k = kcache[r.smiles] = metric_key(r.smiles) or ""
        if not k:
            continue
        mz, it = clean_peaks(r.ms2_mzs, r.ms2_normalized_intensities, r.precursor_mz)
        if len(mz) < 3:
            continue
        s = keys.get(k)
        if s is None:
            s = keys[k] = len(keys)
            smis.append(r.smiles)
        prec.append(float(r.precursor_mz)); sid.append(s); add.append(r.adduct)
        mzl.append(mz); itl.append(it); off.append(off[-1] + len(mz))
    st = pd.DataFrame({"key": list(keys), "smiles": smis})
    st["mass"] = [neutral_mass(s) for s in st.smiles]
    return Library(np.array(prec), np.array(sid, np.int32), np.array(add, dtype=object), np.array(off, np.int64),
                   np.concatenate(mzl), np.concatenate(itl), st).index()


# ------------------------------------------------------------------ query -> neighbours -> candidates -> features
def neighbours(lib: Library, q, exclude: set):
    """q: list of (adduct, prec, mz, it). Returns [(sid, cos, n, delta)] best first; structures in `exclude`
    (structure indices) are never returned."""
    best = {}
    smass = lib.structs.mass.to_numpy()
    for adduct, p, qm, qi in q:
        if adduct not in lib.by_add:
            continue
        m_q = p - ADDUCT_SHIFT[adduct]
        rows, precs = lib.by_add[adduct]
        for d in ALL_DELTAS:
            lo, hi = np.searchsorted(precs, [p - d - PREC_TOL, p - d + PREC_TOL])
            for r in rows[lo:hi]:
                s = int(lib.sid[r])
                if s in exclude or abs((m_q - smass[s]) - d) > 0.006:
                    continue
                lm, li = lib.peaks(r)
                c, n = modified_cosine(qm, qi, lm, li, p - lib.prec[r])
                if n >= MIN_MATCHED and c >= MIN_COS and c > best.get(s, (0,))[0]:
                    best[s] = (c, n, m_q - smass[s])
    return [(s, *v) for s, v in sorted(best.items(), key=lambda kv: -kv[1][0])[:MAX_NB]]


def candidates(lib: Library, nbs, kcache: dict):
    rows = []
    for rank, (s, c, n, d) in enumerate(nbs):
        for path in edit_paths(d):
            prods = generate(lib.structs.smiles.iat[s], path)
            for smi in prods:
                k = kcache.get(smi)
                if k is None:
                    k = kcache[smi] = metric_key(smi) or ""
                if k and k != lib.structs.key.iat[s]:
                    rows.append((k, smi, rank, c, n, s, "+".join(path), len(path), len(prods)))
    return pd.DataFrame(rows, columns=["cand_key", "cand_smiles", "nb_rank", "nb_cos", "nb_matched", "nb_sid",
                                       "edit_path", "steps", "n_sites"])


FEATURES = ["nb_cos_max", "nb_cos_sum", "nb_count", "nb_rank_min", "nb_matched_max", "steps_min", "n_sites_min",
            "frag_mean", "frag_rank", "frag_gap", "heavy_atoms", "n_cands", "cos_gap", "edit_code"]


def features(cands: pd.DataFrame, q, fcache: dict) -> pd.DataFrame:
    g = cands.groupby("cand_key")
    f = g.agg(cand_smiles=("cand_smiles", "first"), nb_cos_max=("nb_cos", "max"), nb_cos_sum=("nb_cos", "sum"),
              nb_count=("nb_sid", "nunique"), nb_rank_min=("nb_rank", "min"), nb_matched_max=("nb_matched", "max"),
              steps_min=("steps", "min"), n_sites_min=("n_sites", "min"), edit_path=("edit_path", "first")).reset_index()
    fr = []
    for s in f.cand_smiles:
        fm = fcache.get(s)
        if fm is None:
            fm = fcache[s] = fragment_masses(s)
        vals = [explained_intensity(fm, m, i, a) for a, p, m, i in q]
        vals = [v for v in vals if v == v]
        fr.append(float(np.mean(vals)) if vals else np.nan)
    f["frag_mean"] = fr
    f["frag_rank"] = f.frag_mean.rank(ascending=False)
    f["frag_gap"] = f.frag_mean - f.frag_mean.max()
    f["heavy_atoms"] = [Chem.MolFromSmiles(s).GetNumHeavyAtoms() for s in f.cand_smiles]
    f["n_cands"] = len(f)
    f["cos_gap"] = f.nb_cos_max - f.nb_cos_max.max()
    f["edit_code"] = pd.Categorical(f.edit_path.str.split("+").str[0], categories=EDIT_NAMES).codes
    return f
