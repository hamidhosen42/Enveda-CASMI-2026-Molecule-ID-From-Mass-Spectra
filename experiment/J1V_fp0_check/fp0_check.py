# J1V (hosen42): CPU check that fold-safe FPNet fold0 logits computed from train np-examples spectra reproduce the cached
# panel_logits.npz (dmitriigluzdov). Grouping variants: per polarity (<=8 merged) and their mean. No GPU, no submission.
import glob, json, sys, os, numpy as np, pandas as pd, torch
def find(p):
    h = sorted(glob.glob('/kaggle/input/**/' + p, recursive=True), key=len); return h[0] if h else None
code = os.path.dirname(os.path.dirname(find('casmi/fpnet.py'))); sys.path.insert(0, code)
from casmi import fpnet, chem, spectra
ck = find('fpnet_fold0.pt'); L = np.load(find('panel_logits.npz'))
print('code', code, 'ckpt', ck, flush=True)
model = fpnet.load_model(ck, 'cpu')
tr = pd.read_parquet(find('train.parquet'), filters=[('ingest_lib', '=', 'enveda-np-examples')])
keys = list(L['keys']); ref = {k: L['fold0'][i] for i, k in enumerate(keys)}
res = []
MY = {}
for k in keys:
    g = tr[tr.inchikey14 == k]
    if not len(g): continue
    outs = {}
    for mode, gg in g.groupby('ionization_mode'):
        gg = gg.head(8)
        pairs = [(np.asarray(a, float), np.asarray(b, float)) for a, b in zip(gg.ms2_mzs, gg.ms2_normalized_intensities)]
        if len(pairs) == 1: mz, it = pairs[0]
        else: mz, it = spectra.merge_spectra(pairs)
        ce = pd.to_numeric(gg.collision_energy_ev, errors='coerce').dropna()
        pm, pi = fpnet.prep_peaks(mz, it, float(gg.precursor_mz.iloc[0]))
        item = dict(mz=pm, it=pi, prec=float(gg.precursor_mz.iloc[0]), adduct_ix=chem.adduct_index(str(gg.adduct.iloc[0])),
                    ce=float(ce.mean()) if len(ce) else 0.0, ce_known=1.0 if len(ce) else 0.0, n_merged=min(len(gg), 8),
                    mode=1.0 if str(mode).lower().startswith('pos') else -1.0)
        with torch.no_grad():
            z, _ = model(*fpnet.collate([item], 'cpu'))
        outs[str(mode)] = z[0].numpy()
    MY[k] = np.mean(list(outs.values()), 0).astype(np.float32)
    r = ref[k]; c = {m: float(np.corrcoef(v, r)[0, 1]) for m, v in outs.items()}
    if len(outs) > 1: c['mean'] = float(np.corrcoef(np.mean(list(outs.values()), 0), r)[0, 1])
    res.append(dict(k=k, n=len(g), **c))
df = pd.DataFrame(res); print(df.describe().T.to_string()); df.to_csv('fp0_check.csv', index=False)
print('best-mode corr>0.999:', float((df.drop(columns=['k', 'n']).max(1) > 0.999).mean()))

np.savez_compressed('my_fold0_logits.npz', keys=np.array(list(MY)), fold0=np.stack(list(MY.values())))
print('saved', len(MY))
