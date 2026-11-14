"""C2 benchmark: a Class-2-shaped, leak-free offline test for spectrum->structure scorers.

Hidden test molecules are timsTOF natural products; Class 2 truths are COCONUT/PubChem structures that are NOT in
train, and the pipeline's candidates for them come from its pool (train structures + COCONUT, 710k keys) at the
query's neutral mass. Our old NP holdout (work/nn/eval_np.py) used only train-structure decoys, and it ranked models in
the opposite order to the LB. Here:
  queries    = the 250 enveda-np-examples identities (timsTOF NPs; NN1/NN2 were trained with them held out)
  candidates = the truth + every pool structure within 10 ppm of the truth's neutral mass (truth key excluded),
               nearest mass first, capped at 400; each decoy keeps its pool source (train vs COCONUT)
  scorers    = sanpier-recipe checkpoints that never saw these identities (NN1 ep4..ep80, NN2a/b)
The scoring math is sanpier's (Apache-2.0) inference rule, re-implemented here so no downloaded code is executed.

usage: python eval_c2.py build            -> work/c2/out/bench.pkl, fps.npz
       python eval_c2.py score <name=ckpt[:config.json]> ...  -> work/c2/out/scores_<name>.npz + metrics
       python eval_c2.py report <name> ... [--blend a,b,w]    -> metrics table (paired bootstrap vs the first)
"""
import os, sys, json, time, ast
import numpy as np, pandas as pd, pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
POOL = os.path.join(PROJ, "external/datasets/ahmedberatozer__casmi26-v2-pool/pool_meta.parquet")
TRAIN = os.path.join(PROJ, "data/train.parquet")
SANPIER_CFG = os.path.join(PROJ, "external/datasets/sanpier__casmi-spectrum-model-v1/casmi_spectrum_model_v1/config.json")
PPM, CAP = 10.0, 400
ADDUCTS = ['[M+H]+', '[M-H]-', '[M+Na]+', '[M+K]+', '[M+NH4]+', '[M+Cl]-', '[M+FA-H]-', '[M+H-H2O]+', '[M+2H]2+', '[M-2H]2-']


# ---------- sanpier feature rules (re-implemented) ----------
def _arr(x):
    if isinstance(x, str):
        try:
            x = json.loads(x)
        except (ValueError, TypeError):
            x = ast.literal_eval(x)
    return np.asarray(x, dtype=np.float32).reshape(-1)


def peaks(mzs, its, prec, max_peaks=96):
    mz, it = _arr(mzs), _arr(its)
    keep = np.isfinite(mz) & np.isfinite(it) & (mz > 0) & (it > 0); mz, it = mz[keep], it[keep]
    if not len(mz):
        return None, 0
    ix = np.argsort(-it, kind='stable')[:max_peaks]; ix = ix[np.argsort(mz[ix], kind='stable')]
    mz, it = mz[ix], it[ix]; it = it / it.max()
    out = np.zeros((max_peaks, 4), np.float32)
    out[:len(mz)] = np.stack([mz / 1000, np.sqrt(it), np.log1p(100 * it) / np.log(101), (float(prec) - mz) / 1000], 1)
    return out, len(mz)


def metadata(prec, adduct, mode, ce):
    try:
        a = _arr(ce); a = a[np.isfinite(a)]; ev = float(a.mean()) if len(a) else 0.; known = float(len(a) > 0)
    except (ValueError, TypeError, SyntaxError):
        ev, known = 0., 0.
    m = str(mode).lower()
    pol = 1. if m in ('positive', 'pos', '1', '+') else -1. if m in ('negative', 'neg', '-1', '-') else 0.
    return np.array([float(prec) / 1000, np.clip(ev, 0, 500) / 100, known, pol], np.float32), (ADDUCTS.index(adduct) + 1 if adduct in ADDUCTS else 0)


def fingerprint(smi, nbits=2048):
    from rdkit import Chem, RDLogger
    from rdkit.Chem import rdFingerprintGenerator
    from rdkit.Chem.MolStandardize import rdMolStandardize
    RDLogger.DisableLog('rdApp.*')
    m = Chem.MolFromSmiles(str(smi))
    if m is None:
        return None
    Chem.RemoveStereochemistry(m)
    try:
        m = rdMolStandardize.TautomerEnumerator().Canonicalize(m)
    except Exception:
        return None
    return rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=nbits).GetFingerprintAsNumPy(m).astype(np.uint8)


def _fp_worker(smis):
    return [fingerprint(s) for s in smis]


# ---------- benchmark ----------
def build():
    t0 = time.time()
    pool = pd.read_parquet(POOL, columns=['key', 'smiles', 'mass', 'src'])
    pool = pool[np.isfinite(pool.mass)].sort_values('mass', kind='stable').reset_index(drop=True)
    ms = pool.mass.to_numpy()
    q = pq.read_table(TRAIN, filters=[('ingest_lib', '=', 'enveda-np-examples')],
                      columns=['inchikey14', 'normalized_smiles', 'molecular_formula', 'ms2_mzs', 'ms2_normalized_intensities',
                               'precursor_mz', 'adduct', 'ionization_mode', 'collision_energy_ev']).to_pandas()
    pos = dict(zip(pool.key, range(len(pool))))
    bench = {}
    for k, g in q.groupby('inchikey14'):
        if k not in pos:
            continue
        m0 = ms[pos[k]]; tol = m0 * PPM * 1e-6
        lo, hi = np.searchsorted(ms, m0 - tol, 'left'), np.searchsorted(ms, m0 + tol, 'right')
        idx = [i for i in range(lo, hi) if pool.key[i] != k]
        idx = sorted(idx, key=lambda i: (abs(ms[i] - m0), i))[:CAP]
        bench[k] = dict(truth_smiles=g.normalized_smiles.iloc[0], truth_mass=float(m0),
                        cand_keys=[pool.key[i] for i in idx], cand_smiles=[pool.smiles[i] for i in idx],
                        cand_train=[int(pool.src[i] != 2) for i in idx])
    q = q[q.inchikey14.isin(bench)]
    print('NP identities in pool:', len(bench), '| spectra', len(q), '| decoys/identity median',
          int(np.median([len(b['cand_keys']) for b in bench.values()])), '| %.0fs' % (time.time() - t0), flush=True)
    smis = sorted({b['truth_smiles'] for b in bench.values()} | {s for b in bench.values() for s in b['cand_smiles']})
    print('unique structures to fingerprint:', len(smis), flush=True)
    from multiprocessing import Pool
    chunks = [smis[i:i + 500] for i in range(0, len(smis), 500)]
    with Pool(max(1, (os.cpu_count() or 2) - 1)) as P:
        res = [fp for part in P.map(_fp_worker, chunks) for fp in part]
    ok = [i for i, f in enumerate(res) if f is not None]
    np.savez_compressed(os.path.join(OUT, 'fps.npz'), smiles=np.array([smis[i] for i in ok], dtype=object),
                        fp=np.packbits(np.stack([res[i] for i in ok]), axis=1))
    pd.to_pickle(dict(q=q, bench=bench), os.path.join(OUT, 'bench.pkl'))
    print('built in %.0fs; fingerprints ok %d/%d' % (time.time() - t0, len(ok), len(smis)), flush=True)


def load_bench():
    B = pd.read_pickle(os.path.join(OUT, 'bench.pkl'))
    f = np.load(os.path.join(OUT, 'fps.npz'), allow_pickle=True)
    fps = dict(zip(f['smiles'], np.unpackbits(f['fp'], axis=1)[:, :2048]))
    return B['q'], B['bench'], fps


# ---------- scoring ----------
def make_model(cfg):
    import torch
    from torch import nn
    from torch.nn import functional as F

    class SpectrumCandidateModel(nn.Module):  # sanpier model.py architecture (Apache-2.0), re-declared
        def __init__(self, cfg):
            super().__init__(); d = cfg['width']; self.cfg = cfg
            self.register_buffer('freq', 2. ** torch.arange(10).float())
            self.peak = nn.Linear(44, d)
            self.meta = nn.Sequential(nn.Linear(4, d), nn.GELU(), nn.Linear(d, d))
            self.adduct = nn.Embedding(11, d); self.cls = nn.Parameter(torch.zeros(1, 1, d))
            layer = nn.TransformerEncoderLayer(d, cfg['heads'], d * 4, cfg['dropout'], batch_first=True, norm_first=True)
            self.transformer = nn.TransformerEncoder(layer, cfg['layers'], enable_nested_tensor=False)
            self.norm = nn.LayerNorm(d)
            self.spec_projection = nn.Linear(d, cfg['embedding'])
            self.fp_head = nn.Linear(d, cfg['fp_bits'])
            self.molecule = nn.Sequential(nn.Linear(cfg['fp_bits'], 512), nn.GELU(), nn.Dropout(cfg['dropout']), nn.Linear(512, cfg['embedding']))

        def encode_spectra(self, x, lengths, meta, adduct):
            a = x[:, :, [0, 3]].unsqueeze(-1) * self.freq * torch.pi
            p = torch.cat([x, a.sin().flatten(2), a.cos().flatten(2)], -1)
            tokens = self.peak(p)
            cls = self.cls.expand(len(x), -1, -1) + self.meta(meta)[:, None] + self.adduct(adduct)[:, None]
            tokens = torch.cat([cls, tokens], 1)
            mask = torch.arange(x.shape[1] + 1, device=x.device)[None] > lengths[:, None]
            h = self.norm(self.transformer(tokens, src_key_padding_mask=mask)[:, 0])
            return F.normalize(self.spec_projection(h), dim=-1), self.fp_head(h)

        def encode_molecules(self, fp):
            return F.normalize(self.molecule(fp), dim=-1)
    return SpectrumCandidateModel(cfg)


def score_model(ckpt, cfgp, q, bench, fps):
    import torch
    cfg = json.load(open(cfgp)); cfg = {k: v for k, v in cfg.items() if k != 'result'}; cfg.setdefault('fp_score_weight', 2.0)
    mod = make_model(cfg); obj = torch.load(ckpt, map_location='cpu', weights_only=True)
    mod.load_state_dict(obj['state_dict'] if 'state_dict' in obj else obj); mod.eval()
    out = {}
    with torch.inference_mode():
        for k, g in q.groupby('inchikey14'):
            rec = []
            for r in g.itertuples():
                p, n = peaks(r.ms2_mzs, r.ms2_normalized_intensities, r.precursor_mz, cfg['max_peaks'])
                if p is None or n < 3:
                    continue
                mt, a = metadata(r.precursor_mz, r.adduct, r.ionization_mode, r.collision_energy_ev); rec.append((p, n, mt, a))
            if not rec:
                continue
            t = [torch.as_tensor(np.array([x[j] for x in rec])) for j in range(4)]
            z, pr = mod.encode_spectra(t[0].float(), t[1].long(), t[2].float(), t[3].long()); z = z.mean(0); pr = pr.mean(0)
            b = bench[k]; cs = [b['truth_smiles']] + b['cand_smiles']
            ok = [i for i, s in enumerate(cs) if s in fps]
            if not ok or ok[0] != 0:
                continue
            fp = torch.as_tensor(np.stack([fps[cs[i]] for i in ok]), dtype=torch.float32)
            sc = np.full(len(cs), -np.inf, np.float32)
            sc[ok] = ((mod.encode_molecules(fp) @ z) / cfg['temperature'] + cfg['fp_score_weight'] * (fp @ pr) / cfg['fp_bits']).numpy()
            out[k] = sc
    return out


def metrics(S, bench):
    rr, t1, top_train, above_tr, above_co = [], [], [], [], []
    for k, sc in S.items():
        tr = np.array(bench[k]['cand_train'], bool); d = sc[1:]
        r = 1 + int(np.sum(d >= sc[0])); rr.append(1 / r if r <= 25 else 0.0); t1.append(r == 1)
        top_train.append(bool(len(d)) and r > 1 and tr[int(np.argmax(d))])
        if tr.any():
            above_tr.append(np.mean(d[tr] >= sc[0]))
        if (~tr).any():
            above_co.append(np.mean(d[~tr] >= sc[0]))
    return dict(n=len(rr), mrr=float(np.mean(rr)), top1=float(np.mean(t1)), wrong_top_is_train=float(np.mean(top_train)),
                frac_train_decoys_above=float(np.mean(above_tr)), frac_coconut_decoys_above=float(np.mean(above_co))), np.array(rr)


def z(S):
    o = {}
    for k, sc in S.items():
        f = np.isfinite(sc); v = np.full_like(sc, -1e9); mu, sd = sc[f].mean(), sc[f].std() + 1e-9; v[f] = (sc[f] - mu) / sd; o[k] = v
    return o


def main():
    cmd = sys.argv[1]
    if cmd == 'build':
        return build()
    q, bench, fps = load_bench()
    if cmd == 'score':
        for spec in sys.argv[2:]:
            name, path = spec.split('=', 1)
            ckpt, cfgp = (path.split(':', 1) + [None])[:2]
            if cfgp is None:
                cand = os.path.join(os.path.dirname(ckpt), 'config_used.json')
                cfgp = cand if os.path.exists(cand) else SANPIER_CFG
            t = time.time(); S = score_model(ckpt, cfgp, q, bench, fps)
            np.savez_compressed(os.path.join(OUT, f'scores_{name}.npz'), **S)
            m, _ = metrics(S, bench)
            print(f"{name:14s} " + ' '.join(f'{a}={b:.4f}' if isinstance(b, float) else f'{a}={b}' for a, b in m.items()) + f'  ({time.time() - t:.0f}s)', flush=True)
    elif cmd == 'report':
        names = [a for a in sys.argv[2:] if not a.startswith('--')]
        blends = [a.split('=', 1)[1] for a in sys.argv[2:] if a.startswith('--blend=')]
        R = {n: dict(np.load(os.path.join(OUT, f'scores_{n}.npz'))) for n in names}
        keys = sorted(set.intersection(*[set(S) for S in R.values()]))
        R = {n: {k: S[k] for k in keys} for n, S in R.items()}
        for spec in blends:  # a,b,w  -> w*z(a) + (1-w)*z(b)
            a, b, w = spec.split(','); w = float(w); Za, Zb = z(R[a]), z(R[b])
            R[f'{a}*{w}+{b}'] = {k: w * Za[k] + (1 - w) * Zb[k] for k in keys}
        base = None; rng = np.random.default_rng(0)
        for n, S in R.items():
            m, rr = metrics(S, bench)
            s = f"{n:28s} MRR {m['mrr']:.4f} top1 {m['top1']:.3f} wrongTop=train {m['wrong_top_is_train']:.3f} " \
                f"trainDecoys>truth {m['frac_train_decoys_above']:.3f} cocoDecoys>truth {m['frac_coconut_decoys_above']:.3f}"
            if base is None:
                base = rr
            else:
                d = rr - base; bs = d[rng.integers(0, len(d), (2000, len(d)))].mean(1)
                s += f"  vs first {d.mean():+.4f} [{np.quantile(bs, .025):+.4f},{np.quantile(bs, .975):+.4f}]"
            print(s, flush=True)


if __name__ == '__main__':
    main()
