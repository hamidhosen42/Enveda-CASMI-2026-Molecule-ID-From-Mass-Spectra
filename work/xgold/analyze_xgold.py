"""XGOLD: multi-evidence rank-1 challenge on lists that no validated rule has changed (cohort C, 516 train molecules, XIW3 order,
exact reciprocal-rank outcomes). Rules and acceptance bar FROZEN here on 12-14 ~11:15 local, before this script was first run.

Pool  lists whose rank 1 was NOT changed by rule i (XIW3) and NOT changed by the base (protects validated corrections).
      Bases: XF3, XT3 (added after the first run; same rules and bar), XTU. XF3 / XT3 = cell fires of hosen42/casmi26-xt3-smoke v2) and XTU (cell fires of hosen42/casmi26-xtu-smoke v1).
Challenger  rank 2-5 of the final list, same formula as the leader, other InChIKey14.
Evidence families (binary; a family with a missing score for the leader or the challenger votes no; margins strict, > 1e-9):
  F  FIORA OS forward spectrum: mean score(c) > mean score(lead)                          (FIO1 fiora_cohort.json, top 10)
  I  timsTOF ICEBERG: mean(tims_ft3, tims_ft2)(c) > (lead)                                 (TICV ice_scores.parquet, top 10)
  S  ISDB CFM-ID 4 (LOTUS + Wikidata): cos(c) >= 0.30 and >= cos(lead) + 0.10, lead without spectrum = 0 (rule i thresholds)
  N  >= 3 of 4 neural scorers prefer c
  E  collision-energy / polarity consistency (FIO2): every polarity with scored groups has mean(c) > mean(lead) -- FIORA-derived,
     so used only as a confirmation filter, never as a vote
Rules (one swap per list; among qualifying challengers: most votes, then larger ICE margin, then higher rank; cap 30 by votes, ICE margin):
  XG-A  PRIMARY  >= 3 of {F, I, S, N}, ranks 2-5
  XG-B  all 4 of {F, I, S, N}, ranks 2-5
  XG-C  XG-A restricted to ranks 4-5 (what the 2-5 extension adds over the rank <= 3 rules)
  XG-D  F and I and S (neural-free: evidence complementary to the neural-driven list order), ranks 2-5
  XG-E  XG-A and E
Acceptance bar (frozen): incremental swaps over the base must have up > down on each of fiora-unseen, clean and conf, and the
bootstrap 95% lower bound of the incremental dMRR over all 516 must be > 0. Otherwise REJECT. Secondary rules are hypotheses only.
Not evaluable offline: candidate-specific diagnostic fragments (cohort spectra and per-peak predictions are not local; the base
pipeline already has a fragment check (c10) and the FR reranker).
Subsets: fiora-unseen, np, tims, no-tims, overlap (FIORA-seen or tims), clean (FIORA-unseen and no-tims), conf, and
scaf-disjoint = the truth's Bemis-Murcko scaffold is non-empty and no OTHER train structure from MSnLib (libs contains pluskal_ms2,
FIORA's training library) has it (approximation: FIORA used the full MSnLib, the train copy is a subset).
usage: .venv/bin/python -I work/xgold/analyze_xgold.py > experiment/runs/XGOLD/analyze_xgold.txt
"""
import contextlib, io, json, os
import numpy as np, pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ns = {'__file__': os.path.abspath('work/fiora/analyze_fio.py')}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(open('work/fiora/analyze_fio.py').read().split("XF3 = rule_xf(")[0], 'a', 'exec'), ns)
O, INFO, ctx, rr, swap, F, X3, FK = ns['O'], ns['INFO'], ns['ctx'], ns['rr'], ns['swap'], ns['F'], ns['X3'], ns['FK']
RNG = np.random.default_rng(0)
MS = sorted(O)
S = pd.read_parquet('experiment/runs/TICV/ice_scores.parquet')
S['v'] = S[['ice_tims_ft3', 'ice_tims_ft2']].mean(axis=1)
ICE = {(m, s): v for m, s, v in zip(S.mol, S.smiles, S.v) if v is not None and np.isfinite(v)}
POL = {}
for g, d in json.load(open('experiment/runs/FIO2/fio2_cohort.json')).items():
    m, rest = g.split('#', 1)
    POL.setdefault(m, []).append(('+' if rest.split('|')[0].endswith('+') else '-', d))
EPS = 1e-9

# scaffold-disjoint subset
SCF = 'experiment/runs/XGOLD/msnlib_scaffolds.json'
from rdkit import Chem, RDLogger
from rdkit.Chem.Scaffolds import MurckoScaffold
RDLogger.DisableLog('rdApp.*')


def scaf(smi):
    try:
        mol = Chem.MolFromSmiles(smi)
        return MurckoScaffold.MurckoScaffoldSmiles(mol=mol) if mol is not None else None
    except Exception:
        return None


ST = pd.read_parquet('work/validation/out/structures.parquet', columns=['ik14', 'smiles', 'libs'])
if not os.path.isfile(SCF):
    ms_ = ST[ST.libs.str.contains('pluskal_ms2', na=False)]
    cnt = {}
    for k, s in zip(ms_.ik14, ms_.smiles):
        sc = scaf(s)
        if sc: cnt.setdefault(sc, []).append(k)
    json.dump(cnt, open(SCF, 'w'))
CNT = json.load(open(SCF))
T_SMI = dict(zip(ST.ik14, ST.smiles))
for m in MS:
    t = next(iter(INFO[m]['truth'] - {m}), m)
    sc = scaf(T_SMI.get(t) or T_SMI.get(m) or '')
    INFO[m]['scaf_disjoint'] = bool(sc) and not any(k not in INFO[m]['truth'] for k in CNT.get(sc, []))
SUB = {'all': lambda i: True, 'fiora-unseen': lambda i: not i['seen'], 'np': lambda i: i['grp'] == 'np', 'tims': lambda i: i['tims'],
       'no-tims': lambda i: not i['tims'], 'overlap': lambda i: i['seen'] or i['tims'], 'clean': lambda i: not i['seen'] and not i['tims'],
       'scaf-disjoint': lambda i: i['scaf_disjoint'], 'conf': lambda i: i['dev'] != 1}
print('subset sizes:', {k: sum(f(INFO[m]) for m in MS) for k, f in SUB.items()})


def fin(x):
    return x is not None and np.isfinite(x)


def cell_lists(v, parts):
    out = {m: list(o) for m, o in O.items()}
    for p in parts:
        for e in json.load(open(f'experiment/runs/{v}/{p}_audit.json'))['fired']:
            m = e['mid']; k2s, *_ = ctx(m); s2k = {s: k for k, s in k2s.items()}
            o = out[m]; assert o[0] == s2k[e['lead']]; out[m] = swap(o, o.index(s2k[e['chal']]))
    return out


BASES = {'XF3': cell_lists('XT3S', ['fio']), 'XT3': cell_lists('XT3S', ['fio', 'ti']), 'XTU': cell_lists('XTUS', ['fio', 'ti'])}
# XT3 base added 12-14 ~11:25 after the first run (XF3-base fires overlapped the XT3 ICE rule); rules and bar unchanged


def evidence(m, o, c):
    k2s, k2f, neu, k2i = ctx(m); lead = o[0]; sl, sc = k2s[lead], k2s[c]
    f = F.get(m) or {}
    vF = fin(f.get(sc)) and fin(f.get(sl)) and f[sc] > f[sl] + EPS
    vI = (m, sc) in ICE and (m, sl) in ICE and ICE[(m, sc)] > ICE[(m, sl)] + EPS
    ic, il = k2i.get(c), k2i.get(lead)
    vS = ic is not None and ic >= 0.30 and ic >= (il or 0.0) + 0.10
    vN = sum(1 for d in neu.values() if fin(d.get(sc)) and fin(d.get(sl)) and d[sc] > d[sl]) >= 3
    pv = {}
    for p, d in POL.get(m, []):
        a, b = d.get(sc), d.get(sl)
        if fin(a) and fin(b): pv.setdefault(p, []).append(a - b)
    vE = bool(pv) and all(np.mean(x) > 0 for x in pv.values())
    im = ICE[(m, sc)] - ICE[(m, sl)] if vI else -1.0
    return dict(F=vF, I=vI, S=vS, N=vN, E=vE, im=im)


def rule(base, ok, ranks=(2, 3, 4, 5), cap=30):
    B = BASES[base]; el = []
    for m in MS:
        o = B[m]
        if len(o) < 2 or o[0] != O[m][0] or X3[m][0] != FK[m][0]: continue      # pool: unchanged by rule i and by the base
        k2s, k2f, *_ = ctx(m); lead = o[0]; best = None
        for r in ranks:
            if r > len(o): break
            c = o[r - 1]
            if k2f.get(c) != k2f.get(lead) or c == lead: continue
            ev = evidence(m, o, c)
            if not ok(ev): continue
            score = (sum(ev[k] for k in 'FISN'), ev['im'], -r)
            if best is None or score > best[0]: best = (score, r, c, ev)
        if best:
            d = rr(swap(o, best[1] - 1), INFO[m]['truth']) - rr(o, INFO[m]['truth'])
            el.append(dict(mid=m, rank=best[1], votes=best[0][0], im=best[3]['im'], ev=''.join(k for k in 'FISNE' if best[3][k]), d=d))
    el.sort(key=lambda e: (-e['votes'], -e['im'], e['mid']))
    return el[:cap], len(el)


def table(name, ents, ne):
    D = {e['mid']: e['d'] for e in ents}
    print(f'\n{name}: eligible {ne}, swaps {len(D)}')
    res = {}
    for s, flt in SUB.items():
        ms = [m for m in MS if flt(INFO[m])]
        z = [D[m] for m in ms if m in D]
        d = np.array([D.get(m, 0.0) for m in ms]); b = d[RNG.integers(0, len(d), (4000, len(d)))].mean(1)
        res[s] = (sum(x > 1e-12 for x in z), sum(x < -1e-12 for x in z), np.percentile(b, 2.5))
        print(f'  {s:13s} n {len(ms):3d} swaps {len(z):2d} up {res[s][0]:2d} down {res[s][1]:2d} neutral {sum(abs(x) <= 1e-12 for x in z):2d} '
              f'sum dRR {sum(z):+.3f} dMRR {d.mean():+.4f} [{np.percentile(b, 2.5):+.4f}, {np.percentile(b, 97.5):+.4f}]')
    if ents:
        print('   by rank:', ' | '.join(f'r{r}: {sum(e["rank"] == r for e in ents)} ({sum(e["rank"] == r and e["d"] > 1e-12 for e in ents)} up / {sum(e["rank"] == r and e["d"] < -1e-12 for e in ents)} down)' for r in (2, 3, 4, 5)))
        print('   by evidence:', ' | '.join(f'{k}: {sum(e["ev"].replace("E", "") == k for e in ents)} ({sum(e["ev"].replace("E", "") == k and e["d"] > 1e-12 for e in ents)}/{sum(e["ev"].replace("E", "") == k and e["d"] < -1e-12 for e in ents)})'
                                       for k in sorted({e['ev'].replace('E', '') for e in ents})))
    return res


RULES = {'XG-A (PRIMARY) >=3 of FISN, r2-5': (lambda ev: sum(ev[k] for k in 'FISN') >= 3, (2, 3, 4, 5)),
         'XG-B all 4 FISN, r2-5': (lambda ev: all(ev[k] for k in 'FISN'), (2, 3, 4, 5)),
         'XG-C >=3 of FISN, r4-5 only': (lambda ev: sum(ev[k] for k in 'FISN') >= 3, (4, 5)),
         'XG-D F and I and S, r2-5': (lambda ev: ev['F'] and ev['I'] and ev['S'], (2, 3, 4, 5)),
         'XG-E XG-A and energy/polarity E': (lambda ev: sum(ev[k] for k in 'FISN') >= 3 and ev['E'], (2, 3, 4, 5))}
for base in BASES:
    pool = sum(1 for m in MS if BASES[base][m][0] == O[m][0] and X3[m][0] == FK[m][0] and len(O[m]) > 1)
    print(f'\n================ base {base}: pool (rank 1 unchanged by rule i and by {base}) {pool} lists')
    for name, (ok, ranks) in RULES.items():
        ents, ne = rule(base, ok, ranks)
        res = table(f'{base} + {name}', ents, ne)
        if name.startswith('XG-A'):
            passed = all(res[s][0] > res[s][1] for s in ('fiora-unseen', 'clean', 'conf')) and res['all'][2] > 0
            print(f'   ACCEPTANCE BAR (frozen): {"PASS" if passed else "FAIL"}')
