"""RG2 (RGEA phase 2): expert B2 = contrastive spectrum-structure encoder (sanpier recipe, NN4a settings: 64 hard
negatives, negative pool 256, width 256, 120 epochs, SWA over the last 24), trained WITHOUT any structure of the
fold-safe 'hold' fold (= RG1 TR) or the np-examples panel (= T1). T2 structures are not in train. Then scores every
RG1 candidate (TR, T1, T2) and writes /kaggle/working/rg2/b2_scores.parquet (qid, pid, b2) + manifest.json.
usage: python build_rg2.py [smoke 0|1]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
SMOKE = int(sys.argv[1]) if len(sys.argv) > 1 else 0
name = "RG2_b2_encoder" + ("_smoke" if SMOKE else "")
V = dict(tag="b2_nn4a", width=256, heads=8, embedding=256, layers=3, epochs=120, seed=20261023, swa_last=24,
         hard_negatives=64, negative_pool=256)
if SMOKE:
    V.update(epochs=3, swa_last=2)

md = f"""# {name} · RGEA expert B2 (leak-free contrastive encoder)

Retrains `sanpier/casmi-spectrum-model-v1` (Apache-2.0) with every structure of the fold-safe split's `hold` fold and
the `np` panel removed from training (they are neither positives nor negatives), then scores the RG1 candidate
windows. Pre-registration: work/rgea/PREREG.md. Smoke = {SMOKE}.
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
import torch; print('torch', torch.__version__, '| cuda', torch.cuda.is_available())
'''

c1 = r'''import os, sys, json, glob, shutil, time, hashlib
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
SMOKE = %(smoke)d
V = json.loads(%(v)r)
def find(pat):
    h = sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len); assert h, pat; return h[0]
_b = find('casmi_spectrum_model_v1/train.py')
CODE = Path('/kaggle/working/code'); CODE.mkdir(parents=True, exist_ok=True)
for f in ('features.py', 'model.py', 'train.py', 'prepare.py', 'inference.py', 'config.json'):
    shutil.copy2(Path(_b).parent / f, CODE / f)
_p = (CODE / 'prepare.py').read_text()
# keep the source library (original_molecule_id) and the row's InChIKey-14 (original_spectrum_id) of every spectrum
for old, new in (("str(row.get('molecule_id',''))", "str(row.get('ingest_lib',''))"),
                 ("str(row.get('spectrum_id',row.get('identifier','')))", "str(row.get('inchikey14',''))"),
                 ("'smiles':['smiles','canonical_smiles']", "'smiles':['smiles','canonical_smiles','normalized_smiles']")):
    assert _p.count(old) == 1, old
    _p = _p.replace(old, new)
(CODE / 'prepare.py').write_text(_p)
sys.path.insert(0, str(CODE))
TRAIN = find('enveda*/train.parquet') if glob.glob('/kaggle/input/**/enveda*/train.parquet', recursive=True) else find('train.parquet')
SPLIT = find('casmi26-fold-safe-fpnet/split.parquet')
RG1 = str(Path(find('rg1/queries.parquet')).parent)
POOLM = find('casmi26-v2-pool/pool_meta.parquet')
CHEM = str(Path(find('casmi26-v3-models/code/casmi/chem.py')).parents[1])
print('train', TRAIN, '| split', SPLIT, '| rg1', RG1, '| pool', POOLM, flush=True)
if SMOKE:
    f = pq.ParquetFile(TRAIN); import pyarrow as pa
    parts = [pq.read_table(TRAIN, filters=[('ingest_lib', '=', 'enveda-np-examples')])] + [f.read_row_group(i) for i in range(2)]
    pq.write_table(pa.concat_tables([t.select(parts[0].column_names) for t in parts]), '/tmp/smoke_train.parquet'); TRAIN = '/tmp/smoke_train.parquet'
'''

c2 = r'''import prepare, features
cfg = json.loads((CODE / 'config.json').read_text())
cfg.update(train_path=TRAIN, external_paths=[], work='/tmp/rg2_cache', output='/kaggle/working/rg2_out',
           patience=10**6, refit_full=False, holdout_hours=(0.3 if SMOKE else 7.0), max_validation_molecules=10**6)
if SMOKE: cfg.update(steps_per_epoch=40)
t0 = time.time(); rep = prepare.prepare(cfg); print('prepare s', int(time.time() - t0), flush=True)
'''

c3 = r'''# re-split. HELD = fold-safe 'hold' + 'np' structures, matched by the row InChIKey-14 of any spectrum OR by sanpier's
# (tautomer-canonical) key. HELD molecules never train (not positives, not negatives: hard_pools draws train ids only).
# validation (diagnostic only) = 1000 hashed 'hold' identities; np-examples (= T1) and other HELD = 'excluded'.
# T1 is never evaluated during training (PREREG addendum 2 erratum).
W = Path(cfg['work'])
mol = pd.read_parquet(W / 'molecules.parquet'); spec = pd.read_parquet(W / 'spectra.parquet')
sp = pd.read_parquet(SPLIT); HELD = set(sp.key.astype(str)) | set(sp.inchikey14.astype(str))
held_by_row = set(spec.loc[spec.original_spectrum_id.isin(HELD), 'key'])
held = held_by_row | (set(mol.key) & HELD)
npkeys = set(spec.loc[spec.original_molecule_id.eq('enveda-np-examples'), 'key'])
assert npkeys <= held, ('np-examples not all held', len(npkeys - held))
rest = sorted(held - npkeys, key=lambda k: hashlib.sha256((str(cfg['seed']) + k).encode()).hexdigest())
val = set(rest[:1000])
assert not (val & npkeys)
mol['split'] = np.where(mol.key.isin(val), 'validation', np.where(mol.key.isin(held), 'excluded', 'train'))
spec['split'] = spec.key.map(dict(zip(mol.key, mol.split)))
mol.to_parquet(W / 'molecules.parquet', index=False); spec.to_parquet(W / 'spectra.parquet', index=False)
RESPLIT = dict(split_keys=len(sp), held_mols=len(held), held_by_row=len(held_by_row), held_by_key_only=len(held - held_by_row),
               np_keys=len(npkeys), split_counts=mol.split.value_counts().to_dict(),
               train_spectra=int(spec.split.eq('train').sum()), removed_spectra=int(spec.split.ne('train').sum()))
print('RESPLIT', RESPLIT, flush=True)
assert SMOKE or RESPLIT['held_mols'] > 40000, RESPLIT
'''

c4 = r'''import torch, train
from train import Data, train_stage
MILESTONES, VAL_EVERY = {32, 64, 96, 120}, 8
ST = dict(ep=0, last=None, swa=None, swa_n=0, epochs=0, swa_last=0)
_atomic_save = train.atomic_save

def _swa_save(obj, path):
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
        print('SWA saved | epochs averaged', ST['swa_n'], flush=True)
train.atomic_save = _swa_save

@torch.inference_mode()
def validate(model, data, candidates, device, cfg):
    ST['ep'] += 1; ep = ST['ep']
    if ST['last'] is not None and not (ep % VAL_EVERY == 0 or ep in MILESTONES or ep == cfg['epochs']):
        return ST['last']
    model.eval(); rows = []
    src = data.spec.source.values
    for i, ids in candidates.items():
        key = data.mol.key.iloc[i]
        assert key not in npkeys, 'T1 structure in validation'
        sr = data.by_mol[i]
        sr = sr[src[sr] == 0]
        if not len(sr): continue
        zsum = 0; psum = 0; n = 0
        for s0 in range(0, len(sr), cfg['batch_size']):
            b = sr[s0:s0 + cfg['batch_size']]
            z, p = model.encode_spectra(*data.batch(b, device)); zsum = zsum + z.sum(0); psum = psum + p.sum(0); n += len(b)
        fp = torch.tensor(np.asarray(data.fp[ids]), device=device, dtype=torch.float32)
        sc = ((model.encode_molecules(fp) @ (zsum / n)) / cfg['temperature'] + cfg['fp_score_weight'] * (fp @ (psum / n)) / cfg['fp_bits']).cpu().numpy()
        rank = 1 + int(np.sum(sc[1:] >= sc[0]))
        rows.append(dict(key=key, rank=rank, mrr25=1 / rank if rank <= 25 else 0., top1=int(rank == 1)))
    fr = pd.DataFrame(rows, columns=['key', 'rank', 'mrr25', 'top1'])
    assert SMOKE or len(fr) > 500, ('too few validation molecules', len(fr))
    rec = dict(epoch=ep, hold_mrr=float(fr.mrr25.mean()), hold_top1=float(fr.top1.mean()), n_hold=len(fr))
    CURVE.append(rec); (OUT / 'curve.json').write_text(json.dumps(CURVE, indent=1)); print('CURVE', rec, flush=True)
    ST['last'] = (rec['hold_mrr'], fr.assign(same_formula_decoys=0, recall25=(fr['rank'] <= 25).astype(int)))
    return ST['last']

train.validate = validate
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu'); print('device', device, flush=True)
data = Data(cfg)
cfg = dict(cfg, **{k: v for k, v in V.items() if k != 'tag'}); CURVE = []
ST.update(ep=0, epochs=int(cfg['epochs']), swa_last=int(V['swa_last']))
OUT = Path('/kaggle/working') / V['tag']; OUT.mkdir(parents=True, exist_ok=True)
print('VARIANT', V, flush=True); t0 = time.time()
res = train_stage(data, cfg, OUT, device, deadline=time.monotonic() + cfg['holdout_hours'] * 3600)
json.dump(dict(cfg, result=res), open(OUT / 'config_used.json', 'w'), indent=1, default=str)
print('RESULT', res, '| minutes', round((time.time() - t0) / 60, 1), flush=True)
for p in OUT.glob('*_validation_model.pt'): p.unlink()
assert (OUT / 'model_swa.pt').exists(), 'SWA checkpoint missing'
'''

c5 = r'''# ---- score the RG1 candidate windows with the SWA model --------------------------------------------------------------
from model import SpectrumCandidateModel
from features import peaks, metadata, structure
sys.path.insert(0, CHEM); from casmi import chem
from multiprocessing import Pool
model = SpectrumCandidateModel(cfg).to(device)
model.load_state_dict(torch.load(OUT / 'model_swa.pt', map_location=device, weights_only=True)['state_dict']); model.eval()
Q = pd.read_parquet(os.path.join(RG1, 'queries.parquet')); C = pd.read_parquet(os.path.join(RG1, 'cands.parquet'))
S = pd.read_parquet(os.path.join(RG1, 'query_spectra.parquet')).set_index('qid')
if SMOKE:
    Q = pd.concat([Q[Q.set != 'TR'], Q[Q.set == 'TR'].head(300)]); C = C[C.qid.isin(Q.qid)]
smi = pd.read_parquet(POOLM, columns=['smiles']).smiles.values
upid = np.unique(C.pid.values); print('unique candidates', len(upid), flush=True)

def _fp(s):
    try: return np.packbits(structure(s, cfg['fp_bits'])[-1].astype(bool))
    except Exception: return None
t0 = time.time()
with Pool(os.cpu_count()) as pool_:
    fps = pool_.map(_fp, list(smi[upid]), chunksize=2000)
ok = np.array([f is not None for f in fps]); print('fingerprints s', int(time.time() - t0), '| invalid', int((~ok).sum()), flush=True)
FPB = np.stack([f if f is not None else np.zeros(cfg['fp_bits'] // 8, np.uint8) for f in fps])
pid2row = dict(zip(upid, range(len(upid))))
FPT = torch.tensor(np.unpackbits(FPB, axis=1)[:, :cfg['fp_bits']], dtype=torch.uint8, device=device)
with torch.inference_mode():
    EMB = torch.cat([model.encode_molecules(FPT[i:i + 8192].float()) for i in range(0, len(FPT), 8192)])
print('molecule embeddings', tuple(EMB.shape), flush=True)

out = np.full(len(C), np.nan, np.float32)
C = C.reset_index(drop=True); grp = C.groupby('qid').indices
with torch.inference_mode():
    for q in Q.itertuples():
        s = S.loc[q.qid]
        ad = chem.ADDUCT_LIST[int(s.adduct_ix)] if 0 <= int(s.adduct_ix) < len(chem.ADDUCT_LIST) else ''
        pk, n = peaks(s.mz, s.it, s.prec, cfg['max_peaks'])
        m, a = metadata(s.prec, ad, 'positive' if q.mode == 1 else 'negative', None)
        z, p = model.encode_spectra(torch.tensor(pk[None], device=device), torch.tensor([n], device=device),
                                    torch.tensor(m[None], device=device), torch.tensor([a], device=device))
        ix = grp.get(q.qid)
        if ix is None: continue
        rows = torch.tensor([pid2row[x] for x in C.pid.values[ix]], device=device)
        sc = (EMB[rows] @ z[0]) / cfg['temperature'] + cfg['fp_score_weight'] * (FPT[rows].float() @ p[0]) / cfg['fp_bits']
        sc = sc.float().cpu().numpy(); sc[~ok[rows.cpu().numpy()]] = -1e9
        out[ix] = sc
C['b2'] = out
R = Path('/kaggle/working/rg2'); R.mkdir(exist_ok=True)
C[['qid', 'pid', 'b2']].to_parquet(R / 'b2_scores.parquet', index=False)

def mrr(qs, col):
    rr, t1 = [], []
    for q in qs.itertuples():
        ix = grp.get(q.qid)
        if not q.truth_in_window or ix is None: rr.append(0.); t1.append(0); continue
        c = C.iloc[ix]; sc = c[col].values; t = int(np.where(c.pid.values == q.truth_pid)[0][0])
        r = int((sc > sc[t]).sum()) + 1; rr.append(1 / r if r <= 25 else 0.); t1.append(int(r == 1))
    return round(float(np.mean(rr)), 4), round(float(np.mean(t1)), 4)
man = dict(resplit=RESPLIT, result=res, curve_last=CURVE[-1] if CURVE else None, invalid_fp=int((~ok).sum()))
# Blinding: no T1/T2 metric is computed here. T1/T2 B2 scores are stored in b2_scores.parquet without labels and
# are evaluated only in the pre-registered evaluation step, after every RGEA choice is fixed.
qs = Q[Q.set == 'TR'].sample(min(2000, len(Q[Q.set == 'TR'])), random_state=0)
man['TR_b2'] = mrr(qs, 'b2'); man['TR_fp0'] = mrr(qs, 'fp0')
man['n_scored'] = {s_: int((Q.set == s_).sum()) for s_ in ('T1', 'T2', 'TR')}
json.dump(man, open(R / 'manifest.json', 'w'), indent=1, default=str); print('MANIFEST', json.dumps(man, default=str), flush=True)
shutil.copy2(OUT / 'model_swa.pt', R / 'b2_model_swa.pt'); shutil.copy2(OUT / 'config_used.json', R / 'b2_config.json')
shutil.copy2(OUT / 'curve.json', R / 'b2_curve.json'); shutil.rmtree(cfg['work'], ignore_errors=True)
'''

cells = [dict(cell_type="markdown", metadata={}, source=md.splitlines(keepends=True))]
for c in (c0, c1 % dict(smoke=SMOKE, v=json.dumps(V)), c2, c3, c4, c5):
    cells.append(dict(cell_type="code", execution_count=None, metadata={}, outputs=[], source=c.splitlines(keepends=True)))
for i, c in enumerate(cells):
    if c["cell_type"] == "code":
        compile("".join(c["source"]), f"{name}_cell{i}", "exec")
nb = dict(cells=cells, metadata=dict(kernelspec=dict(display_name="Python 3", language="python", name="python3"),
                                     language_info=dict(name="python")), nbformat=4, nbformat_minor=5)
json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1)
src = dict(datasetDataSources=["sanpier/casmi-spectrum-model-v1", "metric/rdkit-2026-3-3-wheel",
                               "dmitriigluzdov/casmi26-fold-safe-fpnet", "dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets"],
           kernelDataSources=["hosen42/casmi26-rg1-candidates"],
           competitionDataSources=["enveda-CASMI26-molecule-id-mass-spectra"], machineShape="NvidiaTeslaT4")
json.dump(src, open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
print("wrote", name)
