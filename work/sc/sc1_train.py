# ===== hosen42 SC1: extra spectrum->structure scorers for the VT neural rerank (public kit, competition train only) =====
# Kit: sanpier/casmi-spectrum-model-v1 (same architecture as bgunshui v2 / ishankarnick x1full; width 192, 3 layers).
# Phase 1 (offline check): 2 seeds on the kit's train split; diagnostic MRR@25 of each seed and of their score average
#          on the kit's fixed held-out candidate sets. Shows whether averaging seeds helps at all.
# Phase 2 (deliverable): 3 seeds refit on ALL identities, x1full recipe (210 epochs x 500 steps), saved as
#          /kaggle/working/sc1/s{k}/final_model.pt + config_used.json (the VT runner loads exactly this layout).
# Data: competition train.parquet only. No external spectra, so no NIST question.
import os, sys, json, time, glob, shutil
from pathlib import Path
T0 = time.monotonic(); WALL = 11.3 * 3600
SMOKE = os.environ.get('SC1_SMOKE') == '1'          # local CPU smoke test: tiny data, 2 epochs x 5 steps
def left(): return WALL - (time.monotonic() - T0)
def log(*a): print(f'[sc1 {time.monotonic() - T0:7.0f}s]', *a, flush=True)

KIT = Path(os.environ.get('SC1_KIT') or Path(sorted(glob.glob('/kaggle/input/**/casmi_spectrum_model_v1/train.py', recursive=True))[0]).parent)
W = Path(os.environ.get('SC1_OUT', '/kaggle/working')); SRC = Path(os.environ.get('SC1_TMP', '/tmp')) / 'sc1_kit'; SRC.mkdir(parents=True, exist_ok=True)
for f in ('features.py', 'model.py', 'prepare.py', 'train.py'):
    shutil.copy(KIT / f, SRC / f)
sys.path.insert(0, str(SRC))
import numpy as np, torch
import prepare as P, train as T
TRAIN = os.environ.get('SC1_TRAIN') or sorted(glob.glob('/kaggle/input/**/train.parquet', recursive=True),
               key=lambda p: ('mass-spectra' not in p.lower(), len(p)))[0]
TMP = Path(os.environ.get('SC1_TMP', '/tmp'))
CFG = json.load(open(KIT / 'config.json'))
CFG.update(train_path=TRAIN, external_paths=[], work=str(TMP / 'sc1_cache'), output=str(TMP / 'sc1_unused'),
           max_validation_molecules=2000, require_gpu=not SMOKE, patience=10 ** 6)
if SMOKE:
    CFG.update(steps_per_epoch=5, batch_size=16, max_validation_molecules=30, val_candidates=32, negative_pool=32)
HOLD_EPOCHS, REFIT_EPOCHS = (2, 2) if SMOKE else (60, 210)
log('kit', KIT, 'train', TRAIN, 'gpu', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'none (cpu)')

# ---- prepare (featurise train.parquet once) ----
if not Path(CFG['work'], 'fingerprints.npy').exists():
    rep = P.prepare(CFG)
    log('prepared spectra', rep['spectra'], 'molecules', rep['molecules'], 'validation ids', rep['validation_identities'])
DEV = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
DATA = T.Data(CFG)
log('data loaded; train ids', len(DATA.train), 'val ids', len(DATA.val))

# ---- phase 1: seed-ensemble diagnostic on the kit holdout ----
# HOLD_EPOCHS set above
res = {}
cands = None
models = []
for k, seed in enumerate((20261127, 20261128)):
    if left() < 7.5 * 3600:
        log('phase 1 skipped for seed', seed, 'time'); break
    out = TMP / f'sc1_hold_{k}'; out.mkdir(exist_ok=True)
    c = dict(CFG, seed=seed)
    r = T.train_stage(DATA, c, out, DEV, epochs=HOLD_EPOCHS, deadline=time.monotonic() + 0.9 * 3600)
    res[f'hold_seed{k}'] = r; log('holdout seed', seed, r)
    m = T.SpectrumCandidateModel(c).to(DEV)
    m.load_state_dict(torch.load(out / 'best_validation_model.pt', map_location=DEV, weights_only=True)['state_dict'])
    models.append(m.eval())
    if cands is None:
        z = np.load(out / 'validation_candidates.npz'); cands = {int(key): z[key] for key in z.files}

@torch.inference_mode()
def ens_eval(nets):
    rr = []
    for i, ids in cands.items():
        sr = DATA.by_mol[i]; sr = sr[DATA.spec.source.values[sr] == 0]
        if not len(sr): continue
        fp = torch.tensor(np.asarray(DATA.fp[ids]), device=DEV, dtype=torch.float32)
        tot = 0
        for net in nets:
            z, p = net.encode_spectra(*DATA.batch(sr, DEV)); z, p = z.mean(0), p.mean(0)
            s = (net.encode_molecules(fp) @ z) / CFG['temperature'] + CFG['fp_score_weight'] * (fp @ p) / CFG['fp_bits']
            tot = tot + (s - s.mean()) / (s.std() + 1e-6)           # z-scored, as the VT neural rerank does
        s = tot.cpu().numpy(); rank = 1 + int(np.sum(s[1:] >= s[0]))
        rr.append(rank)
    rr = np.array(rr)
    return dict(n=int(len(rr)), mrr25=float(np.where(rr <= 25, 1 / rr, 0).mean()), top1=float((rr == 1).mean()))

if len(models) == 2:
    res['diag_single0'] = ens_eval(models[:1]); res['diag_single1'] = ens_eval(models[1:])
    res['diag_ensemble2'] = ens_eval(models)
    log('DIAG', json.dumps({k: v for k, v in res.items() if k.startswith('diag')}))
del models; torch.cuda.empty_cache()

# ---- phase 2: full-data refits (x1full recipe) ----
# REFIT_EPOCHS set above
OUT = W / 'sc1'; OUT.mkdir(exist_ok=True)
for k, seed in enumerate((20261201, 20261202, 20261203), 1):
    need = 1.25 * 3600
    if left() < need + 600:
        log('stop before refit', k, 'left', round(left())); break
    d = OUT / f's{k}'; d.mkdir(exist_ok=True)
    c = dict(CFG, seed=seed, epochs=REFIT_EPOCHS, refit_epochs=REFIT_EPOCHS, output=str(d))
    r = T.train_stage(DATA, c, d, DEV, refit=True, epochs=REFIT_EPOCHS, deadline=time.monotonic() + min(need, left() - 600))
    json.dump({k2: v for k2, v in c.items() if k2 not in ('work',)}, open(d / 'config_used.json', 'w'), indent=1)
    json.dump(r, open(d / 'training_result.json', 'w'), indent=1)
    res[f'refit_s{k}'] = r; log('refit', k, seed, r)
json.dump(res, open(W / 'sc1_result.json', 'w'), indent=1, default=str)
log('DONE', sorted(str(p.relative_to(W)) for p in OUT.rglob('*') if p.is_file()))
