"""Rows for the judge with fp = OUR fold0 logits (polarity mean, as deployed) . raw_fp(candidate)[fp_bits]."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "work/j1"); import judge_c2 as J, fp0
S = "/private/tmp/claude-501/-Users-md-hamidhosen-Documents-Kaggle-Enveda-CASMI-2026---Molecule-ID-From-Mass-Spectra/30233604-5999-4bd4-82ec-fee60f8b91f8/scratchpad/j1v/my_fold0_logits.npz"
L = np.load(S); LG = {str(k): L["fold0"][i] for i, k in enumerate(L["keys"])}
BITS = np.load("external/datasets/dmitriigluzdov__casmi26-fold-safe-fpnet/fp_bits.npy")
D = J.build()
sc = []
for k, i in zip(D.id, D.i):
    b = J.B[k]; s = b["truth_smiles"] if i == 0 else b["cand_smiles"][i - 1]
    f = fp0.raw_fp(s)
    sc.append(float(f[BITS].astype(np.float32) @ LG[k]) if (f is not None and k in LG) else np.nan)
D["fp_cached"] = D.fp; D["fp"] = sc
print("corr my vs cached", D[["fp", "fp_cached"]].corr().iloc[0, 1], "na", D.fp.isna().mean())
D.to_pickle("work/j1/rows_my.pkl")
