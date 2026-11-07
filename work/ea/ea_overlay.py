"""E-A deploy overlay: learned same-formula isomer reranker for ranks 2-25 of a finished submission.

For each answer list (skipped when library_max >= LIB_TAU): the leader stays; the candidates in ranks 2-25 are split
by molecular formula; inside every formula group with >= 2 movable members, members that are training-set structures
(FREEZE) keep their slots and the others are reordered by  z(-log position) + ALPHA * z(model score)  and written back
into the same slots. Features are the ones of work/ea/features.py (MetFrag-lite fr_*, RDKit ds_*, sanpier nn z-score),
computed by the same functions here. Any error for a molecule leaves its list unchanged.
"""
import math, time
import numpy as np

CFGS = {
    "def": {},
    "base": dict(w2=1.0, intensity="sqrt", tol=0.01, h_shifts=tuple(range(-2, 3))),
    "sqrt5": dict(intensity="sqrt"),
    "lin10": dict(tol=0.01),
    "mz1": dict(mz_power=1.0),
}
DESC_SMARTS = {"glyco": "[OX2;R]C1OC(CO)C(O)C(O)C1O", "methoxy": "[CH3][OX2][c,C]", "phenol": "c[OH]",
               "carboxyl": "C(=O)[OH]", "ester": "C(=O)O[#6]", "amide": "C(=O)N", "prenyl": "CC(C)=CC"}


def frag_features(F, spec, smiles, cache):
    feats = {}
    for name, cfg in CFGS.items():
        feats["fr_" + name] = F.score_molecule(spec, smiles, cfg, cache)
    c = F.resolve_cfg({})
    preps = [p for p in (F._prep_spectrum(s, c) for s in spec) if p is not None]
    cols = {k: [] for k in ("fr_l0", "fr_l1", "fr_l2", "fr_top10", "fr_nfrag")}
    for smi in smiles:
        lv = F._levels_cached(smi, c, cache)
        if lv is None or not preps:
            for k in cols:
                cols[k].append(np.nan)
            continue
        for j, k in enumerate(("fr_l0", "fr_l1", "fr_l2")):
            w = [0.0, 0.0, 0.0]; w[j] = 1.0
            cols[k].append(float(np.mean([F._score_spectrum(lv, w, p, c["tol"]) for p in preps])))
        tops = []
        for p in preps:
            iw, q, ns, npk = p
            top = np.argsort(-iw)[:10]
            hit = np.zeros(npk, bool)
            for arr in lv:
                if len(arr):
                    a = np.searchsorted(arr, q - c["tol"]); b = np.searchsorted(arr, q + c["tol"], "right")
                    hit |= (b > a).reshape(ns, npk).any(0)
            tops.append(hit[top].mean())
        cols["fr_top10"].append(float(np.mean(tops)))
        cols["fr_nfrag"].append(float(sum(len(a) for a in lv)))
    feats.update(cols)
    return {k: [np.nan if v is None else float(v) for v in vals] for k, vals in feats.items()}


def desc_features(smi):
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdMolDescriptors as R
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return {}
    d = dict(ds_rings=R.CalcNumRings(m), ds_arom=R.CalcNumAromaticRings(m), ds_fsp3=R.CalcFractionCSP3(m),
             ds_hbd=R.CalcNumHBD(m), ds_hba=R.CalcNumHBA(m), ds_rot=R.CalcNumRotatableBonds(m),
             ds_logp=Descriptors.MolLogP(m), ds_tpsa=R.CalcTPSA(m), ds_stereo=len(Chem.FindMolChiralCenters(m, includeUnassigned=True)),
             ds_bridge=R.CalcNumBridgeheadAtoms(m), ds_spiro=R.CalcNumSpiroAtoms(m))
    for k, s in DESC_SMARTS.items():
        d["ds_" + k] = len(m.GetSubstructMatches(Chem.MolFromSmarts(s)))
    return d


def group_matrix(F, spec, smiles, nn, feats, zcols, cache):
    """Feature matrix (rows = smiles) in the model's column order; z_* are z-scores inside this group."""
    import pandas as pd
    X = pd.DataFrame(frag_features(F, spec, smiles, cache))
    X = pd.concat([X, pd.DataFrame([desc_features(s) for s in smiles])], axis=1)
    X["nn_sanpier"] = nn
    for c in zcols:
        v = X[c].astype(float)
        sd = v.std()
        X["z_" + c] = ((v - v.mean()) / sd).fillna(0.0) if sd and sd > 0 else 0.0
    for c in feats:
        if c not in X:
            X[c] = np.nan
    return X[feats].astype(float)


def _z(v):
    v = np.asarray(v, float)
    sd = v.std()
    return (v - v.mean()) / sd if sd > 0 else np.zeros_like(v)


def rerank(sub, spectra, nn_map, key_map, lib_max, train_keys, booster, feats, zcols, alpha=1.0, lib_tau=0.9,
           budget_s=1800, log=print):
    """sub: DataFrame molecule_id, smiles. spectra: {mid: [spectrum dicts]}. nn_map/key_map: {(mid, smiles): value}."""
    import frag_rescore as F
    from rdkit import Chem
    from rdkit.Chem.rdMolDescriptors import CalcMolFormula
    t0, cache, fcache = time.time(), {}, {}
    audit = dict(molecules=len(sub), lists_changed=0, groups=0, groups_reordered=0, moved_candidates=0, frozen=0,
                 skipped_library=0, skipped_no_spectra=0, failed=0, timed_out=0, alpha=alpha)

    def formula(s):
        if s not in fcache:
            m = Chem.MolFromSmiles(s)
            fcache[s] = CalcMolFormula(m) if m is not None else None
        return fcache[s]

    out = []
    for mid, smiles in zip(sub.molecule_id.astype(str), sub.smiles.astype(str)):
        L = [s for s in smiles.split(";") if s]
        new = list(L)
        try:
            if lib_max.get(mid, 0.0) >= lib_tau:
                audit["skipped_library"] += 1
            elif not spectra.get(mid):
                audit["skipped_no_spectra"] += 1
            elif time.time() - t0 > budget_s:
                audit["timed_out"] += 1
            else:
                groups = {}
                for i in range(1, len(L)):
                    groups.setdefault(formula(L[i]), []).append(i)
                for f, idx in groups.items():
                    if f is None or len(idx) < 2:
                        continue
                    audit["groups"] += 1
                    smis = [L[i] for i in idx]
                    frozen = [key_map.get((mid, s)) in train_keys for s in smis]
                    audit["frozen"] += sum(frozen)
                    mov = [j for j, fr in enumerate(frozen) if not fr]
                    if len(mov) < 2:
                        continue
                    X = group_matrix(F, spectra[mid], smis, [nn_map.get((mid, s), np.nan) for s in smis], feats, zcols, cache)
                    sc = booster.predict(X)
                    pos = np.array([idx[j] + 1 for j in mov], float)
                    comb = _z(-np.log(pos)) + alpha * _z(sc[mov])
                    order = [mov[j] for j in np.argsort(-comb, kind="stable")]
                    slots = [idx[j] for j in mov]
                    for slot, j in zip(slots, order):
                        new[slot] = smis[j]
                    moved = sum(new[s] != L[s] for s in slots)
                    audit["moved_candidates"] += moved
                    audit["groups_reordered"] += int(moved > 0)
        except Exception as e:
            audit["failed"] += 1
            if audit["failed"] <= 3:
                log(f"[ea] {mid} failed: {type(e).__name__} {e}")
            new = list(L)
        assert sorted(new) == sorted(L) and new[0] == L[0]
        audit["lists_changed"] += int(new != L)
        out.append(";".join(new))
    res = sub.copy()
    res["smiles"] = out
    audit["seconds"] = round(time.time() - t0, 1)
    return res, audit
