# J1V v3 (hosen42): fold-safe FPNet fold0 logits (mean over polarities, <=8 merged spectra each) for the rp3 replay
# spectra (80 labelled molecules, private dataset hosen42/casmi26-j1-rp3). CPU, no submission.
import glob, sys, os, numpy as np, pandas as pd, torch
def find(p):
    h = sorted(glob.glob('/kaggle/input/**/' + p, recursive=True), key=len); return h[0] if h else None
sys.path.insert(0, os.path.dirname(os.path.dirname(find('casmi/fpnet.py'))))
from casmi import fpnet, chem, spectra
model = fpnet.load_model(find('fpnet_fold0.pt'), 'cpu')

def logits(g):
    outs = []
    for mode, gg in g.groupby('ionization_mode'):
        gg = gg.head(8)
        pairs = [(np.asarray(a, float), np.asarray(b, float)) for a, b in zip(gg.ms2_mzs, gg.ms2_normalized_intensities)]
        mz, it = pairs[0] if len(pairs) == 1 else spectra.merge_spectra(pairs)
        ce = pd.to_numeric(gg.collision_energy_ev, errors='coerce').dropna()
        pm, pi = fpnet.prep_peaks(mz, it, float(gg.precursor_mz.iloc[0]))
        item = dict(mz=pm, it=pi, prec=float(gg.precursor_mz.iloc[0]), adduct_ix=chem.adduct_index(str(gg.adduct.iloc[0])),
                    ce=float(ce.mean()) if len(ce) else 0.0, ce_known=1.0 if len(ce) else 0.0, n_merged=min(len(gg), 8),
                    mode=1.0 if str(mode).lower().startswith('pos') else -1.0)
        with torch.no_grad():
            outs.append(model(*fpnet.collate([item], 'cpu'))[0][0].numpy())
    return np.mean(outs, 0).astype(np.float32)

t = pd.read_parquet(find('j1_rp3_spectra.parquet'))
K, Z = [], []
for m, g in t.groupby('molecule_id'):
    K.append(str(m)); Z.append(logits(g))
np.savez_compressed('rp3_fold0_logits.npz', keys=np.array(K), fold0=np.stack(Z)); print('saved', len(K))
