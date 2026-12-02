"""Clean-room MS/MS spectral similarity and bond-cleavage fragment scoring."""
from __future__ import annotations

import numba
import numpy as np
from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")

TOPK_PEAKS = 30
PROTON_MASS = 1.007276466812
H_MASS = 1.00782503207
ELECTRON_MASS = 0.000548579909

MONOISOTOPIC_MASS: dict[str, float] = {
    "C": 12.0,
    "H": H_MASS,
    "N": 14.0030740048,
    "O": 15.9949146196,
    "P": 30.97376163,
    "S": 31.97207100,
    "F": 18.99840322,
    "Cl": 34.96885268,
    "Br": 78.9183371,
    "I": 126.904473,
    "Na": 22.9897692809,
    "K": 38.96370668,
    "Si": 27.9769265325,
    "B": 11.0093054,
    "Se": 79.9165213,
}

FRAGMENT_CARRIERS: dict[str, tuple[float, ...]] = {
    "[M+H]+": (PROTON_MASS,),
    "[M-H2O+H]+": (PROTON_MASS,),
    "[M-2H2O+H]+": (PROTON_MASS,),
    "[M+NH4]+": (PROTON_MASS, 18.0338255538),
    "[M+Na]+": (PROTON_MASS, MONOISOTOPIC_MASS["Na"] - ELECTRON_MASS),
    "[M+K]+": (PROTON_MASS, MONOISOTOPIC_MASS["K"] - ELECTRON_MASS),
    "[M-H]-": (-PROTON_MASS,),
    "[M-H2O-H]-": (-PROTON_MASS,),
    "[M+CH2O2-H]-": (-PROTON_MASS, 44.998201),
    "[M+Cl]-": (-PROTON_MASS, MONOISOTOPIC_MASS["Cl"] + ELECTRON_MASS),
}


def preprocess_peaks(mzs, intensities, precursor_mz: float, top_k: int = TOPK_PEAKS) -> tuple[np.ndarray, np.ndarray]:
    """Keep fragment peaks below precursor_mz - 0.5, take top_k by intensity, sqrt & L2-normalize."""
    mz_arr = np.asarray(mzs, dtype=np.float64).ravel()
    it_arr = np.asarray(intensities, dtype=np.float64).ravel()
    n = min(len(mz_arr), len(it_arr))
    mz_arr, it_arr = mz_arr[:n], it_arr[:n]
    valid = np.isfinite(mz_arr) & np.isfinite(it_arr) & (it_arr > 0.0) & (mz_arr < precursor_mz - 0.5)
    mz_arr, it_arr = mz_arr[valid], it_arr[valid]
    if len(mz_arr) > top_k:
        top_idx = np.argpartition(-it_arr, top_k)[:top_k]
        mz_arr, it_arr = mz_arr[top_idx], it_arr[top_idx]
    order = np.argsort(mz_arr)
    mz_arr = mz_arr[order].astype(np.float32)
    it_sqrt = np.sqrt(it_arr[order])
    norm = float(np.linalg.norm(it_sqrt))
    if norm > 0.0:
        it_sqrt = it_sqrt / norm
    return mz_arr, it_sqrt.astype(np.float32)


@numba.njit(cache=True)
def modified_cosine(mz1: np.ndarray, it1: np.ndarray, mz2: np.ndarray, it2: np.ndarray, shift: float, tol: float) -> tuple[float, int]:
    """Greedy 1-to-1 modified cosine similarity between two L2-normalized spectra."""
    n1, n2 = len(mz1), len(mz2)
    if n1 == 0 or n2 == 0:
        return 0.0, 0
    scores = np.empty(n1 * n2, np.float64)
    idx1 = np.empty(n1 * n2, np.int64)
    idx2 = np.empty(n1 * n2, np.int64)
    count = 0
    for i in range(n1):
        for j in range(n2):
            dm = mz1[i] - mz2[j]
            if abs(dm) <= tol or abs(dm - shift) <= tol:
                scores[count] = it1[i] * it2[j]
                idx1[count] = i
                idx2[count] = j
                count += 1
    if count == 0:
        return 0.0, 0
    order = np.argsort(-scores[:count])
    used1 = np.zeros(n1, np.bool_)
    used2 = np.zeros(n2, np.bool_)
    total = 0.0
    matched = 0
    for pos in order:
        i = idx1[pos]
        j = idx2[pos]
        if not used1[i] and not used2[j]:
            used1[i] = True
            used2[j] = True
            total += scores[pos]
            matched += 1
    return total, matched


@numba.njit(cache=True)
def _uf_find(parent: np.ndarray, x: int) -> int:
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


@numba.njit(cache=True)
def _collect_components(
    n_atoms: int,
    atom_mass: np.ndarray,
    edge_u: np.ndarray,
    edge_v: np.ndarray,
    cut_mask: np.ndarray,
    parent: np.ndarray,
    comp_mass: np.ndarray,
    out_mass: np.ndarray,
    out_depth: np.ndarray,
    cursor: int,
    depth: int,
) -> int:
    for a in range(n_atoms):
        parent[a] = a
        comp_mass[a] = 0.0
    n_comp = n_atoms
    for e in range(edge_u.shape[0]):
        if cut_mask[e]:
            continue
        ru = _uf_find(parent, edge_u[e])
        rv = _uf_find(parent, edge_v[e])
        if ru != rv:
            parent[ru] = rv
            n_comp -= 1
    if n_comp < 2:
        return cursor
    for a in range(n_atoms):
        comp_mass[_uf_find(parent, a)] += atom_mass[a]
    for a in range(n_atoms):
        if parent[a] == a:
            out_mass[cursor] = comp_mass[a]
            out_depth[cursor] = depth
            cursor += 1
    return cursor


@numba.njit(cache=True)
def _enumerate_cleavages(
    n_atoms: int,
    atom_mass: np.ndarray,
    edge_u: np.ndarray,
    edge_v: np.ndarray,
    max_cleavages: int,
    base_frags: int,
) -> tuple[np.ndarray, np.ndarray]:
    n_bonds = edge_u.shape[0]
    n_pairs = (n_bonds * (n_bonds - 1)) // 2 if max_cleavages >= 2 else 0
    capacity = base_frags + (base_frags + 1) * n_bonds + (base_frags + 2) * n_pairs
    out_mass = np.empty(capacity, np.float64)
    out_depth = np.empty(capacity, np.int8)
    parent = np.empty(n_atoms, np.int64)
    comp_mass = np.empty(n_atoms, np.float64)
    cut_mask = np.zeros(n_bonds, np.bool_)
    cursor = 0
    for i in range(n_bonds):
        cut_mask[i] = True
        cursor = _collect_components(n_atoms, atom_mass, edge_u, edge_v, cut_mask, parent, comp_mass, out_mass, out_depth, cursor, 1)
        if max_cleavages >= 2:
            for j in range(i + 1, n_bonds):
                cut_mask[j] = True
                cursor = _collect_components(n_atoms, atom_mass, edge_u, edge_v, cut_mask, parent, comp_mass, out_mass, out_depth, cursor, 2)
                cut_mask[j] = False
        cut_mask[i] = False
    return out_mass[:cursor], out_depth[:cursor]


def candidate_fragment_masses(smiles: str, max_cleavages: int = 2, max_bonds_for_2: int = 90) -> list[np.ndarray] | None:
    """Return sorted neutral fragment masses by minimum cleavage depth [depth0, depth1, depth2]."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None or mol.GetNumAtoms() == 0:
        return None
    pt = Chem.GetPeriodicTable()
    n_atoms = mol.GetNumAtoms()
    atom_mass = np.empty(n_atoms, dtype=np.float64)
    for atom in mol.GetAtoms():
        sym = atom.GetSymbol()
        am = MONOISOTOPIC_MASS.get(sym)
        if am is None:
            am = pt.GetMostCommonIsotopeMass(sym)
        atom_mass[atom.GetIdx()] = am + atom.GetTotalNumHs() * H_MASS
    edge_u = np.array([b.GetBeginAtomIdx() for b in mol.GetBonds()], dtype=np.int64)
    edge_v = np.array([b.GetEndAtomIdx() for b in mol.GetBonds()], dtype=np.int64)
    n_frags = len(Chem.GetMolFrags(mol))
    depth_cap = 1 if len(edge_u) > max_bonds_for_2 else max_cleavages
    intact = np.array([atom_mass.sum()], dtype=np.float64)
    if len(edge_u) == 0:
        return [intact] + [np.zeros(0, dtype=np.float64) for _ in range(max_cleavages)]
    fm, fd = _enumerate_cleavages(n_atoms, atom_mass, edge_u, edge_v, depth_cap, n_frags)
    fm = np.concatenate([intact, fm])
    fd = np.concatenate([np.zeros(len(intact), dtype=np.int8), fd])
    rounded = np.round(fm, 5)
    order = np.lexsort((fd, rounded))
    rounded, fm, fd = rounded[order], fm[order], fd[order]
    keep = np.ones(len(rounded), dtype=bool)
    keep[1:] = rounded[1:] != rounded[:-1]
    fm, fd = fm[keep], fd[keep]
    return [np.sort(fm[fd == d]) for d in range(max_cleavages + 1)]


def score_fragment_explanation(
    query_spectra: list[tuple[str, float, np.ndarray, np.ndarray]],
    candidate_smiles: list[str],
    tol: float = 0.005,
    w2: float = 0.6,
    h_shifts: tuple[int, ...] = (-2, -1, 0, 1, 2, 3),
    cache: dict | None = None,
) -> list[float]:
    """Compute mean fraction of linear peak intensity explained by <=2-bond fragments."""
    cache = {} if cache is None else cache
    weights = (1.0, 1.0, w2)
    prepared = []
    for adduct, _prec, mzs, its_sqrt in query_spectra:
        linear_it = its_sqrt.astype(np.float64) ** 2
        total_it = float(linear_it.sum())
        if len(mzs) == 0 or total_it <= 0.0:
            continue
        iw = linear_it / total_it
        carriers = FRAGMENT_CARRIERS.get(adduct, (PROTON_MASS,) if adduct.endswith("+") else (-PROTON_MASS,))
        shifts = np.array([c + dh * H_MASS for c in carriers for dh in h_shifts], dtype=np.float64)
        neutral_targets = (mzs.astype(np.float64)[None, :] - shifts[:, None]).ravel()
        prepared.append((iw, neutral_targets, len(shifts), len(mzs)))

    out: list[float] = []
    for smi in candidate_smiles:
        if smi not in cache:
            cache[smi] = candidate_fragment_masses(smi)
        levels = cache[smi]
        if levels is None or not prepared:
            out.append(float("nan"))
            continue
        spec_scores = []
        for iw, targets, n_shifts, n_peaks in prepared:
            best = np.zeros(n_peaks, dtype=np.float64)
            for arr, wt in zip(levels, weights):
                if len(arr) == 0:
                    continue
                lo = np.searchsorted(arr, targets - tol, side="left")
                hi = np.searchsorted(arr, targets + tol, side="right")
                hit = (hi > lo).reshape(n_shifts, n_peaks).any(axis=0)
                best = np.where(hit & (wt > best), wt, best)
            spec_scores.append(float(iw @ best))
        out.append(float(np.mean(spec_scores)))
    return out


def warmup_jit() -> None:
    """Trigger Numba compilation once before parallel/batch execution."""
    dummy_mz = np.array([100.0, 150.0], dtype=np.float32)
    dummy_it = np.array([0.6, 0.8], dtype=np.float32)
    modified_cosine(dummy_mz, dummy_it, dummy_mz, dummy_it, 0.0, 0.02)
    candidate_fragment_masses("CCOC(=O)c1ccccc1O")
