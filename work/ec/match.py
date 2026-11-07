"""Library matcher shared by calibration and the Kaggle overlay (same code -> same scores).

prep_query(mz, it, prec, mode) -> (mode, prec, mz, sqrt_it) or None   (peaks <= prec + 0.5, it > 0, sorted)
RefIndex(refs_df).best(spectra, exclude_key=None) -> (cosine, n_matched, key, smiles) of the best reference spectrum
over all query spectra; a reference counts when ion mode matches and |prec - ref_prec| <= 10 ppm + 0.002 Da.
Cosine: sqrt intensities, greedy one-to-one pairing of peaks within 0.01 Da (highest products first).
"""
import numpy as np

TOL, PPM, ABS = 0.01, 10e-6, 0.002


def prep_query(mz, it, prec, mode):
    mz = np.asarray(mz, np.float64); it = np.asarray(it, np.float64); prec = float(prec)
    ok = np.isfinite(mz) & np.isfinite(it) & (it > 0) & (mz <= prec + 0.5)
    mz, it = mz[ok], it[ok]
    if len(mz) < 3:
        return None
    o = np.argsort(mz)
    m = 1 if str(mode).lower().startswith("pos") or str(mode) == "1" else -1
    return m, prec, mz[o], np.sqrt(it[o])


def cosine(qm, qa, rm, ra):
    j0 = np.searchsorted(rm, qm - TOL, "left"); j1 = np.searchsorted(rm, qm + TOL, "right")
    ii, jj = [], []
    for i in np.nonzero(j1 > j0)[0]:
        for j in range(j0[i], j1[i]):
            ii.append(i); jj.append(j)
    if not ii:
        return 0.0, 0
    ii = np.asarray(ii); jj = np.asarray(jj)
    p = qa[ii] * ra[jj]
    order = np.argsort(-p, kind="stable")
    ui, uj, s, n = set(), set(), 0.0, 0
    for o in order:
        i, j = ii[o], jj[o]
        if i in ui or j in uj:
            continue
        ui.add(i); uj.add(j); s += p[o]; n += 1
    return float(s / (np.linalg.norm(qa) * np.linalg.norm(ra) + 1e-12)), n


class RefIndex:
    def __init__(self, refs):
        self.idx = {}
        for mode in (1, -1):
            r = refs[refs.ionmode == mode].sort_values("prec")
            self.idx[mode] = (r.prec.to_numpy(np.float64), [np.asarray(x, np.float64) for x in r.mz],
                              [np.sqrt(np.asarray(x, np.float64)) for x in r.it], r.key.to_numpy(), r.smiles_canonical.to_numpy())

    def best(self, spectra, exclude_key=None, kmin=3):
        best = (0.0, 0, None, None)
        for mode, prec, qm, qa in spectra:
            P, M, A, K, S = self.idx[mode]
            tol = prec * PPM + ABS
            a, b = np.searchsorted(P, prec - tol, "left"), np.searchsorted(P, prec + tol, "right")
            for t in range(a, b):
                if exclude_key is not None and K[t] == exclude_key:
                    continue
                c, n = cosine(qm, qa, M[t], A[t])
                if n >= kmin and c > best[0]:
                    best = (c, n, K[t], S[t])
        return best
