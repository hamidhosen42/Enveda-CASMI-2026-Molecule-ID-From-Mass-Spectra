"""ICE rule audit for the last two slots (12-14 ~11:00 local). Cohort C (516 train molecules, XIW3 order), exact reciprocal-rank outcomes.

Parts
  A  Cap-order check: re-implement the cell's _ti_select + eligibility + sort (tice_block.py lines 48-75, 171-192) on offline scores
     (FIORA: FIO1 fiora_cohort.json, ICE: TICV ice_scores.parquet mean(tims_ft3, tims_ft2), neural: ABCV2), skipping the lists that the
     cell's own FIORA audit fired, and compare with the 30 fires the Kaggle cell wrote (XT3 smoke v2, XTU smoke v1): set, order,
     challenger, margins.
  B  Swaps beyond the cap: eligible entries ranked 31+ by ICE margin (what XT3N / XTUN would add). Wins / losses / neutral / dMRR by subset.
  C  Prediction disagreement among XF3, XFU, XT3, XTU on the cohort, built from the cells' own fire lists (fio_audit / ti_audit).
  D  Selective ICE on the beyond-cap pool X, using evidence the triple rule does not use. Frozen here BEFORE any outcome of these
     conditions was computed (only the aggregate of X was known: XT3N uncapped 64 fires 25 up / 11 down):
       E_ISDB  ISDB in-silico (CFM-ID 4, LOTUS + Wikidata) cos(chal) >= 0.30 and >= cos(lead) + 0.10, lead without spectrum = 0
               (thresholds copied from rule i / rule D, not tuned here)
       E_POL   FIO2 per-polarity FIORA: every polarity that has groups with both candidates scored gives mean(chal) > mean(lead);
               at least one polarity present
       E_UNAN  each ICE checkpoint (tims_ft3, tims_ft2) prefers the challenger AND 4/4 neural prefer it
     PRIMARY  SEL1 = X and E_ISDB            (the only signal independent of FIORA / ICE / neural)
     secondary (exploratory, several looks -> treat as hypothesis only): SEL2 = X and E_UNAN, SEL3 = X and E_POL,
               SEL4 = X and at least 2 of {E_ISDB, E_POL, E_UNAN}
     A selective variant is worth a submission only if it adds wins without losses on the FIORA-unseen / no-tims / conf subsets.
Subsets: fiora-unseen (pluskal_ms2 not in the molecule's libraries), np, tims (has timsTOF train spectra -> may be in the ICE fine-tune),
no-tims, overlap (FIORA-seen or tims), clean (FIORA-unseen and no-tims), conf (confirmation half).
usage: .venv/bin/python -I work/ticv/analyze_ice_extra.py > experiment/runs/TICV/analyze_ice_extra.txt
"""
import contextlib, io, json, os
import numpy as np, pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ns = {'__file__': os.path.abspath('work/fiora/analyze_fio.py')}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open('work/fiora/analyze_fio.py').read().split("XF3 = rule_xf(")[0], 'a', 'exec'), ns)
O, INFO, ctx, rr, swap, F = ns['O'], ns['INFO'], ns['ctx'], ns['rr'], ns['swap'], ns['F']
RNG = np.random.default_rng(0)
MS = sorted(O)
S = pd.read_parquet('experiment/runs/TICV/ice_scores.parquet')
S['v'] = S[['ice_tims_ft3', 'ice_tims_ft2']].mean(axis=1)
ICE = {(m, s): (v, a, b) for m, s, v, a, b in zip(S.mol, S.smiles, S.v, S.ice_tims_ft3, S.ice_tims_ft2)}
F2 = json.load(open('experiment/runs/FIO2/fio2_cohort.json'))
POL = {}
for g, d in F2.items():
    m, rest = g.split('#', 1)
    POL.setdefault(m, []).append(('+' if rest.split('|')[0].endswith('+') else '-', d))
SUB = {'all': lambda i: True, 'fiora-unseen': lambda i: not i['seen'], 'np': lambda i: i['grp'] == 'np', 'tims': lambda i: i['tims'],
       'no-tims': lambda i: not i['tims'], 'overlap': lambda i: i['seen'] or i['tims'], 'clean': lambda i: not i['seen'] and not i['tims'],
       'conf': lambda i: i['dev'] != 1}


def fin(x):
    return x is not None and np.isfinite(x)


def ice(m, s):
    t = ICE.get((m, s))
    return t if t is not None and fin(t[0]) else None


def eligible(skip):
    """Cell logic on offline scores. Returns sorted eligible list and stats."""
    st, el = {'lists': 0, 'prefiltered': 0, 'no_agreement': 0, 'leader_unscored': 0}, []
    for m in MS:
        if m in skip: continue
        o = O[m]
        if len(o) < 2: continue
        st['lists'] += 1
        k2s, k2f, neu, k2i = ctx(m); lead = o[0]
        ch = []
        for c in o[1:3]:
            if k2f[c] != k2f[lead]: continue
            v = sum(1 for d in neu.values() if fin(d.get(k2s[c])) and fin(d.get(k2s[lead])) and d[k2s[c]] > d[k2s[lead]])
            if v >= 3: ch.append(c)
        if not ch: continue
        st['prefiltered'] += 1
        f = F.get(m) or {}; f0 = f.get(k2s[lead]); i0 = ice(m, k2s[lead])
        if f0 is None or i0 is None:
            st['leader_unscored'] += 1; continue
        best = None
        for c in ch:
            fc, ic = f.get(k2s[c]), ice(m, k2s[c])
            if fc is None or ic is None or fc <= f0 or ic[0] <= i0[0]: continue
            if best is None or ic[0] - i0[0] > best['ice_margin']:
                best = dict(mid=m, chal_key=c, chal=k2s[c], rank=o.index(c) + 1, ice_margin=ic[0] - i0[0], fiora_margin=fc - f0,
                            ft3=ic[1] > i0[1], ft2=ic[2] > i0[2],
                            n4=sum(1 for d in neu.values() if fin(d.get(k2s[c])) and fin(d.get(k2s[lead])) and d[k2s[c]] > d[k2s[lead]]) == 4)
        if best is None:
            st['no_agreement'] += 1; continue
        ic_, il_ = k2i.get(best['chal_key']), k2i.get(lead)
        best['E_ISDB'] = ic_ is not None and ic_ >= 0.30 and ic_ >= (il_ or 0.0) + 0.10
        pv = {}
        for p, d in POL.get(m, []):
            a, b = d.get(k2s[best['chal_key']]), d.get(k2s[lead])
            if fin(a) and fin(b): pv.setdefault(p, []).append(a - b)
        best['E_POL'] = bool(pv) and all(np.mean(x) > 0 for x in pv.values())
        best['E_UNAN'] = best['ft3'] and best['ft2'] and best['n4']
        best['d'] = rr(swap(o, o.index(best['chal_key'])), INFO[m]['truth']) - rr(o, INFO[m]['truth'])
        el.append(best)
    el.sort(key=lambda e: (-e['ice_margin'], e['mid']))
    return el, st


def table(name, ents, subs=SUB):
    D = {e['mid']: e['d'] for e in ents}
    print(f'\n{name}: {len(D)} swaps')
    for s, flt in subs.items():
        ms = [m for m in MS if flt(INFO[m])]
        z = [D[m] for m in ms if m in D]
        d = np.array([D.get(m, 0.0) for m in ms]); b = d[RNG.integers(0, len(d), (4000, len(d)))].mean(1)
        print(f'  {s:13s} n {len(ms):3d} swaps {len(z):2d} up {sum(x > 1e-12 for x in z):2d} down {sum(x < -1e-12 for x in z):2d} '
              f'neutral {sum(abs(x) <= 1e-12 for x in z):2d} sum dRR {sum(z):+.3f} dMRR {d.mean():+.4f} [{np.percentile(b, 2.5):+.4f}, {np.percentile(b, 97.5):+.4f}]')


CELL = {}
for v in ('XT3S', 'XTUS'):
    fa = json.load(open(f'experiment/runs/{v}/fio_audit.json')); ta = json.load(open(f'experiment/runs/{v}/ti_audit.json'))
    CELL[v] = dict(fio=fa['fired'], ti=ta['fired'], ti_stats=ta['stats'], ti_eligible=ta['eligible'])

print('A  cap-order check: offline re-implementation vs the Kaggle cell')
EL = {}
for v, name in (('XT3S', 'XT3'), ('XTUS', 'XTU')):
    skip = {e['mid'] for e in CELL[v]['fio']}
    el, st = eligible(skip); EL[name] = el
    cell = CELL[v]['ti']; off = el[:30]
    co, oo = [e['mid'] for e in cell], [e['mid'] for e in off]
    print(f'\n {name}: skipped FIORA lists {len(skip)} | cell stats {CELL[v]["ti_stats"]} eligible {CELL[v]["ti_eligible"]}')
    print(f'   offline stats {st} eligible {len(el)}')
    print(f'   top-30 set equal: {set(co) == set(oo)} | same order: {co == oo} | shared {len(set(co) & set(oo))}')
    od = {e['mid']: e for e in el}; pos = {e['mid']: i + 1 for i, e in enumerate(el)}
    diffs = []
    for i, e in enumerate(cell):
        o = od.get(e['mid'])
        if o is None:
            print(f'   cell #{i + 1} {e["mid"]} not eligible offline (cell fiora margin {e["fiora_margin"]}, ice {e["ice_margin"]})'); continue
        if o['chal'] != e['chal']: print(f'   cell #{i + 1} {e["mid"]} other challenger offline')
        diffs.append((abs(o['ice_margin'] - e['ice_margin']), abs(o['fiora_margin'] - e['fiora_margin'])))
        if pos[e['mid']] != i + 1: print(f'   cell #{i + 1} {e["mid"]} offline position {pos[e["mid"]]}')
    for e in off:
        if e['mid'] not in co: print(f'   offline #{pos[e["mid"]]} {e["mid"]} not fired by the cell (offline fiora margin {e["fiora_margin"]:.2e}, ice {e["ice_margin"]:.4f})')
    if diffs:
        print(f'   max |ICE margin diff| {max(x for x, _ in diffs):.2e} | max |FIORA margin diff| {max(y for _, y in diffs):.2e} on {len(diffs)} shared fires')

print('\nB  swaps beyond the cap (offline eligible list, ICE-margin rank 31+), i.e. what the uncapped XT3N / XTUN add')
for name in ('XT3', 'XTU'):
    table(f'{name} capped part (offline ranks 1-30)', EL[name][:30])
    table(f'{name} beyond-cap pool X (ranks 31+)', EL[name][30:])
    x = EL[name][30:]
    print('   pool X by ICE-margin band:', ' | '.join(
        f'{lo:.2f}-{hi:.2f}: {sum(1 for e in x if lo <= e["ice_margin"] < hi)} swaps up {sum(1 for e in x if lo <= e["ice_margin"] < hi and e["d"] > 1e-12)} down {sum(1 for e in x if lo <= e["ice_margin"] < hi and e["d"] < -1e-12)}'
        for lo, hi in ((0.0, 0.01), (0.01, 0.02), (0.02, 0.05), (0.05, 1.0))))

print('\nC  disagreement among XF3, XFU, XT3, XTU on the cohort (from the cells\' own fire lists)')


def apply(fires_list):
    out = {m: list(o) for m, o in O.items()}
    for fires in fires_list:
        for e in fires:
            m = e['mid']; k2s, *_ = ctx(m); s2k = {v: k for k, v in k2s.items()}
            o = out[m]; lead, chal = s2k[e['lead']], s2k[e['chal']]
            assert o[0] == lead, (m, 'lead mismatch'); out[m] = swap(o, o.index(chal))
    return out


SYS = {'XF3': apply([CELL['XT3S']['fio']]), 'XFU': apply([CELL['XTUS']['fio']]),
       'XT3': apply([CELL['XT3S']['fio'], CELL['XT3S']['ti']]), 'XTU': apply([CELL['XTUS']['fio'], CELL['XTUS']['ti']])}
base = {m: rr(O[m], INFO[m]['truth']) for m in MS}
for k, o in SYS.items():
    print(f'  {k}: rank-1 changed vs XIW3 on {sum(o[m][0] != O[m][0] for m in MS)} lists, dMRR {np.mean([rr(o[m], INFO[m]["truth"]) - base[m] for m in MS]):+.4f}')
names = list(SYS)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        dif = [m for m in MS if SYS[a][m][0] != SYS[b][m][0]]
        ra = sum(SYS[a][m][0] in INFO[m]['truth'] for m in dif); rb = sum(SYS[b][m][0] in INFO[m]['truth'] for m in dif)
        dm = np.mean([rr(SYS[a][m], INFO[m]['truth']) - rr(SYS[b][m], INFO[m]['truth']) for m in MS])
        print(f'  {a} vs {b}: rank-1 differs on {len(dif):2d} lists ({len(dif) / len(MS):.1%}) | {a} right {ra}, {b} right {rb}, neither {len(dif) - ra - rb} | dMRR {a}-{b} {dm:+.4f}')
allsame = sum(len({SYS[k][m][0] for k in names}) == 1 for m in MS)
print(f'  all four agree on rank 1 for {allsame} of {len(MS)} lists')

print('\nD  selective ICE on the beyond-cap pool X (frozen conditions, see docstring)')
for name in ('XT3', 'XTU'):
    x = EL[name][30:]
    print(f'\n {name}: pool X {len(x)} | E_ISDB {sum(e["E_ISDB"] for e in x)} | E_POL {sum(e["E_POL"] for e in x)} | E_UNAN {sum(e["E_UNAN"] for e in x)}')
    sel = {'SEL1 (PRIMARY) X and E_ISDB': [e for e in x if e['E_ISDB']],
           'SEL2 X and E_UNAN': [e for e in x if e['E_UNAN']],
           'SEL3 X and E_POL': [e for e in x if e['E_POL']],
           'SEL4 X and >=2 of 3': [e for e in x if e['E_ISDB'] + e['E_POL'] + e['E_UNAN'] >= 2],
           'X rejected by all three': [e for e in x if not (e['E_ISDB'] or e['E_POL'] or e['E_UNAN'])]}
    for k, ents in sel.items():
        table(f' {name} {k}', ents, {s: SUB[s] for s in ('all', 'fiora-unseen', 'no-tims', 'clean', 'np', 'conf')})
    cp = EL[name][:30]
    print(f'   same conditions on the CAPPED 30 (for reference): E_ISDB {sum(e["E_ISDB"] for e in cp)} '
          f'(up {sum(e["E_ISDB"] and e["d"] > 1e-12 for e in cp)} down {sum(e["E_ISDB"] and e["d"] < -1e-12 for e in cp)}) | '
          f'E_POL {sum(e["E_POL"] for e in cp)} (up {sum(e["E_POL"] and e["d"] > 1e-12 for e in cp)} down {sum(e["E_POL"] and e["d"] < -1e-12 for e in cp)}) | '
          f'E_UNAN {sum(e["E_UNAN"] for e in cp)} (up {sum(e["E_UNAN"] and e["d"] > 1e-12 for e in cp)} down {sum(e["E_UNAN"] and e["d"] < -1e-12 for e in cp)})')

print('\nE  the cells\' own ICE fires (exact Kaggle output) by subset, and FIORA exact-tie lists')


def cell_ents(v):
    out = []
    for e in CELL[v]['ti']:
        m = e['mid']; k2s, *_ = ctx(m); s2k = {s: k for k, s in k2s.items()}; o = O[m]
        out.append(dict(mid=m, d=rr(swap(o, o.index(s2k[e['chal']])), INFO[m]['truth']) - rr(o, INFO[m]['truth']), fm=e['fiora_margin']))
    return out


for v, name in (('XT3S', 'XT3'), ('XTUS', 'XTU')):
    table(f'{name} cell ICE fires (exact)', cell_ents(v))
for name in ('XT3', 'XTU'):
    ties = [e for e in EL[name] if abs(e['fiora_margin']) < 1e-9]
    print(f'  {name} offline eligible with |FIORA margin| < 1e-9 (exact ties, eligibility decided by float noise): '
          + ', '.join(f'{e["mid"]} pos {EL[name].index(e) + 1} d {e["d"]:+.3f}' for e in ties))
for v, name in (('XT3S', 'XT3'), ('XTUS', 'XTU')):
    ties = [e for e in cell_ents(v) if abs(e['fm']) < 1e-9]
    print(f'  {name} cell fires with |FIORA margin| < 1e-9: ' + (', '.join(f'{e["mid"]} d {e["d"]:+.3f}' for e in ties) or 'none'))
for name in ('XT3', 'XTU'):
    x = [e for e in EL[name][30:] if abs(e['fiora_margin']) >= 1e-9]
    table(f'{name} beyond-cap pool X without exact FIORA ties', x, {s: SUB[s] for s in ('all', 'fiora-unseen', 'no-tims', 'overlap', 'clean', 'np', 'conf')})
