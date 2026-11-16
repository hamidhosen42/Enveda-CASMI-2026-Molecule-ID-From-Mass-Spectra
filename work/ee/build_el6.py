"""EL6: EL4 (EH2 + N-1c LAM 0.35 = public 0.492, team best) + N-1c v2, three structural changes chosen offline
(work/ee/n1c_offline.py, C2 bench, simulated Class-1 anchors at 15/30/45%: +0.0135/+0.0137/+0.0148 MRR vs deployed,
95% CI above 0 in all three):
  1. pin: lists whose pipeline library match (frozen_candidate_evidence library_max) >= 0.9 keep their order;
  2. such anchors vote with their rank-1 structure only (others with their top 5, as before);
  3. two propagation rounds (round 2 reads the round-1 lists).
LAM 0.35 and TAU 0.6 unchanged. If the evidence file is missing, pin/anchor votes are off (as in EL4) but 2 rounds run.
usage: python build_el6.py   (reads experiment/EL4_lam35.ipynb, writes experiment/EL6_n1c_v2.ipynb + sources)
"""
import json, os, shutil
PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SRC_NB = os.path.join(PROJ, "experiment", "EL4_lam35.ipynb"); NAME = "EL6_n1c_v2"

OLD_SIG = "def _n1c(work='/kaggle/working', inp='/kaggle/input', LAM=0.35, TAU=0.6):\n"
NEW_SIG = "def _n1c(work='/kaggle/working', inp='/kaggle/input', LAM=0.35, TAU=0.6, ROUNDS=2, PIN=0.9):   # EL6: N-1c v2\n"
OLD_LOOP = """    z = lambda v: (v - v.mean()) / (v.std() + 1e-9); nch = nt1 = 0; out = []
    for m, s in zip(sub.molecule_id.astype(str), sub.smiles):
        lst = L[m][:25]; nb_ = E.get(m, [])
        if nb_ and len(lst) > 1:
            base = -np.log(np.arange(1, len(lst) + 1)); N = np.zeros(len(lst))
            for b, w in nb_:
                lb = L.get(b, [])[:5]; p = 1 / np.arange(1, len(lb) + 1); p = p / p.sum() if len(lb) else p
                jf = [(fp(j), pp) for j, pp in zip(lb, p)]
                for i, c in enumerate(lst):
                    fi = fp(c)
                    if fi is None: continue
                    N[i] += w ** 4 * sum(pp * DataStructs.TanimotoSimilarity(fi, fj) for fj, pp in jf if fj is not None)
            o = np.argsort(-(z(base) + LAM * z(N)), kind='stable'); nl = [lst[i] for i in o]
            if nl != lst: nch += 1; nt1 += nl[0] != lst[0]
            out.append(';'.join(nl))
        else: out.append(s)
    sub['smiles'] = out; sub.to_csv(sp, index=False)
"""
NEW_LOOP = """    CONF = {}   # EL6: pipeline library match per molecule (anchors = library_max >= PIN)
    try:
        _ev = pd.read_parquet(os.path.join(work, 'frozen_candidate_evidence.parquet'), columns=['molecule_id', 'library_max'])
        CONF = {str(k): float(v) for k, v in _ev.groupby('molecule_id').library_max.max().items() if np.isfinite(v)}
    except Exception as _e:
        print('[n1c] library_max unavailable, pin/anchor votes off:', type(_e).__name__, str(_e)[:120], flush=True)
    anc = lambda m: CONF.get(m, 0.0) >= PIN
    z = lambda v: (v - v.mean()) / (v.std() + 1e-9); nch = nt1 = 0; out = []
    L0 = {m: L[m][:25] for m in L}; cur = dict(L0)
    for _round in range(ROUNDS):
        new = {}
        for m, lst in cur.items():
            nb_ = E.get(m, [])
            if not nb_ or len(lst) < 2 or anc(m): new[m] = lst; continue
            base = -np.log(np.arange(1, len(lst) + 1)); N = np.zeros(len(lst))
            for b, w in nb_:
                lb = cur.get(b, [])[:(1 if anc(b) else 5)]; p = 1 / np.arange(1, len(lb) + 1); p = p / p.sum() if len(lb) else p
                jf = [(fp(j), pp) for j, pp in zip(lb, p)]
                for i, c in enumerate(lst):
                    fi = fp(c)
                    if fi is None: continue
                    N[i] += w ** 4 * sum(pp * DataStructs.TanimotoSimilarity(fi, fj) for fj, pp in jf if fj is not None)
            o = np.argsort(-(z(base) + LAM * z(N)), kind='stable'); new[m] = [lst[i] for i in o]
        cur = new
    for m, s in zip(sub.molecule_id.astype(str), sub.smiles):
        nl, lst = cur.get(m, L0.get(m, [])), L0.get(m, [])
        if nl and nl != lst:
            nch += 1; nt1 += nl[0] != lst[0]; out.append(';'.join(nl))
        else: out.append(s)
    sub['smiles'] = out; sub.to_csv(sp, index=False)
    print(f'[n1c] v2: rounds {ROUNDS}, anchors (library_max >= {PIN}) {sum(1 for m in L if anc(m))}, anchors with neighbours {sum(1 for m in E if anc(m))}', flush=True)
"""
nb = json.load(open(SRC_NB)); c = nb["cells"]
hits = [i for i, x in enumerate(c) if x["cell_type"] == "code" and "def _n1c(" in "".join(x["source"])]
assert len(hits) == 1
s = "".join(c[hits[0]]["source"])
assert s.count(OLD_SIG) == 1 and s.count(OLD_LOOP) == 1
s = s.replace(OLD_SIG, NEW_SIG).replace(OLD_LOOP, NEW_LOOP)
c[hits[0]]["source"] = s.splitlines(keepends=True)
for i, x in enumerate(c):
    if x["cell_type"] == "code":
        compile("".join(x["source"]), f"c{i}", "exec")
c[0]["source"] = [f"# {NAME} · hosen42 probe on EL4 (team best 0.492)\n\n",
                  "Base: EL4_lam35.ipynb (v589 + N-1c LAM 0.35). Change: N-1c v2 = pin lists with library_max >= 0.9, "
                  "such anchors vote with rank 1 only, two propagation rounds (LAM/TAU unchanged).\n"]
json.dump(nb, open(os.path.join(PROJ, "experiment", NAME + ".ipynb"), "w"), indent=1, ensure_ascii=False)
shutil.copy(os.path.join(PROJ, "experiment", "sources_EL4_lam35.json"), os.path.join(PROJ, "experiment", f"sources_{NAME}.json"))
print("wrote", NAME)
