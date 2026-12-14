"""XCE / XRATIO / XFRAG: energy-, ratio- and fragment-level FIORA evidence for same-formula rank-1 challenges.
Rules, gates and bar FROZEN here on 12-14 ~16:10 local, before the FIO3 raw predictions existed.

Data  FIO3 kernel (work/fiora/build_fio3.py): cohort C molecules, adducts [M+H]+ / [M-H]-, every measured energy (timsTOF rows
      first, <= 24 rows per adduct); observed spectra + RAW FIORA OS v1.0.0 predicted peaks (mz, intensity, annotation) of the
      top-4 candidates at every measured energy of that adduct. FIORA never saw competition data (MSnLib only) -> leak = 'seen'.
Cleaning  peaks with m/z > precursor - 1.5 removed (observed and predicted), intensities / max, keep >= 1 %, top 150.
      Similarity = weighted entropy similarity (Li et al. 2021), greedy one-to-one matching, tol 0.01 Da.
Groups  g = (adduct, instrument class tims/other, energy rounded 0.1 eV); block b = (adduct, instrument class).
Scores per candidate c (label-free):
  MATCH(c)  mean over groups of mean_obs sim(obs_g, pred_c(e_g))                     (whole-spectrum FIORA, matched energy)
  ES(c)     mean over blocks with >= 2 energies of [mean diag S - mean off-diag S], S[i,j] = sim(obs_i, pred_c(e_j))
  TRJ(c)    blocks with >= 3 energies: for each predicted fragment of c (rel >= 5 % at some energy), Pearson r between the
            predicted rel-intensity trajectory over energies and the observed rel intensity at that m/z (0 if absent);
            weighted mean r (weight = max predicted rel intensity); constant vectors skipped
Pair scores for leader L and challenger C (label-free, computed per group at matched energy, pooled over groups):
  RAT(C,L)  shared fragments (rel >= 2 % in both predictions, top 10 by summed intensity); for fragment pairs (p,q) with
            |log(L_p/L_q) - log(C_p/C_q)| > log 2 (diagnostic, chosen from predictions only) and both observed (rel >= 1 %):
            C wins if its predicted log ratio is closer to the observed one; RAT = weighted win share (weight = the predicted
            log-ratio gap), NDIAG = number of observed diagnostic pairs
  DF(C,L)   unique fragments (pred rel >= 5 % with no peak of the other candidate >= 1 % within tol): intensity-weighted share
            observed (rel >= 1 %); DF = mean over groups where both unique sets are non-empty of cov(U_C) - cov(U_L)
Feasibility (label-based, truth vs same-formula wrong candidate among the top 4, ties dropped):
  G-XCE   mean ES(truth) > 0 with bootstrap 95 % lower bound > 0, AND pairwise accuracy of ES >= 0.55 (all) and > 0.50 (clean)
  G-RAT   pairwise accuracy of RAT (NDIAG >= 1) >= 0.55 (all) and > 0.50 (clean)
  G-FRAG  pairwise accuracy of DF >= 0.55 (all) and > 0.50 (clean)
  Also reported: accuracy on pairs where MATCH prefers the wrong candidate (what the score adds beyond whole-spectrum FIORA).
  An architecture whose gate fails is REJECTED (its rule is printed for information only).
Rules (bases XF3 and XFU; pool = lists whose rank 1 neither rule i nor the base changed; challenger rank 2-3, same formula,
       other InChIKey14; >= 3 of 4 neural scorers prefer it; one swap per list, strongest first, cap 20):
  XCE-A    PRIMARY  dES > tES, tES = 80th percentile of |dES| over all pool pairs (label-free)
  XRAT-A   PRIMARY  NDIAG >= 3 and RAT >= 0.75
  XFRAG-A  PRIMARY  dDF > tDF, tDF = 80th percentile of |dDF| over all pool pairs
  XCOMB    secondary  MATCH(C) > MATCH(L) and >= 2 of {dES > 0, RAT > 0.5 with NDIAG >= 3, dDF > 0}
Acceptance bar (frozen): incremental swaps over the base have up > down on fiora-unseen, clean and conf, up >= down on
  scaf-disjoint, and the bootstrap 95 % lower bound of the incremental dMRR over all cohort molecules is > 0. Otherwise REJECT.
usage: .venv/bin/python -I work/xce/analyze_xce.py <fio3_raw.json> > experiment/runs/XCE/analyze_xce.txt
"""
import contextlib, io, itertools, json, os, sys
import numpy as np
RAW = os.path.abspath(sys.argv[1])
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ns = {'__file__': os.path.abspath('work/xgold/analyze_xgold.py')}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open('work/xgold/analyze_xgold.py').read().split("def evidence(")[0], 'x', 'exec'), ns)
O, INFO, ctx, rr, swap, X3, FK, SUB, MS, cell_lists = (ns[k] for k in ('O', 'INFO', 'ctx', 'rr', 'swap', 'X3', 'FK', 'SUB', 'MS', 'cell_lists'))
fin = ns['fin']
BASES = {'XF3': ns['BASES']['XF3'], 'XFU': cell_lists('XTUS', ['fio'])}
RNG = np.random.default_rng(0)
TOL = 0.01
D = json.load(open(RAW))
print('FIO3 molecules', len(D), 'cohort', len(MS), 'overlap', len(set(D) & set(MS)))


def clean(mz, it, prec, floor=0.01, topk=150):
    mz = np.asarray(mz, float); it = np.asarray(it, float)
    k = np.isfinite(mz) & np.isfinite(it) & (it > 0) & (mz > 0) & (mz < prec - 1.5)
    mz, it = mz[k], it[k]
    if not len(it): return mz, it
    it = it / it.max(); k = it >= floor; mz, it = mz[k], it[k]
    if len(it) > topk:
        o = np.argsort(-it)[:topk]; mz, it = mz[o], it[o]
    o = np.argsort(mz)
    return mz[o], it[o]


def _w(p):
    p = p / p.sum(); s = -np.sum(p * np.log(p))
    if s < 3.0:
        p = p ** (0.25 + 0.25 * s); p = p / p.sum()
    return p


def esim(m1, i1, m2, i2):
    if not len(m1) or not len(m2): return 0.0
    a, b = _w(i1), _w(i2); used = np.zeros(len(m2), bool); ua = np.zeros(len(m1), bool); merged = []
    for i in np.argsort(-a):
        j0, j1 = np.searchsorted(m2, m1[i] - TOL), np.searchsorted(m2, m1[i] + TOL, 'right')
        best, bj = -1.0, -1
        for j in range(j0, j1):
            if not used[j] and b[j] > best: best, bj = b[j], j
        if bj >= 0: used[bj] = True; ua[i] = True; merged.append(a[i] + b[bj])
    ab = np.concatenate([a[~ua], b[~used], np.asarray(merged)]) / 2.0; ab = ab[ab > 0]
    h = lambda p: -np.sum(p * np.log(p))
    return float(max(0.0, 1.0 - (2 * h(ab) - h(a[a > 0]) - h(b[b > 0])) / np.log(4)))


def at(mz, it, x):
    j0, j1 = np.searchsorted(mz, x - TOL), np.searchsorted(mz, x + TOL, 'right')
    return float(it[j0:j1].max()) if j1 > j0 else 0.0


# ---------------------------------------------------------------- per-molecule structures
def prep(m):
    r = D[m]; G = {}
    for o in r['obs']:
        g = (o['adduct'], 'tims' if o['inst'] == 'timsTOF' else 'other', float(o['ev']))
        G.setdefault(g, dict(prec=[], spec=[]))
        G[g]['prec'].append(o['prec']); G[g]['spec'].append((o['mz'], o['it']))
    out = {}
    for g, v in G.items():
        p = float(np.mean(v['prec'])); sp = [clean(a, b, p) for a, b in v['spec']]; sp = [s for s in sp if len(s[0])]
        if sp: out[g] = dict(prec=p, obs=sp)
    P = {}
    for key, v in r['pred'].items():
        k, a, ev = key.split('|'); P[(k, a, float(ev))] = v
    return out, P


def pred(P, k, g, prec):
    v = P.get((k, g[0], g[2]))
    return None if v is None else clean(v['mz'], v['it'], prec)


CACHE = {}


def cand_scores(m, k):
    key = (m, k)
    if key in CACHE: return CACHE[key]
    G, P = MOL[m]; res = dict(MATCH=None, ES=None, TRJ=None)
    diag = []
    for g, v in G.items():
        p = pred(P, k, g, v['prec'])
        if p is not None: diag.append(np.mean([esim(*s, *p) for s in v['obs']]))
    if diag: res['MATCH'] = float(np.mean(diag))
    blocks = {}
    for g in G: blocks.setdefault(g[:2], []).append(g)
    es, trj = [], []
    for b, gs in blocks.items():
        gs = sorted(gs, key=lambda g: g[2])
        if len(gs) < 2: continue
        pr = [pred(P, k, g, G[g]['prec']) for g in gs]
        if any(p is None for p in pr): continue
        S = np.array([[np.mean([esim(*s, *pr[j]) for s in G[gi]['obs']]) for j in range(len(gs))] for gi in gs])
        n = len(gs); off = (S.sum() - np.trace(S)) / (n * n - n)
        es.append(np.trace(S) / n - off)
        if n >= 3:
            frag = {}
            for p in pr:
                for x, y in zip(*p):
                    if y >= 0.05: frag[round(x, 2)] = max(frag.get(round(x, 2), 0), y)
            rs, ws = [], []
            for x, wmax in frag.items():
                pv = np.array([at(p[0], p[1], x) for p in pr])
                ov = np.array([np.mean([at(s[0], s[1], x) for s in G[g]['obs']]) for g in gs])
                if pv.std() < 1e-9 or ov.std() < 1e-9: continue
                rs.append(float(np.corrcoef(pv, ov)[0, 1])); ws.append(wmax)
            if rs: trj.append(float(np.average(rs, weights=ws)))
    if es: res['ES'] = float(np.mean(es))
    if trj: res['TRJ'] = float(np.mean(trj))
    CACHE[key] = res
    return res


def pair_scores(m, c, l):
    """RAT, NDIAG, DF of challenger c against leader l."""
    G, P = MOL[m]; wins = tot = 0.0; nd = 0; dfs = []
    for g, v in G.items():
        pc, pl = pred(P, c, g, v['prec']), pred(P, l, g, v['prec'])
        if pc is None or pl is None or not len(pc[0]) or not len(pl[0]): continue
        # shared fragments
        sh = []
        for x, yc in zip(*pc):
            yl = at(pl[0], pl[1], x)
            if yc >= 0.02 and yl >= 0.02: sh.append((yc + yl, x, yc, yl))
        sh = sorted(sh, reverse=True)[:10]
        for (_, x1, c1, l1), (_, x2, c2, l2) in itertools.combinations(sh, 2):
            rc, rl = np.log(c1 / c2), np.log(l1 / l2); gap = abs(rc - rl)
            if gap <= np.log(2): continue
            for s in v['obs']:
                o1, o2 = at(s[0], s[1], x1), at(s[0], s[1], x2)
                if o1 >= 0.01 and o2 >= 0.01:
                    ro = np.log(o1 / o2); nd += 1; tot += gap
                    if abs(ro - rc) < abs(ro - rl): wins += gap
        # unique fragments
        def cov(pa, pb):
            u = [(x, y) for x, y in zip(*pa) if y >= 0.05 and at(pb[0], pb[1], x) < 0.01]
            if not u: return None
            w = np.array([y for _, y in u])
            sup = np.array([np.mean([at(s[0], s[1], x) >= 0.01 for s in v['obs']]) for x, _ in u])
            return float((w * sup).sum() / w.sum())
        a, b = cov(pc, pl), cov(pl, pc)
        if a is not None and b is not None: dfs.append(a - b)
    return dict(RAT=(wins / tot) if tot > 0 else None, NDIAG=nd, DF=float(np.mean(dfs)) if dfs else None)


MOL = {m: prep(m) for m in MS if m in D}
print('molecules with FIO3 data', len(MOL), '| with >= 1 block of >= 2 energies',
      sum(1 for m in MOL if any(sum(1 for g in MOL[m][0] if g[:2] == b) >= 2 for b in {g[:2] for g in MOL[m][0]})))


# ---------------------------------------------------------------- feasibility: truth vs same-formula wrong (top 4)
def boot_lb(x):
    x = np.asarray(x, float); b = x[RNG.integers(0, len(x), (4000, len(x)))].mean(1)
    return np.percentile(b, 2.5), np.percentile(b, 97.5)


PAIRS = []
for m in MOL:
    k2s, k2f, *_ = ctx(m); cands = [k for k in D[m]['cands'] if k in k2s]; tr = INFO[m]['truth']
    T = [k for k in cands if k in tr]
    if not T: continue
    t = T[0]
    for w in cands:
        if w in tr or k2f.get(w) != k2f.get(t): continue
        PAIRS.append((m, t, w))
print(f'\nfeasibility pairs (truth vs same-formula wrong, top 4): {len(PAIRS)} from {len({p[0] for p in PAIRS})} molecules')
es_truth = [cand_scores(m, t)['ES'] for m, t in {(p[0], p[1]) for p in PAIRS} if cand_scores(m, t)['ES'] is not None]
lo, hi = boot_lb(es_truth) if es_truth else (np.nan, np.nan)
print(f'ES(truth): n {len(es_truth)} mean {np.mean(es_truth) if es_truth else np.nan:+.4f} 95% CI [{lo:+.4f}, {hi:+.4f}] '
      f'share > 0 {np.mean(np.array(es_truth) > 0) if es_truth else np.nan:.3f}')
G1 = bool(es_truth) and np.mean(es_truth) > 0 and lo > 0


def acc(name, f, subset='all', cond=None):
    r = []
    for m, t, w in PAIRS:
        if not SUB[subset](INFO[m]): continue
        if cond is not None and not cond(m, t, w): continue
        v = f(m, t, w)
        if v is None or abs(v) < 1e-12: continue
        r.append(v > 0)
    return (np.mean(r) if r else np.nan), len(r)


def dS(key):
    def f(m, t, w):
        a, b = cand_scores(m, t)[key], cand_scores(m, w)[key]
        return None if a is None or b is None else a - b
    return f


def fRAT(m, t, w):
    p = pair_scores(m, t, w)
    return None if p['RAT'] is None or p['NDIAG'] < 1 else p['RAT'] - 0.5


def fDF(m, t, w):
    return pair_scores(m, t, w)['DF']


match_wrong = lambda m, t, w: (dS('MATCH')(m, t, w) or 0) < 0
SC = {'MATCH': dS('MATCH'), 'ES': dS('ES'), 'TRJ': dS('TRJ'), 'RAT': fRAT, 'DF': fDF}
GATE = {}
print('\npairwise accuracy (truth beats same-formula wrong), n in brackets')
print('score   ' + ' '.join(f'{s:>18s}' for s in ('all', 'clean', 'fiora-unseen', 'tims', 'scaf-disjoint', 'MATCH-wrong')))
for name, f in SC.items():
    cells = [acc(name, f, s) for s in ('all', 'clean', 'fiora-unseen', 'tims', 'scaf-disjoint')] + [acc(name, f, 'all', match_wrong)]
    print(f'{name:7s} ' + ' '.join(f'{a:8.3f} ({n:4d})    ' for a, n in cells))
    GATE[name] = cells[0][0] >= 0.55 and cells[1][0] > 0.50
GATES = {'XCE': G1 and GATE['ES'], 'XRAT': GATE['RAT'], 'XFRAG': GATE['DF']}
print('\nGATES (frozen):', {k: 'PASS' if v else 'REJECT' for k, v in GATES.items()}, '| G1 energy sensitivity', 'PASS' if G1 else 'FAIL')


# ---------------------------------------------------------------- rules
def neural_ok(m, c, l):
    k2s, k2f, neu, _ = ctx(m); sc, sl = k2s[c], k2s[l]
    return sum(1 for d in neu.values() if fin(d.get(sc)) and fin(d.get(sl)) and d[sc] > d[sl]) >= 3


def pool_pairs(base):
    B = BASES[base]; out = []
    for m in MS:
        o = B[m]
        if m not in MOL or len(o) < 2 or o[0] != O[m][0] or X3[m][0] != FK[m][0]: continue
        k2s, k2f, *_ = ctx(m); l = o[0]
        for r in (2, 3):
            if r > len(o): break
            c = o[r - 1]
            if c == l or k2f.get(c) != k2f.get(l): continue
            a, b = cand_scores(m, c), cand_scores(m, l); p = pair_scores(m, c, l)
            out.append(dict(m=m, r=r, c=c, l=l, dES=None if a['ES'] is None or b['ES'] is None else a['ES'] - b['ES'],
                            dM=None if a['MATCH'] is None or b['MATCH'] is None else a['MATCH'] - b['MATCH'],
                            RAT=p['RAT'], ND=p['NDIAG'], dDF=p['DF'], nok=neural_ok(m, c, l)))
    return out


def run(base, name, ok, strength, pp):
    B = BASES[base]; best = {}
    for e in pp:
        if not e['nok'] or not ok(e): continue
        s = strength(e)
        if e['m'] not in best or s > best[e['m']][0]: best[e['m']] = (s, e)
    el = sorted(best.values(), key=lambda x: (-x[0], x[1]['m']))[:20]
    Dd = {}
    for s, e in el:
        o = B[e['m']]; tr = INFO[e['m']]['truth']
        Dd[e['m']] = rr(swap(o, o.index(e['c'])), tr) - rr(o, tr)
    print(f'\n{base} + {name}: eligible {len(best)}, swaps {len(Dd)}')
    res = {}
    for s, flt in SUB.items():
        ms = [m for m in MS if flt(INFO[m])]; z = [Dd[m] for m in ms if m in Dd]
        d = np.array([Dd.get(m, 0.0) for m in ms]); lo, hi = boot_lb(d)
        res[s] = (sum(x > 1e-12 for x in z), sum(x < -1e-12 for x in z), lo)
        print(f'  {s:13s} n {len(ms):3d} swaps {len(z):2d} up {res[s][0]:2d} down {res[s][1]:2d} neutral {sum(abs(x) <= 1e-12 for x in z):2d} '
              f'dMRR {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]')
    return res


for base in BASES:
    pp = pool_pairs(base)
    q = lambda k: np.percentile([abs(e[k]) for e in pp if e[k] is not None], 80) if any(e[k] is not None for e in pp) else np.inf
    tES, tDF = q('dES'), q('dDF')
    print(f'\n================ base {base}: pool pairs {len(pp)} in {len({e["m"] for e in pp})} lists; tES {tES:.4f} tDF {tDF:.4f}')
    RULES = {'XCE-A (PRIMARY)': ('XCE', lambda e: e['dES'] is not None and e['dES'] > tES, lambda e: e['dES']),
             'XRAT-A (PRIMARY)': ('XRAT', lambda e: e['RAT'] is not None and e['ND'] >= 3 and e['RAT'] >= 0.75, lambda e: e['RAT']),
             'XFRAG-A (PRIMARY)': ('XFRAG', lambda e: e['dDF'] is not None and e['dDF'] > tDF, lambda e: e['dDF']),
             'XCOMB (secondary)': (None, lambda e: (e['dM'] or 0) > 0 and sum([(e['dES'] or 0) > 0, (e['RAT'] or 0) > 0.5 and e['ND'] >= 3,
                                                                                   (e['dDF'] or 0) > 0]) >= 2, lambda e: e['dM'])}
    for name, (arch, ok, st) in RULES.items():
        res = run(base, name, ok, st, pp)
        if arch:
            bar = (all(res[s][0] > res[s][1] for s in ('fiora-unseen', 'clean', 'conf')) and res['scaf-disjoint'][0] >= res['scaf-disjoint'][1]
                   and res['all'][2] > 0)
            print(f'   gate {"PASS" if GATES[arch] else "REJECT"} | acceptance bar {"PASS" if bar else "FAIL"} -> '
                  f'{"PASS" if GATES[arch] and bar else "REJECT"}')
