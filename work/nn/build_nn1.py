"""NN1: does the sanpier spectrum model's quality on timsTOF natural products track its random-holdout quality over epochs?

Background: busyaprime's e1 -> e3 swapped sanpier's 16-epoch model for a long-trained one (random-holdout MRR 0.484 -> 0.718)
and the public LB fell 0.472 -> 0.453. So the random holdout does not predict the hidden test. This run retrains the same
recipe (sanpier/casmi-spectrum-model-v1 train.py, Apache-2.0) with every enveda-np-examples identity held out (250 timsTOF
NPs, the closest thing to the hidden test; all their spectra from all libraries are removed from training) and scores, per
epoch, (a) 1000 random holdout identities on all their competition spectra, (b) the NP identities on their np-examples
spectra only. If (b) peaks early while (a) keeps rising, the NP holdout reproduces the LB result and can steer the neural
model (epochs, augmentation, instrument weighting). Checkpoints are kept at milestone epochs. Nothing is submitted.

usage: python build_nn1.py [name] [smoke 0|1] [epochs] [VARIANTS json] [refit 0|1]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
name = sys.argv[1] if len(sys.argv) > 1 else "NN1_sanpier_np_holdout"
SMOKE = int(sys.argv[2]) if len(sys.argv) > 2 else 0
EPOCHS = int(sys.argv[3]) if len(sys.argv) > 3 else 80
VARIANTS = sys.argv[4] if len(sys.argv) > 4 else '[{"tag": "nn1_out"}]'   # JSON list of config overrides, one training run each
REFIT = int(sys.argv[5]) if len(sys.argv) > 5 else 0   # 1: deployment models, every identity (np-examples included) trains, no holdout

md = f"""# {name} · neural model curve on a timsTOF NP holdout (no submission)

**hosen42 experiment.** Retrains `sanpier/casmi-spectrum-model-v1` (Apache-2.0, its own `train.py`) with all
`enveda-np-examples` identities held out and tracks two holdouts per epoch: 1000 random identities and the 250 timsTOF NPs.
Question: does NP-holdout MRR peak early while random-holdout MRR keeps rising (as the public LB said for a long-trained
model: 0.472 -> 0.453)? Smoke = {SMOKE}, epochs = {EPOCHS}.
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
from train import Data, train_stage, atomic_save
NPKEYS, CURVE, MILESTONES = npkeys, [], {16, 32, 48, 64, 80, 96, 112, 128, 144, 160, 200}

@torch.inference_mode()
def validate(model, data, candidates, device, cfg):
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
    ep = len(CURVE) + 1
    rec = dict(epoch=ep, rand_mrr=float(a.mrr25.mean()), rand_top1=float(a.top1.mean()), np_mrr=float(b.mrr25.mean()),
               np_top1=float(b.top1.mean()), n_rand=len(a), n_np=len(b))
    CURVE.append(rec); (OUT / 'curve.json').write_text(json.dumps(CURVE, indent=1))
    fr.assign(epoch=ep).to_csv(OUT / 'val_ranks.csv', mode='a', header=(ep == 1), index=False)
    print('CURVE', rec, flush=True)
    if ep in MILESTONES or ep == cfg['epochs']:
        atomic_save(dict(state_dict={k: v.detach().cpu() for k, v in model.state_dict().items()}, epoch=ep), OUT / f'model_ep{ep:03d}.pt')
    return rec['np_mrr'], fr.assign(same_formula_decoys=0, recall25=(fr['rank'] <= 25).astype(int))

train.validate = validate
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu'); print('device', device, flush=True)
data = Data(cfg); BASE_CFG = dict(cfg); RUNS = {}
for V in VARIANTS:
    cfg = dict(BASE_CFG, **{k: v for k, v in V.items() if k != 'tag'}); CURVE = []
    OUT = Path('/kaggle/working') / V['tag']; OUT.mkdir(parents=True, exist_ok=True)
    print('VARIANT', V, flush=True)
    if REFIT:   # all identities, fixed epoch count, final_model.pt written every epoch
        res = train_stage(data, cfg, OUT, device, refit=True, epochs=cfg['epochs'], deadline=time.monotonic() + cfg['holdout_hours'] * 3600)
        _h = hashlib.sha256((OUT / 'final_model.pt').read_bytes()).hexdigest(); print('FINAL', V['tag'], _h[:16], flush=True)
    else:
        res = train_stage(data, cfg, OUT, device, deadline=time.monotonic() + cfg['holdout_hours'] * 3600)
    json.dump(dict(cfg, result=res), open(OUT / 'config_used.json', 'w'), indent=1, default=str)
    RUNS[V['tag']] = CURVE; print('RESULT', V['tag'], res, flush=True)
'''

c5 = r'''for _tag, _c in RUNS.items():
    cur = pd.DataFrame(_c); OUT = Path('/kaggle/working') / _tag
    if len(cur):
        print(_tag); print(cur.iloc[::8].round(4).to_string(index=False))
        print(_tag, 'best np epoch', int(cur.loc[cur.np_mrr.idxmax(), 'epoch']), '| best random epoch', int(cur.loc[cur.rand_mrr.idxmax(), 'epoch']))
    for p in OUT.glob('*_validation_model.pt'): p.unlink()     # duplicates of the milestone files
    print(sorted((p.name, p.stat().st_size >> 20) for p in OUT.iterdir()))
shutil.rmtree(BASE_CFG['work'], ignore_errors=True)
'''

cells = [dict(cell_type="markdown", metadata={}, source=md.splitlines(keepends=True))]
for c in (c0, c1 % dict(smoke=SMOKE, epochs=EPOCHS, variants=VARIANTS, refit=REFIT), c2, c3, c4, c5):
    cells.append(dict(cell_type="code", execution_count=None, metadata={}, outputs=[], source=c.splitlines(keepends=True)))
nb = dict(cells=cells, metadata=dict(kernelspec=dict(display_name="Python 3", language="python", name="python3"),
                                     language_info=dict(name="python")), nbformat=4, nbformat_minor=5)
json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1)
src = dict(datasetDataSources=["sanpier/casmi-spectrum-model-v1", "metric/rdkit-2026-3-3-wheel"], competitionDataSources=["enveda-CASMI26-molecule-id-mass-spectra"],
           machineShape="NvidiaTeslaT4")
json.dump(src, open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
print("wrote", name)
