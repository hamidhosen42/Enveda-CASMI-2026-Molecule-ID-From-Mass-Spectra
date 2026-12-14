"""XFP: precursor-removed FIORA similarity inside the XF3 / XFU rules (12-14 ~17:20 local). Rules, variants and bar FROZEN here
before the first run.

Mechanism. The shipped scorer (ahmedberatozer fiora_score.score_candidates) cleans the query spectrum with mz <= precursor + 1 and
compares it with the RAW FIORA prediction (precursor peak included, no floor). The FIORA paper (Nat Commun 2025, PMC11889238) says the
non-precursor similarity separates correct from false candidates better. Here the only change is: drop every peak with
mz >= precursor - 1.5 from both the query and the prediction (then the query floor 1 % / top 150 as before).
Emulation of the inference on cohort C with the FIO3 raw predictions (experiment/runs/FIO3/fio3_raw.json): per molecule the adduct
with more spectra ([M+H]+ on ties; timsTOF rows first), its first 8 rows with a usable energy, score = mean over those spectra of the
weighted entropy similarity (tol 0.01) to the candidate's prediction at that spectrum's energy.
  S_ref = shipped cleaning on FIO3 data (sanity: should track FIO1, which drives the submitted XF3 / XFU)
  S_np  = precursor removed
Rules (as shipped): XF3 = challenger rank <= 3 of the XIW3 list, same formula, 4/4 neural prefer it, S(c) >= S(lead) + 0.10, best S wins,
cap 30 by margin. XFU = XF3 + on the remaining lists the XF2W rule: rank-2 challenger, same formula, 4/4 neural, S(c) - S(lead) >= 0,
cap 40 by margin. (Offline, no library guard, as in all earlier cohort runs.)
Candidates: XFUP = XFU rules on S_np; XF3P = XF3 rule on S_np. Reference: the real XFU / XF3 cell fires (FIO1 scores).
Bar (frozen): vs the real XFU (for XFUP) / XF3 (for XF3P), the lists whose final rank 1 differs must give up > down on fiora-unseen,
clean and conf, up >= down on scaf-disjoint, and bootstrap 95 % lower bound of the incremental dMRR over all 516 > 0; and on identical
truth-vs-same-formula-wrong pairs S_np must be at least as accurate as S_ref overall and on fiora-unseen. Otherwise REJECT.
usage: .venv/bin/python -I work/xfp/analyze_xfp.py > experiment/runs/XFP/analyze_xfp.txt
"""
import contextlib, io, json, os
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ns = {'__file__': os.path.abspath('work/xgold/analyze_xgold.py')}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open('work/xgold/analyze_xgold.py').read().split("def evidence(")[0], 'x', 'exec'), ns)
O, INFO, ctx, rr, swap, SUB, MS, cell_lists, F1 = (ns[k] for k in ('O', 'INFO', 'ctx', 'rr', 'swap', 'SUB', 'MS', 'cell_lists', 'F'))
REAL = {'XF3': ns['BASES']['XF3'], 'XFU': cell_lists('XTUS', ['fio'])}
RNG = np.random.default_rng(0)
D = json.load(open('experiment/runs/FIO3/fio3_raw.json'))
TOL = 0.01


def _w(p):
    p = p / p.sum(); s = -np.sum(p * np.log(p))
    if s < 3.0:
        p = p ** (0.25 + 0.25 * s); p = p / p.sum()
    return p


def esim(m1, i1, m2, i2):
    """weighted entropy similarity, greedy one-to-one matching (same algorithm as fiora_score.entropy_sim)"""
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


def qclean(mz, it, prec, nop):
    mz = np.asarray(mz, float); it = np.asarray(it, float)
    hi = prec - 1.5 if nop else prec + 1.0
    k = np.isfinite(mz) & (mz > 0) & ((mz < hi) if nop else (mz <= hi)) & np.isfinite(it) & (it > 0)
    mz, it = mz[k], it[k]
    if not len(it): return mz, it
    k = it >= 0.01 * it.max(); mz, it = mz[k], it[k]
    if len(it) > 150:
        o = np.argsort(-it)[:150]; mz, it = mz[o], it[o]
    o = np.argsort(mz)
    return mz[o], it[o]


def pclean(v, prec, nop):
    mz = np.asarray(v['mz'], float); it = np.asarray(v['it'], float)
    if nop:
        k = mz < prec - 1.5; mz, it = mz[k], it[k]
    o = np.argsort(mz)
    return mz[o], it[o]


def scores(nop):
    out = {}
    for m in MS:
        r = D.get(m)
        if not r: continue
        best = None
        for a in ('[M+H]+', '[M-H]-'):
            rows = [o for o in r['obs'] if o['adduct'] == a]
            if not rows: continue
            tims = [o for o in rows if o['inst'] == 'timsTOF']; use = tims if tims else rows
            k = (int(len(tims) > 0), min(len(use), 8))
            if best is None or k > best[0]: best = (k, a, use[:8])
        if best is None: continue
        a, rows = best[1], best[2]
        k2s = ctx(m)[0]; res = {}
        for k in r['cands']:
            if k not in k2s: continue
            sims = []
            for o in rows:
                v = r['pred'].get(f"{k}|{a}|{o['ev']}")
                if v is None: sims = None; break
                q = qclean(o['mz'], o['it'], o['prec'], nop); p = pclean(v, o['prec'], nop)
                if not len(q[0]) or not len(p[0]): continue
                sims.append(esim(*q, *p))
            if sims: res[k2s[k]] = float(np.mean(sims))
        out[m] = res
    return out


S = {'FIO1': F1, 'S_ref': scores(False), 'S_np': scores(True)}
x = [(S['FIO1'][m][s], S['S_ref'][m][s]) for m in S['S_ref'] for s in S['S_ref'][m] if (S['FIO1'].get(m) or {}).get(s) is not None]
print(f'sanity: corr(FIO1, S_ref) over {len(x)} shared candidate scores r = {np.corrcoef(np.array(x).T)[0, 1]:.3f}')
x = [(S['S_ref'][m][s], S['S_np'][m][s]) for m in S['S_ref'] for s in S['S_ref'][m] if s in S['S_np'].get(m, {})]
print(f'corr(S_ref, S_np) over {len(x)} = {np.corrcoef(np.array(x).T)[0, 1]:.3f}')


def votes(m, c, l):
    k2s, k2f, neu, _ = ctx(m)
    return sum(1 for d in neu.values() if d.get(k2s[c]) is not None and d.get(k2s[l]) is not None and d[k2s[c]] > d[k2s[l]])


def rule_lists(F, union):
    out = {m: list(o) for m, o in O.items()}; e3, e2 = [], []
    for m, o in O.items():
        f = F.get(m) or {}
        if len(o) < 2: continue
        k2s, k2f, *_ = ctx(m); g = lambda k: f.get(k2s.get(k)); l = o[0]; f0 = g(l)
        if f0 is None: continue
        best = None
        for j in range(1, min(3, len(o))):
            c = o[j]; fc = g(c)
            if fc is None or k2f.get(c) != k2f.get(l) or votes(m, c, l) < 4: continue
            if fc - f0 >= 0.10 and (best is None or fc > best[1]): best = (j, fc)
        if best: e3.append((best[1] - f0, m, best[0]))
        c = o[1]; fc = g(c)
        if fc is not None and k2f.get(c) == k2f.get(l) and votes(m, c, l) >= 4 and fc - f0 >= 0: e2.append((fc - f0, m, 1))
    e3 = sorted(e3, key=lambda t: (-t[0], t[1]))[:30]; taken = {t[1] for t in e3}
    for _, m, j in e3: out[m] = swap(O[m], j)
    if union:
        e2 = sorted([t for t in e2 if t[1] not in taken], key=lambda t: (-t[0], t[1]))[:40]
        for _, m, j in e2: out[m] = swap(O[m], j)
    return out


def boot(d):
    b = d[RNG.integers(0, len(d), (4000, len(d)))].mean(1); return np.percentile(b, 2.5), np.percentile(b, 97.5)


def compare(name, new, ref):
    Dd = {m: rr(new[m], INFO[m]['truth']) - rr(ref[m], INFO[m]['truth']) for m in MS if new[m][0] != ref[m][0]}
    print(f'\n{name}: lists whose rank 1 differs {len(Dd)}')
    res = {}
    for s, flt in SUB.items():
        ms = [m for m in MS if flt(INFO[m])]; z = [Dd[m] for m in ms if m in Dd]
        d = np.array([Dd.get(m, 0.0) for m in ms]); lo, hi = boot(d)
        res[s] = (sum(v > 1e-12 for v in z), sum(v < -1e-12 for v in z), lo)
        print(f'  {s:13s} n {len(ms):3d} changed {len(z):2d} up {res[s][0]:2d} down {res[s][1]:2d} neutral {sum(abs(v) <= 1e-12 for v in z):2d} '
              f'dMRR {d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]')
    return res


def mrr(L):
    return np.mean([rr(L[m], INFO[m]['truth']) for m in MS])


print(f'\nMRR cohort: XIW3 {mrr(O):.4f} | real XF3 {mrr(REAL["XF3"]):.4f} | real XFU {mrr(REAL["XFU"]):.4f}')
L = {}
for nm, F in S.items():
    L[nm + ' XF3'] = rule_lists(F, False); L[nm + ' XFU'] = rule_lists(F, True)
    print(f'  rules on {nm:5s}: XF3 {mrr(L[nm + " XF3"]):.4f} (rank-1 differs from real XF3 on {sum(L[nm + " XF3"][m][0] != REAL["XF3"][m][0] for m in MS)}) | '
          f'XFU {mrr(L[nm + " XFU"]):.4f} (differs from real XFU on {sum(L[nm + " XFU"][m][0] != REAL["XFU"][m][0] for m in MS)})')

# pairwise accuracy on identical pairs
P = []
for m in MS:
    r = D.get(m)
    if not r: continue
    k2s, k2f, *_ = ctx(m); ks = [k for k in r['cands'] if k in k2s]; T = [k for k in ks if k in INFO[m]['truth']]
    if not T: continue
    for w in ks:
        if w not in INFO[m]['truth'] and k2f.get(w) == k2f.get(T[0]): P.append((m, k2s[T[0]], k2s[w]))
ok = lambda F, m, t, w: (F.get(m) or {}).get(t) is not None and (F.get(m) or {}).get(w) is not None and abs(F[m][t] - F[m][w]) > 1e-12
idn = [p for p in P if all(ok(S[k], *p) for k in S)]
print(f'\npairwise accuracy, truth vs same-formula wrong (top 4), identical pairs where FIO1, S_ref and S_np all score and none ties: n = {len(idn)}')
for s in ('all', 'fiora-unseen', 'clean', 'scaf-disjoint', 'np', 'tims'):
    pp = [p for p in idn if SUB[s](INFO[p[0]])]
    if not pp: continue
    acc = {k: sum(S[k][m][t] > S[k][m][w] for m, t, w in pp) for k in S}
    print(f'  {s:13s} n {len(pp):3d} | ' + ' | '.join(f'{k} {acc[k]}/{len(pp)} = {acc[k] / len(pp):.3f}' for k in S))
pp = idn
c = lambda a, b: sum((S['S_ref'][m][t] > S['S_ref'][m][w]) == a and (S['S_np'][m][t] > S['S_np'][m][w]) == b for m, t, w in pp)
print(f'  contingency S_ref x S_np (all): ref right & np right {c(True, True)}, ref right & np wrong {c(True, False)}, '
      f'ref wrong & np right {c(False, True)}, ref wrong & np wrong {c(False, False)}')

res_u = compare('XFUP (XFU rules on S_np) vs real XFU', L['S_np XFU'], REAL['XFU'])
res_3 = compare('XF3P (XF3 rule on S_np) vs real XF3', L['S_np XF3'], REAL['XF3'])
compare('control: XFU rules on S_ref vs real XFU', L['S_ref XFU'], REAL['XFU'])
compare('XFUP vs XFU rules on S_ref (same data, precursor only)', L['S_np XFU'], L['S_ref XFU'])
compare('XFUP vs XIW3', L['S_np XFU'], O)
compare('real XFU vs XIW3', REAL['XFU'], O)
for nm, res in (('XFUP', res_u), ('XF3P', res_3)):
    pa = {s: [p for p in idn if SUB[s](INFO[p[0]])] for s in ('all', 'fiora-unseen')}
    pw = all(sum(S['S_np'][m][t] > S['S_np'][m][w] for m, t, w in pa[s]) >= sum(S['S_ref'][m][t] > S['S_ref'][m][w] for m, t, w in pa[s]) for s in pa)
    bar = (all(res[s][0] > res[s][1] for s in ('fiora-unseen', 'clean', 'conf')) and res['scaf-disjoint'][0] >= res['scaf-disjoint'][1]
           and res['all'][2] > 0 and pw)
    print(f'\n{nm}: pairwise S_np >= S_ref (all, fiora-unseen): {pw} | ACCEPTANCE BAR (frozen): {"PASS" if bar else "FAIL"}')
