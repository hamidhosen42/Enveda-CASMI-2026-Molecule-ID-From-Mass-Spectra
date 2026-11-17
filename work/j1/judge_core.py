"""J1 rank-1 judge applied to final pipeline lists (shared by the rp3 check and the EL8 notebook cell).
Inputs: lists {mid: [smiles...]}, nn {mid: {smiles: neural z}}, logits {mid: fold0 logits}, lib {mid: library_max},
pop DataFrame indexed by inchikey14, LightGBM booster + feature names. Returns new lists + audit.
Eligible candidates: the top-25 entries with a neural score, a fingerprint and a PubChem popularity row. A list changes
only when library_max < LIB_TAU, rank 1 is eligible and the judge's best of the eligible top-K beats rank 1 by MARGIN:
best -> rank 1, old rank 1 -> rank 2, the rest keep their order."""
import numpy as np, pandas as pd

POPC = ["pop", "log1p_pubmed", "log1p_patents", "n_vendors", "n_depositors", "np_coconut", "np_lotus",
        "src_spectral_library", "src_natural_product", "src_metabolite_pathway"]


def feats_for(rows):
    df = pd.DataFrame(rows)
    for c in ["nn", "fp", "pop", "log1p_pubmed", "n_vendors"]:
        mu, sd = df[c].mean(), (df[c].std() if len(df) > 1 else 0.0)
        sd = 0.0 if not np.isfinite(sd) else sd
        df[c + "_z"] = (df[c] - mu) / (sd + 1e-9)
        df[c + "_rk"] = df[c].rank(ascending=False, method="min")
        df[c + "_gap"] = df[c] - df[c].max()
    return df


def judge(lists, nn, logits, lib, pop, booster, feat_names, raw_fp, bits, ik14, K=10, MARGIN=2.0, LIB_TAU=0.9):
    out, audit = {}, dict(lists=0, eligible=0, swapped=0, skipped_lib=0, skipped_r1=0)
    for m, L in lists.items():
        out[m] = L; audit["lists"] += 1
        if lib.get(m, 0.0) >= LIB_TAU:
            audit["skipped_lib"] += 1; continue
        if m not in logits or m not in nn or len(L) < 2:
            continue
        rows = []
        for pos, s in enumerate(L[:25]):
            k = ik14(s); f = raw_fp(s)
            if k is None or f is None or s not in nn[m] or k not in pop.index:
                continue
            p = pop.loc[k]
            if isinstance(p, pd.DataFrame):
                p = p.iloc[0]
            rows.append(dict(pos=pos, smi=s, nn=nn[m][s], fp=float(f[bits].astype(np.float32) @ logits[m]),
                             prank=pos + 1, **{c: float(p[c]) for c in POPC}))
        if len(rows) < 2 or rows[0]["pos"] != 0:
            audit["skipped_r1"] += 1; continue
        audit["eligible"] += 1
        df = feats_for(rows)
        sc = booster.predict(df[feat_names].values)
        cand = [i for i in range(len(df)) if df.pos.iloc[i] < K]
        best = max(cand, key=lambda i: sc[i])
        if best != 0 and sc[best] - sc[0] >= MARGIN:
            b = df.smi.iloc[best]
            out[m] = [b, L[0]] + [x for x in L[1:] if x != b]
            audit["swapped"] += 1
    return out, audit
