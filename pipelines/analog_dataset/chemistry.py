"""Clean-room chemistry and natural-product biotransformation utilities.

Implements:
- Tautomer-canonical InChIKey14 (`metric_key`) matching the CASMI 2026 evaluation key.
- Adduct mass offsets for supported positive/negative MS/MS ionization adducts.
- Rule-based 1- and 2-step natural-product biotransformation candidate generation.
"""
from __future__ import annotations

import hashlib
import itertools
from dataclasses import dataclass

from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors
from rdkit.Chem.MolStandardize import rdMolStandardize

RDLogger.DisableLog("rdApp.*")

# Monoisotopic mass shifts from neutral molecule M to precursor ion m/z
ADDUCT_MASS_SHIFT: dict[str, float] = {
    "[M+H]+": 1.007276466812,
    "[M+NH4]+": 18.0338255538,
    "[M-H2O+H]+": -17.003288217,
    "[M-2H2O+H]+": -35.013852901,
    "[M+Na]+": 22.989220702,
    "[M+K]+": 38.9631581,
    "[M-H]-": -1.007276466812,
    "[M-H2O-H]-": -19.017841151,
    "[M+CH2O2-H]-": 44.998201,
    "[M+Cl]-": 34.96940126,
}

H_EXACT_MASS = 1.00782503207
MAX_PRODUCTS_PER_EDIT = 300
_TAUTOMER_ENUM = rdMolStandardize.TautomerEnumerator()


def canonical_keys(smiles: str) -> tuple[str | None, str | None, float | None, int | None]:
    """Return (ik14, tautomer_metric_key, exact_mass, heavy_atoms) for a SMILES string."""
    if not isinstance(smiles, str) or not smiles:
        return None, None, None, None
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or mol.GetNumAtoms() == 0:
        return None, None, None, None
    ik14 = Chem.MolToInchiKey(mol)[:14]
    exact_mass = float(Descriptors.ExactMolWt(mol))
    heavy_atoms = int(mol.GetNumHeavyAtoms())
    try:
        canon_mol = _TAUTOMER_ENUM.Canonicalize(mol)
        metric_key = Chem.MolToInchiKey(canon_mol)[:14]
    except Exception:
        metric_key = ik14
    return ik14, metric_key, exact_mass, heavy_atoms


def deterministic_fold(metric_key: str, n_folds: int = 5) -> int:
    """Deterministic fold assignment from tautomer-canonical metric_key."""
    digest = hashlib.sha256(metric_key.encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big") % n_folds


@dataclass(frozen=True)
class AttachRule:
    code: str
    group_smiles: str
    anchor_smarts: str


@dataclass(frozen=True)
class DetachRule:
    code: str
    substruct_smarts: str


_HEX = "C1OC(CO)C(O)C(O)C1O"
_PEN = "C1OCC(O)C(O)C1O"
_DHEX = "C1OC(C)C(O)C(O)C1O"
_GLCA = "C1OC(C(=O)O)C(O)C(O)C1O"

ATTACH_RULES: tuple[AttachRule, ...] = (
    AttachRule("+OH", "O", "[#6;!H0;!$([#6]=O);!$([#6]O)]"),
    AttachRule("+Me_O", "C", "[OX2H1]"),
    AttachRule("+Me_N", "C", "[NX3;!H0]"),
    AttachRule("+Me_Ar", "C", "[c;H1]"),
    AttachRule("+Me_C", "C", "[CX4;!H0]"),
    AttachRule("+OMe", "OC", "[c;H1]"),
    AttachRule("+Hex", _HEX, "[OX2H1]"),
    AttachRule("+C_Hex", _HEX, "[c;H1]"),
    AttachRule("+Pen", _PEN, "[OX2H1]"),
    AttachRule("+dHex", _DHEX, "[OX2H1]"),
    AttachRule("+GlcA", _GLCA, "[OX2H1]"),
    AttachRule("+Ac", "C(C)=O", "[OX2H1]"),
    AttachRule("+Mal", "C(=O)CC(=O)O", "[OX2H1]"),
    AttachRule("+Coum", "C(=O)C=Cc1ccc(O)cc1", "[OX2H1]"),
    AttachRule("+Caff", "C(=O)C=Cc1ccc(O)c(O)c1", "[OX2H1]"),
    AttachRule("+Fer", "C(=O)C=Cc1ccc(O)c(OC)c1", "[OX2H1]"),
    AttachRule("+Gall", "C(=O)c1cc(O)c(O)c(O)c1", "[OX2H1]"),
    AttachRule("+Prenyl", "CC=C(C)C", "[c;H1]"),
    AttachRule("+O_Prenyl", "CC=C(C)C", "[OX2H1]"),
    AttachRule("+SO3", "S(=O)(=O)O", "[OX2H1]"),
)

DETACH_RULES: tuple[DetachRule, ...] = (
    DetachRule("-OH", "[#6][OX2H1]"),
    DetachRule("-Me_O", "[OX2][CH3]"),
    DetachRule("-Me_N", "[NX3][CH3]"),
    DetachRule("-Me_Ar", "c[CH3]"),
    DetachRule("-Me_C", "[CX4][CH3]"),
    DetachRule("-OMe", "[#6][OX2][CH3]"),
    DetachRule("-Hex", "[OX2,c]-[CH1;R1]1O[CH1;R1]([CH2][OH])[CH1;R1]([OH])[CH1;R1]([OH])[CH1;R1]1[OH]"),
    DetachRule("-Pen", "[OX2]-[CH1;R1]1O[CH2;R1][CH1;R1]([OH])[CH1;R1]([OH])[CH1;R1]1[OH]"),
    DetachRule("-dHex", "[OX2]-[CH1;R1]1O[CH1;R1]([CH3])[CH1;R1]([OH])[CH1;R1]([OH])[CH1;R1]1[OH]"),
    DetachRule("-GlcA", "[OX2]-[CH1;R1]1O[CH1;R1](C(=O)[OH])[CH1;R1]([OH])[CH1;R1]([OH])[CH1;R1]1[OH]"),
    DetachRule("-Ac", "[OX2][CX3](=O)[CH3]"),
    DetachRule("-Mal", "[OX2][CX3](=O)[CH2][CX3](=O)[OH]"),
    DetachRule("-Coum", "[OX2][CX3](=O)C=Cc1ccc([OH])cc1"),
    DetachRule("-Caff", "[OX2][CX3](=O)C=Cc1ccc([OH])c([OH])c1"),
    DetachRule("-Fer", "[OX2][CX3](=O)C=Cc1ccc([OH])c(O[CH3])c1"),
    DetachRule("-Gall", "[OX2][CX3](=O)c1cc([OH])c([OH])c([OH])c1"),
    DetachRule("-Prenyl", "[c,O][CH2][CH]=C([CH3])[CH3]"),
    DetachRule("-SO3", "[OX2]S(=O)(=O)[OH]"),
)

_ATTACH_MAP = {r.code: r for r in ATTACH_RULES}
_ATTACH_PATTERNS = {r.code: Chem.MolFromSmarts(r.anchor_smarts) for r in ATTACH_RULES}
_ATTACH_FRAGS = {r.code: Chem.MolFromSmiles(r.group_smiles) for r in ATTACH_RULES}
_DETACH_PATTERNS = {r.code: Chem.MolFromSmarts(r.substruct_smarts) for r in DETACH_RULES}

_BOND_MASSES: dict[str, float] = {
    "+H2": 2.0 * H_EXACT_MASS,
    "-H2": -2.0 * H_EXACT_MASS,
    "+H2O": 18.010564684,
    "-H2O": -18.010564684,
    "+H2_CO": 2.0 * H_EXACT_MASS,
    "-H2_CO": -2.0 * H_EXACT_MASS,
    "+CH2_chain": 14.015650064,
    "-CH2_chain": -14.015650064,
}

# Build mass-delta table for every edit code
EDIT_DELTAS: dict[str, float] = {}
for _r in ATTACH_RULES:
    EDIT_DELTAS[_r.code] = float(Descriptors.ExactMolWt(_ATTACH_FRAGS[_r.code])) - 2.0 * H_EXACT_MASS
for _r in DETACH_RULES:
    _pos = "+" + _r.code[1:]
    EDIT_DELTAS[_r.code] = -EDIT_DELTAS[_pos]
EDIT_DELTAS.update(_BOND_MASSES)

MOVABLE_GROUPS = {
    "OH", "Me_O", "Me_Ar", "Me_C", "OMe", "Hex", "Pen", "dHex", "GlcA",
    "Ac", "Mal", "Coum", "Caff", "Fer", "Gall", "Prenyl", "SO3",
}

ALL_EDIT_CODES: tuple[str, ...] = tuple(EDIT_DELTAS.keys())


def _sanitize_smiles(rw: Chem.RWMol) -> str | None:
    try:
        mol = rw.GetMol()
        Chem.SanitizeMol(mol)
        smi = Chem.MolToSmiles(mol, canonical=True)
        return smi if smi and "." not in smi else None
    except Exception:
        return None


def _run_attach(mol: Chem.Mol, code: str) -> set[str]:
    frag = _ATTACH_FRAGS[code]
    pat = _ATTACH_PATTERNS[code]
    out: set[str] = set()
    n_parent = mol.GetNumAtoms()
    for (atom_idx,) in mol.GetSubstructMatches(pat, uniquify=True, maxMatches=200):
        rw = Chem.RWMol(Chem.CombineMols(mol, frag))
        anchor = rw.GetAtomWithIdx(atom_idx)
        anchor.SetNoImplicit(False)
        if anchor.GetNumExplicitHs() > 0:
            anchor.SetNumExplicitHs(anchor.GetNumExplicitHs() - 1)
        rw.AddBond(atom_idx, n_parent, Chem.BondType.SINGLE)
        smi = _sanitize_smiles(rw)
        if smi:
            out.add(smi)
    return out


def _run_detach(mol: Chem.Mol, code: str) -> set[str]:
    pat = _DETACH_PATTERNS[code]
    out: set[str] = set()
    for match in mol.GetSubstructMatches(pat, uniquify=True, maxMatches=200):
        rw = Chem.RWMol(mol)
        anchor = rw.GetAtomWithIdx(match[0])
        if anchor.GetIsAromatic() and anchor.GetSymbol() == "N":
            anchor.SetNumExplicitHs(anchor.GetNumExplicitHs() + 1)
        for idx in sorted(match[1:], reverse=True):
            rw.RemoveAtom(idx)
        smi = _sanitize_smiles(rw)
        if smi:
            out.add(smi)
    return out


def _run_bond_or_chain(mol: Chem.Mol, code: str) -> set[str]:
    out: set[str] = set()
    if code in ("+H2", "-H2", "+H2O", "-H2O"):
        for bond in mol.GetBonds():
            a1, a2 = bond.GetBeginAtom(), bond.GetEndAtom()
            if bond.GetIsAromatic() or a1.GetSymbol() != "C" or a2.GetSymbol() != "C":
                continue
            bt = bond.GetBondType()
            if code == "+H2" and bt == Chem.BondType.DOUBLE:
                rw = Chem.RWMol(mol)
                rw.GetBondWithIdx(bond.GetIdx()).SetBondType(Chem.BondType.SINGLE)
            elif code == "-H2" and bt == Chem.BondType.SINGLE and a1.GetTotalNumHs() > 0 and a2.GetTotalNumHs() > 0:
                rw = Chem.RWMol(mol)
                rw.GetBondWithIdx(bond.GetIdx()).SetBondType(Chem.BondType.DOUBLE)
            elif code == "+H2O" and bt == Chem.BondType.DOUBLE:
                rw = Chem.RWMol(mol)
                rw.GetBondWithIdx(bond.GetIdx()).SetBondType(Chem.BondType.SINGLE)
                o_idx = rw.AddAtom(Chem.Atom(8))
                rw.AddBond(a1.GetIdx(), o_idx, Chem.BondType.SINGLE)
            elif code == "-H2O" and bt == Chem.BondType.SINGLE and a2.GetTotalNumHs() > 0:
                hydroxyls = [nb for nb in a1.GetNeighbors() if nb.GetSymbol() == "O" and nb.GetTotalNumHs() == 1]
                if not hydroxyls:
                    continue
                rw = Chem.RWMol(mol)
                rw.GetBondWithIdx(bond.GetIdx()).SetBondType(Chem.BondType.DOUBLE)
                rw.RemoveAtom(hydroxyls[0].GetIdx())
            else:
                continue
            for atom in rw.GetAtoms():
                atom.SetNoImplicit(False)
                if not atom.GetIsAromatic():
                    atom.SetNumExplicitHs(0)
            smi = _sanitize_smiles(rw)
            if smi:
                out.add(smi)
    elif code in ("+H2_CO", "-H2_CO"):
        for bond in mol.GetBonds():
            a1, a2 = bond.GetBeginAtom(), bond.GetEndAtom()
            if a1.GetSymbol() == "O":
                a1, a2 = a2, a1
            if a1.GetSymbol() != "C" or a2.GetSymbol() != "O" or bond.GetIsAromatic():
                continue
            if (
                code == "+H2_CO"
                and bond.GetBondType() == Chem.BondType.DOUBLE
                and a2.GetDegree() == 1
                and not any(nb.GetSymbol() in ("O", "N") and nb.GetIdx() != a2.GetIdx() for nb in a1.GetNeighbors())
            ):
                rw = Chem.RWMol(mol)
                rw.GetBondWithIdx(bond.GetIdx()).SetBondType(Chem.BondType.SINGLE)
            elif (
                code == "-H2_CO"
                and bond.GetBondType() == Chem.BondType.SINGLE
                and a2.GetDegree() == 1
                and a2.GetTotalNumHs() == 1
                and a1.GetTotalNumHs() >= 1
                and not a1.GetIsAromatic()
            ):
                rw = Chem.RWMol(mol)
                rw.GetBondWithIdx(bond.GetIdx()).SetBondType(Chem.BondType.DOUBLE)
            else:
                continue
            for idx in (a1.GetIdx(), a2.GetIdx()):
                atom = rw.GetAtomWithIdx(idx)
                atom.SetNoImplicit(False)
                atom.SetNumExplicitHs(0)
            smi = _sanitize_smiles(rw)
            if smi:
                out.add(smi)
    elif code == "+CH2_chain":
        for bond in mol.GetBonds():
            a1, a2 = bond.GetBeginAtom(), bond.GetEndAtom()
            if (
                bond.GetBondType() != Chem.BondType.SINGLE
                or bond.IsInRing()
                or a1.GetSymbol() != "C"
                or a2.GetSymbol() != "C"
                or a1.GetIsAromatic()
                or a2.GetIsAromatic()
            ):
                continue
            rw = Chem.RWMol(mol)
            rw.RemoveBond(a1.GetIdx(), a2.GetIdx())
            c_idx = rw.AddAtom(Chem.Atom(6))
            rw.AddBond(a1.GetIdx(), c_idx, Chem.BondType.SINGLE)
            rw.AddBond(c_idx, a2.GetIdx(), Chem.BondType.SINGLE)
            smi = _sanitize_smiles(rw)
            if smi:
                out.add(smi)
    elif code == "-CH2_chain":
        for atom in mol.GetAtoms():
            if atom.GetSymbol() != "C" or atom.IsInRing() or atom.GetDegree() != 2 or atom.GetTotalNumHs() != 2:
                continue
            nbs = [nb.GetIdx() for nb in atom.GetNeighbors()]
            if any(mol.GetAtomWithIdx(n).GetSymbol() != "C" for n in nbs):
                continue
            rw = Chem.RWMol(mol)
            rw.AddBond(nbs[0], nbs[1], Chem.BondType.SINGLE)
            rw.RemoveAtom(atom.GetIdx())
            smi = _sanitize_smiles(rw)
            if smi:
                out.add(smi)
    return out


def apply_single_edit(smiles: str, code: str) -> set[str]:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return set()
    if code in _ATTACH_MAP:
        products = _run_attach(mol, code)
    elif code in _DETACH_PATTERNS:
        products = _run_detach(mol, code)
    else:
        products = _run_bond_or_chain(mol, code)
    if len(products) > MAX_PRODUCTS_PER_EDIT:
        products = set(sorted(products)[:MAX_PRODUCTS_PER_EDIT])
    return products


def apply_edit_sequence(smiles: str, path: tuple[str, ...]) -> set[str]:
    current = {smiles}
    for step in path:
        nxt: set[str] = set()
        for s in current:
            nxt.update(apply_single_edit(s, step))
        current = nxt
        if not current:
            break
    return current


def enumerate_mass_deltas(max_steps: int = 2) -> list[float]:
    deltas = set()
    for k in range(1, max_steps + 1):
        for combo in itertools.combinations_with_replacement(ALL_EDIT_CODES, k):
            deltas.add(round(sum(EDIT_DELTAS[c] for c in combo), 5))
    return sorted(deltas)


def matching_edit_paths(delta_mass: float, tol: float = 0.006, max_steps: int = 2) -> list[tuple[str, ...]]:
    """Return 1- or 2-step edit sequences matching delta_mass within tol Da."""
    paths: list[tuple[str, ...]] = []
    for k in range(1, max_steps + 1):
        for combo in itertools.combinations_with_replacement(ALL_EDIT_CODES, k):
            if abs(sum(EDIT_DELTAS[c] for c in combo) - delta_mass) <= tol:
                base_names = {c[1:] for c in combo}
                inverses = [b for b in base_names if ("+" + b) in combo and ("-" + b) in combo]
                if inverses and not (k == 2 and inverses[0] in MOVABLE_GROUPS):
                    continue
                paths.append(combo)
    return paths
