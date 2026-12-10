# ===== Ours (GX): the analog channel's confident top structure takes rank 1 =====
# arm A (GX_A): the structure is ALREADY in the list the catalogue engines wrote (before the virtual tier and the analog
#   insert) but is not the leader: two independent channels agree on it. Offline, on 1,300 structure-disjoint lists not used
#   to find the rule: raw score >= 2 -> analog right 32, leader right 7.
# arm B (GX_B): the structure is in NO list, on weak lists only (truth at rank 1 or missing). Only useful for novel
#   molecules; offline it loses whenever the truth is in the catalogue. Off by default.
# Never on library matches (direct >= 0.80, library_max >= 0.825) or when the external library moved rank 1.
GX_A, GX_B = True, False
GX_A_SCOPE = 'nonweak'      # 'nonweak' | 'all'
GX_A_PRED, GX_B_PRED = __PA__, __PB__   # thresholds on analog_cands.json scores (= raw R4 score __RA__ / __RB__ through the XR4 calibration)
GX_CAP_A, GX_CAP_B = 25, 20


def _gx(work='/kaggle/working'):
    import json, os, time
    import pandas as pd
    from rdkit import Chem, RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    RDLogger.DisableLog('rdApp.*')
    t0 = time.time(); te = rdMolStandardize.TautomerEnumerator(); memo = {}

    def key(s):                              # metric identity: stereo removed, canonical tautomer, InChIKey-14
        if s not in memo:
            m = Chem.MolFromSmiles(s)
            if m is not None:
                Chem.RemoveStereochemistry(m); m = te.Canonicalize(m)
            memo[s] = Chem.MolToInchiKey(m)[:14] if m is not None else None
        return memo[s]
    rd = lambda n: {str(a): [t for t in b.split(';') if t] for a, b in pd.read_csv(os.path.join(work, n), dtype=str, keep_default_na=False).iloc[:, :2].values}
    path = os.path.join(work, 'submission.csv')
    sub = pd.read_csv(path, dtype=str, keep_default_na=False)
    A = json.load(open(os.path.join(work, 'analog_cands.json'), encoding='utf-8'))
    ev = pd.read_parquet(os.path.join(work, 'frozen_candidate_evidence.parquet'), columns=['molecule_id', 'library_max'])
    lib = {str(k): float(v) for k, v in ev.groupby('molecule_id').library_max.max().items()}
    cat = rd('submission_before_vt.csv')     # catalogue list: before the virtual tier, AN2 and the overlay
    pre, post = rd('submission_pre_apex_extlib.csv'), rd('submission_pre_uniq.csv')
    if os.path.exists(os.path.join(work, 'submission_pre_aprior.csv')):
        post = rd('submission_pre_aprior.csv')
    weak = _weak_group(work)
    n = dict(lists=len(sub), weak=len(weak), analog=0, confident=0, agree_leader=0, a_eligible=0, b_eligible=0, a_fired=0, b_fired=0)
    fa, fb = [], []
    for m, x in zip(sub.molecule_id.astype(str), sub.smiles):
        a, L = A.get(m), [t for t in x.split(';') if t]
        if not a or not a.get('cands') or not L:
            continue
        n['analog'] += 1
        if float(a.get('direct', 1.0)) >= 0.80 or lib.get(m, 0.0) >= 0.825:
            continue
        if not pre.get(m) or not post.get(m) or pre[m][0] != post[m][0]:     # external library moved rank 1
            continue
        k0, p = max(a['cands'].items(), key=lambda kv: kv[1]); s = (a.get('smiles') or {}).get(k0); p = float(p)
        if not s or ';' in s or p < min(GX_A_PRED, GX_B_PRED):
            continue
        k = key(s)
        if k is None:
            continue
        n['confident'] += 1
        if key(L[0]) == k:
            n['agree_leader'] += 1; continue
        in_cat = k in [key(t) for t in cat.get(m, [])[:25]]
        if in_cat and p >= GX_A_PRED and (GX_A_SCOPE == 'all' or m not in weak):
            n['a_eligible'] += 1
            if GX_A: fa.append((p, m, s, k))
        elif not in_cat and p >= GX_B_PRED and m in weak:
            n['b_eligible'] += 1
            if GX_B: fb.append((p, m, s, k))
    fire = {m: (s, k) for _, m, s, k in sorted(fa, reverse=True)[:GX_CAP_A]}
    n['a_fired'] = len(fire); fb = {m: (s, k) for _, m, s, k in sorted(fb, reverse=True)[:GX_CAP_B]}
    n['b_fired'] = len(fb); fire.update(fb)
    new = []
    for m, x in zip(sub.molecule_id.astype(str), sub.smiles):
        if m not in fire:
            new.append(x); continue
        s, k = fire[m]; L = [t for t in x.split(';') if t]
        out = ([next((t for t in L if key(t) == k), s)] + [t for t in L if key(t) != k])[:25]
        assert out[1] == L[0]                # the old leader becomes rank 2
        new.append(';'.join(out))
    res = sub.assign(smiles=new)
    assert len(res) == len(sub) and all(1 <= len(v.split(';')) <= 25 and all(v.split(';')) for v in res.smiles)
    sub.to_csv(os.path.join(work, 'submission_pre_gx.csv'), index=False)
    res.to_csv(path + '.gx_tmp', index=False); os.replace(path + '.gx_tmp', path)
    print('[gx] applied:', json.dumps({**n, 'changed': sum(a != b for a, b in zip(sub.smiles, new)), 'seconds': round(time.time() - t0, 1)}), flush=True)


try:
    _gx()
except Exception:
    import traceback
    traceback.print_exc()
    if not globals().get('IS_RERUN'):
        raise
    print('[gx] failed in the scoring rerun: submission.csv kept', flush=True)
