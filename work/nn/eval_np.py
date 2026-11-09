"""Score NN1 checkpoints (np-examples never seen) and their z-score blends on the timsTOF NP holdout.

Candidates per NP identity: the identity + up to 255 train structures, same formula first, then nearest neutral mass
(sanpier's hard_pools rule, rebuilt from the dataset columns). Queries: the identity's enveda-np-examples spectra only.
usage: python eval_np.py <ckpt_dir> [model ...]   (model = file name in ckpt_dir, or a bundle dir with final_model.pt)
Writes <ckpt_dir>/np_scores.npz (per model, per identity candidate scores) and prints MRR@25 / top-1 for models and blends.
"""
import os, sys, json, re, itertools
import numpy as np, pandas as pd, pyarrow.parquet as pq, torch

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
BUNDLE = os.path.join(PROJ, "external/datasets/sanpier__casmi-spectrum-model-v1/casmi_spectrum_model_v1")
sys.path.insert(0, BUNDLE)
from features import peaks, metadata, structure  # noqa: E402
from model import SpectrumCandidateModel  # noqa: E402

ck_dir = sys.argv[1]; models = sys.argv[2:]
TRAIN = os.path.join(PROJ, "data/train.parquet"); CACHE = os.path.join(HERE, "out", "np_eval_cache.pkl")
AM = dict(C=12.0, H=1.0078250319, N=14.0030740052, O=15.9949146221, S=31.97207069, P=30.97376151, F=18.99840320,
          Cl=34.96885271, Br=78.9183376, I=126.904468, Na=22.98976966, K=38.9637069, Si=27.9769265, B=11.0093055, Se=79.9165218)


def fmass(f):
    m = 0.0
    for el, n in re.findall(r'([A-Z][a-z]?)(\d*)', str(f)):
        if el not in AM:
            return np.nan
        m += AM[el] * (int(n) if n else 1)
    return m


if os.path.exists(CACHE):
    C = pd.read_pickle(CACHE)
else:
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    u = pq.read_table(TRAIN, columns=['inchikey14', 'normalized_smiles', 'molecular_formula']).to_pandas().drop_duplicates('inchikey14')
    u['mass'] = u.molecular_formula.map(fmass); u = u[np.isfinite(u.mass)].reset_index(drop=True)
    q = pq.read_table(TRAIN, filters=[('ingest_lib', '=', 'enveda-np-examples')]).to_pandas()
    npk = sorted(q.inchikey14.unique())
    order = np.argsort(u.mass.to_numpy(), kind='stable'); ms = u.mass.to_numpy()[order]
    byf = u.groupby('molecular_formula').indices; pos = dict(zip(u.inchikey14, range(len(u))))
    cands = {}
    for k in npk:
        i = pos[k]; same = [j for j in byf[u.molecular_formula[i]] if j != i]
        p = int(np.searchsorted(ms, u.mass[i])); near = sorted(order[max(0, p - 255):p + 256].tolist(), key=lambda j: (abs(u.mass[j] - u.mass[i]), j))
        out, seen = [], {i}
        for j in same + near:
            if j not in seen:
                seen.add(j); out.append(j)
            if len(out) >= 255:
                break
        cands[k] = [u.normalized_smiles[i]] + [u.normalized_smiles[j] for j in out]
    C = dict(q=q, cands=cands)
    pd.to_pickle(C, CACHE)
q, cands = C['q'], C['cands']
smis = sorted({s for v in cands.values() for s in v})
fpc = {}
for s in smis:
    try:
        fpc[s] = structure(s, 2048)[-1]
    except Exception:
        fpc[s] = None
print('NP identities', len(cands), '| spectra', len(q), '| unique candidates', len(smis), flush=True)


def load(m):
    p = os.path.join(ck_dir, m) if os.path.exists(os.path.join(ck_dir, m)) else m
    cfgp = os.path.join(p, 'config.json') if os.path.isdir(p) else os.path.join(BUNDLE, 'config.json')
    cfg = json.load(open(cfgp)); cfg.setdefault('fp_score_weight', 2.0)
    mod = SpectrumCandidateModel(cfg); obj = torch.load(os.path.join(p, 'final_model.pt') if os.path.isdir(p) else p, map_location='cpu', weights_only=True)
    mod.load_state_dict(obj['state_dict']); mod.eval(); return mod, cfg


@torch.inference_mode()
def score(mod, cfg):
    out = {}
    for k, g in q.groupby('inchikey14'):
        rec = []
        for r in g.itertuples():
            try:
                p, n = peaks(r.ms2_mzs, r.ms2_normalized_intensities, r.precursor_mz, cfg['max_peaks'])
            except ValueError:
                continue
            if n < 3:
                continue
            mt, a = metadata(r.precursor_mz, r.adduct, r.ionization_mode, r.collision_energy_ev); rec.append((p, n, mt, a))
        if not rec:
            continue
        t = [torch.as_tensor(np.array([x[j] for x in rec])) for j in range(4)]
        z, pr = mod.encode_spectra(t[0].float(), t[1].long(), t[2].float(), t[3].long()); z = z.mean(0); pr = pr.mean(0)
        cs = cands[k]; ok = [i for i, s in enumerate(cs) if fpc[s] is not None]
        fp = torch.as_tensor(np.array([fpc[cs[i]] for i in ok]), dtype=torch.float32)
        sc = np.full(len(cs), -np.inf, np.float32)
        sc[ok] = ((mod.encode_molecules(fp) @ z) / cfg['temperature'] + cfg['fp_score_weight'] * (fp @ pr) / cfg['fp_bits']).numpy()
        out[k] = sc
    return out


def mrr(S):
    rr, t1 = [], []
    for k, sc in S.items():
        r = 1 + int(np.sum(sc[1:] >= sc[0])); rr.append(1 / r if r <= 25 else 0.0); t1.append(r == 1)
    return np.array(rr), float(np.mean(t1))


def z(S):
    o = {}
    for k, sc in S.items():
        f = np.isfinite(sc); v = sc.copy(); mu, sd = sc[f].mean(), sc[f].std() + 1e-9; v[f] = (sc[f] - mu) / sd; v[~f] = -1e9; o[k] = v
    return o


R = {}
for m in models:
    mod, cfg = load(m); R[m] = score(mod, cfg); a, t = mrr(R[m]); print(f'{m:40s} MRR {a.mean():.4f}  top1 {t:.3f}', flush=True)
np.savez_compressed(os.path.join(ck_dir, 'np_scores.npz'), **{f'{m}|{k}': v for m, S in R.items() for k, v in S.items()})
Z = {m: z(S) for m, S in R.items()}
keys = sorted(set.intersection(*[set(S) for S in R.values()]))
base = {m: mrr({k: R[m][k] for k in keys})[0] for m in R}
rng = np.random.default_rng(0)
print('--- 0.5/0.5 z blends (paired vs the better single) ---')
for a, b in itertools.combinations(models, 2):
    bl = {k: 0.5 * Z[a][k] + 0.5 * Z[b][k] for k in keys}; rr, t = mrr(bl)
    best = a if base[a].mean() >= base[b].mean() else b; d = rr - base[best]
    bs = d[rng.integers(0, len(d), (2000, len(d)))].mean(1)
    print(f'{a} + {b}: MRR {rr.mean():.4f} top1 {t:.3f} | vs {best} {d.mean():+.4f} [{np.quantile(bs, .025):+.4f},{np.quantile(bs, .975):+.4f}]')
