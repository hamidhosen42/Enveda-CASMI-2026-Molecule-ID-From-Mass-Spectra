# VT (hosen42): V-tims validation queries = 2000 fold-0-hold structures (dmitriigluzdov split, never seen by fpnet_fold0)
# with enveda-180 timsTOF spectra ([M+H]+ / [M-H]-). Computes fold0 logits (mean over polarities, <=8 merged spectra each)
# and saves query metadata. CPU, no submission.
import glob, sys, os, numpy as np, pandas as pd, pyarrow.parquet as pq, torch, time
t0 = time.time()
def find(p):
    h = sorted(glob.glob('/kaggle/input/**/' + p, recursive=True), key=len); return h[0] if h else None
sys.path.insert(0, os.path.dirname(os.path.dirname(find('casmi/fpnet.py'))))
from casmi import fpnet, chem, spectra
torch.set_num_threads(4)
model = fpnet.load_model(find('fpnet_fold0.pt'), 'cpu')
split = pd.read_parquet(find('split.parquet')); hold = set(split[split.fold == 'hold'].inchikey14)
T = pq.read_table(find('train.parquet'), columns=['ingest_lib', 'inchikey14', 'normalized_smiles', 'ionization_mode', 'adduct', 'precursor_mz',
                  'ms2_mzs', 'ms2_normalized_intensities', 'collision_energy_ev'], filters=[('ingest_lib', '=', 'enveda-180')]).to_pandas()
T = T[T.inchikey14.isin(hold) & T.adduct.isin(['[M+H]+', '[M-H]-'])]
keys = sorted(T.inchikey14.unique()); rng = np.random.default_rng(0); keys = list(rng.choice(keys, 2000, replace=False))
T = T[T.inchikey14.isin(set(keys))]
print('queries', len(keys), 'spectra', len(T), round(time.time() - t0), flush=True)
K, Z, meta = [], [], []
for k, g in T.groupby('inchikey14'):
    outs = []
    for mode, gg in g.groupby('ionization_mode'):
        gg = gg.head(8)
        pairs = [(np.asarray(a, float), np.asarray(b, float)) for a, b in zip(gg.ms2_mzs, gg.ms2_normalized_intensities)]
        mz, it = pairs[0] if len(pairs) == 1 else spectra.merge_spectra(pairs)
        ce = pd.to_numeric(gg.collision_energy_ev.map(lambda x: np.nanmean(x) if x is not None and len(x) else np.nan), errors='coerce').dropna()
        pm, pi = fpnet.prep_peaks(mz, it, float(gg.precursor_mz.iloc[0]))
        item = dict(mz=pm, it=pi, prec=float(gg.precursor_mz.iloc[0]), adduct_ix=chem.adduct_index(str(gg.adduct.iloc[0])),
                    ce=float(ce.mean()) if len(ce) else 0.0, ce_known=1.0 if len(ce) else 0.0, n_merged=min(len(gg), 8),
                    mode=1.0 if str(mode).lower().startswith('pos') else -1.0)
        with torch.no_grad():
            outs.append(model(*fpnet.collate([item], 'cpu'))[0][0].numpy())
    K.append(k); Z.append(np.mean(outs, 0).astype(np.float32))
    meta.append(dict(key=k, smiles=g.normalized_smiles.iloc[0], n_spec=len(g), modes=','.join(sorted(g.ionization_mode.unique())),
                     prec=float(g.precursor_mz.iloc[0]), adduct=g.adduct.iloc[0]))
    if len(K) % 250 == 0: print(len(K), round(time.time() - t0), flush=True)
np.savez_compressed('vt_fold0_logits.npz', keys=np.array(K), fold0=np.stack(Z)); pd.DataFrame(meta).to_parquet('vt_meta.parquet', index=False)
print('saved', len(K), round(time.time() - t0))
