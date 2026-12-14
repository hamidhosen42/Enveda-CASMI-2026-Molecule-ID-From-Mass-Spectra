"""Audit of the XFRAG (DF) numbers in analyze_xce.txt (12-14, user's 10-point audit). Read-only re-use of analyze_xce.py: same pairs,
same scores, same frozen rules and thresholds; nothing is tuned, XRATIO is not inverted.
usage: .venv/bin/python -I work/xce/audit_xfrag.py experiment/runs/FIO3/fio3_raw.json > experiment/runs/XCE/audit_xfrag.txt
"""
import contextlib, io, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ns = {'__file__': os.path.join(HERE, 'analyze_xce.py'), '__name__': 'axce'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open(os.path.join(HERE, 'analyze_xce.py')).read(), 'analyze_xce', 'exec'), ns)
PAIRS, SC, SUB, INFO, BASES, O, X3, FK, MS, ctx = (ns[k] for k in ('PAIRS', 'SC', 'SUB', 'INFO', 'BASES', 'O', 'X3', 'FK', 'MS', 'ctx'))
cand_scores, pair_scores, neural_ok, pool_pairs, rr, swap = (ns[k] for k in ('cand_scores', 'pair_scores', 'neural_ok', 'pool_pairs', 'rr', 'swap'))
EPS = 1e-12


def state(v):
    if v is None: return 'missing'
    if abs(v) < EPS: return 'tie'
    return 'correct' if v > 0 else 'wrong'


V = {name: [f(m, t, w) for m, t, w in PAIRS] for name, f in SC.items()}
ST = {name: [state(v) for v in vals] for name, vals in V.items()}
print(f'pairs (truth vs same-formula wrong, top 4): {len(PAIRS)} from {len({p[0] for p in PAIRS})} molecules\n')

# 1 + 2 + 4: exact numerators / denominators, ties and abstentions per metric
print('1/2/4. per metric over all 1,007 pairs: accuracy = correct / (correct + wrong); ties and missing are dropped')
print(f'{"score":6s} {"correct":>8s} {"wrong":>6s} {"tie":>5s} {"missing":>8s}   accuracy')
for name in SC:
    c = {k: ST[name].count(k) for k in ('correct', 'wrong', 'tie', 'missing')}
    print(f'{name:6s} {c["correct"]:8d} {c["wrong"]:6d} {c["tie"]:5d} {c["missing"]:8d}   {c["correct"]}/{c["correct"] + c["wrong"]} = '
          f'{c["correct"] / max(1, c["correct"] + c["wrong"]):.3f}')
print('''   missing: MATCH / ES / TRJ = None when the candidate has no prediction for any usable group (molecules whose spectra all lack a
   usable energy are skipped by FIO3), ES needs a block with >= 2 energies, TRJ a block with >= 3; RAT = None when no diagnostic
   shared-fragment pair is observed (NDIAG = 0); DF = None when no group has non-empty unique-fragment sets for BOTH candidates.
   The "MATCH wrong" column of analyze_xce.txt conditions on dMATCH < 0 (MATCH missing or tied -> excluded), then drops the
   metric's own ties and missing values. So the three DF numbers have three different denominators: 0.820 = DF over 401 pairs,
   0.744 = MATCH over 714 pairs, 0.088 = DF over the 57 pairs where MATCH is wrong AND DF is scored.''')


# 3 + 5: contingency on identical paired observations
def cont(a, b, idx):
    keys = ('correct', 'wrong', 'tie', 'missing'); T = {(x, y): 0 for x in keys for y in keys}
    for i in idx: T[(ST[a][i], ST[b][i])] += 1
    print(f'   rows {a}, columns {b}')
    print('   ' + ' ' * 9 + ''.join(f'{k:>9s}' for k in keys) + '      sum')
    for x in keys:
        print(f'   {x:9s}' + ''.join(f'{T[(x, y)]:9d}' for y in keys) + f'{sum(T[(x, y)] for y in keys):9d}')
    return T


print('\n3/5. full 4x4 table MATCH x DF over all 1,007 pairs')
T = cont('MATCH', 'DF', range(len(PAIRS)))
cc, cw, wc, ww = T[('correct', 'correct')], T[('correct', 'wrong')], T[('wrong', 'correct')], T[('wrong', 'wrong')]
n = cc + cw + wc + ww
print(f'\n   identical paired set (both scored, neither tied): n = {n}')
print(f'     MATCH correct / DF correct {cc}\n     MATCH correct / DF wrong   {cw}\n     MATCH wrong   / DF correct {wc}\n     MATCH wrong   / DF wrong   {ww}')
print(f'   on this identical set: MATCH {cc + cw}/{n} = {(cc + cw) / n:.3f}, DF {cc + wc}/{n} = {(cc + wc) / n:.3f}, agreement {(cc + ww) / n:.3f}')
print(f'   DF | MATCH correct = {cc}/{cc + cw} = {cc / max(1, cc + cw):.3f}; DF | MATCH wrong = {wc}/{wc + ww} = {wc / max(1, wc + ww):.3f}')
print(f'   discordant pairs: MATCH-only right {cw}, DF-only right {wc}  (McNemar: DF better than MATCH would need DF-only > MATCH-only)')
print(f'   user bound check on this set: MATCH acc + (1 - MATCH acc) * DF|MATCH wrong = {(cc + cw) / n + (1 - (cc + cw) / n) * wc / max(1, wc + ww):.3f}'
      f' >= DF acc {(cc + wc) / n:.3f} -> consistent')
dfonly = [i for i in range(len(PAIRS)) if ST['DF'][i] in ('correct', 'wrong') and ST['MATCH'][i] in ('tie', 'missing')]
print(f'   DF scored but MATCH missing/tied: {len(dfonly)} pairs, DF correct {sum(ST["DF"][i] == "correct" for i in dfonly)}')
idx_both = [i for i in range(len(PAIRS)) if ST['MATCH'][i] in ('correct', 'wrong')]
print(f'   MATCH accuracy on the 401 DF-scored pairs vs the rest: '
      f'{sum(ST["MATCH"][i] == "correct" for i in range(len(PAIRS)) if ST["DF"][i] in ("correct", "wrong") and i in set(idx_both))}/'
      f'{sum(1 for i in idx_both if ST["DF"][i] in ("correct", "wrong"))} vs '
      f'{sum(ST["MATCH"][i] == "correct" for i in idx_both if ST["DF"][i] not in ("correct", "wrong"))}/'
      f'{sum(1 for i in idx_both if ST["DF"][i] not in ("correct", "wrong"))}  (selection: DF is scored on easier pairs)')

# 6: subsets on the identical paired set
print('\n6. identical paired set by subset: n | MATCH acc | DF acc | DF given MATCH wrong | discordant MATCH-only / DF-only')
for s in ('all', 'clean', 'fiora-unseen', 'scaf-disjoint', 'np', 'tims'):
    ii = [i for i in range(len(PAIRS)) if SUB[s](INFO[PAIRS[i][0]]) and ST['MATCH'][i] in ('correct', 'wrong') and ST['DF'][i] in ('correct', 'wrong')]
    a = lambda x, y: sum(ST['MATCH'][i] == x and ST['DF'][i] == y for i in ii)
    k = len(ii)
    if not k: print(f'   {s:13s} n 0'); continue
    print(f'   {s:13s} n {k:3d} | MATCH {(a("correct", "correct") + a("correct", "wrong")) / k:.3f} | DF {(a("correct", "correct") + a("wrong", "correct")) / k:.3f}'
          f' | {a("wrong", "correct")}/{a("wrong", "correct") + a("wrong", "wrong")} | {a("correct", "wrong")} / {a("wrong", "correct")}')

# 7: pairwise vs per-molecule weighting
print('\n7. pairwise vs per-molecule weighting (each molecule weight 1, split over its pairs)')
for name in ('MATCH', 'DF'):
    w = {}
    for i, (m, t, x) in enumerate(PAIRS):
        if ST[name][i] in ('correct', 'wrong'): w.setdefault(m, []).append(ST[name][i] == 'correct')
    pm = np.mean([np.mean(v) for v in w.values()])
    pw = np.mean([x for v in w.values() for x in v])
    print(f'   {name:6s} pairwise {pw:.3f} over {sum(map(len, w.values()))} pairs | per-molecule {pm:.3f} over {len(w)} molecules')
ii = [i for i in range(len(PAIRS)) if ST['MATCH'][i] in ('correct', 'wrong') and ST['DF'][i] in ('correct', 'wrong')]
w = {}
for i in ii: w.setdefault(PAIRS[i][0], []).append((ST['MATCH'][i] == 'correct', ST['DF'][i] == 'correct'))
print(f'   identical set per-molecule: MATCH {np.mean([np.mean([a for a, b in v]) for v in w.values()]):.3f}, '
      f'DF {np.mean([np.mean([b for a, b in v]) for v in w.values()]):.3f} over {len(w)} molecules')


# 8: incremental discrimination beyond MATCH (grouped 5-fold, symmetric no-intercept logistic, identical pair set)
def fit(X, y, iters=50, lam=1e-3):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ b)); g = X.T @ (p - y) + lam * b
        H = X.T @ (X * (p * (1 - p))[:, None]) + lam * np.eye(X.shape[1]); b -= np.linalg.solve(H, g)
    return b


ii = [i for i in range(len(PAIRS)) if V['MATCH'][i] is not None and V['DF'][i] is not None]
mols = sorted({PAIRS[i][0] for i in ii}); fold = {m: k % 5 for k, m in enumerate(np.random.default_rng(0).permutation(mols))}
Xa = np.array([[V['MATCH'][i], V['DF'][i]] for i in ii]); sd = Xa.std(0); sd[sd == 0] = 1
print(f'\n8. incremental test on {len(ii)} pairs with MATCH and DF both present ({len(mols)} molecules), grouped 5-fold by molecule,')
print('   symmetric logistic without intercept (each pair in both orientations), features standardised on the training folds only')
for name, cols in (('MATCH only', [0]), ('DF only', [1]), ('MATCH + DF', [0, 1])):
    acc, ll, nn = 0, 0.0, 0
    for f in range(5):
        tr = [j for j, i in enumerate(ii) if fold[PAIRS[i][0]] != f]; te = [j for j, i in enumerate(ii) if fold[PAIRS[i][0]] == f]
        s = Xa[tr][:, cols].std(0); s[s == 0] = 1
        Xt = Xa[tr][:, cols] / s; X = np.vstack([Xt, -Xt]); y = np.r_[np.ones(len(tr)), np.zeros(len(tr))]
        b = fit(X, y); z = (Xa[te][:, cols] / s) @ b
        acc += int((z > 0).sum()); nn += len(te); ll += float(np.log1p(np.exp(-z)).sum())
    print(f'   {name:11s} out-of-fold pair accuracy {acc}/{nn} = {acc / nn:.3f}, log-loss {ll / nn:.4f}')
print('   (exact ties z = 0 count as wrong)')

# 9 + 10: XFRAG-A eligibility funnel, both bases, frozen threshold
print('\n9/10. XFRAG-A eligibility funnel (frozen: rank 2-3 same formula, pool = rank 1 unchanged by rule i and base, dDF > tDF = 80th pct |dDF|, >= 3/4 neural)')
for base in ('XF3', 'XFU'):
    B = BASES[base]
    in_pool = [m for m in MS if m in ns['MOL'] and len(B[m]) >= 2 and B[m][0] == O[m][0] and X3[m][0] == FK[m][0]]
    pp = pool_pairs(base)
    dfv = [e for e in pp if e['dDF'] is not None]
    tDF = np.percentile([abs(e['dDF']) for e in dfv], 80)
    pos = [e for e in dfv if e['dDF'] > 0]; big = [e for e in dfv if e['dDF'] > tDF]; fin_ = [e for e in big if e['nok']]
    roles = lambda E: (sum(e['l'] in INFO[e['m']]['truth'] for e in E), sum(e['c'] in INFO[e['m']]['truth'] for e in E),
                       sum(e['l'] not in INFO[e['m']]['truth'] and e['c'] not in INFO[e['m']]['truth'] for e in E))
    print(f'\n   base {base}: cohort lists 516 -> pool lists {len(in_pool)} -> lists with a rank 2-3 same-formula challenger '
          f'{len({e["m"] for e in pp})} ({len(pp)} pairs)')
    for lab, E in (('pool pairs', pp), ('DF present', dfv), ('dDF > 0', pos), (f'dDF > tDF ({tDF:.3f})', big), ('+ >= 3/4 neural', fin_)):
        a, b, c = roles(E)
        print(f'     {lab:22s} {len(E):4d} pairs in {len({e["m"] for e in E}):3d} lists | leader correct {a:3d}, challenger correct {b:3d}, neither {c:3d}')
    vals = np.array([e['dDF'] for e in dfv])
    print(f'     dDF distribution: share |dDF| = 1 {np.mean(np.isclose(np.abs(vals), 1)):.3f}, share 0 {np.mean(np.isclose(vals, 0)):.3f}, '
          f'quantiles of |dDF| 50/80/90 {np.percentile(np.abs(vals), 50):.3f}/{np.percentile(np.abs(vals), 80):.3f}/{np.percentile(np.abs(vals), 90):.3f}')
    a, b, c = roles(pos)
    print(f'     among dDF > 0 (DF prefers the challenger): challenger correct {b}, leader correct {a}, neither {c} '
          f'-> a swap on these would be {b} up / {a} down / {c} neutral before the threshold and neural filter')
    ok_neu = [e for e in pos if e['nok']]; a, b, c = roles(ok_neu)
    print(f'     dDF > 0 and >= 3/4 neural (no threshold, for information only, NOT a new rule): {len(ok_neu)} pairs, challenger correct {b}, leader correct {a}, neither {c}')
