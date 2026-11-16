"""Offline N-1c variant test on the C2 bench (234 timsTOF NP identities, Class-2-shaped candidate lists).

Re-implements the deployed N-1c cell (EL4: LAM 0.35, TAU 0.6, >=6 matched peaks, [M+H]+/[M-H]- merged spectra,
N[i] = sum_nb w^4 * sum_j p_j Tanimoto(cand_i, nb top-5 j), order by z(-log rank) + LAM z(N)) and structural variants.
Base list per identity = 0.5 z(sanpier v1) + 0.5 z(v80) over truth + pool decoys, top 25.
Class-1 anchors are simulated: a random ANCHOR_FRAC of identities get the truth at rank 1 and library_max 1.0
(the hidden test has ~28% Class 1 per the discussion thread 748524); others library_max 0.5. Averaged over seeds.
usage: python n1c_offline.py
"""
import os, sys, pickle, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(PROJ, "work", "c2", "out")
B = pickle.load(open(os.path.join(OUT, "bench.pkl"), "rb")); Q, BENCH = B["q"], B["bench"]
S1 = np.load(os.path.join(OUT, "scores_sanpier_v1.npz"), allow_pickle=True)
S2 = np.load(os.path.join(OUT, "scores_v80.npz"), allow_pickle=True)
from rdkit import Chem, DataStructs, RDLogger
from rdkit.Chem import rdFingerprintGenerator
RDLogger.DisableLog("rdApp.*")
GEN = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048); FPC = {}


def fp(s):
    if s not in FPC:
        m = Chem.MolFromSmiles(s); FPC[s] = GEN.GetFingerprint(m) if m is not None else None
    return FPC[s]


zf = lambda v: (v - v.mean()) / (v.std() + 1e-9)
KEYS = sorted(BENCH)
LISTS, TRUTH = {}, {}
for k in KEYS:
    sc = 0.5 * zf(np.asarray(S1[k], float)) + 0.5 * zf(np.asarray(S2[k], float))
    smi = [BENCH[k]["truth_smiles"]] + list(BENCH[k]["cand_smiles"])
    o = sorted(range(len(sc)), key=lambda i: (-sc[i], i == 0))      # ties: truth after decoys (pessimistic)
    LISTS[k] = [smi[i] for i in o][:25]; TRUTH[k] = BENCH[k]["truth_smiles"]


def spectra(adducts):
    SP = {}
    for (m, ad), g in Q.groupby(["inchikey14", "adduct"]):
        if (adducts is not None and str(ad) not in adducts) or m not in BENCH:
            continue
        pr = float(np.median(g.precursor_mz.astype(float)))
        mz = np.concatenate([np.asarray(x, float) for x in g.ms2_mzs])
        it = np.concatenate([np.asarray(x, float) / max(float(np.max(x)) if len(x) else 1.0, 1e-9) for x in g.ms2_normalized_intensities])
        kk = mz < pr - 1.5; mz, it = mz[kk], it[kk]
        if not len(mz):
            continue
        kb = np.round(mz, 2); u, inv = np.unique(kb, return_inverse=True); w = np.zeros(len(u)); np.maximum.at(w, inv, it)
        o = np.argsort(-w)[:120]; u, w = u[o], np.sqrt(w[o]); oo = np.argsort(u)
        SP.setdefault(m, {})[str(ad)] = (u[oo], (w / max(np.linalg.norm(w), 1e-12))[oo], pr)
    return SP


def mcos(a, b):
    (ma, ia_, pa), (mb, ib, pb) = a, b; sh = pa - pb; cand = []
    for i in range(len(ma)):
        for off in (0.0, sh):
            lo, hi = np.searchsorted(mb, ma[i] - off - 0.0101), np.searchsorted(mb, ma[i] - off + 0.0101, "right")
            for j in range(lo, hi):
                cand.append((ia_[i] * ib[j], i, j))
    cand.sort(reverse=True); ui, uj, s, n = set(), set(), 0.0, 0
    for v, i, j in cand:
        if i in ui or j in uj:
            continue
        ui.add(i); uj.add(j); s += v; n += 1
    return s, n


def edges(SP, tau=0.6, minp=6):
    K = sorted(SP); E = {}
    for x in range(len(K)):
        for y in range(x + 1, len(K)):
            best = None
            for ad in set(SP[K[x]]) & set(SP[K[y]]):
                s, n = mcos(SP[K[x]][ad], SP[K[y]][ad])
                if n >= minp and s >= tau and (best is None or s > best):
                    best = s
            if best is not None:
                E.setdefault(K[x], []).append((K[y], best)); E.setdefault(K[y], []).append((K[x], best))
    return E


def n1c(L, E, conf, LAM=0.35, pin=0.0, nbw=None, anchor_top1=False, rounds=1, topk=5, wpow=4):
    """L: dict key -> list. conf: key -> library_max. pin: lists with conf >= pin (if pin>0) keep their order.
    nbw: (anchor_w, other_w) multiplies a neighbour's weight by its confidence class. anchor_top1: anchors vote with top-1 only."""
    cur = dict(L)
    for _ in range(rounds):
        new = {}
        for m, lst in cur.items():
            nb_ = E.get(m, [])
            if not nb_ or len(lst) < 2 or (pin > 0 and conf[m] >= pin):
                new[m] = lst; continue
            base = -np.log(np.arange(1, len(lst) + 1)); N = np.zeros(len(lst))
            for b, w in nb_:
                lb = cur.get(b, [])[:(1 if (anchor_top1 and conf[b] >= 0.9) else topk)]
                p = 1 / np.arange(1, len(lb) + 1); p = p / p.sum() if len(lb) else p
                ww = w ** wpow
                if nbw is not None:
                    ww *= nbw[0] if conf[b] >= 0.9 else nbw[1]
                jf = [(fp(j), pp) for j, pp in zip(lb, p)]
                for i, c in enumerate(lst):
                    fi = fp(c)
                    if fi is None:
                        continue
                    N[i] += ww * sum(pp * DataStructs.TanimotoSimilarity(fi, fj) for fj, pp in jf if fj is not None)
            o = np.argsort(-(zf(base) + LAM * zf(N)), kind="stable"); new[m] = [lst[i] for i in o]
        cur = new
    return cur


def rr(lst, t):
    return 1.0 / (lst.index(t) + 1) if t in lst else 0.0


def main():
    t0 = time.time()
    SP2 = spectra({"[M+H]+", "[M-H]-"}); E2 = edges(SP2)
    SPA = spectra(None); EA = edges(SPA)
    print(f"ids {len(KEYS)} | 2-adduct: spectra {len(SP2)} nodes-with-edges {len(E2)} edges {sum(map(len, E2.values()))//2} | "
          f"all-adduct: spectra {len(SPA)} nodes {len(EA)} edges {sum(map(len, EA.values()))//2} | {time.time()-t0:.0f}s", flush=True)
    V = {
        "V0 no N-1c": None,
        "V1 deployed LAM0.35": dict(E=E2),
        "V2 +pin anchors": dict(E=E2, pin=0.9),
        "V3 +nb weight anchor1/other0.5": dict(E=E2, nbw=(1.0, 0.5)),
        "V3b +nb weight anchor1/other0.25": dict(E=E2, nbw=(1.0, 0.25)),
        "V4 +anchor votes top1 only": dict(E=E2, anchor_top1=True),
        "V5 all adducts": dict(E=EA),
        "V6 2 rounds": dict(E=E2, rounds=2),
        "V7 pin+nbw0.5+top1": dict(E=E2, pin=0.9, nbw=(1.0, 0.5), anchor_top1=True),
        "V8 pin+nbw0.5+top1 all-adducts": dict(E=EA, pin=0.9, nbw=(1.0, 0.5), anchor_top1=True),
        "V9 V7 LAM0.25": dict(E=E2, pin=0.9, nbw=(1.0, 0.5), anchor_top1=True, LAM=0.25),
        "V10 pin + 2 rounds": dict(E=E2, pin=0.9, rounds=2),
        "V11 pin + top1 + 2 rounds": dict(E=E2, pin=0.9, anchor_top1=True, rounds=2),
        "V12 pin + 3 rounds": dict(E=E2, pin=0.9, rounds=3),
        "V13 pin + 2 rounds LAM0.25": dict(E=E2, pin=0.9, rounds=2, LAM=0.25),
        "V14 pin + 2 rounds LAM0.30": dict(E=E2, pin=0.9, rounds=2, LAM=0.30),
        "V15 3 rounds (no pin)": dict(E=E2, rounds=3),
    }
    if os.environ.get("ONLY"):
        keep = os.environ["ONLY"].split(",")
        V = {k: v for k, v in V.items() if k.split()[0] in keep}
    seeds = range(10); res = {v: [] for v in V}; res_na = {v: [] for v in V}
    for sd in seeds:
        rng = np.random.default_rng(sd)
        anch = set(rng.choice(KEYS, size=int(round(float(os.environ.get("AF", "0.30")) * len(KEYS))), replace=False))
        L = {}
        for k in KEYS:
            l = LISTS[k]
            if k in anch:
                l = [TRUTH[k]] + [x for x in l if x != TRUTH[k]][:24]
            L[k] = l
        conf = {k: (1.0 if k in anch else 0.5) for k in KEYS}
        for v, cfg in V.items():
            if cfg is None:
                out = L
            else:
                cfg = dict(cfg); E = cfg.pop("E"); out = n1c(L, E, conf, **cfg)
            r = np.array([rr(out[k], TRUTH[k]) for k in KEYS]); na = np.array([k not in anch for k in KEYS])
            res[v].append(r); res_na[v].append(r[na])
        print(f"seed {sd} done {time.time()-t0:.0f}s", flush=True)
    base = np.stack(res["V1 deployed LAM0.35"])
    print(f"\n{'variant':36s}  MRR all   non-anchor  anchor-MRR  d_vs_V1 [95% CI over ids]")
    for v in V:
        a = np.stack(res[v]); na = np.concatenate(res_na[v])
        d = (a - base).mean(0); rng = np.random.default_rng(0)
        bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
        anc = (a.sum() - na.sum()) / (a.size - na.size)
        print(f"{v:36s}  {a.mean():.4f}   {na.mean():.4f}      {anc:.4f}       {d.mean():+.4f} [{np.percentile(bs,2.5):+.4f},{np.percentile(bs,97.5):+.4f}]")


if __name__ == "__main__":
    main()
