"""Offline evaluation of FIORA evidence on cohort C, on top of the XIW3 order.

Rules tested (rank 1 is the XIW3 rank 1 unless a swap rule fires):
  S  rank-1 swap: best j in 2..J with fiora_j - fiora_1 >= margin and >= npos of the 4 neural scorers preferring j to rank 1
  R  ranks 2..K reorder: z(-log rank) + lam * z(fiora) inside ranks 2..K, rank 1 kept
Reports MRR delta, up/down counts, separately for dev and confirm groups (dev flag from isdbr_cohort.json).
usage: python work/fiora/eval_fio.py <fiora_cohort.json> <out.txt>
"""
import ast, json, math, sys
import numpy as np

F = json.load(open(sys.argv[1])); OUT = sys.argv[2]
AB = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
O = json.load(open('work/isdbw/ins_expected.json'))['order']
R = json.load(open('experiment/runs/ISDBR/isdbr_cohort.json'))
P = lambda v: ast.literal_eval(v) if isinstance(v, str) else v
lines = []
def out(*a):
    s = ' '.join(str(x) for x in a); print(s); lines.append(s)

mols = [m for m in O if m in F and F[m]]
data = {}
for m in mols:
    keys, smis = P(AB[m]['keys']), P(AB[m]['smiles'])
    k2s = dict(zip(keys, smis)); t = R[m]['truth_std'] or m
    order = O[m]
    fio = [F[m].get(k2s.get(k)) for k in order]
    neu = [[P(AB[m][s]).get(k2s.get(k)) for s in ('v10', 'v9', 'cp', 'v11')] for k in order]
    tr = next((i for i, k in enumerate(order) if k in (m, t)), None)
    libs = AB[m]['libs'].split('|')
    # FIORA OS v1.0.0 was trained on MSnLib v7 = the Pluskal-lab library (train.parquet ingest_lib 'pluskal_ms2'); GNPS also
    # hosts MSnLib. 'unseen' = no pluskal_ms2 spectra; 'strict' = no pluskal_ms2 and no gnps spectra for this structure.
    data[m] = dict(order=order, fio=fio, neu=neu, tr=tr, dev=R[m]['dev'], grp=R[m]['group'],
                   seen='pluskal_ms2' in libs, strict=('pluskal_ms2' not in libs and 'gnps' not in libs))
out('molecules with FIORA scores', len(mols), '| scored candidates', sum(sum(v is not None for v in d['fio']) for d in data.values()))

def rr(pos):
    return 0.0 if pos is None or pos >= 25 else 1.0 / (pos + 1)

# FIORA-only quality inside the scored top-K, per leak subset
SUB = {'all': lambda d: True, 'seen': lambda d: d['seen'], 'unseen': lambda d: not d['seen'], 'strict': lambda d: d['strict'],
       'dev': lambda d: d['dev'] == 1, 'conf': lambda d: d['dev'] != 1}
for name in ('all', 'seen', 'unseen', 'strict'):
    k_tr = [d for d in data.values() if SUB[name](d) and d['tr'] is not None and d['tr'] < len(d['fio']) and d['fio'][d['tr']] is not None]
    if not k_tr: continue
    fr = [1 + sum((v if v is not None else -1) > d['fio'][d['tr']] for v in d['fio']) for d in k_tr]
    out(f'{name:7s} n={sum(SUB[name](d) for d in data.values())} truth inside scored top-K: {len(k_tr)} | FIORA-only top1', round(np.mean([x == 1 for x in fr]), 3),
        'MRR', round(np.mean([1 / x for x in fr]), 3), '| XIW3 order top1 on same', round(np.mean([d['tr'] == 0 for d in k_tr]), 3),
        'MRR', round(np.mean([1 / (d['tr'] + 1) for d in k_tr]), 3))

RNG = np.random.default_rng(0)
def ci(deltas):
    a = np.asarray(deltas, float)
    if len(a) < 5: return (float('nan'), float('nan'))
    b = a[RNG.integers(0, len(a), (2000, len(a)))].mean(1)
    return (np.percentile(b, 2.5), np.percentile(b, 97.5))

def evaluate(newpos_fn, label):
    res = {}
    for split in ('unseen', 'strict', 'seen', 'all'):
        ds = [d for d in data.values() if SUB[split](d)]
        deltas, fires = [], 0
        for d in ds:
            npos, fired = newpos_fn(d)
            fires += fired
            deltas.append(rr(npos) - rr(d['tr']))
        lo, hi = ci(deltas)
        res[split] = (len(ds), fires, sum(x > 1e-12 for x in deltas), sum(x < -1e-12 for x in deltas), float(np.mean(deltas)) if deltas else 0.0, lo, hi)
    out(f'{label:20s}', ' | '.join(f'{s_}: n{v[0]} f{v[1]} +{v[2]}/-{v[3]} d{v[4]:+.4f} [{v[5]:+.3f},{v[6]:+.3f}]' for s_, v in res.items()))
    return res

def swap_rule(J, margin, npos):
    def fn(d):
        f, nu, tr = d['fio'], d['neu'], d['tr']
        if f[0] is None: return tr, 0
        best, bj = None, None
        for j in range(1, min(J, len(f))):
            if f[j] is None or f[j] - f[0] < margin: continue
            votes = sum(1 for a, b in zip(nu[j], nu[0]) if a is not None and b is not None and a > b)
            if votes < npos: continue
            if best is None or f[j] > best: best, bj = f[j], j
        if bj is None: return tr, 0
        if tr is None: return None, 1
        if tr == bj: return 0, 1
        if tr < bj: return tr + 1, 1
        return tr, 1
    return fn

def reorder_rule(K, lam):
    def fn(d):
        f, tr = d['fio'], d['tr']
        idx = [j for j in range(1, min(K, len(f)))]
        if len(idx) < 2 or any(f[j] is None for j in idx): return tr, 0
        base = np.array([-math.log(j + 1) for j in idx]); fv = np.array([f[j] for j in idx])
        z = lambda x: (x - x.mean()) / (x.std() + 1e-9)
        s = z(base) + lam * z(fv)
        new = [idx[i] for i in np.argsort(-s, kind='stable')]
        if tr is None or tr not in idx: return tr, int(new != idx)
        return 1 + new.index(tr), int(new != idx)
    return fn

out('\n== rank-1 swap (J, margin, npos)')
for J in (2, 3, 5):
    for margin in (0.0, 0.05, 0.1, 0.2):
        for npos in (0, 3, 4):
            evaluate(swap_rule(J, margin, npos), f'S J{J} m{margin} npos{npos}')
out('\n== ranks 2..K reorder (K, lam)')
for K in (3, 5, 10):
    for lam in (0.25, 0.5, 1.0, 2.0):
        evaluate(reorder_rule(K, lam), f'R K{K} lam{lam}')
open(OUT, 'w').write('\n'.join(lines) + '\n')
