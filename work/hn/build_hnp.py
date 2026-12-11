"""HN (own experiment, 12-12): hard-negative listwise fine-tune of jnliang's public V10 forward model (CC0 code + weights).
HNP = CPU data-prep kernel. It writes /kaggle/working/hn_data.pkl:
  anchors   = train molecules (pool rows linked to train via train_sid) with up to 3 train spectra each
  negatives = same-formula, train-linked pool molecules (4 most Tanimoto-similar + 3 random), so 'looks like a train molecule'
              cannot be a shortcut (truth and negatives are both train molecules)
  caches    = MAGMa v2 fragment enumeration (max 255 frags, as the e160 inference), graphs (kit6.smiles_to_graph), element ids
Leak-free protocol: every molecule in jnliang's cv_excluded_train_inchikey14.csv (Stage-1 CV holdout) is barred from being a
negative, and anchors carry cv=True only if they are outside that list. The CV fine-tune uses cv anchors only, so the tuned
Stage-1 checkpoint can be scored on our 516-molecule ABCV2 cohort (cv_excluded & fold-0 holdout). Not a submission.
usage: .venv/bin/python work/hn/build_hnp.py   -> experiment/HNP.ipynb, experiment/HNPS_smoke.ipynb, experiment/sources_HNP.json"""
import ast, json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CODE = r'''
# HNP: data prep for a hard-negative fine-tune of V10 (own experiment). CPU only; not a submission.
import glob, hashlib, json, os, pickle, subprocess, sys, time
T0 = time.time()
def log(*a): print(f'[hnp {time.time() - T0:7.0f}s]', *a, flush=True)
def find(pat): return sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
SMOKE = __SMOKE__
N_CV, N_EX = (300, 30) if SMOKE else (30000, 3500)     # anchor molecules: CV-train / cv_excluded (the latter only for a FULL refit)
K_TOP, K_RND, SPEC_PER_MOL, MAX_PEAKS, SEED = 4, 3, 3, 256, 20261212
NP_LIBS = {'riken', 'gnps', 'massbank', 'mona', 'msdial', 'enveda-np-examples', 'masaryk', 'spectraverse'}
try:
    import rdkit
except ImportError:
    tag = f'cp{sys.version_info.major}{sys.version_info.minor}'
    whl = [w for w in find('rdkit-2026.3.3-*.whl') if tag in w]
    assert whl, 'no rdkit wheel for ' + tag
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
import numpy as np, pandas as pd, pyarrow.parquet as pq, rdkit
from rdkit import Chem, RDLogger, DataStructs
from rdkit.Chem import rdFingerprintGenerator
RDLogger.DisableLog('rdApp.*')
log('python', sys.version.split()[0], 'rdkit', rdkit.__version__, 'cpus', os.cpu_count())

def pick(name, pref):
    hits = find(name); assert hits, name
    log(name, {h: hashlib.md5(open(h, 'rb').read()).hexdigest()[:10] for h in hits})
    return ([h for h in hits if pref in h] or hits)[0]
for _n in ('magma_v2_kit.py', 'v6_phys_kit.py', 'v10_fwdfrag_kit.py'):
    _d = os.path.dirname(pick(_n, 'v10-fwdfrag'))
    if _d not in sys.path: sys.path.insert(0, _d)
import magma_v2_kit as mk, v6_phys_kit as kit6, v10_fwdfrag_kit as kit10
log('kits', mk.__file__, kit6.__file__, kit10.__file__)

ex = pd.read_csv(find('cv_excluded_train_inchikey14.csv')[0], dtype=str, keep_default_na=False)
EXCL = set(ex.inchikey14); log('cv_excluded', len(EXCL), ex.cv_holdout_role.value_counts().to_dict())
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
cols = pq.ParquetFile(TR[0]).schema_arrow.names; log('train', TR[0], cols)
tm = pd.read_parquet(TR[0], columns=['inchikey14', 'ingest_lib', 'instrument_type'])
log('train rows', len(tm), 'molecules', tm.inchikey14.nunique())
g = tm.groupby('inchikey14')
has_tims = g.instrument_type.agg(lambda s: bool((s == 'timsTOF').any())).to_dict()
has_np = g.ingest_lib.agg(lambda s: bool(set(map(str, s)) & NP_LIBS)).to_dict()

pool = pd.read_parquet(find('casmi26-v2-pool/pool_meta.parquet')[0], columns=['key', 'smiles', 'formula', 'mass', 'src', 'train_sid'])
assert pool.key.is_unique
lk = pool[pool.train_sid >= 0].copy()
best = None   # train_sid indexes the 275,810 unique train molecules; find which ordering (sorted / first appearance)
for name, arr in (('sorted', np.array(sorted(tm.inchikey14.unique()))), ('first', pd.unique(tm.inchikey14))):
    ik = arr[lk.train_sid.to_numpy()]; a = float((ik == lk.key.to_numpy()).mean())
    log('train_sid order', name, 'key == ik14', round(a, 4), {int(s): round(float((ik[lk.src.to_numpy() == s] == lk.key.to_numpy()[lk.src.to_numpy() == s]).mean()), 4) for s in (1, 3)})
    if best is None or a > best[1]: best = (name, a, ik)
lk['ik'] = best[2]; agree = best[1]
log('pool rows', len(pool), 'train-linked', len(lk), 'order', best[0], 'key == linked train ik14', round(agree, 4))
assert agree > 0.6, 'train_sid does not index the unique train molecules'
lk = lk.sort_values(['src', 'key']).drop_duplicates('ik')            # one pool row per train molecule (src 1 first)
lk['excl'] = lk.ik.isin(EXCL)
neg_ok = lk[~lk.excl]                                                  # negatives never come from the CV holdout
grp = {f: d for f, d in neg_ok.groupby('formula')}
lk['n_iso'] = [len(grp.get(f, ())) - (0 if e else 1) for f, e in zip(lk.formula, lk.excl)]
elig = lk[lk.n_iso >= 2].copy()
elig['w'] = [1.0 + 2.0 * has_tims.get(i, False) + 1.0 * has_np.get(i, False) for i in elig.ik]
log('eligible anchors', len(elig), 'cv', int((~elig.excl).sum()), 'excl', int(elig.excl.sum()))
rng = np.random.default_rng(SEED)
def sample(d, n):
    n = min(n, len(d)); return d.iloc[rng.choice(len(d), n, replace=False, p=(d.w / d.w.sum()).to_numpy())]
anc = pd.concat([sample(elig[~elig.excl], N_CV), sample(elig[elig.excl], N_EX)]).reset_index(drop=True)
log('anchors sampled', len(anc), 'cv', int((~anc.excl).sum()))

mg = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
_fp = {}
def fp(smi):
    if smi not in _fp:
        m = Chem.MolFromSmiles(smi); _fp[smi] = mg.GetFingerprint(m) if m is not None else None
    return _fp[smi]
negs, tani = [], []
for r in anc.itertuples(index=False):
    d = grp.get(r.formula); d = d[(d.key != r.key) & (d.ik != r.ik)]
    fa = fp(r.smiles)
    if fa is None or len(d) < 2:
        negs.append([]); tani.append([]); continue
    sm = d.smiles.tolist(); fps = [fp(s) for s in sm]
    ok = [i for i, f in enumerate(fps) if f is not None]
    t = np.array(DataStructs.BulkTanimotoSimilarity(fa, [fps[i] for i in ok]))
    ok = [i for i, ti in zip(ok, t) if ti < 0.999]; t = t[t < 0.999]
    order = np.argsort(-t, kind='stable')
    top = list(order[:K_TOP]); rest = order[K_TOP:]
    if len(rest): top += list(rng.choice(rest, min(K_RND, len(rest)), replace=False))
    negs.append([sm[ok[i]] for i in top]); tani.append([round(float(t[i]), 4) for i in top])
anc['negs'] = negs; anc['tani'] = tani
anc = anc[anc.negs.map(len) >= 2].reset_index(drop=True)
log('anchors with >= 2 negatives', len(anc), 'mean negs', round(anc.negs.map(len).mean(), 2),
    'mean tanimoto top1', round(float(np.mean([t[0] for t in anc.tani])), 3))

# spectra: up to 2 timsTOF (random) + the rest by base peak intensity, each filtered like the V10 scorer
spec_cols = ['inchikey14', 'ingest_lib', 'instrument_type', 'ionization_mode', 'adduct', 'precursor_mz', 'collision_energy_ev',
             'base_peak_intensity', 'ms2_mzs', 'ms2_normalized_intensities']
tr = pd.read_parquet(TR[0], columns=[c for c in spec_cols if c in cols], filters=[('inchikey14', 'in', anc.ik.tolist())])
log('spectra rows for anchors', len(tr))
def clean(mz, it, prec):
    mz = np.asarray(mz, np.float64); it = np.asarray(it, np.float64)
    if len(mz) != len(it) or not np.isfinite(prec) or prec <= 0: return None
    k = np.isfinite(mz) & np.isfinite(it) & (mz >= 40.0) & (mz < prec - 1.5) & (it > 0)
    mz, it = mz[k], it[k]
    if len(mz) < 3: return None
    k = it >= it.max() * 0.002; mz, it = mz[k], it[k]
    if len(mz) > MAX_PEAKS:
        ix = np.argsort(-it, kind='stable')[:MAX_PEAKS]; mz, it = mz[ix], it[ix]
    o = np.argsort(mz, kind='stable'); mz, it = mz[o], it[o]
    return (mz.astype(np.float64), (it / it.max()).astype(np.float32)) if len(mz) >= 3 else None
specs = {}
for ik, d in tr.groupby('inchikey14'):
    tims = d[d.instrument_type == 'timsTOF']; oth = d[d.instrument_type != 'timsTOF'].sort_values('base_peak_intensity', ascending=False, kind='stable')
    tims = tims.iloc[rng.permutation(len(tims))]
    out = []
    for part, cap in ((tims, 2), (oth, SPEC_PER_MOL)):
        n_part = 0
        for r in part.itertuples(index=False):
            if len(out) >= SPEC_PER_MOL or n_part >= cap: break
            c = clean(r.ms2_mzs, r.ms2_normalized_intensities, float(r.precursor_mz))
            if c is None: continue
            ad = str(r.adduct or ''); pol = 1 if kit6.parse_pol(r.ionization_mode, ad) >= 0 else -1
            ce, ck = kit6.parse_ce(getattr(r, 'collision_energy_ev', None))
            out.append(dict(mz=c[0], it=c[1], prec=float(r.precursor_mz), adduct=ad, aid=int(kit6.adduct_to_index(ad)), pol=pol,
                            ce=float(ce), ck=float(ck), tims=int(r.instrument_type == 'timsTOF'), lib=str(r.ingest_lib)))
            n_part += 1
    if out: specs[ik] = out
anc['specs'] = [specs.get(i, []) for i in anc.ik]
anc = anc[anc.specs.map(len) > 0].reset_index(drop=True)
del tr
log('anchors with spectra', len(anc), 'spectra', int(anc.specs.map(len).sum()),
    'tims share', round(float(np.mean([s['tims'] for ss in anc.specs for s in ss])), 3),
    'neg-mode share', round(float(np.mean([s['pol'] < 0 for ss in anc.specs for s in ss])), 3))

uniq = sorted(set(anc.smiles) | {s for n in anc.negs for s in n})
log('unique molecules to enumerate', len(uniq))
def work(smi):
    try:
        fi = mk.enumerate_cleavage_v2(smi, max_frags_out=255, return_masks=True)
        gr = kit6.smiles_to_graph(smi, max_atoms=96); mol = Chem.MolFromSmiles(smi)
        if fi is None or gr is None or mol is None or len(fi['mass']) == 0: return smi, None
        na = int(fi['n_atoms'])
        el = np.array([kit6.ELEM_MAP.get(a.GetAtomicNum(), 0) for a in mol.GetAtoms()][:na], dtype=np.uint8)
        fi = {k: fi[k] for k in ('mass', 'cost', 'depth', 'mask_lo', 'mask_hi', 'n_atoms', 'tot_mass') if k in fi}
        return smi, (fi, gr, el)
    except Exception as e:
        return smi, None
import multiprocessing as mp
cache, t1 = {}, time.time()
with mp.get_context('fork').Pool(os.cpu_count() or 4) as p:
    for i, (s, rec) in enumerate(p.imap_unordered(work, uniq, chunksize=32)):
        cache[s] = rec
        if (i + 1) % 20000 == 0: log('enumerated', i + 1, f'{(time.time() - t1) / (i + 1) * 1000:.1f} ms/mol wall')
bad = sum(v is None for v in cache.values()); log('enumeration done', len(cache), 'failed', bad, f'{time.time() - t1:.0f}s')
anc['negs'] = [[s for s in n if cache.get(s) is not None] for n in anc.negs]
anc = anc[np.array([cache.get(s) is not None for s in anc.smiles]) & (anc.negs.map(len) >= 2).to_numpy()].reset_index(drop=True)

# dataset checks: split leakage, duplicates, missing values
neg_iks = set(lk.set_index('smiles').loc[[s for n in anc.negs for s in n], 'ik']) if len(anc) else set()
assert not (neg_iks & EXCL), 'a negative is in the CV holdout'
assert not (set(anc[~anc.excl].ik) & EXCL), 'a cv anchor is in the CV holdout'
assert anc.ik.is_unique and anc.key.is_unique, 'duplicate anchors'
assert all(s not in n for s, n in zip(anc.smiles, anc.negs)), 'truth among its negatives'
assert all(np.isfinite(sp['mz']).all() and np.isfinite(sp['it']).all() and len(sp['mz']) >= 3 for ss in anc.specs for sp in ss)
mols = sorted(set(anc.smiles) | {s for n in anc.negs for s in n}); mi = {s: i for i, s in enumerate(mols)}
data = dict(version=1, seed=SEED, mols=mols, rec=[cache[s] for s in mols],
            anchors=[dict(m=mi[r.smiles], key=r.key, ik=r.ik, cv=not r.excl, formula=r.formula, negs=[mi[s] for s in r.negs],
                          tani=r.tani, specs=r.specs) for r in anc.itertuples(index=False)])
stats = dict(n_anchors=len(anc), n_cv=int((~anc.excl).sum()), n_excl=int(anc.excl.sum()), n_mols=len(mols), n_failed_enum=int(bad),
             n_spectra=int(anc.specs.map(len).sum()), mean_negs=float(anc.negs.map(len).mean()),
             tani_top1_mean=float(np.mean([t[0] for t in anc.tani])), elapsed_s=round(time.time() - T0, 1))
pickle.dump(data, open('/kaggle/working/hn_data.pkl', 'wb'), protocol=5)
json.dump(stats, open('/kaggle/working/hnp_stats.json', 'w'), indent=1)
log('stats', stats, 'pkl MB', round(os.path.getsize('/kaggle/working/hn_data.pkl') / 1e6, 1))
log('HNP DONE')
'''
for name, smoke in (('HNP', 0), ('HNPS_smoke', 1)):
    code = CODE.replace('__SMOKE__', str(smoke)); ast.parse(code)
    nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
          "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
    json.dump(nb, open(f'experiment/{name}.ipynb', 'w'))
src = {"datasetDataSources": ["jnliang/casmi26-scorers-training-code", "jnliang/casmi26-scorer-v10-fwdfrag",
                              "dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets", "metric/rdkit-2026-3-3-wheel"],
       "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"], "kernelDataSources": []}
json.dump(src, open('experiment/sources_HNP.json', 'w'))
print('ok hnp')
