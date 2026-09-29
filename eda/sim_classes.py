"""Simulate the hidden test with enveda-np-examples (timsTOF + natural products) as queries.

Scenario A (Class 1): reference = every other library, true structure's spectra kept.
Scenario B (Class 2-like): same, but every reference spectrum of the true structure removed.
Reports MRR@25, candidate-pool sizes, confidence-gate separability, and analog closeness.
"""
import duckdb, numpy as np, pandas as pd, time, sys
from collections import defaultdict
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
SP = sys.argv[1]; P = 'data/train.parquet'; t0 = time.time()
TEST_ADDUCTS = ['[M+H]+', '[M+NH4]+', '[M-H2O+H]+', '[M-2H2O+H]+', '[M+Na]+', '[M+K]+',
                '[M-H]-', '[M-H2O-H]-', '[M+CH2O2-H]-', '[M+Cl]-']
con = duckdb.connect(); con.execute("PRAGMA threads=10")
meta = con.execute(f"""SELECT file_row_number rid, ingest_lib, inchikey14, normalized_smiles, adduct,
                        precursor_mz, instrument_type, collision_energy_ev
                       FROM read_parquet('{P}', file_row_number=true)""").df()
print('meta', meta.shape, f'{time.time()-t0:.0f}s')
q = meta[(meta.ingest_lib == 'enveda-np-examples') & meta.adduct.isin(TEST_ADDUCTS)].copy()
ref = meta[meta.ingest_lib != 'enveda-np-examples'].sort_values(['adduct', 'precursor_mz'])
print('queries', len(q), 'spectra /', q.inchikey14.nunique(), 'molecules')
print('np-examples adducts:', q.adduct.value_counts().to_dict())
print('np-examples spectra/molecule:', q.groupby('inchikey14').size().describe().round(2).to_dict())
print('np-examples CE:', q.collision_energy_ev.astype(str).value_counts().head(8).to_dict())

# candidate windows (same adduct, max(10 ppm, 0.01 Da))
ref_by_add = {a: g for a, g in ref.groupby('adduct')}
cand = {}
for r in q.itertuples():
    g = ref_by_add.get(r.adduct)
    if g is None: cand[r.rid] = np.array([], int); continue
    tol = max(10e-6 * r.precursor_mz, 0.01); pm = g.precursor_mz.values
    lo, hi = np.searchsorted(pm, [r.precursor_mz - tol, r.precursor_mz + tol])
    cand[r.rid] = g.rid.values[lo:hi]
need = np.unique(np.concatenate([q.rid.values] + list(cand.values())))
print('rows needing peaks:', len(need), f'{time.time()-t0:.0f}s')
con.register('need', pd.DataFrame({'rid': need}))
pk = con.execute(f"""SELECT file_row_number rid, precursor_mz, ms2_mzs, ms2_normalized_intensities
                     FROM read_parquet('{P}', file_row_number=true)
                     WHERE file_row_number IN (SELECT rid FROM need)""").df().set_index('rid')
print('peaks loaded', f'{time.time()-t0:.0f}s')

def clean(mz, it, prec, topn=64, floor=0.01):
    mz = np.asarray(mz, float); it = np.asarray(it, float)
    if not len(it): return mz, it
    m = (mz < prec - 1.0) & (it >= floor * it.max())
    mz, it = mz[m], it[m]
    if len(it) > topn:
        k = np.sort(np.argsort(it)[-topn:]); mz, it = mz[k], it[k]
    it = np.sqrt(it); n = np.linalg.norm(it)
    return mz, (it / n if n else it)

S = {rid: clean(r.ms2_mzs, r.ms2_normalized_intensities, r.precursor_mz) for rid, r in pk.iterrows()}
print('cleaned', f'{time.time()-t0:.0f}s')

def cosine(a, b, tol=0.01):
    (ma, ia), (mb, ib) = a, b
    if not len(ma) or not len(mb): return 0.0
    d = np.abs(ma[:, None] - mb[None, :]) <= tol
    ii, jj = np.nonzero(d)
    if not len(ii): return 0.0
    w = ia[ii] * ib[jj]; o = np.argsort(-w); ua, ub = set(), set(); s = 0.0
    for k in o:
        x, y = ii[k], jj[k]
        if x in ua or y in ub: continue
        ua.add(x); ub.add(y); s += w[k]
    return s

k14 = meta.set_index('rid').inchikey14; lib = meta.set_index('rid').ingest_lib
rows = []
for mol, g in q.groupby('inchikey14'):
    best = defaultdict(float); bestlib = {}
    for r in g.itertuples():
        for c in cand[r.rid]:
            s = cosine(S[r.rid], S[c]); key = k14[c]
            if s > best[key]: best[key] = s; bestlib[key] = lib[c]
    for scen in ('A', 'B'):
        sc = dict(best) if scen == 'A' else {k: v for k, v in best.items() if k != mol}
        ranked = sorted(sc.items(), key=lambda kv: -kv[1])
        keys = [k for k, _ in ranked]
        rank = keys.index(mol) + 1 if mol in keys else None
        rows.append(dict(mol=mol, scen=scen, pool=len(keys), in_pool=mol in keys, rank=rank,
                         rr=(1 / rank if rank and rank <= 25 else 0.0),
                         top1=keys[0] if keys else None, top1_score=ranked[0][1] if ranked else 0.0,
                         top2_score=ranked[1][1] if len(ranked) > 1 else 0.0,
                         top1_lib=bestlib.get(keys[0]) if keys else None,
                         true_lib=bestlib.get(mol), n_spec=len(g), adducts='|'.join(sorted(set(g.adduct)))))
res = pd.DataFrame(rows); res.to_parquet(f'{SP}/sim_classes.parquet')
print(f'scored {time.time()-t0:.0f}s')

A, B = res[res.scen == 'A'], res[res.scen == 'B']
print('\n=== Scenario A (Class 1: reference spectra of truth exist) ===')
print(f"MRR@25={A.rr.mean():.4f}  top1={np.mean(A['rank']==1):.3f}  top5={np.mean(A['rank']<=5):.3f} "
      f"recall@25={np.mean(A['rank']<=25):.3f}  truth-in-pool={A.in_pool.mean():.3f}")
print('pool size (structures sharing adduct+precursor):', A.pool.describe(percentiles=[.1, .25, .5, .75, .9]).round(1).to_dict())
print('library supplying the truth\'s best match:', A.true_lib.value_counts().to_dict())
print('MRR by #spectra:', A.groupby(A.n_spec.clip(upper=6)).rr.agg(['mean', 'count']).round(3).to_dict())
print('\n=== Scenario B (Class 2-like: truth has no reference spectra) ===')
print(f"pool size: {B.pool.describe(percentiles=[.1, .5, .9]).round(1).to_dict()}  empty-pool molecules={np.mean(B.pool==0):.3f}")
print('uniform-random MRR@25 over these pools:',
      round(np.mean([sum(1/k for k in range(1, min(n, 25)+1))/n if n else 0 for n in B.pool]), 4),
      '(if the truth were added to the pool)')
# gate separability: top1 score when truth present (A) vs absent (B)
from sklearn.metrics import roc_auc_score
y = np.r_[np.ones(len(A)), np.zeros(len(B))]; s = np.r_[A.top1_score.values, B.top1_score.values]
print(f'\nConfidence gate — AUC(top1 cosine separates Class1 vs Class2-like) = {roc_auc_score(y, s):.3f}')
for th in (0.9, 0.8, 0.7, 0.6, 0.5):
    print(f'  top1>={th}: Class1 kept {np.mean(A.top1_score>=th):.2f} (of which correct {np.mean((A.top1_score>=th)&(A["rank"]==1))/max(np.mean(A.top1_score>=th),1e-9):.2f}) | Class2-like false-accept {np.mean(B.top1_score>=th):.2f}')
print('top1 score quantiles A:', A.top1_score.quantile([.1, .25, .5, .75, .9]).round(3).tolist())
print('top1 score quantiles B:', B.top1_score.quantile([.1, .25, .5, .75, .9]).round(3).tolist())
# analog closeness in B (Tanimoto between wrong top1 isomer and truth)
from rdkit import Chem, DataStructs, RDLogger; from rdkit.Chem import rdFingerprintGenerator
RDLogger.DisableLog('rdApp.*'); gen = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
smi = meta.drop_duplicates('inchikey14').set_index('inchikey14').normalized_smiles
fp = lambda k: gen.GetFingerprint(Chem.MolFromSmiles(smi[k]))
tan = [DataStructs.TanimotoSimilarity(fp(r.mol), fp(r.top1)) for r in B.itertuples() if r.top1]
print('Tanimoto(top1 isomer in B, truth):', pd.Series(tan).describe(percentiles=[.25, .5, .75, .9]).round(3).to_dict())
print(f'  share >=0.7: {np.mean(np.array(tan)>=0.7):.3f}   share >=0.5: {np.mean(np.array(tan)>=0.5):.3f}')
print(f'done {time.time()-t0:.0f}s')
