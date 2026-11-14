"""NN4: recipe sweep for the sanpier spectrum model, scored offline on the C2 benchmark (no submission).

Why: offline (work/c2) the neural scorer only moves the fused score when it is much stronger than today (NN2 blend 0.43
alone; an oracle neural would lift the fused C2 from 0.54 to 0.73-0.95), so small seed/epoch changes are not enough.
Each variant here changes the training recipe only; inference code, features and bundle layout stay sanpier's, so a
winner can be deployed like NN1/NN2 (new final_model.pt + config.json). np-examples identities are held out exactly as
in NN1/NN2, so the checkpoints can be scored leak-free on C2 and compared with NN2b (w256, 120 ep, same seed).
  nn4a_hn64          hard negatives 16 -> 64 per query, negative pool 128 -> 256 (more same-formula isomers per step)
  nn4b_aux1          fingerprint auxiliary loss weight 0.5 -> 1.0
  nn4c_hn64_aux1_pd  both + peak-dropout augmentation (p 0.2, 3 strongest peaks kept)
  nn4d_..._l4        nn4c + 4 transformer layers
All variants also write model_swa.pt = mean weights over the last 24 epochs (constant-LR AdamW, LayerNorm only).
usage: python build_nn4.py [name] [smoke 0|1]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
name = sys.argv[1] if len(sys.argv) > 1 else "NN4_recipe_sweep"
SMOKE = int(sys.argv[2]) if len(sys.argv) > 2 else 0
REFIT = 0
BASE = dict(width=256, heads=8, embedding=256, layers=3, epochs=120, seed=20261023, swa_last=24, holdout_hours=2.0)
VARS = [dict(tag="nn4a_hn64", hard_negatives=64, negative_pool=256),
        dict(tag="nn4b_aux1", aux_weight=1.0),
        dict(tag="nn4c_hn64_aux1_pd", hard_negatives=64, negative_pool=256, aux_weight=1.0, peak_drop=0.2),
        dict(tag="nn4d_hn64_aux1_pd_l4", hard_negatives=64, negative_pool=256, aux_weight=1.0, peak_drop=0.2, layers=4)]
VARIANTS_L = [dict(BASE, **v) for v in VARS]
if SMOKE:
    VARIANTS_L = [dict(v, epochs=3, swa_last=2, holdout_hours=0.2) for v in VARIANTS_L]
VARIANTS = json.dumps(VARIANTS_L)
EPOCHS = 3 if SMOKE else 120

md = f"""# {name} · sanpier-recipe sweep with np-examples held out (no submission)

**hosen42 experiment.** Retrains `sanpier/casmi-spectrum-model-v1` (Apache-2.0, its own `train.py`) with all
`enveda-np-examples` identities held out (as NN1/NN2) and four recipe changes: more hard negatives, a stronger
fingerprint auxiliary loss, peak-dropout augmentation and a deeper encoder; each run also writes a weight-averaged
(SWA) checkpoint. Checkpoints are scored offline on the C2 benchmark (234 NPs vs their real pool candidates).
Smoke = {SMOKE}.
"""

c0 = r'''import sys, glob, subprocess
try:
    import rdkit; print('rdkit', rdkit.__version__)
except ImportError:
    _tag = 'cp%d%d' % sys.version_info[:2]
    _w = sorted(glob.glob(f'/kaggle/input/**/rdkit-*-{_tag}-{_tag}-*.whl', recursive=True))
    assert _w, 'attach metric/rdkit-2026-3-3-wheel'
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--no-index', '--no-deps', '-q', _w[0]], check=True)
    import rdkit; print('rdkit installed', rdkit.__version__)
import torch; print('torch', torch.__version__, '| cuda', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')
'''

c1 = r'''import os, sys, json, glob, shutil, time, hashlib
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq, pyarrow.compute as pc
SMOKE, EPOCHS, REFIT = %(smoke)d, %(epochs)d, %(refit)d
VARIANTS = json.loads(%(variants)r)
_b = sorted(glob.glob('/kaggle/input/**/casmi_spectrum_model_v1/train.py', recursive=True), key=len)
assert _b, 'attach sanpier/casmi-spectrum-model-v1'
CODE = Path('/kaggle/working/code'); CODE.mkdir(parents=True, exist_ok=True)
for f in ('features.py', 'model.py', 'train.py', 'prepare.py', 'inference.py', 'config.json'):
    shutil.copy2(Path(_b[0]).parent / f, CODE / f)
# keep the source library of every spectrum (prepare stores it in original_molecule_id)
_p = (CODE / 'prepare.py').read_text()
_old = "str(row.get('molecule_id',''))"
assert _p.count(_old) == 1
_p = _p.replace(_old, "str(row.get('ingest_lib',''))")
_a = "'smiles':['smiles','canonical_smiles']"
assert _p.count(_a) == 1
(CODE / 'prepare.py').write_text(_p.replace(_a, "'smiles':['smiles','canonical_smiles','normalized_smiles']"))
sys.path.insert(0, str(CODE))
TRAIN = sorted(glob.glob('/kaggle/input/**/train.parquet', recursive=True), key=len)[0]
print('bundle', _b[0], '| train', TRAIN, flush=True)
if SMOKE:   # np-examples rows + the first row groups only
    f = pq.ParquetFile(TRAIN); parts = [pq.read_table(TRAIN, filters=[('ingest_lib', '=', 'enveda-np-examples')])]
    parts += [f.read_row_group(i) for i in range(2)]
    import pyarrow as pa
    pq.write_table(pa.concat_tables([t.select(parts[0].column_names) for t in parts]), '/tmp/smoke_train.parquet'); TRAIN = '/tmp/smoke_train.parquet'
    print('SMOKE rows', pq.ParquetFile(TRAIN).metadata.num_rows, flush=True)
'''

c2 = r'''import prepare, features
cfg = json.loads((CODE / 'config.json').read_text())
cfg.update(train_path=TRAIN, external_paths=[], work='/tmp/nn1_cache', output='/kaggle/working/nn1_out',
           epochs=EPOCHS, patience=10**6, refit_full=False, holdout_hours=(0.3 if SMOKE else 7.0), max_validation_molecules=10**6)
if SMOKE: cfg.update(steps_per_epoch=40)
t0 = time.time(); rep = prepare.prepare(cfg); print('prepare s', int(time.time() - t0), flush=True)
'''

c3 = r'''# re-split: validation = all np-examples identities + 1000 random others; everything else trains
W = Path(cfg['work'])
mol = pd.read_parquet(W / 'molecules.parquet'); spec = pd.read_parquet(W / 'spectra.parquet')
npkeys = set(spec.loc[spec.original_molecule_id.eq('enveda-np-examples'), 'key'])
others = sorted(set(mol.key) - npkeys, key=lambda k: hashlib.sha256((str(cfg['seed']) + k).encode()).hexdigest())
randkeys = set(others[:1000])
mol['split'] = np.where(mol.key.isin(npkeys | randkeys), 'validation', 'train')   # refit ignores the split (all identities)
spec['split'] = spec.key.map(dict(zip(mol.key, mol.split)))
mol.to_parquet(W / 'molecules.parquet', index=False); spec.to_parquet(W / 'spectra.parquet', index=False)
print('np identities', len(npkeys), '| random', len(randkeys), '| train identities', int(mol.split.eq('train').sum()),
      '| np spectra', int(spec.original_molecule_id.eq('enveda-np-examples').sum()),
      '| spectra removed from training', int(spec.split.eq('validation').sum()), flush=True)
'''


c4 = r'''import torch, train
from train import Data, train_stage
NPKEYS, MILESTONES, VAL_EVERY = npkeys, {32, 64, 96, 112, 120, 128, 160}, 4
ST = dict(ep=0, last=None, swa=None, swa_n=0, epochs=0, swa_last=0, peak_drop=0.0)
_atomic_save = train.atomic_save

def _swa_save(obj, path):
    # train.atomic_save wrapper: running mean of the weights over the last ST['swa_last'] epochs -> model_swa.pt
    _atomic_save(obj, path)
    p = Path(path)
    if p.name not in ('final_model.pt', 'last_validation_model.pt') or not ST['swa_last']:
        return
    ep = int(obj['epoch'])
    if ep <= ST['epochs'] - ST['swa_last']:
        return
    n = ST['swa_n']
    if ST['swa'] is None:
        ST['swa'] = {k: v.detach().float().clone() for k, v in obj['state_dict'].items()}
    else:
        for k, v in obj['state_dict'].items():
            ST['swa'][k].mul_(n / (n + 1)).add_(v.detach().float(), alpha=1 / (n + 1))
    ST['swa_n'] = n + 1
    if ep == ST['epochs']:
        _atomic_save(dict(state_dict={k: v.clone() for k, v in ST['swa'].items()}, epoch=ep, swa_epochs=ST['swa_n']),
                     p.parent / 'model_swa.pt')
        print('SWA saved', p.parent.name, '| epochs averaged', ST['swa_n'], flush=True)
train.atomic_save = _swa_save

_orig_batch = Data.batch
def _batch(self, rows, device, augment=False):
    # peak dropout on training batches only: drop each peak with p, keep the 3 strongest, repack, renormalise intensity
    x, lengths, meta, adduct = _orig_batch(self, rows, device, augment)
    p = ST['peak_drop']
    if augment and p > 0:
        B, P, C = x.shape
        pos = torch.arange(P, device=x.device)[None]
        valid = pos < lengths[:, None]
        it = x[:, :, 1].square() * valid
        keep = valid & (torch.rand(B, P, device=x.device) >= p)
        keep.scatter_(1, torch.argsort(-it, dim=1)[:, :3], True)
        keep &= valid
        order = torch.argsort((~keep).long() * P + pos, dim=1)
        x = x.gather(1, order[:, :, None].expand(-1, -1, C))
        lengths = keep.sum(1)
        x = x * (pos < lengths[:, None]).float()[:, :, None]
        it = x[:, :, 1].square()
        it = it / it.max(dim=1, keepdim=True).values.clamp_min(1e-8)
        x[:, :, 1] = it.sqrt(); x[:, :, 2] = torch.log1p(100 * it) / np.log(101)
    return x, lengths, meta, adduct
Data.batch = _batch

@torch.inference_mode()
def validate(model, data, candidates, device, cfg):
    ST['ep'] += 1; ep = ST['ep']
    if ST['last'] is not None and not (ep % VAL_EVERY == 0 or ep in MILESTONES or ep == cfg['epochs']):
        return ST['last']
    model.eval(); rows = []
    lib = data.spec.original_molecule_id.values; src = data.spec.source.values
    for i, ids in candidates.items():
        key = data.mol.key.iloc[i]; isnp = key in NPKEYS
        sr = data.by_mol[i]
        sr = sr[(lib[sr] == 'enveda-np-examples')] if isnp else sr[src[sr] == 0]
        if not len(sr): continue
        zsum = 0; psum = 0; n = 0
        for s0 in range(0, len(sr), cfg['batch_size']):
            b = sr[s0:s0 + cfg['batch_size']]
            z, p = model.encode_spectra(*data.batch(b, device)); zsum = zsum + z.sum(0); psum = psum + p.sum(0); n += len(b)
        fp = torch.tensor(np.asarray(data.fp[ids]), device=device, dtype=torch.float32)
        sc = ((model.encode_molecules(fp) @ (zsum / n)) / cfg['temperature'] + cfg['fp_score_weight'] * (fp @ (psum / n)) / cfg['fp_bits']).cpu().numpy()
        rank = 1 + int(np.sum(sc[1:] >= sc[0]))
        rows.append(dict(key=key, np=isnp, rank=rank, mrr25=1 / rank if rank <= 25 else 0., top1=int(rank == 1)))
    fr = pd.DataFrame(rows)
    a, b = fr[~fr['np']], fr[fr['np']]
    rec = dict(epoch=ep, rand_mrr=float(a.mrr25.mean()), rand_top1=float(a.top1.mean()), np_mrr=float(b.mrr25.mean()),
               np_top1=float(b.top1.mean()), n_rand=len(a), n_np=len(b))
    CURVE.append(rec); (OUT / 'curve.json').write_text(json.dumps(CURVE, indent=1))
    fr.assign(epoch=ep).to_csv(OUT / 'val_ranks.csv', mode='a', header=(len(CURVE) == 1), index=False)
    print('CURVE', rec, flush=True)
    if ep in MILESTONES or ep == cfg['epochs']:
        _atomic_save(dict(state_dict={k: v.detach().cpu() for k, v in model.state_dict().items()}, epoch=ep), OUT / f'model_ep{ep:03d}.pt')
    ST['last'] = (rec['np_mrr'], fr.assign(same_formula_decoys=0, recall25=(fr['rank'] <= 25).astype(int)))
    return ST['last']

train.validate = validate
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu'); print('device', device, flush=True)
data = Data(cfg); BASE_CFG = dict(cfg); RUNS = {}
for V in VARIANTS:
    cfg = dict(BASE_CFG, **{k: v for k, v in V.items() if k != 'tag'}); CURVE = []
    ST.update(ep=0, last=None, swa=None, swa_n=0, epochs=int(cfg['epochs']), swa_last=int(V.get('swa_last', 0)),
              peak_drop=float(V.get('peak_drop', 0.0)))
    OUT = Path('/kaggle/working') / V['tag']; OUT.mkdir(parents=True, exist_ok=True)
    print('VARIANT', V, flush=True); t0 = time.time()
    res = train_stage(data, cfg, OUT, device, deadline=time.monotonic() + cfg['holdout_hours'] * 3600)
    json.dump(dict(cfg, result=res), open(OUT / 'config_used.json', 'w'), indent=1, default=str)
    RUNS[V['tag']] = CURVE; print('RESULT', V['tag'], res, '| minutes', round((time.time() - t0) / 60, 1), flush=True)
'''

c5 = r'''for _tag, _c in RUNS.items():
    cur = pd.DataFrame(_c); OUT = Path('/kaggle/working') / _tag
    if len(cur):
        print(_tag); print(cur.round(4).to_string(index=False))
        print(_tag, 'best np epoch', int(cur.loc[cur.np_mrr.idxmax(), 'epoch']), '| best random epoch', int(cur.loc[cur.rand_mrr.idxmax(), 'epoch']))
    for p in OUT.glob('*_validation_model.pt'): p.unlink()     # per-epoch working copies
    print(sorted((p.name, p.stat().st_size >> 20) for p in OUT.iterdir()))
    assert (OUT / 'model_swa.pt').exists(), _tag + ': SWA checkpoint missing'
shutil.rmtree(BASE_CFG['work'], ignore_errors=True)
'''

cells = [dict(cell_type="markdown", metadata={}, source=md.splitlines(keepends=True))]
for c in (c0, c1 % dict(smoke=SMOKE, epochs=EPOCHS, variants=VARIANTS, refit=REFIT), c2, c3, c4, c5):
    cells.append(dict(cell_type="code", execution_count=None, metadata={}, outputs=[], source=c.splitlines(keepends=True)))
for i, c in enumerate(cells):
    if c["cell_type"] == "code":
        compile("".join(c["source"]), f"{name}_cell{i}", "exec")
nb = dict(cells=cells, metadata=dict(kernelspec=dict(display_name="Python 3", language="python", name="python3"),
                                     language_info=dict(name="python")), nbformat=4, nbformat_minor=5)
json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1)
src = dict(datasetDataSources=["sanpier/casmi-spectrum-model-v1", "metric/rdkit-2026-3-3-wheel"],
           competitionDataSources=["enveda-CASMI26-molecule-id-mass-spectra"], machineShape="NvidiaTeslaT4")
json.dump(src, open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
print("wrote", name, "| variants", [v["tag"] for v in VARIANTS_L])
