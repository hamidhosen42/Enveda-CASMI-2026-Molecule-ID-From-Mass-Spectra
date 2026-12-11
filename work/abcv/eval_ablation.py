"""Scorer ablation on the 516 leak-free molecules (ABCV2 GPU cache): per-scorer top-1 / MRR on the FPNet top-25 lists, per-scorer
rank-1 isomer discrimination, and what each scorer does on N3's fixable-but-missed lists and on its fires.
usage: .venv/bin/python work/abcv/eval_ablation.py <abcv2_scores.json>"""
import json, math, os, sys
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SC = json.load(open(sys.argv[1]))['scores']; NM = ('v10', 'v9', 'cp', 'v11'); LAM = (0.48, 0.22, 0.16, 0.14)
ns = {'__name__': 'c2_test'}; exec(compile(open('work/xc/cell40_XCT1.py').read(), 'cell', 'exec'), ns); formula, key = ns['_c2_chem'](); zf = ns['_c2_z']
mids = [m for m in SC if all(SC[m].get(n) for n in NM)]
kof = {m: dict(zip(SC[m]['smiles'], SC[m]['keys'])) for m in mids}; T = {m: SC[m]['truth'] for m in mids}
L = {m: SC[m]['smiles'][:25] for m in mids}
def rr_of(order, m): return next((1.0 / (i + 1) for i, s in enumerate(order) if kof[m][s] == T[m]), 0.0)
print('== single-scorer reranking of the full top-25 list (MRR / top1), and of the same-formula isomer set only')
for n in NM + ('fused',):
    mrr, top1, iso_ok, iso_n = [], [], 0, 0
    for m in mids:
        l = L[m]
        if n == 'fused':
            Z = [zf(l, SC[m][k]) for k in NM]; sc = {s: sum(w * (z[s] if math.isfinite(z[s]) else -9) for w, z in zip(LAM, Z)) for s in l}
        else:
            sc = {s: (SC[m][n].get(s) if SC[m][n].get(s) is not None else -1e9) for s in l}
        o = sorted(l, key=lambda s: -sc[s]); mrr.append(rr_of(o, m)); top1.append(kof[m][o[0]] == T[m])
        tr = [s for s in l if kof[m][s] == T[m]]
        if tr:
            ft = formula(tr[0]); iso = [s for s in l if formula(s) == ft and kof[m][s] != T[m]]
            if iso:
                iso_n += 1; iso_ok += sc[tr[0]] > max(sc[s] for s in iso)
    print(f'  {n:6s} MRR {np.mean(mrr):.4f} top1 {np.mean(top1):.3f} | truth beats all its same-formula isomers in the list: {iso_ok}/{iso_n} = {iso_ok / max(1, iso_n):.3f}')
print('  FPNet  MRR %.4f top1 %.3f' % (np.mean([rr_of(L[m], m) for m in mids]), np.mean([kof[m][L[m][0]] == T[m] for m in mids])))
# N3 diagnostics
ev, _ = ns['_c2_nrule']('n3', 'all', None, L, {'_%s_out' % n: {m: SC[m][n] for m in mids} for n in NM}, {}, None, formula, key, float('inf'), set())
E = {e['mid']: e for e in ev}
fixable = [m for m in mids if kof[m][L[m][0]] != T[m] and any(kof[m][s] == T[m] for s in L[m][1:]) and formula(next(s for s in L[m] if kof[m][s] == T[m])) == formula(L[m][0])]
print(f'\n== N3 on all {len(mids)}: fired {len(E)}; lists whose truth is a same-formula isomer of a wrong leader (fixable by a swap): {len(fixable)}; N3 fixed {sum(m in E and kof[m][E[m]["chal"]] == T[m] for m in fixable)}')
miss = [m for m in fixable if not (m in E and kof[m][E[m]['chal']] == T[m])]
cnt_neg = {n: 0 for n in NM}; wm = []
for m in miss:
    l = L[m]; lead = l[0]; tr = next(s for s in l if kof[m][s] == T[m]); Z = [zf(l, SC[m][n]) for n in NM]
    dz = [z[tr] - z[lead] for z in Z]
    if not all(math.isfinite(x) for x in dz): continue
    wm.append(float(np.dot(LAM, dz)))
    for n, x in zip(NM, dz): cnt_neg[n] += x <= 0
print(f'  missed fixable lists: {len(miss)} | scorer rates the leader >= the truth (per scorer):', {n: f'{c}/{len(wm)}' for n, c in cnt_neg.items()})
print('  weighted mean dz(truth - leader) on missed lists: quantiles 10/25/50/75/90 =', np.round(np.percentile(wm, [10, 25, 50, 75, 90]), 2).tolist())
print('  missed lists with weighted mean dz >= 1.5 (lost only to the 3-of-4 condition or to a better-scoring wrong challenger):', sum(x >= 1.5 for x in wm))
# what kills the fires that were wrong (neither fix nor break)
wrong = [m for m in E if kof[m][E[m]['chal']] != T[m]]
print(f'\n== N3 fires that promote a wrong candidate: {len(wrong)} (leader correct in {sum(kof[m][L[m][0]] == T[m] for m in wrong)}) | truth in list for {sum(any(kof[m][s] == T[m] for s in L[m]) for m in wrong)}')
agree_wrong = {n: 0 for n in NM}
for m in wrong:
    l = L[m]; c = E[m]['chal']; Z = [zf(l, SC[m][n]) for n in NM]
    for n, z in zip(NM, Z): agree_wrong[n] += (z[c] - z[l[0]]) > 0
print('  scorers that voted for the wrong challenger:', agree_wrong)
