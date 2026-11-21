"""IJ1: our own same-formula isomer judge (CPU kernel), trained leak-free, measured against the 0.495 pipeline's real lists.

Train: fold-safe 'hold' queries from RG1 (FPNet fold 0 never saw them). Group = one query, items = its same-formula
pool candidates (truth + up to 29 others, best by FPNet fold 0). Features: FPNet fold-0 score (raw, z, rank, gap),
MetFrag-lite peak explanation (casmi.frag, 5 numbers + fragment count), and optionally documentation (pop, NP flags).
Model: LightGBM lambdarank, two variants: SPEC (spectral only) and DOC (spectral + documentation).
Measure: the 0.495 pipeline's own lists on XN (396 unseen NPs; pre-APEX and final) and NPV-C2 (250 np-examples;
pipeline leaky, so a harm test). For every list: rank 1 against its same-formula members at ranks 2-10 -> margin
(best member score - rank-1 score), and whether rank 1 / that member is the truth. Thresholds are chosen locally.
No submission; outputs in /kaggle/working/ij1/.
usage: python build_ij1.py [smoke 0|1]
"""
import base64, gzip, io, json, os, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
SMOKE = int(sys.argv[1]) if len(sys.argv) > 1 else 0
name = 'IJ1_isomer_judge' + ('_smoke' if SMOKE else '')

panels = {}
for tag, d, f in (('xn_pre', 'xn_x2', 'submission_pre_apex_extlib'), ('xn_fin', 'xn_x2', 'submission'),
                  ('c2_pre', 'npv_c2', 'submission_pre_apex_extlib'), ('c2_fin', 'npv_c2', 'submission')):
    panels[tag] = open(os.path.join(PROJ, f'experiment/runs/{d}/npv_eval__answers__{f}.csv')).read()
labels = {}
for tag, d in (('xn', 'xn_x2'), ('c2', 'npv_c2')):
    lab = pd.read_parquet(os.path.join(PROJ, f'experiment/runs/{d}/npv_private__labels.parquet'), columns=['molecule_id', 'inchikey14'])
    labels[tag] = dict(zip(lab.molecule_id.astype(str), lab.inchikey14.astype(str)))
BLOB = base64.b64encode(gzip.compress(json.dumps(dict(panels=panels, labels=labels)).encode())).decode()

md = f"""# {name} · same-formula isomer judge (leak-free training, measured on the 0.495 pipeline's real lists)
CPU only. No submission. Smoke = {SMOKE}.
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
for _m in ('lightgbm', 'sklearn', 'numba', 'torch'):
    __import__(_m); print(_m, 'ok')
'''

c1 = r'''import base64, glob, gzip, io, json, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd
T0 = time.time(); SMOKE = %(smoke)d
N_TR = 600 if SMOKE else 9000
OUT = Path('/kaggle/working/ij1'); OUT.mkdir(parents=True, exist_ok=True)
def log(*a): print(f'[ij1 {time.time()-T0:6.0f}s]', *a, flush=True)
def find(p):
    h = sorted(glob.glob('/kaggle/input/**/' + p, recursive=True), key=len); assert h, p; return h[0]
CODE = str(Path(find('casmi26-v3-models/code/casmi/fpnet.py')).parents[1]); sys.path.insert(0, CODE)
POOL = str(Path(find('casmi26-v2-pool/pool_meta.parquet')).parent)
FOLD = str(Path(find('casmi26-fold-safe-fpnet/fpnet_fold0.pt')).parent)
RG1 = str(Path(find('rg1/queries.parquet')).parent)
POP = find('pool_popularity.csv')
log('code', CODE, '| pool', POOL, '| fold', FOLD, '| rg1', RG1, '| pop', POP)
from casmi import chem, frag as F, fpnet
from rdkit import Chem, RDLogger; RDLogger.DisableLog('rdApp.*')
from rdkit.Chem.rdMolDescriptors import CalcMolFormula
meta = pd.read_parquet(os.path.join(POOL, 'pool_meta.parquet'), columns=['key', 'smiles', 'formula', 'n_heavy'])
pop = pd.read_csv(POP, usecols=['inchikey14', 'pop', 'np_coconut', 'np_lotus', 'np_npatlas']).drop_duplicates('inchikey14').set_index('inchikey14')
popd = pop['pop'].to_dict(); npd = (pop.np_coconut.fillna(0) + pop.np_lotus.fillna(0) + pop.np_npatlas.fillna(0)).clip(0, 1).to_dict()
has_frag = os.path.exists(os.path.join(POOL, 'pool_frag_off.npy'))
if has_frag:
    FOFF = np.load(os.path.join(POOL, 'pool_frag_off.npy'), mmap_mode='r'); FMASS = np.load(os.path.join(POOL, 'pool_frag_mass.npy'), mmap_mode='r')
log('pool', len(meta), '| frag cache', has_frag)
BLOB = json.loads(gzip.decompress(base64.b64decode(%(blob)r)))
'''

c2 = r'''Q = pd.read_parquet(os.path.join(RG1, 'queries.parquet')); C = pd.read_parquet(os.path.join(RG1, 'cands.parquet'))
S = pd.read_parquet(os.path.join(RG1, 'query_spectra.parquet'))
sg = S.groupby('qid').indices
# ---------- helpers ----------
import torch
BITS = np.load(os.path.join(FOLD, 'fp_bits.npy'))
_ck = torch.load(os.path.join(FOLD, 'fpnet_fold0.pt'), map_location='cpu', weights_only=True)
M0 = fpnet.FPNet(_ck['nbits'], d=_ck['d'], layers=_ck['layers'], heads=_ck.get('heads', 8)); M0.load_state_dict(_ck['model']); M0.eval()
torch.set_num_threads(os.cpu_count() or 4)
QN = dict(zip(Q.qid, Q.n_spec)) if 'Q' in globals() else {}
_rawc, _skc = {}, {}
def fpbits(s):
    if s not in _rawc:
        try:
            raw = chem.raw_fingerprint(s); _rawc[s] = None if raw is None else raw[BITS].astype(np.float32)
        except Exception: _rawc[s] = None
    return _rawc[s]
def skey(s):
    if s not in _skc:
        try: _skc[s] = chem.score_key(s)
        except Exception: _skc[s] = None
    return _skc[s]
def mol_logits(qids):
    """FPNet fold-0 logits averaged over the merged spectrum of each query (one per polarity); same code for train and panels"""
    items = []
    for qid in qids:
        for r in S.iloc[sg[qid]].itertuples():
            pm, pi = fpnet.prep_peaks(np.asarray(r.mz, np.float64), np.asarray(r.it, np.float64), float(r.prec))
            items.append(dict(mz=pm, it=pi, prec=float(r.prec), adduct_ix=int(r.adduct_ix), ce=0.0, ce_known=0.0,
                              n_merged=min(int(QN.get(qid, 1)), 8), mode=1.0 if chem.ADDUCT_LIST[int(r.adduct_ix)].endswith('+') else -1.0))
    if not items: return None
    with torch.no_grad():
        z = M0(*fpnet.collate(items, 'cpu'))[0].float().numpy()
    return z.mean(0)
_fragc = {}
def frags_smiles(s):
    if s not in _fragc:
        try: _fragc[s] = F.fragments_for_smiles(s)
        except Exception: _fragc[s] = np.zeros(0)
    return _fragc[s]
def frags_pid(pid):
    if has_frag: return np.asarray(FMASS[FOFF[pid]:FOFF[pid + 1]], np.float64)
    return frags_smiles(meta.smiles.iat[pid])
def peaks_of(srows):
    out = []
    for r in srows.itertuples():
        ad = chem.ADDUCT_LIST[int(r.adduct_ix)] if 0 <= int(r.adduct_ix) < len(chem.ADDUCT_LIST) - 1 else '[M+H]+'
        mz = np.asarray(r.mz, np.float64); it = np.asarray(r.it, np.float64)
        if len(mz) and it.max() > 0: out.append((mz, it / it.max(), ad))
    return out
def group_feats(fp0, fr, frn, pops, nps, nh):
    fp0 = np.asarray(fp0, np.float64); n = len(fp0)
    z = (fp0 - fp0.mean()) / (fp0.std() + 1e-6)
    rk = np.argsort(np.argsort(-fp0)) + 1
    fr = np.asarray(fr, np.float64)
    frz = (fr[:, 0] - fr[:, 0].mean()) / (fr[:, 0].std() + 1e-6)
    lp = np.log1p(np.maximum(np.asarray(pops, np.float64), 0)); lpz = (lp - lp.mean()) / (lp.std() + 1e-6)
    X = dict(fp0=fp0, fp0_z=z, fp0_lrank=np.log(rk), fp0_gap=fp0 - fp0.max(),
             fr_max=fr[:, 0], fr_mean=fr[:, 1], fr_cnt=fr[:, 2], fr_top10=fr[:, 3], fr_strict=fr[:, 4], fr_z=frz,
             fr_gap=fr[:, 0] - fr[:, 0].max(), lfrag_n=np.log1p(np.asarray(frn, np.float64)), n_heavy=np.asarray(nh, np.float64),
             lgroup=np.full(n, np.log(n)), lpop=lp, lpop_z=lpz, lpop_gap=lp - lp.max(), isnp=np.asarray(nps, np.float64))
    return X
SPEC = ['fp0', 'fp0_z', 'fp0_lrank', 'fp0_gap', 'fr_max', 'fr_mean', 'fr_cnt', 'fr_top10', 'fr_strict', 'fr_z', 'fr_gap', 'lfrag_n', 'n_heavy', 'lgroup']
DOC = SPEC + ['lpop', 'lpop_z', 'lpop_gap', 'isnp']

# ---------- training groups from RG1 'hold' queries ----------
tr = Q[(Q.set == 'TR') & Q.truth_in_window].sample(frac=1.0, random_state=7)
cg = C.groupby('qid').indices
rows, ng = [], 0
for q in tr.itertuples():
    if ng >= N_TR: break
    ix = cg.get(q.qid)
    if ix is None: continue
    c = C.iloc[ix]; pids = c.pid.values
    f0 = meta.formula.iat[q.truth_pid]
    same = c[meta.formula.values[pids] == f0]
    if len(same) < 2 or q.truth_pid not in set(same.pid): continue
    same = same.sort_values('fp0', ascending=False)
    keep = pd.concat([same[same.pid == q.truth_pid], same[same.pid != q.truth_pid].head(29)])
    pk = peaks_of(S.iloc[sg[q.qid]])
    fr, frn = [], []
    for pid in keep.pid.values:
        fg = frags_pid(int(pid)); frn.append(len(fg)); fr.append(F.frag_features(fg, pk) if len(fg) else np.zeros(5, np.float32))
    keys = meta.key.values[keep.pid.values]
    z = mol_logits([q.qid]); fb = [fpbits(meta.smiles.iat[int(p_)]) for p_ in keep.pid.values]
    if z is None or fb[0] is None: continue
    okb = np.array([b is not None for b in fb])
    fp0v = np.array([(b @ z) if b is not None else np.nan for b in fb]); fp0v[~okb] = np.nanmin(fp0v[okb]) - 1.0
    X = group_feats(fp0v, fr, frn, [popd.get(k, 0.0) for k in keys], [npd.get(k, 0.0) for k in keys],
                    meta.n_heavy.values[keep.pid.values])
    X['y'] = (keep.pid.values == q.truth_pid).astype(int); X['g'] = np.full(len(keep), ng); X['key14'] = np.full(len(keep), q.key14)
    rows.append(pd.DataFrame(X)); ng += 1
    if ng % 500 == 0: log('train groups', ng)
TRD = pd.concat(rows, ignore_index=True); TRD.to_parquet(OUT / 'train_groups.parquet', index=False)
log('train groups', ng, '| rows', len(TRD), '| mean group size', round(len(TRD) / ng, 1))
'''

c3 = r'''# ---------- LightGBM lambdarank, structure-disjoint 5-fold OOF, then full fit ----------
import lightgbm as lgb
from sklearn.model_selection import GroupKFold
PRM = dict(objective='lambdarank', metric='ndcg', ndcg_eval_at=[1], learning_rate=0.05, num_leaves=31, min_data_in_leaf=40,
           feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, lambda_l2=1.0, verbose=-1, seed=7)
NROUND = 60 if SMOKE else 400
def top1(df, col):
    return float(df.loc[df.groupby('g')[col].idxmax(), 'y'].mean())
res = dict(groups=int(ng), rows=int(len(TRD)), fp0_top1=top1(TRD, 'fp0'))
models = {}
for nm, feats in (('SPEC', SPEC), ('DOC', DOC)):
    oof = np.zeros(len(TRD))
    for k, (a, b) in enumerate(GroupKFold(5).split(TRD, groups=TRD.key14)):
        A = TRD.iloc[a].sort_values('g'); B = TRD.iloc[b]
        ds = lgb.Dataset(A[feats], A.y, group=A.groupby('g').size().values)
        m = lgb.train(PRM, ds, NROUND); oof[b] = m.predict(B[feats])
    TRD['oof_' + nm] = oof; res[nm + '_oof_top1'] = top1(TRD, 'oof_' + nm)
    A = TRD.sort_values('g')
    models[nm] = lgb.train(PRM, lgb.Dataset(A[feats], A.y, group=A.groupby('g').size().values), NROUND)
    models[nm].save_model(str(OUT / f'judge_{nm}.txt'))
    res[nm + '_importance'] = dict(sorted(zip(feats, models[nm].feature_importance('gain').round(1).tolist()), key=lambda x: -x[1])[:8])
log('train', json.dumps(res))
'''

c4 = r'''# ---------- panels: the 0.495 pipeline's own lists ----------
qs_by = {}
for r in Q.itertuples(): qs_by.setdefault((r.set, r.key14), []).append(r.qid)
K = 10
out = []
for tag, txt in BLOB['panels'].items():
    lab = BLOB['labels'][tag[:2]]; st = 'T2' if tag.startswith('xn') else 'T1'
    sub = pd.read_csv(io.StringIO(txt), dtype=str, keep_default_na=False)
    if SMOKE: sub = sub.head(40)
    for mid, sm in zip(sub.molecule_id, sub.smiles):
        L = [x for x in sm.split(';') if x][:K]; truth = lab.get(mid)
        if not L or truth is None: continue
        qids = qs_by.get((st, truth), [])
        rec = dict(panel=tag, molecule_id=mid, truth_rank=next((i + 1 for i, x in enumerate([x for x in sm.split(';') if x]) if skey(x) == truth), 0))
        m1 = Chem.MolFromSmiles(L[0])
        if m1 is None or not qids:
            rec['status'] = 'no_rank1' if m1 is None else 'no_spectra'; out.append(rec); continue
        f0 = CalcMolFormula(m1)
        idx = [0] + [i for i in range(1, len(L)) if (Chem.MolFromSmiles(L[i]) is not None and CalcMolFormula(Chem.MolFromSmiles(L[i])) == f0)]
        if len(idx) < 2:
            rec['status'] = 'no_isomer'; out.append(rec); continue
        z = mol_logits(qids); pk = peaks_of(pd.concat([S.iloc[sg[q]] for q in qids]))
        sm_ = [L[i] for i in idx]; fb = [fpbits(s) for s in sm_]
        ok = [i for i, b in enumerate(fb) if b is not None]
        if 0 not in ok or len(ok) < 2:
            rec['status'] = 'no_fp'; out.append(rec); continue
        sm_ = [sm_[i] for i in ok]; pos = [idx[i] for i in ok]
        fp0 = np.array([fb[i] @ z for i in ok]); frl = [frags_smiles(s) for s in sm_]
        fr = [F.frag_features(fg, pk) if len(fg) else np.zeros(5, np.float32) for fg in frl]
        keys = [Chem.MolToInchiKey(Chem.MolFromSmiles(s))[:14] for s in sm_]
        X = pd.DataFrame(group_feats(fp0, fr, [len(f) for f in frl], [popd.get(k, 0.0) for k in keys], [npd.get(k, 0.0) for k in keys],
                                     [Chem.MolFromSmiles(s).GetNumHeavyAtoms() for s in sm_]))
        rec['status'] = 'judged'; rec['n_iso'] = len(sm_) - 1
        for nm, feats in (('SPEC', SPEC), ('DOC', DOC)):
            sc = models[nm].predict(X[feats]); j = int(np.argmax(sc[1:])) + 1
            rec[nm + '_margin'] = float(sc[j] - sc[0]); rec[nm + '_best_pos'] = pos[j] + 1
            rec[nm + '_best_is_truth'] = int(skey(sm_[j]) == truth)
        rec['fp0_margin'] = float(fp0[1:].max() - fp0[0]); rec['fp0_best_pos'] = pos[int(np.argmax(fp0[1:])) + 1] + 1
        rec['fp0_best_is_truth'] = int(skey(sm_[int(np.argmax(fp0[1:])) + 1]) == truth)
        rec['rank1_is_truth'] = int(skey(L[0]) == truth)
        out.append(rec)
    log('panel', tag, 'done')
P = pd.DataFrame(out); P.to_csv(OUT / 'panel_judgements.csv', index=False)
summ = {}
for tag, g in P.groupby('panel'):
    j = g[g.status == 'judged']
    d = dict(molecules=len(g), judged=len(j), rank1_correct_among_judged=int(j.rank1_is_truth.sum()),
             truth_at_isomer_pos=int(((j.rank1_is_truth == 0) & (j.truth_rank > 1) & (j.truth_rank <= K)).sum()))
    for nm in ('SPEC', 'DOC', 'fp0'):
        for tau in ((0.0, 0.5, 1.0, 1.5, 2.0, 3.0) if nm != 'fp0' else (0.0, 0.5, 1.0, 2.0, 4.0)):
            s = j[j[nm + '_margin'] > tau]
            d[f'{nm}>{tau}'] = dict(swaps=len(s), gain=int(s[nm + '_best_is_truth'].sum()), loss=int(s.rank1_is_truth.sum()))
    summ[tag] = d
res['panels'] = summ; res['seconds'] = round(time.time() - T0)
json.dump(res, open(OUT / 'summary.json', 'w'), indent=1); log(json.dumps(res))
'''

cells = [dict(cell_type='markdown', metadata={}, source=md.splitlines(True))]
for c in (c0, c1 % dict(smoke=SMOKE, blob=BLOB), c2, c3, c4):
    cells.append(dict(cell_type='code', execution_count=None, metadata={}, outputs=[], source=c.splitlines(True)))
for i, c in enumerate(cells):
    if c['cell_type'] == 'code':
        compile(''.join(c['source']), f'{name}_cell{i}', 'exec')
nb = dict(cells=cells, metadata=dict(kernelspec=dict(display_name='Python 3', language='python', name='python3'), language_info=dict(name='python')),
          nbformat=4, nbformat_minor=5)
json.dump(nb, open(os.path.join(PROJ, 'experiment', name + '.ipynb'), 'w'), indent=1)
src = dict(datasetDataSources=['dmitriigluzdov/casmi26-fold-safe-fpnet', 'dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets',
                               'dmitriigluzdov/casmi26-pubchem-popularity-prior', 'metric/rdkit-2026-3-3-wheel'],
           kernelDataSources=['hosen42/casmi26-rg1-candidates'], competitionDataSources=[])
json.dump(src, open(os.path.join(PROJ, 'experiment', 'sources_' + name + '.json'), 'w'), indent=1)
print('wrote', name, '| blob KB', len(BLOB) // 1024)
