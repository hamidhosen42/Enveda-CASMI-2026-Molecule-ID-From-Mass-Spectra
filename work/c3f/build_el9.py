"""EL9 = EL4 (0.492) + FRIGID class-3 channel (riochiang's watcher cell, official kvswim FRIGID weights) with a new merge:
up to 3 generated picks (sim >= 0.70, <= 30 heavy atoms, lib < 0.9) at ranks 2-4; rank 1 never changes; waits for FRIGID."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
el4 = json.load(open(os.path.join(PROJ, "experiment/EL4_lam35.ipynb")))
rio = json.load(open(os.path.join(HERE, "rio_frigid_ref.ipynb")))
watch = [c for c in rio["cells"] if "".join(c["source"]).startswith("# ===== FRIGID class-3 channel")]
assert len(watch) == 1
MERGE = r'''# ===== EL9 (hosen42): FRIGID merge, up to K generated picks at ranks 2..K+1 for low-library molecules; rank 1 kept =====
def _frigid_merge3(work='/kaggle/working', gate=0.9, min_sim=0.70, max_heavy=30, K=3):
    import json, os, time
    import pandas as pd
    from rdkit import Chem
    try:
        while FRIGID_PROC.poll() is None and time.time() < _FRIGID_DEADLINE + 300:
            time.sleep(15)
    except NameError:
        pass
    p = os.path.join(work, 'frigid_e1.jsonl'); sp = os.path.join(work, 'submission.csv')
    if not os.path.exists(p) or not os.path.exists(sp):
        print('[frigid3] nothing to merge', flush=True); return
    recs = {}
    for line in open(p):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get('preds'):
            recs[str(r.get('molecule_id'))] = r
    sub = pd.read_csv(sp, dtype=str, keep_default_na=False)
    lib = {}
    ev = os.path.join(work, 'frozen_candidate_evidence.parquet')
    if os.path.exists(ev):
        d = pd.read_parquet(ev, columns=['molecule_id', 'library_max'])
        lib = {str(m): float(v) for m, v in d.groupby('molecule_id', sort=False).library_max.max().items()}
    def key14(s):
        m = Chem.MolFromSmiles(s)
        if m is None: return None
        k = Chem.MolToInchiKey(m); return k[:14] if k else None
    st = dict(frigid_molecules=len(recs), lists=0, picks=0, inserted=0, moved=0)
    out = []
    for mid, s in zip(sub.molecule_id.astype(str), sub.smiles):
        lst = [x for x in str(s).split(';') if x]
        r = recs.get(mid)
        if r and len(lst) > 1 and lib.get(mid, 0.0) < gate:
            k0 = key14(lst[0]); picks, seen = [], {k0}
            for item in r['preds'][:20]:
                smi, sim = item[0], float(item[2]); mol = Chem.MolFromSmiles(smi)
                if mol is None or mol.GetNumHeavyAtoms() > max_heavy or sim < min_sim: continue
                k = key14(smi)
                if k is None or k in seen: continue
                seen.add(k); picks.append(smi)
                if len(picks) >= K: break
            if picks:
                st['lists'] += 1; st['picks'] += len(picks)
                pk = {key14(x) for x in picks}
                rest = [x for x in lst[1:] if key14(x) not in pk]
                st['moved'] += (len(lst) - 1) - len(rest); st['inserted'] += len(picks) - ((len(lst) - 1) - len(rest))
                lst = [lst[0]] + picks + rest
        out.append(';'.join(lst[:25]))
    assert all(a.split(';')[0] == b.split(';')[0] for a, b in zip(sub.smiles, out)), 'rank 1 changed'
    sub['smiles'] = out
    sub.to_csv(sp + '.tmp', index=False); os.replace(sp + '.tmp', sp)
    print('[frigid3] merge', st, flush=True)
try:
    _frigid_merge3()
except Exception as e:
    import traceback; traceback.print_exc(); print('[frigid3] merge failed -> unchanged:', repr(e)[:300], flush=True)
'''
nb = json.loads(json.dumps(el4))
i16 = [i for i, c in enumerate(nb["cells"]) if "".join(c["source"]).startswith("BUNDLE = materialise_sources()")]
assert len(i16) == 1
nb["cells"].insert(i16[0], json.loads(json.dumps(watch[0])))
ia = [i for i, c in enumerate(nb["cells"]) if "APEX OVERLAY" in "".join(c["source"])][0]
nb["cells"].insert(ia + 1, dict(cell_type="code", execution_count=None, metadata={}, outputs=[], source=MERGE.splitlines(True)))
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] == "code": compile("".join(c["source"]), f"cell{i}", "exec")
nb["cells"][0]["source"] = ["# EL9_frigid3 · hosen42 probe on EL4 (0.492)\n", "EL4 + FRIGID class-3 channel (official weights via kvswim datasets); up to 3 generated picks at ranks 2-4 for library_max < 0.9; rank 1 unchanged.\n"]
json.dump(nb, open(os.path.join(PROJ, "experiment/EL9_frigid3.ipynb"), "w"), indent=1)
src = json.load(open(os.path.join(PROJ, "experiment/sources_EL4_lam35.json")))
src["datasetDataSources"] += ["kvswim/frigidckpts-casmi26", "kvswim/frigiddeps-casmi26", "kvswim/frigidsrc-casmi26", "gloriachen0816/frigidarm-runner-assets"]
json.dump(src, open(os.path.join(PROJ, "experiment/sources_EL9_frigid3.json"), "w"), indent=1)
print("built EL9, cells", len(nb["cells"]), "watcher at", i16[0], "merge at", ia + 1)
