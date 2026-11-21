# RG1 (RGEA phase 1): leak-free candidate windows + FPNet scores for TR (fold-0 'hold'), T1 (np-examples, timsTOF) and
# T2 (XN, extlib structures not in train). See work/rgea/PREREG.md. Runs on Kaggle (GPU).
# Outputs in /kaggle/working/rg1/: queries.parquet, cands.parquet, query_spectra.parquet, manifest.json
import glob, json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd

T0 = time.time()
OUT = Path('/kaggle/working/rg1'); OUT.mkdir(parents=True, exist_ok=True)
N_TR = int(os.environ.get('RG1_NTR', '24000'))
XN_KEYS = __XN_KEYS__


def log(*a):
    print(f'[rg1 {time.time() - T0:7.0f}s]', *a, flush=True)


def find(pattern):
    hits = sorted(glob.glob('/kaggle/input/**/' + pattern, recursive=True), key=len)
    assert hits, pattern
    return hits[0]


CODE = str(Path(find('casmi26-v3-models/code/casmi/fpnet.py')).parents[1])
POOL = str(Path(find('casmi26-v2-pool/pool_meta.parquet')).parent)
FOLD = str(Path(find('casmi26-fold-safe-fpnet/split.parquet')).parent)
TRAIN = find('enveda*/train.parquet') if glob.glob('/kaggle/input/**/enveda*/train.parquet', recursive=True) else find('train.parquet')
EXT = str(Path(find('ext_meta.parquet')).parent)
log('code', CODE, '| pool', POOL, '| fold', FOLD, '| train', TRAIN, '| ext', EXT)
sys.path.insert(0, CODE)
RUN = Path('/kaggle/working/rg1_run'); (RUN / 'work').mkdir(parents=True, exist_ok=True)
os.chdir(RUN)
for f in ['pool_meta.parquet', 'pool_fp.npy', 'fp_bits.npy', 'train_structs.parquet']:
    if not os.path.exists(f'work/{f}'):
        os.symlink(os.path.join(POOL, f), f'work/{f}')
if not os.path.exists('work/split.parquet'):
    os.symlink(os.path.join(FOLD, 'split.parquet'), 'work/split.parquet')
import torch
from casmi import fpnet, traindata, chem
from casmi.build import build_spec_cache, LIB_IX
from casmi.spectra import merge_spectra
if not os.path.exists('work/spec_meta.parquet'):
    build_spec_cache(TRAIN, 'work')
log('spec cache ready')
D = traindata.Data('cpu', holdout_folds=('hold', 'np'))
pool = pd.read_parquet('work/pool_meta.parquet', columns=['key', 'mass'])
key2pid = dict(zip(pool.key.values, np.arange(len(pool))))
st = pd.read_parquet('work/train_structs.parquet', columns=['sid', 'key'])
sid2key = dict(zip(st.sid.values, st.key.values))
assert np.all(np.diff(D.pmass) >= 0), 'pool must be mass-sorted'

# ---- query groups --------------------------------------------------------------------------------------------------
rng = np.random.default_rng(12345)


def groups_of(mask):
    g = {}
    for i in np.where(mask)[0]:
        g.setdefault((int(D.sid[i]), int(D.mode[i])), []).append(int(i))
    return g


g_tr = groups_of(np.isin(D.fold[D.sid], ['hold']))
keys = sorted(g_tr)
if len(keys) > N_TR:
    keys = [keys[i] for i in sorted(rng.choice(len(keys), N_TR, replace=False))]
g_t1 = groups_of(np.isin(D.fold[D.sid], ['np']) & (D.lib == LIB_IX['enveda-np-examples']))
queries = []   # dict(set, key14, mode, items=[(mz, it, prec, adduct_ix, ce)], adduct)
for s, gg, kk in (('TR', g_tr, keys), ('T1', g_t1, sorted(g_t1))):
    for k in kk:
        idx = gg[k][:8]
        queries.append(dict(set=s, key14=str(sid2key[k[0]]), mode=k[1],
                            spec=[(D.mz[D.off[i]:D.off[i + 1]], D.it[D.off[i]:D.off[i + 1]], float(D.prec[i]), int(D.adduct[i]),
                                   float(D.ce[i]), int(D.ce_n[i])) for i in idx]))
log('TR groups', sum(q['set'] == 'TR' for q in queries), '| T1 groups', sum(q['set'] == 'T1' for q in queries))

# T2 from the extlib (not in train): squared intensities (extlib stores sqrt(int/max))
NORM = {'[M+H-H2O]+': '[M-H2O+H]+', '[M+H-2H2O]+': '[M-2H2O+H]+', '[M+HCOO]-': '[M+CH2O2-H]-', '[M+FA-H]-': '[M+CH2O2-H]-',
        '[M-H-H2O]-': '[M-H2O-H]-'}
TEST_ADDUCTS = {'[M+H]+', '[M+NH4]+', '[M-H2O+H]+', '[M-2H2O+H]+', '[M+Na]+', '[M+K]+', '[M-H]-', '[M-H2O-H]-', '[M+CH2O2-H]-', '[M+Cl]-'}
em = pd.read_parquet(os.path.join(EXT, 'ext_meta.parquet'))
emz = np.load(os.path.join(EXT, 'ext_mz.npy'), mmap_mode='r'); ein = np.load(os.path.join(EXT, 'ext_in.npy'), mmap_mode='r')
em['ad'] = em.adduct.map(lambda a: NORM.get(a, a))
sel = em[em.inchikey14.astype(str).isin(set(XN_KEYS)) & em.ad.isin(TEST_ADDUCTS)]
g_t2 = {}
for i, r in sel.iterrows():
    M = XN_KEYS[str(r.inchikey14)][0]
    nm = float(chem.neutral_mass(np.array([float(r.precursor_mz)]), np.array([r.ad]))[0])
    if not np.isfinite(nm) or abs(nm - M) / M * 1e6 > 20:
        continue
    mz = np.asarray(emz[i], np.float64); it = np.asarray(ein[i], np.float64) ** 2
    m = (mz > 0) & (it > 0)
    if m.sum() < 3:
        continue
    o = np.argsort(mz[m]); mz, it = mz[m][o], it[m][o] / it[m].max()
    mode = 1 if r.ad.endswith('+') else -1
    g_t2.setdefault((str(r.inchikey14), mode), []).append((mz, it, float(r.precursor_mz), int(chem.adduct_index(r.ad)), np.nan, 0))
for (k, mode), sp in sorted(g_t2.items()):
    queries.append(dict(set='T2', key14=k, mode=mode, spec=sp[:8]))
log('T2 groups', sum(q['set'] == 'T2' for q in queries))

# ---- FPNet scoring -----------------------------------------------------------------------------------------------------
dev = 'cuda'
PFP = D.PFP.to(dev); nb = D.nbits
dtype = fpnet.autocast_dtype(dev)


def load(p):
    ck = torch.load(p, map_location='cpu', weights_only=True)
    m = fpnet.FPNet(ck['nbits'], d=ck['d'], layers=ck['layers'], heads=ck.get('heads', 8))
    m.load_state_dict(ck['model'])
    return m.to(dev).eval()


fold_ckpts = sorted(glob.glob(os.path.join(FOLD, 'fpnet_fold*.pt')))
log('fpnet checkpoints', [os.path.basename(p) for p in fold_ckpts])
m0 = load(os.path.join(FOLD, 'fpnet_fold0.pt'))
mall = [load(p) for p in fold_ckpts]


def item_of(q):
    sp = q['spec']
    if len(sp) == 1:
        mz, it, prec, ad, ce, cen = sp[0]; nm_ = max(1, cen)
    else:
        mz, it = merge_spectra([(s[0], s[1]) for s in sp]); prec, ad = sp[0][2], sp[0][3]
        ces = np.array([s[4] for s in sp], float); ces = ces[~np.isnan(ces)]; ce = ces.mean() if len(ces) else np.nan
        nm_ = int(sum(max(1, s[5]) for s in sp))
    pm, pi = fpnet.prep_peaks(mz, it, prec)
    return dict(mz=pm, it=pi, prec=float(prec), adduct_ix=int(ad), ce=0.0 if np.isnan(ce) else float(ce),
                ce_known=0.0 if np.isnan(ce) else 1.0, n_merged=min(nm_, 8), mode=float(q['mode'])), (mz, it, prec)


qrows, crows, srows = [], [], []
with torch.no_grad():
    for s in range(0, len(queries), 128):
        chunk = queries[s:s + 128]
        built = [item_of(q) for q in chunk]
        inp = fpnet.collate([b[0] for b in built], dev)
        with torch.autocast(dev, dtype=dtype):
            z0 = m0(*inp)[0].float()
            za = torch.stack([m(*inp)[0].float() for m in mall]).mean(0) if len(mall) > 1 else z0
        for r, q in enumerate(chunk):
            qid = s + r
            sp0 = q['spec'][0]
            adname = chem.ADDUCT_LIST[sp0[3]] if 0 <= sp0[3] < len(chem.ADDUCT_LIST) - 1 else None
            nm = float(chem.neutral_mass(np.array([sp0[2]]), np.array([adname]))[0]) if adname else np.nan
            if not np.isfinite(nm):
                pid_t = key2pid.get(q['key14'], -1); nm = float(D.pmass[pid_t]) if pid_t >= 0 else np.nan
            tol = nm * 10e-6
            lo = int(np.searchsorted(D.pmass, nm - tol, 'left')); hi = int(np.searchsorted(D.pmass, nm + tol, 'right'))
            pid_t = key2pid.get(q['key14'], -1)
            sc0 = (fpnet.unpack_gpu(PFP[lo:hi], nb) @ z0[r]).cpu().numpy() if hi > lo else np.zeros(0)
            sca = (fpnet.unpack_gpu(PFP[lo:hi], nb) @ za[r]).cpu().numpy() if hi > lo else np.zeros(0)
            qrows.append(dict(qid=qid, set=q['set'], key14=q['key14'], mode=q['mode'], n_spec=len(q['spec']), nm=nm,
                              lo=lo, hi=hi, truth_pid=pid_t, truth_in_window=bool(lo <= pid_t < hi)))
            for j in range(hi - lo):
                crows.append((qid, lo + j, float(sc0[j]), float(sca[j])))
            mzm, itm, prec = built[r][1]
            srows.append(dict(qid=qid, prec=prec, adduct_ix=sp0[3], mz=np.asarray(mzm, np.float32), it=np.asarray(itm, np.float32)))
        if (s // 128) % 40 == 0:
            log('scored', s + len(chunk), '/', len(queries))
Q = pd.DataFrame(qrows)
C = pd.DataFrame(crows, columns=['qid', 'pid', 'fp0', 'fp_all'])
Q.to_parquet(OUT / 'queries.parquet', index=False); C.to_parquet(OUT / 'cands.parquet', index=False)
pd.DataFrame(srows).to_parquet(OUT / 'query_spectra.parquet', index=False)


def mrr(qs, col):
    rr = []
    for q in qs.itertuples():
        if not q.truth_in_window:
            rr.append(0.0); continue
        c = C[C.qid == q.qid]
        sc = c[col].values; t = int(np.where(c.pid.values == q.truth_pid)[0][0])
        rank = int((sc > sc[t]).sum()) + 1
        rr.append(1.0 / rank if rank <= 25 else 0.0)
    return float(np.mean(rr))


man = dict(n_queries=len(Q), sets=Q.set.value_counts().to_dict(), median_window=float((Q.hi - Q.lo).median()),
           truth_in_window={k: float(v) for k, v in Q.groupby('set').truth_in_window.mean().items()},
           checkpoints=[os.path.basename(p) for p in fold_ckpts], seconds=round(time.time() - T0))
for s in ('T1', 'T2'):
    qs = Q[Q.set == s]
    man[f'{s}_mrr_fp0'] = mrr(qs, 'fp0'); man[f'{s}_mrr_fpall'] = mrr(qs, 'fp_all')
qs = Q[Q.set == 'TR'].sample(min(2000, (Q.set == 'TR').sum()), random_state=0)
man['TR2000_mrr_fp0'] = mrr(qs, 'fp0')
json.dump(man, open(OUT / 'manifest.json', 'w'), indent=1)
log(json.dumps(man))
