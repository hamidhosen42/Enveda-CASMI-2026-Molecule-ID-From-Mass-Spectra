# ===== OUR analog ranker training (reproducible): leave-one-structure-out queries from train.parquet =====
import os, sys, time, glob, json, random, subprocess
T0 = time.time()
BUDGET_H = float(os.environ.get('ANALOG_BUDGET_H', '7.3'))
N_QUERIES = int(os.environ.get('ANALOG_NQ', '20000'))
SEED = 0
whl = glob.glob('/kaggle/input/**/rdkit*.whl', recursive=True)
try:
    import rdkit
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--no-index', '--no-deps', whl[0]], check=True)
SRC = '/kaggle/working/asrc'; os.makedirs(SRC, exist_ok=True)
for n, c in FILES.items():
    open(os.path.join(SRC, n), 'w').write(c)
sys.path.insert(0, SRC)
import numpy as np, pandas as pd
import analog_core as ac
import frag_rescore as fr
train = sorted(glob.glob('/kaggle/input/**/train.parquet', recursive=True), key=len)[0]
lib = ac.library_from_parquet(train)
print(f'library {len(lib.prec):,} spectra / {len(lib.structs):,} structures  {time.time()-T0:.0f}s', flush=True)
fr.warmup() if hasattr(fr, 'warmup') else None

# queries: random structures (mass 150-1200) with >=1 spectrum; their own spectra are the query, struct excluded
order = np.argsort(lib.struct, kind='stable')
starts = np.searchsorted(lib.struct[order], np.arange(len(lib.structs) + 1))
mass = lib.structs.mass.to_numpy()
cand_structs = [s for s in range(len(lib.structs)) if np.isfinite(mass[s]) and 150 <= mass[s] <= 1200]
random.Random(SEED).shuffle(cand_structs)
inv_add = {v: k for k, v in lib.add_codes.items()}

def qspecs_of(s):
    rows = order[starts[s]:starts[s + 1]]
    out = []
    for r in rows:
        m, i = lib.peaks(r)
        out.append((inv_add[int(lib.adduct[r])], float(lib.prec[r]), m, i))
    out.sort(key=lambda x: -float(np.sum(x[3])))
    return out[:ac.MAX_QUERY_SPECTRA]

def one(s):
    t = time.time()
    try:
        q = qspecs_of(s)
        if not q:
            return None
        dm, _ = ac.direct_match(lib, q, exclude_struct=s)
        nb = ac.neighbours(lib, q, exclude_struct=s)
        if not nb:
            return ('nonb', s, dm, time.time() - t)
        c = ac.generate_candidates(lib, nb)
        if c.empty:
            return ('nocand', s, dm, time.time() - t)
        f = ac.features(c, q, frag_cache={})
        truth = lib.structs.ik14[s]
        f['label'] = (f.ik14 == truth).astype(int)
        f['qid'] = s; f['direct'] = dm
        return ('ok', s, dm, time.time() - t, f.drop(columns=['smiles']))
    except Exception as e:
        return ('err', s, repr(e)[:200], time.time() - t)

from multiprocessing import Pool
stats, parts, n_done = {}, [], 0
with Pool(os.cpu_count()) as pool:
    for res in pool.imap_unordered(one, cand_structs[:N_QUERIES], chunksize=4):
        n_done += 1
        if res is None:
            continue
        stats[res[0]] = stats.get(res[0], 0) + 1
        if res[0] == 'ok':
            parts.append(res[4])
        if n_done % 200 == 0:
            print(f'{n_done} queries  {stats}  {(time.time()-T0)/3600:.2f}h', flush=True)
        if (time.time() - T0) / 3600 > BUDGET_H:
            print('time budget reached', flush=True); pool.terminate(); break
F = pd.concat(parts, ignore_index=True)
F.to_parquet('/kaggle/working/analog_train_rows.parquet')
pos = F.groupby('qid').label.max()
print(f'queries ok {F.qid.nunique():,}, truth among analogs {pos.sum():,} ({pos.mean():.1%}), rows {len(F):,}', flush=True)

# ---- LambdaRank on queries that contain the truth; 5-fold by query for an honest estimate ----
import lightgbm as lgb
FEATS = ac.FEATS
G = F[F.qid.isin(pos[pos == 1].index)].sort_values('qid').reset_index(drop=True)
params = dict(objective='lambdarank', metric='map', eval_at=[1, 5, 25], learning_rate=0.05, num_leaves=31,
              min_data_in_leaf=50, feature_fraction=0.9, bagging_fraction=0.9, bagging_freq=1, verbose=-1, seed=SEED)
def mrr(df, col):
    r = df.groupby('qid')[col].rank(ascending=False, method='first')
    rr = (1.0 / r)[df.label == 1]
    return float(rr.groupby(df.qid[df.label == 1]).max().mean())
qids = G.qid.unique(); rng = np.random.RandomState(SEED); rng.shuffle(qids)
fold = {q: i % 5 for i, q in enumerate(qids)}; G['fold'] = G.qid.map(fold)
G['oof'] = np.nan
for k in range(5):
    tr, va = G[G.fold != k], G[G.fold == k]
    d = lgb.Dataset(tr[FEATS], tr.label, group=tr.groupby('qid', sort=False).size().to_numpy(), categorical_feature=['path_code'])
    m = lgb.train(params, d, num_boost_round=400)
    G.loc[va.index, 'oof'] = m.predict(va[FEATS])
G['base'] = G.max_sc + 1e-3 * G.frag.fillna(0)
rep = dict(queries=int(F.qid.nunique()), pos_queries=int(len(qids)), recall=float(pos.mean()), stats=stats,
           mrr_oof=mrr(G, 'oof'), mrr_base_maxsc=mrr(G, 'base'), mrr_frag=mrr(G.assign(fr_=G.frag.fillna(-1)), 'fr_'),
           hours=(time.time() - T0) / 3600)
d = lgb.Dataset(G[FEATS], G.label, group=G.groupby('qid', sort=False).size().to_numpy(), categorical_feature=['path_code'])
final = lgb.train(params, d, num_boost_round=400)
final.save_model('/kaggle/working/analog_ranker_ours.txt')
json.dump(rep, open('/kaggle/working/analog_train_report.json', 'w'), indent=1)
print('REPORT', json.dumps(rep), flush=True)
