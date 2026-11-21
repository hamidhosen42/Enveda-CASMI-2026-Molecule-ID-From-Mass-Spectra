"""Static upper bound for adding GNPS2 references of NEW structures (not in train, extlib, or MassBank) to APEX.
Read-only: parses downloaded MGFs, matches against data/test.parquet with APEX's window and cosine.
usage: python -I work/top1121/gnps2_static_count.py <mgf> [...]"""
import sys
import numpy as np, pandas as pd
from rdkit import Chem, RDLogger; RDLogger.DisableLog('rdApp.*')
from rdkit.Chem.MolStandardize import rdMolStandardize
sys.path.insert(0, 'work/casmi_0495_probes')
T = rdMolStandardize.TautomerEnumerator()
known = (set(pd.read_parquet('experiment/runs/lx0/train_keys.parquet').inchikey14)
         | set(pd.read_parquet('experiment/runs/lx0/extlib_meta_small.parquet').inchikey14)
         | set(pd.read_parquet('experiment/runs/lx0/massbank_structs.parquet').inchikey.astype(str).str[:14]))

def cosine(qm, qi, rm, ri, tol=0.015):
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

def k14(smi, aux):
    mol = Chem.MolFromSmiles(smi) if smi and smi not in ('N/A', ' ') else None
    if mol is not None:
        try: return Chem.MolToInchiKey(T.Canonicalize(mol))[:14]
        except Exception: pass
    return aux[:14] if len(aux) >= 14 and aux != 'N/A' else ''

refs = []
for f in sys.argv[1:]:
    cur, peaks = {}, []
    for line in open(f, errors='replace'):
        line = line.strip()
        if line == 'BEGIN IONS': cur, peaks = {}, []
        elif line == 'END IONS':
            k = k14(cur.get('SMILES', ''), cur.get('INCHIAUX', ''))
            if not k or k in known or len(peaks) < 3: continue
            try: prec = float(cur.get('PEPMASS', '0').split()[0])
            except ValueError: continue
            md = 1 if cur.get('IONMODE', '').lower().startswith('pos') else -1 if cur.get('IONMODE', '').lower().startswith('neg') else 0
            if prec <= 0 or md == 0: continue
            p = np.array(peaks); p = p[(p[:, 0] > 0) & (p[:, 1] > 0)]; p = p[np.argsort(p[:, 0])]
            refs.append((prec, md, p[:, 0], p[:, 1], k, f.split('/')[-1]))
        elif '=' in line: a, b = line.split('=', 1); cur[a] = b
        else:
            x = line.split()
            if len(x) >= 2:
                try: peaks.append((float(x[0]), float(x[1])))
                except ValueError: pass
print('new-structure reference spectra', len(refs), '| structures', len({r[4] for r in refs}))
refs.sort(key=lambda r: r[0]); rp = np.array([r[0] for r in refs])
t = pd.read_parquet('data/test.parquet', columns=['molecule_id', 'precursor_mz', 'ionization_mode', 'ms2_mzs', 'ms2_normalized_intensities'])
rows, inwin = [], set()
for q in t.itertuples():
    qmode = 1 if 'pos' in str(q.ionization_mode).lower() else -1
    tol = q.precursor_mz * 10e-6 + 0.002
    lo, hi = np.searchsorted(rp, q.precursor_mz - tol, 'left'), np.searchsorted(rp, q.precursor_mz + tol, 'right')
    qm = np.asarray(q.ms2_mzs, float); qi = np.asarray(q.ms2_normalized_intensities, float)
    ok = (qm > 0) & (qi > 0) & (qm <= q.precursor_mz + 0.5); qm, qi = qm[ok], qi[ok]; s = np.argsort(qm); qm, qi = qm[s], qi[s]
    for k in range(lo, hi):
        if refs[k][1] != qmode: continue
        inwin.add(q.molecule_id)
        c, n = cosine(qm, qi, refs[k][2], refs[k][3])
        rows.append((q.molecule_id, refs[k][4], refs[k][5], round(c, 3), n))
H = pd.DataFrame(rows, columns=['molecule_id', 'ref_k14', 'library', 'cos', 'peaks'])
print('test molecules with a new-structure ref in the precursor window:', len(inwin))
for lo_, hi_ in ((0.80, 9), (0.75, 0.80), (0.60, 0.75)):
    sel = H[(H.cos >= lo_) & (H.cos < hi_) & (H.peaks >= 4)] if len(H) else H
    print(f'molecules with cos in [{lo_}, {hi_}) and >= 4 peaks:', sel.molecule_id.nunique() if len(sel) else 0)
if len(H):
    print(H[H.peaks >= 4].sort_values('cos', ascending=False).drop_duplicates('molecule_id').head(10).to_string(index=False))
