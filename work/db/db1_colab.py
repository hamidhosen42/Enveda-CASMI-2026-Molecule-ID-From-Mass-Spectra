# %% [setup] DB1: DreaMS ssl backbone (host-allowed ssl_model.ckpt) + own contrastive head on permitted data.
# Build kernel, internet ON. Outputs (to /kaggle/working/db1): backbone weights, head weights, library embeddings, eval.
import os, sys, time, json, glob, types, subprocess, importlib, importlib.abc, importlib.machinery, re, gc, math
from pathlib import Path
T0 = time.time()
import threading
threading.Thread(target=lambda: (time.sleep(20 * 3600), print('[db1] watchdog: 20 h, exiting', flush=True), os._exit(3)),
                 daemon=True).start()
# Colab: data and outputs live in Google Drive (mounted at /content/drive before this script runs)
BASE = Path(os.environ.get('DB1_BASE', '/content/drive/MyDrive/15-Kaggle/Enveda CASMI 2026'))
OUT = BASE / 'db1_out'; OUT.mkdir(parents=True, exist_ok=True)
TMP = Path('/content/tmp'); TMP.mkdir(parents=True, exist_ok=True)
def log(*a):
    print('[db1 %6.0fs]' % (time.time() - T0), *a, flush=True)

def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    log(cmd[:90], '-> rc', r.returncode, (r.stdout + r.stderr)[-600:].replace('\n', ' | '))
    return r.returncode

sh(f'pip download -q --no-deps -d "{OUT}/wheels" pytorch-lightning==2.4.0 lightning-utilities==0.11.9 torchmetrics==1.4.2')   # pure-python wheels, reused offline on Kaggle
sh(f'pip install -q --no-deps "{OUT}"/wheels/*.whl')
sh('pip install -q rdkit')
sh(f'rm -rf "{OUT}/DreaMS_src" && git clone -q --depth 1 https://github.com/pluskal-lab/DreaMS "{OUT}/DreaMS_src"')
sh(f'cd "{OUT}/DreaMS_src" && git rev-parse HEAD > ../dreams_commit.txt && rm -rf .git tutorials docs assets experiments data')
CKPT = TMP / 'ssl_model.ckpt'
if not CKPT.exists():
    sh(f'wget -q -O {CKPT} https://huggingface.co/roman-bushuiev/DreaMS/resolve/main/ssl_model.ckpt')
log('ckpt bytes', CKPT.stat().st_size)

# %% [model] load the backbone with the repo's own class; unused optional deps are stubbed
STUB_ROOTS = {'ase', 'igraph', 'matchms', 'pandarallel', 'pynndescent', 'pyopenms', 'pyteomics', 'umap', 'wandb',
              'molplotly', 'fire', 'click'}
FORCE_STUB = {'umap', 'wandb', 'pynndescent'}   # real umap imports torchvision -> torch inspect walk crashed (v3)
def _stub_attr(n):
    if n.startswith('__') and n.endswith('__'):
        raise AttributeError(n)
    return _Any()

class _Any:
    def __init__(self, *a, **k): pass
    def __call__(self, *a, **k): return _Any()
    def __getattr__(self, n):
        if n.startswith('__') and n.endswith('__'):
            raise AttributeError(n)      # inspect/IPython read __file__ etc.; a fake value broke tracebacks (DB1 v3 hang)
        return _Any()
    def __iter__(self): return iter(())
    def __mro_entries__(self, bases): return (object,)

class _StubLoader(importlib.abc.Loader):
    def create_module(self, spec):
        m = types.ModuleType(spec.name); m.__path__ = []; m.__file__ = None; m.__getattr__ = _stub_attr; return m
    def exec_module(self, module): pass

class _StubFinder(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        root = name.split('.')[0]
        if root not in STUB_ROOTS:
            return None
        if root in FORCE_STUB:
            return importlib.machinery.ModuleSpec(name, _StubLoader(), is_package=True)
        for f in sys.meta_path:
            if f is self: continue
            try:
                s = f.find_spec(name, path, target)
            except Exception:
                s = None
            if s is not None:
                return None          # real module exists: use it
        return importlib.machinery.ModuleSpec(name, _StubLoader(), is_package=True)

sys.meta_path.insert(0, _StubFinder())
sys.path.insert(0, str(OUT / 'DreaMS_src'))
import numpy as np, pandas as pd, torch
for _try in range(30):   # any optional third-party module missing on this image is stubbed, then the import is retried
    try:
        from dreams.models.dreams.dreams import DreaMS as DreaMSModel
        import dreams.utils.data as du, dreams.utils.dformats as dformats
        break
    except ModuleNotFoundError as _e:
        _root = str(_e.name or '').split('.')[0]
        if not _root or _root.startswith('dreams') or _root in STUB_ROOTS or _root in ('torch', 'numpy', 'pandas'):
            raise
        STUB_ROOTS.add(_root); log('stubbed missing module', _root)
        for _m in [m for m in sys.modules if m == 'dreams' or m.startswith('dreams.')]:
            del sys.modules[_m]

def safe_load(path):
    """torch.load with weights_only=True; allow-list only classes from argparse/pathlib/dreams/numpy as they appear."""
    import argparse, pickle
    allowed = []
    for _ in range(40):
        try:
            with torch.serialization.safe_globals(allowed):
                return torch.load(path, map_location='cpu', weights_only=True)
        except pickle.UnpicklingError as e:
            m = re.search(r'GLOBAL ([\w\.]+)\.(\w+) was not an allowed global', str(e))
            if not m:
                raise
            mod, name = m.group(1), m.group(2)
            if not (mod.startswith('dreams') or mod.startswith('msml.') or mod in ('argparse', 'pathlib', 'collections')
                    or mod.startswith('numpy') or mod.startswith('torch')):
                raise RuntimeError('refusing to unpickle ' + mod + '.' + name)
            # the public ssl checkpoint was saved when the package was called msml (now dreams); the pickle names
            # msml.utils.data.SpectrumPreprocessor and msml.utils.dformats.DataFormatA, which live in dreams.utils.*
            real = 'dreams.' + mod[len('msml.'):] if mod.startswith('msml.') else mod
            obj = getattr(importlib.import_module(real), name)
            full = mod + '.' + name
            if any((a[1] if isinstance(a, tuple) else None) == full for a in allowed):
                raise RuntimeError('allow-list had no effect for ' + full)
            # (obj, name): the pickle's name can differ from obj.__module__ (py3.13: pathlib.PosixPath lives in pathlib._local)
            allowed.append((obj, full))
            log('allow-listed', full, '(defined in %s)' % getattr(obj, '__module__', '?'))
    raise RuntimeError('too many globals')

ck = safe_load(CKPT)
hp = ck['hyper_parameters']
model = DreaMSModel(**hp)
miss, unexp = model.load_state_dict(ck['state_dict'], strict=False)
log('state_dict missing', len(miss), miss[:5], 'unexpected', len(unexp), unexp[:5])
for attr in ('ff_out', 'mz_masking_loss', 'ro_out'):
    if hasattr(model, attr):
        delattr(model, attr)
DEV = torch.device('cuda')
model = model.to(DEV).eval()   # fp32: Fourier features of m/z need full precision
CHARGE = bool(getattr(model, 'charge_feature', False))
log('d_model', model.d_model, 'n_layers', model.n_layers, 'charge_feature', CHARGE)
args_dict = {k: (str(v) if isinstance(v, Path) else v) for k, v in vars(hp['args']).items()}
json.dump(args_dict, open(OUT / 'dreams_args.json', 'w'), default=str, indent=1)
torch.save(model.state_dict(), OUT / 'dreams_ssl_backbone_fp32.pt')
del ck; gc.collect()

N_PEAKS, PREC_INT = 100, 1.1

def prep(mz, it, prec):
    """DreaMS SpectrumPreprocessor (DataFormatA, n_highest_peaks=100): top peaks by intensity, m/z order, pad, base-peak
    relative intensity, precursor token (prec, 1.1) first. Returns (101, 2) float32."""
    mz = np.asarray(mz, np.float64); it = np.asarray(it, np.float64)
    ok = (mz > 0) & (it > 0) & np.isfinite(mz) & np.isfinite(it)
    mz, it = mz[ok], it[ok]
    out = np.zeros((N_PEAKS + 1, 2), np.float32)
    out[0] = (prec, PREC_INT)
    if len(mz):
        if len(mz) > N_PEAKS:
            keep = np.sort(np.argsort(it)[-N_PEAKS:]); mz, it = mz[keep], it[keep]
        o = np.argsort(mz); mz, it = mz[o], it[o]
        out[1:1 + len(mz), 0] = mz; out[1:1 + len(mz), 1] = it / it.max()
    return out

@torch.inference_mode()
def embed(specs, bs=256):     # bs=1024 OOMs: graphormer pair features are (bs, 101, 101, d)
    """specs: (N, 101, 2) float32 -> (N, d) float16 precursor-token embeddings of the last layer."""
    res = np.zeros((len(specs), model.d_model), np.float16)
    for i in range(0, len(specs), bs):
        x = torch.from_numpy(specs[i:i + bs]).to(DEV)
        if CHARGE:
            h = model(x, torch.ones(len(x), device=DEV))
        else:
            h = model(x, None)
        res[i:i + bs] = h[:, 0, :].float().cpu().numpy().astype(np.float16)
    return res

# sanity: deterministic and finite
_t = np.stack([prep([50, 80, 120.5], [1, 5, 2], 200.1), prep([60, 90], [3, 1], 150.0)])
_e = embed(_t)
assert np.isfinite(_e.astype(np.float32)).all() and np.abs(_e.astype(np.float32)).sum() > 0
log('embed self-test ok', _e.shape)

# TorchScript export (optional convenience; the scoring notebook can also rebuild from the state dict)
try:
    class _W(torch.nn.Module):
        def __init__(self, m): super().__init__(); self.m = m
        def forward(self, x): return self.m(x, None)[:, 0, :]
    if not CHARGE:
        ex = torch.from_numpy(np.stack([prep([50 + i, 80, 120.5], [1, 5, 2], 200.1) for i in range(8)])).to(DEV)
        ts = torch.jit.trace(_W(model), ex, check_trace=False)
        x2 = torch.from_numpy(np.stack([prep([51, 99, 130.5, 140], [1, 5, 2, 7], 300.1) for _ in range(5)])).to(DEV)
        d = (ts(x2).float() - _W(model)(x2).float()).abs().max().item()
        log('torchscript max diff', d)
        if d < 1e-2:
            ts.save(str(OUT / 'dreams_ssl_ts_fp32.pt'))
except Exception as e:
    log('torchscript export skipped:', repr(e)[:300])

# %% [data] reference spectra: train.parquet (all libraries; enveda-180 capped) + taeyangg4 extlib without NIST rows
INP = BASE
train_p = BASE / 'data' / 'train.parquet'
import pyarrow.parquet as pq
sch = pq.read_schema(train_p).names
log('train columns', sch)
want = [c for c in ['ingest_lib', 'inchikey14', 'normalized_smiles', 'adduct', 'ionization_mode', 'precursor_mz',
                    'ms2_mzs', 'ms2_normalized_intensities', 'instrument_type', 'collision_energy_orig'] if c in sch]
pf = pq.ParquetFile(train_p)
E180_CAP = 1          # v7 on Kaggle: cap 3 kept 962k enveda-180 rows and the embedding took 5.2 h
rows_meta, specs_all = [], []
seen180 = {}
for rg in range(pf.num_row_groups):
    df = pf.read_row_group(rg, columns=want).to_pandas()
    for r in df.itertuples(index=False):
        lib = str(r.ingest_lib); key = str(r.inchikey14)
        if lib == 'enveda-180':
            k = (key, str(r.adduct)); c = seen180.get(k, 0)
            if c >= E180_CAP: continue
            seen180[k] = c + 1
        prec = float(r.precursor_mz)
        specs_all.append(prep(r.ms2_mzs, r.ms2_normalized_intensities, prec))
        mode = 1 if 'pos' in str(getattr(r, 'ionization_mode', '')).lower() or str(r.adduct).endswith('+') else -1
        rows_meta.append((lib, key, str(getattr(r, 'normalized_smiles', '')), str(r.adduct), mode, prec,
                          str(getattr(r, 'instrument_type', '')), str(getattr(r, 'collision_energy_orig', ''))))
    del df
    if rg % 10 == 0: log('train row group', rg, '/', pf.num_row_groups, 'kept', len(rows_meta))
n_train = len(rows_meta)

meta_hits = sorted(glob.glob(str(INP) + '/**/ext_meta.parquet', recursive=True), key=len)
mz_hits = sorted(glob.glob(str(INP) + '/**/ext_mz.npy', recursive=True), key=len)
in_hits = sorted(glob.glob(str(INP) + '/**/ext_in.npy', recursive=True), key=len)
n_ext = 0
if meta_hits and mz_hits and in_hits:
    em = pd.read_parquet(meta_hits[0]); log('extlib columns', list(em.columns), len(em))
    nist = em['source_library'].astype(str).str.contains('NIST', case=False, na=False)
    log('extlib NIST rows excluded', int(nist.sum()))
    mz_all = np.load(mz_hits[0], mmap_mode='r'); in_all = np.load(in_hits[0], mmap_mode='r')
    for idx, r in em[~nist].iterrows():
        prec = float(r['precursor_mz'])
        if not np.isfinite(prec) or prec <= 0: continue
        specs_all.append(prep(mz_all[idx], in_all[idx], prec))
        mode = 1 if 'pos' in str(r.get('ionization_mode', 'pos')).lower() else -1
        rows_meta.append(('ext:' + str(r.get('source_library', '')), str(r.get('inchikey14', '')),
                          str(r.get('normalized_smiles', '')), str(r.get('adduct', '')), mode, prec, '', ''))
        n_ext += 1
META = pd.DataFrame(rows_meta, columns=['lib', 'key', 'smiles', 'adduct', 'mode', 'prec', 'instrument', 'ce'])
SPECS = np.stack(specs_all); del specs_all, rows_meta; gc.collect()
log('spectra', len(META), 'train', n_train, 'ext', n_ext, 'libs', META.lib.value_counts().head(15).to_dict())

# %% [embed]
t = time.time()
EMB = embed(SPECS)
log('embedded', EMB.shape, '%.0f spectra/s' % (len(EMB) / (time.time() - t)))
np.save(TMP / 'ssl_emb.npy', EMB); log('ssl embeddings cached')

# %% [head] contrastive projection head on ssl embeddings; structures split fold-safe
rng = np.random.default_rng(0)
keys = META.key.values
NPX_KEYS = set(META.key[META.lib == 'enveda-np-examples'])
all_keys = np.array(sorted(set(keys) - {'', 'nan', 'None'}))
other = np.array([k for k in all_keys if k not in NPX_KEYS])
hold = set(rng.choice(other, size=max(1, len(other) // 20), replace=False)) | NPX_KEYS
tr_mask = np.array([(k not in hold) and k not in ('', 'nan', 'None') for k in keys])
tr_idx = np.where(tr_mask)[0]
grp = pd.Series(tr_idx).groupby(keys[tr_idx]).apply(list)
grp = grp[grp.map(len) >= 2]
gkeys = grp.index.values; glist = grp.values
gmass = META.prec.values[[g[0] for g in glist]]
order_mass = np.argsort(gmass)
log('head train structures', len(gkeys), 'held-out structures', len(hold))

D = EMB.shape[1]
class Head(torch.nn.Module):
    def __init__(self, d=D, h=1024, o=256):
        super().__init__()
        self.net = torch.nn.Sequential(torch.nn.Linear(d, h), torch.nn.GELU(), torch.nn.LayerNorm(h), torch.nn.Linear(h, o))
        self.skip = torch.nn.Linear(d, o, bias=False)
    def forward(self, x):
        return torch.nn.functional.normalize(self.net(x) + self.skip(x), dim=-1)

EMB_T = torch.from_numpy(EMB)   # cpu fp16
head = Head().to(DEV)
opt = torch.optim.AdamW(head.parameters(), lr=1e-3, weight_decay=1e-4)
STEPS, B, TEMP = 6000, 1024, 0.05
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=1e-3, total_steps=STEPS, pct_start=0.05)
for step in range(STEPS):
    if step % 2 == 0:
        gi = rng.choice(len(gkeys), size=B, replace=False)
    else:                                                   # near-isobaric batch: hard negatives
        s0 = rng.integers(0, max(1, len(order_mass) - B)); gi = order_mass[s0:s0 + B]
    a = np.array([glist[g][rng.integers(len(glist[g]))] for g in gi])
    b = np.array([glist[g][rng.integers(len(glist[g]))] for g in gi])
    same = a == b
    if same.any():
        b[same] = [glist[g][(glist[g].index(x) + 1) % len(glist[g])] for g, x in zip(gi[same], a[same])]
    xa = head(EMB_T[a].to(DEV).float()); xb = head(EMB_T[b].to(DEV).float())
    logits = xa @ xb.T / TEMP
    lab = torch.arange(len(gi), device=DEV)
    loss = 0.5 * (torch.nn.functional.cross_entropy(logits, lab) + torch.nn.functional.cross_entropy(logits.T, lab))
    opt.zero_grad(); loss.backward(); opt.step(); sched.step()
    if step % 500 == 0: log('head step', step, 'loss %.4f' % loss.item())
head.eval()
torch.save(head.state_dict(), OUT / 'db1_head.pt')

@torch.inference_mode()
def project(E, bs=8192):
    out = np.zeros((len(E), 256), np.float16)
    for i in range(0, len(E), bs):
        out[i:i + bs] = head(torch.from_numpy(E[i:i + bs]).to(DEV).float()).cpu().numpy().astype(np.float16)
    return out
PROJ = project(EMB)
def l2n(E, bs=200000):
    """row-normalised fp16 copy, in chunks (v7 died here: a full fp32 copy of 2.5M x 1024 needs ~20 GB)"""
    out = np.empty(E.shape, np.float16)
    for i in range(0, len(E), bs):
        x = E[i:i + bs].astype(np.float32); out[i:i + bs] = x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-8)
    return out

# %% [eval] retrieval of held-out structures: enveda-np-examples (timsTOF, natural products) and 5% other structures
def cos_peaks(a, b, tol=0.02):
    ma, ia = a[1:, 0], np.sqrt(a[1:, 1]); mb, ib = b[1:, 0], np.sqrt(b[1:, 1])
    ma, ia = ma[ma > 0], ia[a[1:, 0] > 0]; mb, ib = mb[mb > 0], ib[b[1:, 0] > 0]
    if not len(ma) or not len(mb): return 0.0
    s = 0.0; used = set()
    for i in np.argsort(-ia):
        j = np.searchsorted(mb, ma[i] - tol); best = -1; bv = 0
        while j < len(mb) and mb[j] <= ma[i] + tol:
            if j not in used and ib[j] > bv: best, bv = j, ib[j]
            j += 1
        if best >= 0: used.add(best); s += ia[i] * ib[best]
    return s / (np.linalg.norm(ia) * np.linalg.norm(ib) + 1e-12)

prec = META.prec.values; mode = META['mode'].values; libs = META.lib.values
ref_ok = np.array([k not in ('', 'nan', 'None') for k in keys])
order_p = np.argsort(prec); prec_sorted = prec[order_p]
SSL_N = l2n(EMB); PRJ_N = l2n(PROJ)

def evaluate(q_mask, name, tol_da=0.02, max_q=4000):
    q_idx = np.where(q_mask)[0]
    qk = keys[q_idx]
    by_key = pd.Series(q_idx).groupby(qk).apply(list)
    if len(by_key) > max_q:
        by_key = by_key.sample(max_q, random_state=0)
    res = {m: [] for m in ('cos', 'ssl', 'head', 'cos+head')}
    n_present = 0
    for true_key, qs in by_key.items():
        qlib = set(libs[qs])
        score = {m: {} for m in res}
        for q in qs:
            lo = np.searchsorted(prec_sorted, prec[q] - tol_da); hi = np.searchsorted(prec_sorted, prec[q] + tol_da)
            cand = order_p[lo:hi]
            cand = cand[(mode[cand] == mode[q]) & ref_ok[cand] & ~np.isin(libs[cand], list(qlib)) & (cand != q)]
            if not len(cand): continue
            s_ssl = SSL_N[cand].astype(np.float32) @ SSL_N[q].astype(np.float32); s_head = PRJ_N[cand].astype(np.float32) @ PRJ_N[q].astype(np.float32)
            s_cos = np.array([cos_peaks(SPECS[q], SPECS[c]) for c in cand]) if len(cand) <= 400 else np.zeros(len(cand))
            for c, a1, a2, a3 in zip(cand, s_cos, s_ssl, s_head):
                k = keys[c]
                for m, v in (('cos', a1), ('ssl', a2), ('head', a3), ('cos+head', 0.5 * a1 + 0.5 * a3)):
                    if v > score[m].get(k, -9): score[m][k] = v
        if true_key not in score['cos']: continue
        n_present += 1
        for m in res:
            ranked = sorted(score[m].items(), key=lambda kv: -kv[1])
            r = [k for k, _ in ranked].index(true_key) + 1
            res[m].append(r)
    out = {'queries': int(len(by_key)), 'true_in_refs': n_present}
    for m, rs in res.items():
        rs = np.array(rs)
        if len(rs):
            out[m] = dict(hit1=float((rs == 1).mean()), hit5=float((rs <= 5).mean()), mrr=float((1 / rs).mean()))
    log('EVAL', name, json.dumps(out))
    return out

EVAL = {}
EVAL['np_examples'] = evaluate(libs == 'enveda-np-examples', 'np_examples')
other_hold = np.array([(k in hold) and (k not in NPX_KEYS) for k in keys]) & ~np.char.startswith(libs.astype(str), 'ext:')
EVAL['holdout_train_libs'] = evaluate(other_hold, 'holdout_train_libs', max_q=600)
json.dump(EVAL, open(OUT / 'db1_eval.json', 'w'), indent=1)

# %% [save] reference library for scoring: projected embeddings + ssl embeddings (fp16) + meta
keep = ref_ok
META[keep].reset_index(drop=True).to_parquet(OUT / 'db1_ref_meta.parquet')
np.save(OUT / 'db1_ref_head256.npy', PROJ[keep])
np.save(OUT / 'db1_ref_ssl1024.npy', EMB[keep])
json.dump(dict(n_ref=int(keep.sum()), n_train=n_train, n_ext=n_ext, e180_cap=E180_CAP, steps=STEPS, temp=TEMP,
               seconds=round(time.time() - T0)), open(OUT / 'db1_info.json', 'w'), indent=1)
log('DONE', sorted(os.listdir(OUT)))
