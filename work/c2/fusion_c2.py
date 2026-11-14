"""Fusion test on the C2 benchmark: does the LB's preference for a weak neural partner come from fusion with the engine?

Engine proxy: FPNet f.z over the pool fingerprints, with the fold-safe fold-0 model's logits for the 250 panel NPs
(dmitriigluzdov natural-product-panel-benchmark/panel_logits.npz, model never saw these molecules). 'ab' = the public
FPNet, which did see them (leaky; shown for reference only).
Fusion: the pipeline's consensus rule (consensus.leader_safe_order): score = 1/(offset + base_rank) + w/(offset + neural_rank),
rank 1 with w_top, ranks 2-25 with w_mid; base order = engine proxy, neural = z-blend of two sanpier-recipe models.
LB facts to reproduce (v589): neural 0.5/0.5 (16ep + 52ep) > 0.4/0.6 > 0.25/0.75 > long model only.
usage: python fusion_c2.py
"""
import os, sys, itertools
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "out")
POOLD = os.path.join(PROJ, "external/datasets/ahmedberatozer__casmi26-v2-pool")
PANEL = os.path.join(PROJ, "external/datasets/dmitriigluzdov__casmi26-natural-product-panel-benchmark/panel_logits.npz")
NB = 10226


def stable_rank(s):
    o = np.argsort(-s, kind='stable'); r = np.empty(len(s), int); r[o] = np.arange(1, len(s) + 1); return r


def fuse(base, neural, w_top=0.25, w_mid=0.75, off=3.0):
    """Pipeline consensus: leader from w_top fusion, the rest from w_mid fusion (leader removed)."""
    rb, rn = stable_rank(base), stable_rank(neural)
    s_top = 1 / (off + rb) + w_top / (off + rn)
    lead = int(np.argmax(s_top))
    s_mid = 1 / (off + rb) + w_mid / (off + rn); s_mid[lead] = np.inf
    return s_mid  # leader first, then w_mid order


def zs(x):
    f = np.isfinite(x); v = np.full_like(x, -1e9, dtype=np.float64); v[f] = (x[f] - x[f].mean()) / (x[f].std() + 1e-9); return v


def rr_of(score):
    r = 1 + int(np.sum(score[1:] >= score[0]))
    return 1 / r if r <= 25 else 0.0


def main():
    B = pd.read_pickle(os.path.join(OUT, 'bench.pkl')); bench = B['bench']
    meta = pd.read_parquet(os.path.join(POOLD, 'pool_meta.parquet'), columns=['key'])
    row = dict(zip(meta.key, range(len(meta))))
    pfp = np.load(os.path.join(POOLD, 'pool_fp.npy'), mmap_mode='r')
    L = np.load(PANEL); keys = list(L['keys']); Z = {'fold0': L['fold0'], 'ab': L['ab']}
    kp = {k: i for i, k in enumerate(keys)}
    names = ['nn1_e016', 'nn1_e048', 'nn1_e080', 'nn2a_e160', 'nn2b_e120', 'sanpier_v1', 'v80']
    N = {n: dict(np.load(os.path.join(OUT, f'scores_{n}.npz'))) for n in names}
    mols = [k for k in bench if k in kp and all(k in N[n] for n in names) and k in row]
    eng = {m: {} for m in Z}
    for k in mols:
        rows = [row[k]] + [row[c] for c in bench[k]['cand_keys']]
        bits = np.unpackbits(np.asarray(pfp[rows]), axis=1)[:, :NB].astype(np.float32)
        for m in Z:
            eng[m][k] = bits @ Z[m][kp[k]]
    print('molecules', len(mols))
    rng = np.random.default_rng(0)

    def report(label, fn, ref=None):
        rr = np.array([rr_of(fn(k)) for k in mols])
        s = f'{label:44s} MRR {rr.mean():.4f} top1 {np.mean(rr == 1):.3f}'
        if ref is not None:
            d = rr - ref; bs = d[rng.integers(0, len(d), (4000, len(d)))].mean(1)
            s += f'  vs ref {d.mean():+.4f} [{np.quantile(bs, .025):+.4f},{np.quantile(bs, .975):+.4f}]'
        print(s, flush=True); return rr

    for m in ('fold0', 'ab'):
        print(f'--- engine proxy: FPNet {m} ---')
        report(f'engine only ({m})', lambda k: eng[m][k])
        for n in names:
            report(f'neural only {n}', lambda k, n=n: N[n][k])
        print(f'  fusion (pipeline rule, w_top 0.25 / w_mid 0.75), neural = w*z(A) + (1-w)*z(B):')
        for a, b in [('nn1_e016', 'nn1_e048'), ('sanpier_v1', 'v80'), ('nn1_e016', 'nn1_e080')]:
            ref = None
            for w in (0.5, 0.4, 0.25, 0.0, 0.6, 0.75, 1.0):
                rr = report(f'  {a}:{w} + {b}:{1 - w:.2f}', lambda k, w=w: fuse(eng[m][k], w * zs(N[a][k]) + (1 - w) * zs(N[b][k])), ref)
                if ref is None:
                    ref = rr
        ref = report('  ref: nn1_e016:0.5 + nn1_e048:0.5', lambda k: fuse(eng[m][k], 0.5 * zs(N['nn1_e016'][k]) + 0.5 * zs(N['nn1_e048'][k])))
        report('  nn2a160 + nn2b120 (0.5/0.5)', lambda k: fuse(eng[m][k], 0.5 * zs(N['nn2a_e160'][k]) + 0.5 * zs(N['nn2b_e120'][k])), ref)
        report('  nn1_e080 alone as neural', lambda k: fuse(eng[m][k], zs(N['nn1_e080'][k])), ref)


if __name__ == '__main__':
    main()
