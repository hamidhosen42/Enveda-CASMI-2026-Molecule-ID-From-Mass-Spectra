# X1 (hosen42): Class-1 library matching benchmark with neural spectral similarities (MS2DeepScore 2, DreaMS) vs cosine.
# Queries: enveda-np-examples (timsTOF NPs). Candidates: other-library train spectra, same mode + adduct, +-10 ppm
# (<=5 spectra per structure x library). Per query identity, structures are ranked by max similarity over query x ref
# spectra pairs that share a precursor window. Internet on (pip + Zenodo), CPU, no submission.
import os, sys, glob, subprocess, time, json, urllib.request
import numpy as np, pandas as pd, pyarrow.parquet as pq
t0 = time.time()
def log(*a): print(f'[{time.time()-t0:6.0f}s]', *a, flush=True)
TR = sorted(glob.glob('/kaggle/input/**/train.parquet', recursive=True), key=len)[0]
cols = ["ingest_lib", "inchikey14", "ionization_mode", "adduct", "precursor_mz", "ms2_mzs", "ms2_normalized_intensities"]
T = pq.read_table(TR, columns=cols).to_pandas()
Q = T[T.ingest_lib == "enveda-np-examples"].reset_index(drop=True)
R = T[T.ingest_lib != "enveda-np-examples"].sort_values("precursor_mz").reset_index(drop=True); del T
pr = R.precursor_mz.values; pairs = {}
for qi, r in enumerate(Q.itertuples()):
    lo, hi = np.searchsorted(pr, r.precursor_mz * (1 - 1e-5)), np.searchsorted(pr, r.precursor_mz * (1 + 1e-5), 'right')
    W = R.iloc[lo:hi]; W = W[(W.ionization_mode == r.ionization_mode) & (W.adduct == r.adduct)]
    pairs[qi] = W.index.values
keep = sorted(set(np.concatenate([v for v in pairs.values() if len(v)])))
C = R.loc[keep]; C = C.groupby(['inchikey14', 'ingest_lib'], group_keys=False).head(5); keepset = set(C.index)
pairs = {q: np.array([i for i in v if i in keepset]) for q, v in pairs.items()}
log('queries', len(Q), 'refs', len(C))

def clean(mz, it, prec):
    mz = np.asarray(mz, float); it = np.asarray(it, float); k = (mz > 0) & (it > 0) & (mz < prec - 1.0); mz, it = mz[k], it[k]
    if len(mz) > 150: o = np.argsort(-it)[:150]; mz, it = mz[o], it[o]
    o = np.argsort(mz); mz, it = mz[o], it[o]
    if len(it): k = it >= 0.01 * it.max(); mz, it = mz[k], it[k]
    return mz, (it / it.max() if len(it) else it)

def write_mgf(path, rows):
    with open(path, 'w') as f:
        for name, r in rows:
            mz, it = clean(r.ms2_mzs, r.ms2_normalized_intensities, r.precursor_mz)
            if len(mz) < 3: mz, it = np.array([50.0, 60.0, 70.0]), np.array([0.01, 0.01, 0.01])
            f.write(f"BEGIN IONS\nTITLE={name}\nPEPMASS={r.precursor_mz}\nCHARGE={'1+' if str(r.ionization_mode).lower().startswith('pos') else '1-'}\n"
                    f"IONMODE={'positive' if str(r.ionization_mode).lower().startswith('pos') else 'negative'}\nADDUCT={r.adduct}\nPRECURSOR_MZ={r.precursor_mz}\n")
            for a, b in zip(mz, it): f.write(f"{a:.5f} {b:.5f}\n")
            f.write("END IONS\n")
rows = [(f'q{i}', r) for i, r in enumerate(Q.itertuples())] + [(f'r{i}', r) for i, r in zip(C.index, C.itertuples())]
write_mgf('/kaggle/working/x1.mgf', rows); names = [n for n, _ in rows]; log('mgf written', len(names))

EMB = {}
def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True); log(cmd[:80], '->', r.returncode, (r.stdout + r.stderr)[-600:]); return r.returncode
# --- MS2DeepScore 2 (done in v2) ---
try:
    raise RuntimeError('skip')
    sh('pip install -q ms2deepscore onnxruntime')
    urllib.request.urlretrieve('https://zenodo.org/records/17826815/files/ms2deepscore_model.pt?download=1', '/kaggle/working/ms2ds.pt')
    from matchms.importing import load_from_mgf
    from matchms.filtering.default_pipelines import DEFAULT_FILTERS
    from matchms.filtering import SpectrumProcessor
    from ms2deepscore.models import load_model
    from ms2deepscore import MS2DeepScore
    sp = list(load_from_mgf('/kaggle/working/x1.mgf'))
    model = load_model('/kaggle/working/ms2ds.pt')
    E = MS2DeepScore(model).get_embedding_array(sp)
    EMB['ms2ds'] = (np.asarray([s.get('title') or s.get('compound_name') for s in sp]), E); log('ms2ds emb', E.shape)
except Exception as e:
    import traceback; traceback.print_exc(); log('ms2ds failed', repr(e)[:300])
# --- DreaMS (own Python 3.11 env via uv; pinned deps) ---
try:
    sh('pip install -q uv && uv venv -q -p 3.11 /kaggle/working/dv')
    sh('git clone -q https://github.com/pluskal-lab/DreaMS.git /kaggle/working/DreaMS')
    sh('cd /kaggle/working/DreaMS && VIRTUAL_ENV=/kaggle/working/dv uv pip install -q --no-deps -e . && VIRTUAL_ENV=/kaggle/working/dv uv pip install -q "numpy<2" torch pytorch-lightning torchmetrics pandas pyarrow h5py rdkit scikit-learn pandarallel matchms igraph fire huggingface_hub numba tqdm "msml @ git+https://github.com/roman-bushuiev/msml_legacy_architectures.git@main"')
    open('/kaggle/working/demb.py', 'w').write("import numpy as np\nfrom dreams.api import dreams_embeddings\n"
        "e = dreams_embeddings('/kaggle/working/x1.mgf', progress_bar=False)\nnp.save('/kaggle/working/dreams.npy', np.asarray(e))\n")
    sh('cd /kaggle/working && /kaggle/working/dv/bin/python demb.py')
    E = np.load('/kaggle/working/dreams.npy')
    EMB['dreams'] = (np.asarray(names), E); log('dreams emb', E.shape)
except Exception as e:
    import traceback; traceback.print_exc(); log('dreams failed', repr(e)[:300])

res = []
for meth, (nm, E) in EMB.items():
    idx = {n: i for i, n in enumerate(nm)}
    En = E / (np.linalg.norm(E, axis=1, keepdims=True) + 1e-9)
    for key, g in Q.groupby('inchikey14'):
        best = {}
        for qi in g.index:
            if f'q{qi}' not in idx or not len(pairs[qi]): continue
            qv = En[idx[f'q{qi}']]
            for ri in pairs[qi]:
                if f'r{ri}' not in idx: continue
                s = float(En[idx[f'r{ri}']] @ qv); k = C.at[ri, 'inchikey14']
                if s > best.get(k, -9): best[k] = s
        order = sorted(best, key=lambda k: -best[k])
        res.append(dict(method=meth, key=key, truth_in=key in best, rank=order.index(key) + 1 if key in best else 0,
                        top=best[order[0]] if order else np.nan, truth=best.get(key, np.nan),
                        wrong=max([v for k, v in best.items() if k != key], default=np.nan), n=len(best)))
df = pd.DataFrame(res); df.to_csv('/kaggle/working/x1_neural.csv', index=False)
for m, g in df[df.truth_in].groupby('method'):
    log(m, 'n', len(g), 'top1', round((g['rank'] == 1).mean(), 3), 'MRR', round((1 / g['rank']).mean(), 3))
