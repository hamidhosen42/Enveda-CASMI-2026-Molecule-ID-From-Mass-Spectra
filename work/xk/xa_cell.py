# ===== Ours (XA): keep the analog channel's rank-2 insert on the weak group =====
# STRAT restores the pre-overlay list on weak molecules, which also drops the AN2 analog insert there. On those lists the
# answer is at rank 1 or missing (ranks 2-25 carry ~0.001), so a novel structure at rank 2 costs almost nothing and is the
# only way a molecule absent from every catalogue can score. Same selection as AN2 (direct < 0.80, pred >= -0.5, top half
# by score). Rank 1 never moves. Runs after STRAT, before the C2 swap; any error keeps submission.csv.
def _xa(work='/kaggle/working', tau=0.80, min_pred=-0.5, frac=0.5):
    import json, os
    import pandas as pd
    from rdkit import Chem
    memo = {}
    def k14(s):
        if s not in memo:
            m = Chem.MolFromSmiles(s); memo[s] = Chem.MolToInchiKey(m)[:14] if m is not None else s
        return memo[s]
    sub_path = os.path.join(work, 'submission.csv')
    sub = pd.read_csv(sub_path, dtype=str, keep_default_na=False)
    A = json.load(open(os.path.join(work, 'analog_cands.json'), encoding='utf-8'))
    weak = _weak_group(work)
    elig = []
    for m in sub.molecule_id.astype(str):
        a = A.get(m)
        if not a or float(a.get('direct', 1.0)) >= tau or not a.get('cands'):
            continue
        k, p = max(a['cands'].items(), key=lambda kv: kv[1])
        s = (a.get('smiles') or {}).get(k)
        if s and ';' not in s and float(p) >= min_pred:
            elig.append((float(p), m, s))
    elig.sort(reverse=True)
    chosen = {m: s for _, m, s in elig[:int(round(frac * len(elig)))]}
    new, n = [], dict(weak=len(weak), eligible=len(elig), chosen=len(chosen), inserted=0, moved=0, already_top=0)
    for m, x in zip(sub.molecule_id.astype(str), sub.smiles):
        L = [t for t in x.split(';') if t]
        s = chosen.get(m)
        if s is None or m not in weak or not L:
            new.append(x); continue
        ks = [k14(t) for t in L]; k = k14(s)
        if k in ks[:2]:
            n['already_top'] += 1; new.append(x); continue
        if k in ks:
            s = L.pop(ks.index(k)); n['moved'] += 1
        else:
            n['inserted'] += 1
        out = ([L[0], s] + L[1:])[:25]
        assert out[0] == x.split(';')[0]
        new.append(';'.join(out))
    res = sub.assign(smiles=new)
    assert len(res) == len(sub) and all(1 <= len(v.split(';')) <= 25 and all(v.split(';')) for v in res.smiles)
    sub.to_csv(os.path.join(work, 'submission_pre_xa.csv'), index=False)
    res.to_csv(sub_path + '.xa_tmp', index=False); os.replace(sub_path + '.xa_tmp', sub_path)
    print('[xa] applied:', json.dumps(n), flush=True)


try:
    _xa()
except Exception:
    import traceback
    traceback.print_exc()
    if not globals().get('IS_RERUN'):
        raise
    print('[xa] failed in the scoring rerun: submission.csv kept', flush=True)
