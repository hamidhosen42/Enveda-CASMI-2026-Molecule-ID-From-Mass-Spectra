# ===== hosen42 NE4 CPU check: can x1full / v2 join the main neural ensemble, and how different are they? =====
# Runs the pipeline's own neural_scores.py (written by the cell above) on CPU for four bundles:
#   public kit, v80 (as the pipeline stages it), x1full and v2 (as NE4 stages them: public config + their own config on top).
# Candidates are synthetic: train structures with the same adduct and precursor m/z within 0.01 of each test molecule.
# Output: load/finite checks, pairwise rank correlation and top-1 agreement, ens2 vs ens4 top-1 changes.
import os, sys, json, time, shutil, subprocess
from pathlib import Path
import numpy as np, pandas as pd

W = Path('/kaggle/working'); CODE = W / 'ne4code'; IN = Path('/kaggle/input')
N_MOL, N_CAND = int(os.environ.get('NE4_N_MOL', 40)), 50


def finals(token):
    return sorted((p for p in IN.rglob('final_model.pt') if token in str(p)), key=lambda p: len(str(p)))


pub = [p.parent for p in finals('casmi-spectrum-model-v1') if (p.parent / 'config.json').is_file()]
assert pub, 'public kit bundle not found'
PUB = pub[0]
print('public bundle', PUB)


def stage(tag, token, own_config):
    hits = finals(token)
    assert hits, f'{tag}: final_model.pt not found'
    src = hits[0].parent
    dst = W / f'ne4_{tag}'; dst.mkdir(parents=True, exist_ok=True)
    for f in ('model.py', 'features.py'):
        shutil.copy2(PUB / f, dst / f)
    cfg = json.load(open(PUB / 'config.json'))
    used = 'public config'
    if own_config:
        own = next((src / c for c in ('config_used.json', 'config.json') if (src / c).is_file()), None)
        if own is not None:
            o = json.load(open(own))
            diff = {k: (cfg.get(k), o[k]) for k in o if k in cfg and cfg.get(k) != o[k] and not isinstance(o[k], (list, dict))}
            print(f'{tag}: own {own.name}; keys differing from public config:', json.dumps(diff, default=str)[:600])
            cfg.update(o); used = own.name
    (dst / 'config.json').write_text(json.dumps(cfg))
    shutil.copy2(src / 'final_model.pt', dst / 'final_model.pt')
    return dst, used, str(src)


B = {'public': (PUB, 'public config', str(PUB))}
B['v80'] = stage('v80', 'scorer-train-v80', own_config=False)       # exactly how the pipeline stages OURS
B['x1full'] = stage('x1full', 'casmi-scorer-x1full', own_config=True)
B['v2'] = stage('v2', 'casmi26-scorer-v2-model', own_config=True)
print({k: (str(v[0]), v[1], v[2]) for k, v in B.items()})

# ---- synthetic evidence ----
comp = sorted(IN.rglob('test.parquet'), key=lambda p: ('mass-spectra' not in str(p).lower(), len(str(p))))[0]
te = pd.read_parquet(comp); te['molecule_id'] = te.molecule_id.astype(str)
need = ['molecule_id', 'ms2_mzs', 'ms2_normalized_intensities', 'precursor_mz', 'adduct', 'ionization_mode', 'collision_energy_ev']
print('test', te.shape, 'missing query columns:', [c for c in need if c not in te.columns])
trp = comp.parent / 'train.parquet'
tr = pd.read_parquet(trp, columns=['normalized_smiles', 'precursor_mz', 'adduct']).rename(columns={'normalized_smiles': 'smiles'}).dropna()
tr = tr.drop_duplicates(['smiles', 'adduct']).sort_values('precursor_mz').reset_index(drop=True)
mz = tr.precursor_mz.to_numpy()
rng = np.random.default_rng(0)
mids = list(dict.fromkeys(te.molecule_id))[:N_MOL]
rows = []
for m in mids:
    q = te[te.molecule_id == m].iloc[0]
    lo, hi = np.searchsorted(mz, q.precursor_mz - 0.01), np.searchsorted(mz, q.precursor_mz + 0.01)
    c = tr.iloc[lo:hi]; c = c[c.adduct == q.adduct].smiles.unique()
    if len(c) < 5:
        continue
    c = rng.permutation(c)[:N_CAND]
    rows += [dict(molecule_id=m, smiles=s, baseline_rank=i + 1, processed=True) for i, s in enumerate(c)]
ev = pd.DataFrame(rows)
print('evidence', ev.shape, 'molecules', ev.molecule_id.nunique())
ev.to_parquet(W / 'ne4_evidence.parquet', index=False)
te[te.molecule_id.isin(ev.molecule_id.unique())][need].to_parquet(W / 'ne4_queries.parquet', index=False)

# ---- score with the pipeline's own scorer, one process per bundle ----
res = {}
for tag, (bdir, used, src) in B.items():
    t0 = time.time()
    p = subprocess.run([sys.executable, str(CODE / 'neural_scores.py'), str(bdir), 'final_model.pt', str(W / 'ne4_evidence.parquet'),
                        str(W / 'ne4_queries.parquet'), str(W / f'ne4_{tag}.parquet'), 'cpu'], capture_output=True, text=True)
    ok = p.returncode == 0
    print(f'[{tag}] rc {p.returncode} {time.time() - t0:.0f}s', (p.stdout + p.stderr).strip().splitlines()[-3:] if not ok else p.stdout.strip().splitlines()[-2:])
    if ok:
        f = pd.read_parquet(W / f'ne4_{tag}.parquet')
        res[tag] = f.set_index(['molecule_id', 'smiles'])
        print(f'[{tag}] neural_ok {f.neural_ok.mean():.3f} finite {np.isfinite(f.neural_score).all()} config {used}')


def z(s):
    g = s.groupby(level=0)
    return (s - g.transform('mean')) / g.transform(lambda x: x.std(ddof=0)).clip(lower=1e-6)


out = {'molecules': int(ev.molecule_id.nunique()), 'loaded': sorted(res), 'pairs': {}}
tags = [t for t in ('public', 'v80', 'x1full', 'v2') if t in res]
Z = {t: z(res[t].neural_score.astype(float)) for t in tags}
ok = pd.concat([res[t].neural_ok.astype(bool) for t in tags], axis=1).all(axis=1)
okm = ok.groupby(level=0).transform('all')
for i, a in enumerate(tags):
    for b in tags[i + 1:]:
        sp, t1 = [], []
        for m, g in Z[a][okm].groupby(level=0):
            h = Z[b].loc[g.index]
            sp.append(pd.Series(g.values).rank().corr(pd.Series(h.values).rank()))
            t1.append(int(np.argmax(g.values) == np.argmax(h.values)))
        out['pairs'][f'{a}~{b}'] = dict(spearman=round(float(np.mean(sp)), 3), top1_agree=round(float(np.mean(t1)), 3))
if all(t in Z for t in ('public', 'v80', 'x1full', 'v2')):
    e2 = 0.5 * Z['public'] + 0.5 * Z['v80']
    e4 = 0.5 * e2 + 0.25 * Z['x1full'] + 0.25 * Z['v2']
    ch, sp, top5 = 0, [], []
    for m, g in e2[okm].groupby(level=0):
        h = e4.loc[g.index]
        ch += int(np.argmax(g.values) != np.argmax(h.values))
        sp.append(pd.Series(g.values).rank().corr(pd.Series(h.values).rank()))
        top5.append(len(set(np.argsort(-g.values)[:5]) & set(np.argsort(-h.values)[:5])))
    out['ens2_vs_ens4'] = dict(top1_changed=ch, molecules=int(okm.groupby(level=0).first().sum()),
                               spearman=round(float(np.mean(sp)), 3), top5_overlap=round(float(np.mean(top5)), 2))
print('[ne4check]', json.dumps(out), flush=True)
json.dump(out, open(W / 'ne4_check.json', 'w'), indent=1)
