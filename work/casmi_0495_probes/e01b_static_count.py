"""Static upper bound for E01b (read-only; no Kaggle, no notebook run).
For every MassBank reference that E01b re-places at its adduct precursor, count test spectra (data/test.parquet) inside
APEX's precursor window (10 ppm + 0.002 Da, same polarity) and compute APEX's own cosine (sqrt intensity, 0.015 Da,
greedy one-to-one). A test molecule can only change under E01b if such a hit has cosine >= 0.80 with >= 4 matched peaks
(and, in the real notebook, also beats every extlib/MassBank hit at the old positions and lib_max < 0.90 - not
checked here, so this is an upper bound).
usage: python -I work/casmi_0495_probes/e01b_static_count.py <massbank spectra.parquet>
"""
import math, sys
import numpy as np, pandas as pd

OFF = {'[M+Na]+': 22.989218, '[M+K]+': 38.963158, '[M+NH4]+': 18.033823, '[M-H2O+H]+': -17.003289, '[M+H-H2O]+': -17.003289,
       '[M]+': -0.000549, '[M+HCOO]-': 44.998201, '[M+FA-H]-': 44.998201, '[M+CH2O2-H]-': 44.998201, '[M+CH3COO]-': 59.013851,
       '[M+CH3COOH-H]-': 59.013851, '[M+Cl]-': 34.969402, '[M-H2O-H]-': -19.017841}

def cosine(qm, qi, rm, ri, tol=0.015):          # copy of calc_cosine in APEX cell 27
    if len(qm) == 0 or len(rm) == 0: return 0.0, 0
    qa, ra = np.sqrt(qi), np.sqrt(ri)
    qa = qa / (np.linalg.norm(qa) + 1e-12); ra = ra / (np.linalg.norm(ra) + 1e-12)
    j0 = np.searchsorted(rm, qm - tol, 'left'); j1 = np.searchsorted(rm, qm + tol, 'right')
    pairs = sorted(((qa[i] * ra[j], i, j) for i in range(len(qm)) for j in range(j0[i], j1[i])), reverse=True)
    ui, uj, s, n = set(), set(), 0.0, 0
    for p, i, j in pairs:
        if i in ui or j in uj: continue
        ui.add(i); uj.add(j); s += p; n += 1
    return float(s), n

m = pd.read_parquet(sys.argv[1], columns=['smiles', 'exact_mass', 'ion_mode', 'precursor_mz', 'adduct', 'is_casmi_subset',
                                          'inchikey', 'mzs', 'intensities'])
m = m[(~m.is_casmi_subset.astype(bool)) & m.smiles.notna()].reset_index(drop=True)
mode = np.where(m.ion_mode.astype(str).str.lower().str.contains('pos'), 1, -1)
old = m.exact_mass.values + 1.007276 * mode; new = old.copy(); moved = np.zeros(len(m), bool)
for i, (ad, nm, md, meas) in enumerate(zip(m.adduct.astype(str).str.strip(), m.exact_mass, mode, m.precursor_mz)):
    if ad in OFF and (1 if ad.endswith('+') else -1) == md:
        th = nm + OFF[ad]
        if meas is None or not math.isfinite(meas) or abs(meas - th) <= 0.5:
            new[i] = th; moved[i] = True
hm = moved & m.adduct.isin(['[M+H]+', '[M-H]-']).values
print(f'MassBank refs {len(m)} | re-placed {int(moved.sum())} | [M+H]+/[M-H]- re-placed {int(hm.sum())} (must be 0)')
print('re-placed by adduct', m[moved].adduct.value_counts().to_dict())
print('re-placed unique structures', m[moved].inchikey.astype(str).str[:14].nunique())

R = m[moved].reset_index(drop=True); rp = new[moved]; rmode = mode[moved]
o = np.argsort(rp); R, rp, rmode = R.iloc[o].reset_index(drop=True), rp[o], rmode[o]
t = pd.read_parquet('data/test.parquet', columns=['molecule_id', 'precursor_mz', 'ionization_mode', 'adduct', 'ms2_mzs',
                                                   'ms2_normalized_intensities'])
rows, inwin = [], set()
for q in t.itertuples():
    qmode = 1 if 'pos' in str(q.ionization_mode).lower() else -1
    tol = q.precursor_mz * 10e-6 + 0.002
    lo, hi = np.searchsorted(rp, q.precursor_mz - tol, 'left'), np.searchsorted(rp, q.precursor_mz + tol, 'right')
    qm = np.asarray(q.ms2_mzs, float); qi = np.asarray(q.ms2_normalized_intensities, float)
    ok = (qm > 0) & (qi > 0) & (qm <= q.precursor_mz + 0.5); qm, qi = qm[ok], qi[ok]; s = np.argsort(qm); qm, qi = qm[s], qi[s]
    for k in range(lo, hi):
        if rmode[k] != qmode: continue
        inwin.add(q.molecule_id)
        rm = np.asarray(R.mzs[k], float); ri = np.asarray(R.intensities[k], float); w = (rm > 0) & (ri > 0)
        rm, ri = rm[w], ri[w]; s2 = np.argsort(rm)
        c, n = cosine(qm, qi, rm[s2], ri[s2])
        rows.append((q.molecule_id, q.adduct, R.adduct[k], str(R.inchikey[k])[:14], round(c, 3), n))
H = pd.DataFrame(rows, columns=['molecule_id', 'test_adduct', 'ref_adduct', 'ref_k14', 'cos', 'peaks'])
print('test molecules with a re-placed ref in the precursor window:', len(inwin))
fire = H[(H.cos >= 0.80) & (H.peaks >= 4)]
print('test molecules with a re-placed ref at cos >= 0.80 and >= 4 peaks (upper bound of E01b changes):', fire.molecule_id.nunique())
print('... at cos 0.75-0.80:', H[(H.cos >= 0.75) & (H.cos < 0.80) & (H.peaks >= 4)].molecule_id.nunique())
if len(fire):
    print(fire.sort_values('cos', ascending=False).drop_duplicates('molecule_id').to_string(index=False))
