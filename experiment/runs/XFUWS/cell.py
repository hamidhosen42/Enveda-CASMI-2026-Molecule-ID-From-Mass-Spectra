# ours (XW, 12-14): XFU + FIORA per-group rank-1 rules P2/E2 (cap 20) after the FIORA rule.
# ours (XF, 12-13): XIW3 + FIORA forward-model rank-1 rule (margin 0.1, neural 4/4, maxrank 3, cap 30, gap3 None, w2 (0.0,40)) after the swap. Everything above the FIORA block = XIW3.
# ours (XI, 12-12): in-silico rank-1 rule i (cos 0.3, margin 0.1, neural 4/4, cap 30, maxrank 3, library ISDB v5 LOTUS + Wikidata) written next to arm a. Everything else = the base notebook.
# ===== ours (7 Dec, real attempt from council branch C2, arm a): NEURAL RANK-1 SWAP on the 0.527 =====
# REAL VERSION: on the fired lists the agreed challenger takes rank 1 and the old leader rank 2; every other list and rank unchanged.
# Any error / time guard / no fire: submission.csv stays exactly as the 0.527 wrote it (no all-C fallback in this version).
# Reads the member scores of the e160 cell (exported by its one added line as _C2_E160_STATE: V10, V9, V7 CrossPhys, V11,
# ICEBERG, GLACIER per molecule and SMILES; nothing is recomputed) and the final lists (after STRAT).
#   a  ICE-blind lists (neither ICE nor GL scored any candidate: negative mode, unsimulable adduct, over budget). Challenger = a
#      same-formula candidate of the final top 25 with another metric key that V10, V9, CP and V11 ALL score above the leader;
#      per list the one with the largest agreed margin min_k (z_k(c) - z_k(leader)) (z over the final top 25 after STRAT; unscored = NaN, unlike e160's 0: ranking only).
#      Lists ranked by that agreed margin.
#   b  ICE-covered lists: the same agreement rule; lists ranked by the e160 fused margin sum_k lam_k (z_k(c) - z_k(leader)) with
#      that list's e160 weights (ICE .25 GL .25 V10 .22 V9 .10 CP .10 V11 .08; one of ICE/GL: .34 .26 .14 .14 .12); fused > 0.
#   c  layer-20 audit: molecules whose leader the VT x analog agreement merge changed (submission_before_agree.csv vs the list
#      right after it = submission_pre_overlay.csv) and whose final leader is not the pre-layer leader.
# a/b REAL: the agreed challenger goes to rank 1 and the leader to rank 2 on the C2_CAP lists with the largest margin
# (library-matched lists, library_max >= C2_LIB_GUARD, excluded); every other list unchanged. Any error, missing e160 state,
# no fire or the session past C2_START_MAX_H: submission.csv is left byte-identical (reason printed). In a commit (visible
# placeholder) it is a dry run with the library guard open: it raises on code errors, leaves submission.csv as it is and
# writes the would-be result to c2_real_dryrun.csv. Arm c is computed for the audit only.
C2_ARM = 'a'
C2_CAP = {'a': 15, 'b': 15, 'c': 25}.get(C2_ARM, 25)   # molecules probed at most (of 400; ~1/3 public); b capped lower: covered-list leaders are right more often (decode needs slot-1 hits <= 3)
C2_LIB_GUARD = 0.825        # arms a/b skip lists with a library match >= this (the e160 cell's _LIB_GUARD); None = no guard
C2_START_MAX_H = 8.80       # session hours: later -> list kept unchanged
C2_ABORT_H = 8.90           # session hours: the arms stop computing -> list kept unchanged
C2_I_COS = 0.3             # ours (XI): in-silico rule, minimum cosine of the challenger to its in-silico spectrum (None = rule off)
C2_I_MARGIN = 0.1          # the leader has no in-silico spectrum or a cosine lower by at least this
C2_I_NPOS = 4              # neural scorers (of V10, V9, CP, V11) that must score the challenger above the leader
C2_I_CAP = 30              # lists written at most, by cosine (None = every list that passes)
C2_I_MAXRANK = 3          # None = any rank; k = the challenger must already be at rank <= k of the final list
import collections as _c2c, json as _c2j, math as _c2m, os as _c2o, time as _c2t, traceback as _c2tb
import numpy as _c2np
import pandas as _c2pd

_C2_LAMS_A = (0.48, 0.22, 0.16, 0.14)                     # e160 weights of lists without ICE/GL: V10, V9, CP, V11
_C2_LAMS_6 = (0.25, 0.25, 0.22, 0.10, 0.10, 0.08)         # ICE, GL, V10, V9, CP, V11
_C2_LAMS_5 = (0.34, 0.26, 0.14, 0.14, 0.12)               # ICE or GL, V10, V9, CP, V11
_C2_BAD = frozenset(('', 'C', 'CC', 'CCC'))
_C2_NEURAL = ('_v10_out', '_v9_out', '_cp_out', '_v11_out')


class _C2Abort(Exception):
    """A planned no-change (time guard, no fire): list kept in the rerun, no raise in the commit."""


def _c2_f(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return _c2m.nan
    return v if _c2m.isfinite(v) else _c2m.nan


def _c2_chem():
    from rdkit import Chem, RDLogger
    from rdkit.Chem import rdMolDescriptors
    from rdkit.Chem.MolStandardize import rdMolStandardize
    RDLogger.DisableLog('rdApp.*')
    te = rdMolStandardize.TautomerEnumerator()
    fc, kc = {}, {}

    def formula(s):
        if s not in fc:
            try:
                m = Chem.MolFromSmiles(s) if s else None
                fc[s] = rdMolDescriptors.CalcMolFormula(m) if m is not None else None
            except Exception:
                fc[s] = None
        return fc[s]

    def key(s):                                             # = casmi chem.score_key: tautomer-canonical InChIKey-14 (metric key)
        if s not in kc:
            try:
                m = Chem.MolFromSmiles(s) if s else None
                k = Chem.MolToInchiKey(te.Canonicalize(m))[:14] if m is not None else None
            except Exception:
                k = None
            kc[s] = k or None
        return kc[s]
    return formula, key


def _c2_z(L, d):
    """= the e160 cell's _zscore_dict over the list (ddof 0, finite scores only); a SMILES without a finite score -> nan."""
    a = _c2np.array([_c2_f(d.get(s)) if d else _c2m.nan for s in L], dtype=_c2np.float64)
    ok = _c2np.isfinite(a)
    if ok.sum() < 2:
        return {s: _c2m.nan for s in L}
    sd = float(_c2np.std(a[ok]))
    if sd < 1e-9:
        return {s: (0.0 if o else _c2m.nan) for s, o in zip(L, ok)}
    mu = float(_c2np.mean(a[ok]))
    return {s: ((float(v) - mu) / sd if o else _c2m.nan) for s, v, o in zip(L, a, ok)}


def _c2_lists(path):
    if not _c2o.path.isfile(path):
        return {}
    d = _c2pd.read_csv(path, dtype=str, keep_default_na=False)
    col = 'smiles' if 'smiles' in d.columns else d.columns[1]
    return {str(m): [t.strip() for t in str(x).split(';') if t.strip()] for m, x in zip(d.molecule_id, d[col])}


def _c2_libmax(work, g):
    """= the e160 cell's _lm: frozen_candidate_evidence library_max per molecule, max with the LIB_MAX global."""
    lm = {}
    p = _c2o.path.join(work, 'frozen_candidate_evidence.parquet')
    if _c2o.path.isfile(p):
        ev = _c2pd.read_parquet(p, columns=['molecule_id', 'library_max'])
        lm = {str(k): float(v) for k, v in ev.groupby('molecule_id')['library_max'].max().items()}
    lg = g.get('LIB_MAX')
    if isinstance(lg, dict):
        for k, v in lg.items():
            lm[str(k)] = max(lm.get(str(k), 0.0), float(v))
    return lm


def _c2_neural(arm, final, S, lib, guard, formula, key, deadline):
    """Arms a (ICE-blind) and b (ICE-covered): one entry per list with an agreed same-formula challenger."""
    N = [S.get(n) or {} for n in _C2_NEURAL]
    ice, gl = S.get('_ice_out') or {}, S.get('_gl_out') or {}
    st, out = _c2c.Counter(), []
    for mid, L0 in final.items():
        if _c2t.time() > deadline:
            raise _C2Abort(f'time guard in arm {arm}')
        L = list(dict.fromkeys(L0[:25]))
        if len(L) < 2 or L[0] in _C2_BAD:
            continue
        di, dg = ice.get(mid) or {}, gl.get(mid) or {}
        has_i = any(v is not None for v in di.values())   # as e160 cell35:806
        has_g = any(v is not None for v in dg.values())
        if (arm == 'a') == (has_i or has_g):
            continue
        st['lists'] += 1
        if guard is not None and lib.get(mid, 0.0) >= guard:
            st['lib_guarded'] += 1
            continue
        N4 = [d.get(mid) or {} for d in N]
        if not all(N4):
            st['neural_missing'] += 1
            continue
        lead = L[0]
        fl = formula(lead)
        same = [s for s in L[1:] if s not in _C2_BAD and fl and formula(s) == fl]
        if not same:
            st['no_isomer'] += 1
            continue
        st['with_isomer'] += 1
        if arm == 'a':
            M, lams = N4, _C2_LAMS_A
        elif has_i and has_g:
            M, lams = [di, dg] + N4, _C2_LAMS_6
        else:
            M, lams = [di if has_i else dg] + N4, _C2_LAMS_5
        Z = [_c2_z(L, d) for d in M]
        Zn = Z[len(M) - 4:]
        rl = [_c2_f(d.get(lead)) for d in N4]
        if not all(_c2m.isfinite(x) for x in rl):
            st['leader_unscored'] += 1
            continue
        cands = []
        for c in same:
            rc = [_c2_f(d.get(c)) for d in N4]
            if not all(_c2m.isfinite(x) for x in rc) or not all(x > y for x, y in zip(rc, rl)):
                continue
            agreed = min(z[c] - z[lead] for z in Zn)
            fused = sum(l * ((z[c] if _c2m.isfinite(z[c]) else 0.0) - (z[lead] if _c2m.isfinite(z[lead]) else 0.0))
                        for l, z in zip(lams, Z))
            if not (_c2m.isfinite(agreed) and _c2m.isfinite(fused)):
                continue
            if arm == 'b' and not fused > 0:
                continue
            cands.append(((agreed, fused) if arm == 'a' else (fused, agreed), c))
        if not cands:
            st['no_agreement'] += 1
            continue
        kl = key(lead)
        if kl is None:
            st['leader_key_none'] += 1
            continue
        cands.sort(key=lambda t: (-t[0][0], -t[0][1], L.index(t[1])))
        pick = next(((m, c) for m, c in cands if key(c) is not None and key(c) != kl), None)
        if pick is None:
            st['same_key_only'] += 1
            continue
        (m1, m2), c = pick
        st['eligible'] += 1
        out.append(dict(mid=mid, lead=lead, chal=c, rank=L.index(c) + 1, metric=round(m1, 6), second=round(m2, 6),
                        n_agree=len(cands), lib=round(lib.get(mid, 0.0), 4),
                        branch='blind' if arm == 'a' else ('ice+gl' if has_i and has_g else ('ice' if has_i else 'gl'))))
    out.sort(key=lambda e: (-e['metric'], -e['second'], e['mid']))
    return out, st


def _c2_layer20(final, work, key, S, deadline):
    """Arm c: the agreement merge changed the leader and the final leader is not the pre-layer leader."""
    pre = _c2_lists(_c2o.path.join(work, 'submission_before_agree.csv'))
    post = _c2_lists(_c2o.path.join(work, 'submission_pre_overlay.csv'))
    st, out = _c2c.Counter(pre_file=int(bool(pre)), post_file=int(bool(post))), []
    N = [S.get(n) or {} for n in _C2_NEURAL]
    for mid, L in final.items():
        if _c2t.time() > deadline:
            raise _C2Abort('time guard in arm c')
        p, q = pre.get(mid), post.get(mid)
        if not p or not q or not L or p[0] == q[0]:
            continue
        st['r1_changed'] += 1
        kp, kq, kf = key(p[0]), key(q[0]), key(L[0])
        if kp is None or kq is None or kp == kq:
            st['same_key'] += 1
            continue
        st['switched'] += 1
        if kf is None or kf == kp or p[0] in _C2_BAD or L[0] in _C2_BAD:
            st['final_is_pre'] += 1
            continue
        N4 = [d.get(mid) or {} for d in N]
        rp, rf = [_c2_f(d.get(p[0])) for d in N4], [_c2_f(d.get(L[0])) for d in N4]
        both = [(x, y) for x, y in zip(rp, rf) if _c2m.isfinite(x) and _c2m.isfinite(y)]
        out.append(dict(mid=mid, lead=p[0], chal=L[0], final_is_agree=bool(kf == kq),
                        pre_rank_final=(L.index(p[0]) + 1) if p[0] in L[:25] else 0,
                        neural_scored=len(both), neural_for_pre=sum(x > y for x, y in both)))
    st['eligible'] = len(out)
    return out, st

_C2_I_POL = {'[M+H]+': 'pos', '[M-H]-': 'neg'}


def _c2_i_prep(mz, it, pmz):
    mz = _c2np.asarray(mz, float); it = _c2np.asarray(it, float); ok = (mz < pmz - 1.5) & (it > 0)
    mz, it = mz[ok], it[ok]
    if len(mz) == 0:
        return mz, it
    it = _c2np.sqrt(it / it.max()); o = _c2np.argsort(mz)
    return mz[o], it[o]


def _c2_i_merge(specs, pmz):   # sum of base-peak-normalised spectra on a 0.005 Da grid (the library sums three collision energies)
    acc = {}
    for mz, it in specs:
        mz = _c2np.asarray(mz, float); it = _c2np.asarray(it, float)
        if len(mz) == 0 or it.max() <= 0:
            continue
        for b, v in zip(_c2np.round(mz / 0.005).astype(_c2np.int64), it / it.max()):
            acc[b] = acc.get(b, 0.0) + float(v)
    if not acc:
        return _c2np.zeros(0), _c2np.zeros(0)
    b = _c2np.array(sorted(acc))
    return _c2_i_prep(b * 0.005, _c2np.array([acc[x] for x in b]), pmz)


def _c2_i_cos(qmz, qi, cmz, ci, tol=0.01):
    if len(qmz) == 0 or len(cmz) == 0:
        return 0.0
    j = _c2np.clip(_c2np.searchsorted(cmz, qmz), 1, len(cmz) - 1) if len(cmz) > 1 else _c2np.zeros(len(qmz), dtype=int)
    if len(cmz) > 1:
        j = _c2np.where(_c2np.abs(cmz[j - 1] - qmz) <= _c2np.abs(cmz[j] - qmz), j - 1, j)
    ok = _c2np.abs(cmz[j] - qmz) <= tol
    if not ok.any():
        return 0.0
    best = {}
    for jj, p in zip(j[ok], (qi * ci[j])[ok]):
        if p > best.get(jj, 0.0):
            best[jj] = p
    return float(sum(best.values()) / (_c2np.linalg.norm(qi) * _c2np.linalg.norm(ci) + 1e-12))


def _c2_i_library(g, wanted):
    '''In-silico spectra of the wanted keys only: {(key, polarity): [(mz, intensity), ...]} from the ISDB v5 npy library (LOTUS +
    Wikidata, CFM-ID 4.4.7 energySum; Zenodo 14887271, CC BY 4.0; arrays built by the casmi26-isdbw kernel); library keys are
    standard InChIKey-14; spectra without a fragment peak (below the library precursor - 1.5 Da) are skipped.'''
    import glob as _gl
    d = g.get('XI_ISDBW_DIR') or next(iter(sorted((_c2o.path.dirname(x) for x in _gl.glob('/kaggle/input/**/isdbw/nfrag.npy', recursive=True)), key=len)), None)
    if not d or not _c2o.path.isfile(_c2o.path.join(d, 'keys.npy')):
        raise RuntimeError('in-silico library not mounted')
    ld = lambda n, **k: _c2np.load(_c2o.path.join(d, n + '.npy'), **k)
    keys, pol, nfrag, off = ld('keys'), ld('pol'), ld('nfrag'), ld('off')
    mz, it = ld('mz', mmap_mode='r'), ld('it', mmap_mode='r')
    assert len(keys) == len(pol) == len(nfrag) == len(off) - 1 and off[-1] == len(mz) == len(it), 'library arrays inconsistent'
    wb = _c2np.array(sorted({k.encode() for k in wanted if k}), dtype='S14')
    rows = _c2np.flatnonzero(_c2np.isin(keys, wb) & (nfrag >= 1)) if len(wb) else _c2np.zeros(0, dtype=_c2np.int64)
    out = {}
    for r in rows:
        k, p = keys[r].decode(), ('pos' if int(pol[r]) == 1 else 'neg')
        out.setdefault((k, p), []).append((_c2np.asarray(mz[off[r]:off[r + 1]], float), _c2np.asarray(it[off[r]:off[r + 1]], float)))
    return out, len(keys)


_C2_I_SK = {}


def _c2_i_stdkey(s):            # standard InChIKey-14 of a SMILES (the library's key); None when RDKit cannot parse it
    if s not in _C2_I_SK:
        try:
            from rdkit import Chem as _Ch
            m = _Ch.MolFromSmiles(s) if s else None
            _C2_I_SK[s] = _Ch.MolToInchiKey(m)[:14] if m is not None else None
        except Exception:
            _C2_I_SK[s] = None
    return _C2_I_SK[s] or None


def _c2_i_queries(g, mids):
    """Per molecule: (polarity, precursor m/z, merged query spectrum) from its test spectra of the most frequent supported adduct."""
    p = g.get('XI_TEST_PATH') or _c2o.path.join(str(g['COMP']), 'test.parquet')
    te = _c2pd.read_parquet(p, columns=['molecule_id', 'adduct', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities'])
    te = te[te.adduct.isin(list(_C2_I_POL))]
    te['molecule_id'] = te.molecule_id.astype(str)
    out = {}
    for mid, d in te.groupby('molecule_id', sort=False):
        if mid not in mids:
            continue
        n = d.adduct.value_counts()
        a = max(_C2_I_POL, key=lambda x: int(n.get(x, 0)))                    # ties: [M+H]+
        d = d[d.adduct == a]
        pmz = float(_c2np.median(d.precursor_mz))
        q = _c2_i_merge(list(zip(d.ms2_mzs.values, d.ms2_normalized_intensities.values))[:8], pmz)
        out[mid] = (_C2_I_POL[a], pmz, q)
    return out


def _c2_irule(final, S, lib, guard, formula, key, deadline, skip, g):
    """ours (XI): in-silico + neural agreement rank-1 rule (frozen on the leak-free cohort, work/isdb/eval_isdb2.py rule A)."""
    N = [S.get(n) or {} for n in _C2_NEURAL]
    st, out, cand = _c2c.Counter(), [], {}
    for mid, L0 in final.items():
        if mid in skip:
            continue
        L = list(dict.fromkeys(L0[:25]))
        if len(L) < 2 or L[0] in _C2_BAD:
            continue
        st['lists'] += 1
        if guard is not None and lib.get(mid, 0.0) >= guard:
            st['lib_guarded'] += 1
            continue
        if not all(d.get(mid) for d in N):
            st['neural_missing'] += 1
            continue
        fl = formula(L[0])                                                    # cheap pre-filter (no metric keys yet): a same-formula candidate
        Zn = [_c2_z(L, d.get(mid) or {}) for d in N]                          # that enough neural scorers put above the leader must exist
        okc = {c for c in L[1:] if fl and c not in _C2_BAD and formula(c) == fl
               and sum(bool(_c2m.isfinite(z[c] - z[L[0]]) and z[c] > z[L[0]]) for z in Zn) >= C2_I_NPOS}
        if not okc:
            st['no_neural_challenger'] += 1
            continue
        cand[mid] = L
    Q = _c2_i_queries(g, set(cand))
    wanted = {k for mid in Q for s in cand[mid] for k in (key(s), _c2_i_stdkey(s))} - {None, ''}
    LIBR, n_lib = _c2_i_library(g, wanted)
    st['library_rows'] = n_lib; st['library_keys_hit'] = len({k for k, _ in LIBR})
    for mid, L in cand.items():
        if _c2t.time() > deadline:                                            # late session: the fires found so far are dropped, arm a stays
            raise TimeoutError('time guard in arm i')
        if mid not in Q:
            st['no_adduct'] += 1
            continue
        pol, pmz, q = Q[mid]
        if len(q[0]) == 0:
            st['no_query_peaks'] += 1
            continue
        cs = []
        for s in L:
            b = None
            for kk in dict.fromkeys((key(s), _c2_i_stdkey(s))):              # metric key or standard key
                for mz, it in LIBR.get((kk, pol), ()):
                    cm = _c2_i_prep(mz, it, pmz)
                    if len(cm[0]) == 0:                                       # no fragment below this precursor: no spectrum
                        continue
                    v = _c2_i_cos(q[0], q[1], *cm)
                    if b is None or v > b:
                        b = v
            cs.append(None if b is None else round(b, 4))                      # 4 decimals = the offline evaluation
        if all(v is None for v in cs):
            st['no_library_candidate'] += 1
            continue
        st['with_library_candidate'] += 1
        j = max(range(len(cs)), key=lambda i: (-1.0 if cs[i] is None else cs[i]))
        lead, c = L[0], L[j]
        if j == 0 or cs[j] is None or cs[j] < C2_I_COS:
            st['below_cos'] += 1
            continue
        if cs[0] is not None and cs[0] >= cs[j] - C2_I_MARGIN:
            st['leader_close'] += 1
            continue
        fl, kl = formula(lead), key(lead)
        if c in _C2_BAD or not fl or kl is None or formula(c) != fl or key(c) is None or key(c) == kl:
            st['not_isomer'] += 1
            continue
        if C2_I_MAXRANK is not None and j + 1 > C2_I_MAXRANK:                 # the challenger must already sit at rank <= k of the final list
            st['rank_rejected'] += 1
            continue
        Zn = [_c2_z(L, d.get(mid) or {}) for d in N]
        dz = [z[c] - z[lead] for z in Zn]
        npos = sum(bool(_c2m.isfinite(x) and x > 0) for x in dz)
        if npos < C2_I_NPOS:
            st['neural_disagree'] += 1
            continue
        st['eligible'] += 1
        out.append(dict(mid=mid, lead=lead, chal=c, rank=j + 1, metric=cs[j], second=(None if cs[0] is None else cs[0]), n_pos=npos,
                        lib=round(lib.get(mid, 0.0), 4), branch='i-' + pol))
    out.sort(key=lambda e: (-e['metric'], e['mid']))
    return out, st


def _c2_run(work='/kaggle/working', g=None):
    g = globals() if g is None else g
    rerun = bool(g.get('IS_RERUN'))
    t0 = _c2t.time()
    el = (t0 - float(g['NB_T0'])) / 3600
    sub_path = _c2o.path.join(work, 'submission.csv')
    sub = _c2pd.read_csv(sub_path, dtype=str, keep_default_na=False)
    assert list(sub.columns) == ['molecule_id', 'smiles'], list(sub.columns)
    ids = [str(m) for m in sub.molecule_id]
    audit = dict(arm=C2_ARM, rerun=rerun, session_h=round(el, 3), cap=C2_CAP, lib_guard=C2_LIB_GUARD, molecules=len(ids))
    picks, reason = {}, None
    try:
        assert C2_ARM in ('a', 'b', 'c'), C2_ARM
        if rerun and el > C2_START_MAX_H:
            raise _C2Abort(f'session {el:.2f} h > {C2_START_MAX_H} h')
        deadline = float(g['NB_T0']) + C2_ABORT_H * 3600 if rerun else float('inf')
        S = g.get('_C2_E160_STATE')
        if not isinstance(S, dict):
            raise RuntimeError('e160 state not exported (_C2_E160_STATE missing)')
        ea = S.get('_audit') or {}
        audit['e160'] = {k: ea.get(k) for k in ('status', 'n_v10_scored', 'n_v9_scored', 'n_cp_scored', 'n_v11_scored', 'n_ice_scored',
                                                'n_gl_scored', 'n_pos_fused', 'n_neg_fused', 'n_5p_reranked')}
        final = {m: [t for t in x.split(';') if t] for m, x in zip(ids, sub.smiles)}
        formula, key = _c2_chem()
        lib = _c2_libmax(work, g)
        guard = C2_LIB_GUARD if rerun else None                    # commit: the visible molecules are library-matched
        neural_ok = ea.get('status') == 'applied' and all(isinstance(S.get(n), dict) for n in _C2_NEURAL)
        fires, stats = {}, {}
        for arm in ('a', 'b', 'c'):
            try:
                if arm == 'c':
                    e, s = _c2_layer20(final, work, key, S, deadline)
                elif neural_ok:
                    e, s = _c2_neural(arm, final, S, lib, guard, formula, key, deadline)
                else:
                    raise RuntimeError(f"e160 member scores unusable (status {ea.get('status')!r})")
            except Exception as ex:
                if arm == C2_ARM or not rerun:
                    raise
                e, s = [], {'error': repr(ex)[:200]}                # another arm's failure: audit only
            fires[arm], stats[arm] = e[:C2_CAP], dict(s, eligible=len(e), fired=min(len(e), C2_CAP))
        try:
            wk = set(g['_weak_group'](work)) if callable(g.get('_weak_group')) else None
        except Exception as ex:
            if not rerun:
                raise
            wk = None
        bvt = _c2_lists(_c2o.path.join(work, 'submission_before_vt.csv'))
        sets = {a: {e['mid'] for e in fires[a]} for a in fires}
        audit.update(stats=stats, overlap=dict(ab=len(sets['a'] & sets['b']), ac=len(sets['a'] & sets['c']), bc=len(sets['b'] & sets['c'])))
        for a in fires:
            for e in fires[a]:
                e['weak'] = None if wk is None else e['mid'] in wk
                e['vt_new'] = [t for t in (e['lead'], e['chal']) if bvt and t not in (bvt.get(e['mid']) or [])]   # G10 (folded)
        sel = list(fires[C2_ARM])
        if C2_I_COS is not None and C2_ARM == 'a':                    # ours (XI): rule fires join arm a's (other lists only)
            try:
                il, is_ = _c2_irule(final, S, lib, guard, formula, key, deadline, {e['mid'] for e in sel}, g)
            except Exception as ex:                                   # the rule's failure or time guard: arm a alone (= XR5)
                if not rerun and not g.get('XI_SOFT'):
                    raise
                il, is_ = [], {'error': repr(ex)[:300]}
            il = il if C2_I_CAP is None else il[:C2_I_CAP]
            for e in il:
                e['weak'] = None if wk is None else e['mid'] in wk
                e['vt_new'] = [t for t in (e['lead'], e['chal']) if bvt and t not in (bvt.get(e['mid']) or [])]
            assert not ({e['mid'] for e in il} & {e['mid'] for e in sel}), 'arm a/i overlap'
            audit.update(i_cos=C2_I_COS, i_margin=C2_I_MARGIN, i_npos=C2_I_NPOS, i_cap=C2_I_CAP, i_maxrank=C2_I_MAXRANK, i_stats=dict(is_), fired_i=len(il),
                         fired_i_weak=sum(bool(e.get('weak')) for e in il), fired_i_vt_new=sum(bool(e.get('vt_new')) for e in il))
            print('[c2i]', _c2j.dumps({k: audit[k] for k in ('i_cos', 'i_margin', 'i_npos', 'i_cap', 'i_maxrank', 'i_stats', 'fired_i')}, default=str), flush=True)
            sel = sel + il
        audit['fired'] = [dict(e) for e in sel]
        audit['fired_weak'] = sum(bool(e.get('weak')) for e in sel)
        audit['fired_vt_new'] = sum(bool(e.get('vt_new')) for e in sel)
        if not sel:
            raise _C2Abort(f'arm {C2_ARM}: no molecule fired')
        for e in sel:
            assert e['lead'] != e['chal'] and key(e['lead']) != key(e['chal']) and not ({e['lead'], e['chal']} & _C2_BAD), e
            picks[e['mid']] = (e['lead'], e['chal'])
    except _C2Abort as ex:
        reason = str(ex)
    except Exception:
        if not rerun:
            raise
        reason = 'error: ' + _c2tb.format_exc()[-1500:]
    if reason is not None:
        picks = {}
    def _c2_swap(m, x):
        if m not in picks:
            return x
        L = [t for t in x.split(';') if t]
        lead, chal = picks[m]
        assert L and L[0] == lead and chal in L[1:], (m, lead, chal)
        return ';'.join([chal, lead] + [t for t in L[1:] if t != chal])
    out = [_c2_swap(m, x) for m, x in zip(ids, sub.smiles)]
    res = sub.assign(smiles=out)
    assert len(res) == len(sub) and list(res.molecule_id) == list(sub.molecule_id)
    for _a, _b in zip(sub.smiles, res.smiles):                      # every row: same members (multiset)
        _la, _lb = _a.split(';'), _b.split(';')
        assert _c2c.Counter(_la) == _c2c.Counter(_lb), (_a[:80], _b[:80])
        if _a != _b:                                                # changed rows: no duplicate, no empty token
            assert len(set(_lb)) == len(_lb) and all(_lb), _b[:80]
    audit['changed'] = int(sum(a != b for a, b in zip(sub.smiles, res.smiles)))
    assert audit['changed'] == len(picks), (audit['changed'], len(picks))
    audit.update(written=len(picks), fallback_unchanged=reason is not None, reason=reason, seconds=round(_c2t.time() - t0, 1))
    _c2j.dump(audit, open(_c2o.path.join(work, f'c2{C2_ARM}_real_audit.json'), 'w'), indent=1, default=str)
    if not rerun:
        res.to_csv(_c2o.path.join(work, 'c2_real_dryrun.csv'), index=False)
        print(f'[c2{C2_ARM}] commit dry run ok (submission.csv unchanged): would fire {len(picks)} | reason {reason} | '
              f'{_c2j.dumps({k: audit[k] for k in audit if k != "fired"}, default=str)}', flush=True)
        return audit
    if not picks:                                                  # nothing fired: the parent's file stays byte-identical
        print(f'[c2{C2_ARM}] NO CHANGE (list kept): {reason}', flush=True)
        return audit
    sub.to_csv(_c2o.path.join(work, 'submission_pre_c2probe.csv'), index=False)
    tmp = sub_path + '.c2_tmp'
    res.to_csv(tmp, index=False)
    assert _c2pd.read_csv(tmp, dtype=str, keep_default_na=False).equals(res)
    _c2o.replace(tmp, sub_path)
    if reason is not None:
        print(f'[c2{C2_ARM}] NO CHANGE (list kept): {reason}', flush=True)
    print(f'[c2{C2_ARM}] swap written: fires {len(picks)} | {_c2j.dumps({k: audit[k] for k in audit if k != "fired"}, default=str)}', flush=True)
    for e in audit.get('fired', []):
        print('[c2%s]' % C2_ARM, _c2j.dumps(e, default=str), flush=True)
    return audit

# ===== ours (XF, 12-13): FIORA forward-model rank-1 rule, runs after the C2 cell's swap; reads and rewrites submission.csv =====
# FIORA OS v1.0.0 (BAMeScience/fiora, MIT; weights trained on MSnLib v7, CC BY 4.0; no NIST; dataset ahmedberatozer/casmi26-fiora-os-v1)
# predicts an MS/MS spectrum for a candidate; score = mean weighted entropy similarity to the molecule's test spectra (that dataset's
# scorer/fiora_score.py, on CPU). Rule (frozen on cohort C, work/fiora/fio_expected.py): the challenger is a candidate at rank
# 2..FIO_MAXRANK of the final list with the leader's formula and another metric key, that all FIO_NPOS neural scorers (V10, V9, CP, V11)
# score above the leader and whose FIORA score is >= the leader's + FIO_MARGIN (the leader must have a FIORA score); the best FIORA score
# wins and takes rank 1, the leader goes to rank 2. Library-matched lists are skipped; at most FIO_CAP lists (by margin).
# Offline (516 unseen-by-FPNet train molecules, XIW3 order): 30 fires, 20 up / 1 down / 9 neutral; on the 204 molecules FIORA never saw
# (no pluskal_ms2 = MSnLib spectra): 8 fires, 7 up / 0 down. Any error / time guard / no fire: submission.csv stays as the C2 cell wrote it.
FIO_MARGIN = 0.1
FIO_NPOS = 4
FIO_MAXRANK = 3
FIO_CAP = 30
FIO_GAP3 = None              # GPT's F3 variant: a rank-2 challenger must also beat the rank-3 candidate's FIORA score by this (None = off)
FIO_W2 = (0.0,40)
                             # top cap2 by margin, chosen on the same scores) on lists the main rule did not take (None = off)
FIO_EV_FALLBACK = 35.0       # spectra without a usable collision energy get this one condition (as in the cohort run)
FIO_MAX_SPECTRA = 8
FIO_START_MAX_H = 8.60       # session hours: later -> list kept unchanged
FIO_ABORT_H = 8.85
_FIO_ADDUCTS = ('[M+H]+', '[M-H]-')
_FIO = {}


def _fio_setup(g):
    """The dataset's fiora_score module with the model loaded on CPU (same construction as its setup(), pure-python wheels only)."""
    if _FIO:
        return _FIO['fs']
    import glob as _gl, subprocess as _sp, sys as _sys, types as _ty, warnings as _wr
    st = g.get('FIO_STATE') or sorted(_gl.glob('/kaggle/input/**/fiora_OS_v1.0.0_state.pt', recursive=True), key=len)
    st = st if isinstance(st, str) else (st[0] if st else None)
    if not st:
        raise RuntimeError('FIORA weights not mounted')
    root = _c2o.path.dirname(_c2o.path.dirname(st))
    whls = [w for w in sorted(_gl.glob(_c2o.path.join(root, '**', '*.whl'), recursive=True)) if 'none-any' in w]
    try:
        import torch_geometric  # noqa: F401
        whls = [w for w in whls if 'torch_geometric' not in w]
    except ImportError:
        pass
    site = '/tmp/fiora_site'
    _c2o.makedirs(site, exist_ok=True)
    r = _sp.run([_sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', '--target', site] + whls, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError('FIORA wheels: ' + r.stderr[-300:])
    if site not in _sys.path:
        _sys.path.append(site)
    fm = _gl.glob(_c2o.path.join(root, '**', 'fiora', 'GNN', 'FioraModel.py'), recursive=True)[0]
    for p in (_c2o.path.dirname(_c2o.path.dirname(_c2o.path.dirname(fm))),
              _c2o.path.dirname(_gl.glob(_c2o.path.join(root, '**', 'scorer', 'fiora_score.py'), recursive=True)[0])):
        if p not in _sys.path:
            _sys.path.insert(0, p)
    _wr.filterwarnings('ignore')
    try:
        import fastobo  # noqa: F401   (cp312-only wheel; needed by FIORA's plotting import only)
    except ImportError:
        _sys.modules['fastobo'] = _ty.ModuleType('fastobo')
    import torch, torch_geometric  # noqa: F401,F811
    import fiora_score as fs
    from fiora.GNN.FioraModel import FioraModel
    from fiora.MS.SimulationFramework import SimulationFramework
    from fiora.GNN.AtomFeatureEncoder import AtomFeatureEncoder
    from fiora.GNN.BondFeatureEncoder import BondFeatureEncoder
    from fiora.GNN.CovariateFeatureEncoder import CovariateFeatureEncoder
    from fiora.MOL.Metabolite import Metabolite
    model = FioraModel.load_from_state_dict(st.replace('_state.pt', '.pt')).eval().to('cpu')
    params = model.model_params
    assert params.get('version') == 'FIORA OS v1.0.0' and params.get('training_library') == 'MSnLib v7', params.get('version')
    sets = params.get('setup_features_categorical_set')
    se = CovariateFeatureEncoder(feature_list=['collision_energy', 'molecular_weight', 'precursor_mode', 'instrument', 'element_composition'], sets_overwrite=sets)
    re_ = CovariateFeatureEncoder(feature_list=['molecular_weight', 'precursor_mode', 'instrument'], sets_overwrite=sets)
    se.normalize_features['collision_energy']['max'] = 100.0
    se.normalize_features['molecular_weight']['max'] = 1000.0
    re_.normalize_features['molecular_weight']['max'] = 1000.0
    fs._S.update(torch=torch, model=model, sim=SimulationFramework(None, dev='cpu'), Metabolite=Metabolite,
                 node=AtomFeatureEncoder(feature_list=['symbol', 'num_hydrogen', 'ring_type']),
                 bond=BondFeatureEncoder(feature_list=['bond_type', 'ring_type']), setup_enc=se, rt_enc=re_)
    if not getattr(fs, '_fio_ev_patched', False):
        _ev = fs.energy_ev
        fs.energy_ev = lambda v: _ev(v) or FIO_EV_FALLBACK
        fs._fio_ev_patched = True
    _FIO['fs'] = fs
    return fs


def _fio_queries(g, mids):
    """Rows of the test spectra used per molecule: the supported adduct with more spectra (timsTOF rows first; ties [M+H]+), first 8."""
    p = g.get('XI_TEST_PATH') or _c2o.path.join(str(g['COMP']), 'test.parquet')
    te = _c2pd.read_parquet(p)
    need = ['molecule_id', 'adduct', 'precursor_mz', 'collision_energy_ev', 'ms2_mzs', 'ms2_normalized_intensities']
    assert all(c in te.columns for c in need), [c for c in need if c not in te.columns]
    te = te[te.adduct.isin(list(_FIO_ADDUCTS))].copy()
    te['molecule_id'] = te.molecule_id.astype(str)
    rows = []
    for mid, d in te.groupby('molecule_id', sort=False):
        if mid not in mids:
            continue
        best = None
        for a in _FIO_ADDUCTS:
            da = d[d.adduct == a]
            if not len(da):
                continue
            dt = da[da.instrument_type == 'timsTOF'] if 'instrument_type' in da.columns else da
            use = dt if len(dt) else da
            k = (int(len(dt) > 0), min(len(use), FIO_MAX_SPECTRA))
            if best is None or k > best[0]:
                best = (k, a, use)
        if best is None:
            continue
        for r in best[2].head(FIO_MAX_SPECTRA).itertuples():
            rows.append(dict(molecule_id=mid, adduct=best[1], precursor_mz=float(r.precursor_mz), collision_energy_ev=r.collision_energy_ev,
                             ms2_mzs=r.ms2_mzs, ms2_normalized_intensities=r.ms2_normalized_intensities))
    return _c2pd.DataFrame(rows, columns=need)


def _fio_select(final, S, lib, guard, formula, key, deadline, g):
    N = [S.get(n) or {} for n in _C2_NEURAL]
    st, cand = _c2c.Counter(), {}
    for mid, L0 in final.items():
        L = list(dict.fromkeys(L0[:25]))
        if len(L) < 2 or L[0] in _C2_BAD:
            continue
        st['lists'] += 1
        if guard is not None and lib.get(mid, 0.0) >= guard:
            st['lib_guarded'] += 1
            continue
        lead = L[0]
        fl, kl = formula(lead), key(lead)
        if not fl or kl is None:
            st['leader_unparsed'] += 1
            continue
        ch = []
        for c in L[1:FIO_MAXRANK]:
            if c in _C2_BAD or formula(c) != fl or key(c) is None or key(c) == kl:
                continue
            v = 0
            for d in N:
                a, b = _c2_f((d.get(mid) or {}).get(c)), _c2_f((d.get(mid) or {}).get(lead))
                v += bool(_c2m.isfinite(a) and _c2m.isfinite(b) and a > b)
            if v >= FIO_NPOS:
                ch.append(c)
        if not ch:
            st['no_neural_challenger'] += 1
            continue
        extra = [L[2]] if (FIO_GAP3 is not None and len(L) > 2 and L[1] in ch and L[2] not in ch and L[2] not in _C2_BAD) else []
        cand[mid] = (L, [lead] + ch, extra)
    st['prefiltered'] = len(cand)
    if not cand:
        return [], st
    t1 = _c2t.time()
    Q = _fio_queries(g, set(cand))
    st['query_rows'] = len(Q); st['with_query'] = int(Q.molecule_id.nunique()) if len(Q) else 0
    qm = set(Q.molecule_id) if len(Q) else set()
    C = {mid: v[1] + v[2] for mid, v in cand.items() if mid in qm}
    if not C:
        return [], st
    scorer = g.get('FIO_SCORER')
    if scorer is None:
        fs = _fio_setup(g)
        st['setup_s'] = round(_c2t.time() - t1, 1); t1 = _c2t.time()
        res = fs.score_candidates(Q, C, max_cands=100000, log_every=10 ** 9, deadline=deadline, checkpoint_path=None)
        fst = getattr(fs.score_candidates, 'last_stats', {}) or {}
        st['predictions'] = fst.get('predictions'); st['valid_scores'] = fst.get('valid_scores'); st['fiora_errors'] = len(fst.get('errors') or [])
        if fst.get('timed_out'):
            raise TimeoutError('time guard in FIORA scoring')
    else:
        res = scorer(Q, C)
    st['score_s'] = round(_c2t.time() - t1, 1)
    out, out2 = [], []
    for mid, cs in C.items():
        if _c2t.time() > deadline:
            raise TimeoutError('time guard in the FIORA rule')
        L, lead = cand[mid][0], cs[0]
        r = res.get(mid) or {}
        f0 = r.get(lead)
        if f0 is None:
            st['leader_unscored'] += 1
            continue
        if FIO_W2 is not None and L[1] in cand[mid][1][1:] and r.get(L[1]) is not None and r.get(L[1]) - f0 >= FIO_W2[0]:
            out2.append(dict(mid=mid, lead=lead, chal=L[1], rank=2, f_lead=round(float(f0), 6), f_chal=round(float(r.get(L[1])), 6),
                             margin=round(float(r.get(L[1]) - f0), 6), lib=round(lib.get(mid, 0.0), 4), tier='w2'))
        best = None
        for c in cand[mid][1][1:]:
            fc = r.get(c)
            if fc is None or fc - f0 < FIO_MARGIN:
                continue
            if FIO_GAP3 is not None and c == L[1] and len(L) > 2 and r.get(L[2]) is not None and fc - r.get(L[2]) < FIO_GAP3:
                st['gap3_rejected'] += 1
                continue
            if best is None or fc > best[1]:
                best = (c, fc)
        if best is None:
            st['below_margin'] += 1
            continue
        st['eligible'] += 1
        out.append(dict(mid=mid, lead=lead, chal=best[0], rank=L.index(best[0]) + 1, f_lead=round(float(f0), 6), f_chal=round(float(best[1]), 6),
                        margin=round(float(best[1] - f0), 6), lib=round(lib.get(mid, 0.0), 4)))
    out.sort(key=lambda e: (-e['margin'], e['mid']))
    if FIO_W2 is not None:
        out2.sort(key=lambda e: (-e['margin'], e['mid']))
        st['w2_eligible'] = len(out2)
        g['_FIO_W2_SEL'] = out2[:FIO_W2[1]]
    return out, st


def _fio_run(work='/kaggle/working', g=None):
    g = globals() if g is None else g
    rerun = bool(g.get('IS_RERUN'))
    t0 = _c2t.time()
    el = (t0 - float(g['NB_T0'])) / 3600
    sub_path = _c2o.path.join(work, 'submission.csv')
    sub = _c2pd.read_csv(sub_path, dtype=str, keep_default_na=False)
    assert list(sub.columns) == ['molecule_id', 'smiles'], list(sub.columns)
    ids = [str(m) for m in sub.molecule_id]
    audit = dict(rule='fiora', rerun=rerun, session_h=round(el, 3), margin=FIO_MARGIN, npos=FIO_NPOS, maxrank=FIO_MAXRANK, cap=FIO_CAP, gap3=FIO_GAP3, molecules=len(ids))
    picks, reason = {}, None
    try:
        if rerun and el > FIO_START_MAX_H:
            raise _C2Abort(f'session {el:.2f} h > {FIO_START_MAX_H} h')
        deadline = float(g['NB_T0']) + FIO_ABORT_H * 3600 if rerun else float('inf')
        S = g.get('_C2_E160_STATE')
        if not isinstance(S, dict) or not all(isinstance(S.get(n), dict) for n in _C2_NEURAL):
            raise RuntimeError('e160 neural member scores missing')
        final = {m: [t for t in x.split(';') if t] for m, x in zip(ids, sub.smiles)}
        formula, key = _c2_chem()
        lib = _c2_libmax(work, g)
        guard = C2_LIB_GUARD if rerun else None
        g.pop('_FIO_W2_SEL', None)
        el_, st = _fio_select(final, S, lib, guard, formula, key, deadline, g)
        audit.update(stats=dict(st), eligible=len(el_))
        sel = el_ if FIO_CAP is None else el_[:FIO_CAP]
        if FIO_W2 is not None:
            taken = {e['mid'] for e in sel}
            add = [e for e in g.get('_FIO_W2_SEL') or [] if e['mid'] not in taken]
            audit['w2'] = list(FIO_W2); audit['w2_added'] = len(add)
            sel = sel + add
        audit['fired'] = [dict(e) for e in sel]
        if not sel:
            raise _C2Abort('fiora rule: no molecule fired')
        for e in sel:
            assert e['lead'] != e['chal'] and key(e['lead']) != key(e['chal']) and not ({e['lead'], e['chal']} & _C2_BAD), e
            picks[e['mid']] = (e['lead'], e['chal'])
    except _C2Abort as ex:
        reason = str(ex)
    except Exception:
        if not rerun and not g.get('XI_SOFT'):
            raise
        reason = 'error: ' + _c2tb.format_exc()[-1500:]
    if reason is not None:
        picks = {}

    def _swap(m, x):
        if m not in picks:
            return x
        L = [t for t in x.split(';') if t]
        lead, chal = picks[m]
        assert L and L[0] == lead and chal in L[1:], (m, lead, chal)
        return ';'.join([chal, lead] + [t for t in L[1:] if t != chal])
    res = sub.assign(smiles=[_swap(m, x) for m, x in zip(ids, sub.smiles)])
    assert len(res) == len(sub) and list(res.molecule_id) == list(sub.molecule_id)
    for _a, _b in zip(sub.smiles, res.smiles):
        _la, _lb = _a.split(';'), _b.split(';')
        assert _c2c.Counter(_la) == _c2c.Counter(_lb), (_a[:80], _b[:80])
        if _a != _b:
            assert len(set(_lb)) == len(_lb) and all(_lb), _b[:80]
    audit['changed'] = int(sum(a != b for a, b in zip(sub.smiles, res.smiles)))
    assert audit['changed'] == len(picks), (audit['changed'], len(picks))
    audit.update(written=len(picks), fallback_unchanged=reason is not None, reason=reason, seconds=round(_c2t.time() - t0, 1))
    _c2j.dump(audit, open(_c2o.path.join(work, 'fio_audit.json'), 'w'), indent=1, default=str)
    if not rerun:
        res.to_csv(_c2o.path.join(work, 'fio_dryrun.csv'), index=False)
        print(f'[fio] commit dry run ok (submission.csv unchanged): would fire {len(picks)} | reason {reason}', flush=True)
        return audit
    if not picks:
        print(f'[fio] NO CHANGE (list kept): {reason}', flush=True)
        return audit
    sub.to_csv(_c2o.path.join(work, 'submission_pre_fio.csv'), index=False)
    tmp = sub_path + '.fio_tmp'
    res.to_csv(tmp, index=False)
    assert _c2pd.read_csv(tmp, dtype=str, keep_default_na=False).equals(res)
    _c2o.replace(tmp, sub_path)
    print(f'[fio] swap written: fires {len(picks)} | {_c2j.dumps({k: audit[k] for k in audit if k != "fired"}, default=str)}', flush=True)
    for e in audit.get('fired', []):
        print('[fio]', _c2j.dumps(e, default=str), flush=True)
    return audit

# ours (XW): FIORA per-group rules block stored lzma + base85 (Kaggle 1 MB source limit); sha256 of the source cbcf50cf6b6a8cb821c3984bf5579a0216d6302898e299244bf63c01fd13a546
exec(compile(__import__('lzma').decompress(__import__('base64').b85decode('{Wp48S^xk9=GL@E0stWa8~^|S5YJf5;4O3z>0JO3hy*v}28p!hdkXOAod!I1{wW~)k!(DcUDkpu`flvY#Hw!t5yC6PAQ)<+e&mSCWI34+c@ZD${5cMeFA{y6!kZg(7B&DhyT$Vu6Hj*rN(@hZZs3g&&`%#Hja>h3!jv$yB^Wb9@Hy7;&G<{S{Up0N!#&|lUrbWz;_Q1kH9Rz&lJN3{yE?oi%j8TE%IAlATuL*b4pxOdzR65Y%gLWcrV0!FVm}@7PAxxO<g!aYcn}%?P<Xi>zvPQkj8}H0v?W~NWX`kXG%0fAqFWGg(?*#i-@5Yyz7SYV=1Fq>aU}epc-)99Jv?Iz>zOV1xo2<sAUO<PeHI?B1{jcC(<edOmAdjUYr9FvJ4nj&@2Mv?MrX6TmDZuZ5;gS4(c@!T$>zjaTu}N={~UAX+L2jS<_`meE@zegpE2?i(7$y2z3_I#Yez+U<-~R(tP7MOkYIDdk=Eq}++T?bDZ0}85Fsvb6?j=Z*<vepyjsta-t`IZ`4}Y;c4-aPg97ips_GOY3_(FG&%Wh|m#*th9w}*ZlaHv|GI_MOX%~_EFEW)0%vRNJ^z=7|cqz=XSJh$Y=cu56SWZBIHX;GCJ9@RHfR;Iz-`HiaTt^W<YF2CL0iPC_y)4t(;~Wj~d!!b>G5XWQaoq5vpbV(CX@^d0vVk9fTB-kvbJ|`+-pOBBkBLykiN9${lx-mt(A_$v^N+9^!O7nzP8kmNikJ`>pPymD8Nnfx8AKAIOl4T*PcxB`0ep9d5;JJV6LWd@^io0)*um&b$c{2XvLI!b_T6WWpMC@Su{B`5c|0f7?%tK4UELJS`IhpBX#*PCO{p?d>f<4ggQZzWl#1>H;krdpy1)p0o&kmIzqVRgS=}Z8hIq{XSo(0xFqSLe`#_3Z4QKa-8+9fQOdz;UfDwu>J814M8IVcNCFEcnLL7<72|#h$)T}wSzs0vL+)ak#BR6NZ2h3F9CHhI0%f<c5-6SigkP5qG=cQj2DS2We3rOuVr}S{`M8QA%Z$&L)$k^`NaG8f%_Sm^+1=fERxhXafRm$zGpihGY_SaQe4ZCdizEFyMmeJFJom}iWJ69^G&qz^c%PZ~xcb@-fnDLa;ve%Sn``U8B5vvFqtpZJr+uMr`<H#?=2`3@MrJx!~?Yqam%aeYTm>~fl8KYmnfa}ir=hnWmq6iW`AsXh|XYFe({hewL{7*&C{=%@>PYWubHAY94$aO?lK~PwgG82EFjkzR(6S(plSLil?4dcfT={PkLcf)3!O<~)cS(FoN+*+>3Qn+)k?`EPLHzJV(p;%Zp%9pc(X*f~T{cnn$Ti{&Jy|1<@Srm9_!aaMJ@%dxd*HEV7V}SUrAt4L>Oe)on^J^Q5eYC%DvfUf+y~)%a)`@`xA}z#+A%O(3xYzySTmc7Fi~|q*(7@(yGB%)T9MLaiA*JFpsZ0#iNms&09ZracRlG+C;9Wlb;QR&>yXV@%^i4niB-I$kYC1JQ?b&=Vy;yvp&X64-p1TOI1K_H%UC7e5cMU%jNSETu()t`FKM<ca!+By(7DnawG~VycocNhMJs-yoJmb8O>ZYamtE!B0#tTVWvL8J4l2Oy7<Ji-#TCDZUVseuDe?|`$Sp`eKvI}G7?ML0*`M?O1*1p=g#ozg3U-T1(IrbK<uk%}2-#?0^j{~^U+V8`b?=cM>5;+EMt!hiyjc2HEe-m0S+8#TCmpEkBAm$G63#wt=!|D4TDGuJFP9;^Ig?$Xa1uq(qylZ<&oalh!>ScViNIJon(2`5w)Ebu_fMidqpZI>9+h~zwaguiG^BYHxMB(|=fezgM;c>)}GeReX*sefy2_tbpQElZhV|i4w1rj|Jd~AZ1u|`7n^-B>^l*LznKLkz7lWfnJj%tR{3IF9e+a3jRBn<+C_Z(fy?BE43UZ)zZTSUiqz<{k_wA?FzmEC=1c5?l!vr9l#k3TZsYmq-|`xYZ4n&x5Xi8NgfEl95nCx;xwmL@9#Ule&YN-HfSmp4^0M_{C<G4&iKyHJVTvdMSrLqjt?RJCy@Oxr#HJajVp4{}AheQ90m?+oI;`d!&F(L|gcoQxcNjPQNqc>H<frbl$5?Qt7>2WtV-sRa)6%$~TE^INw@;fS9TwbpEor5_boJx{k3KePTU-EZa(1AFLiGAp$3mMMX)E3{WxAnOT3%yO2N0SY?`HOfytx}UqEc}BOaEFV5ZS>|(r4(m*>n^<na8Zig=b>km^j>`c`h)?m{a(|EUMZSJH+m8<m%|t{m92UhmgQmdMXQT7M54>3gVoz5X)Nbpq7EzV%Mf&84^xwgGVY5QH_f<0~U}Xg<1)>|r4$!!TiTkIp#Chb<u?0}Tt@WxOJ3xYFW^g?8*WokPB5E3P!di5c=@L)qtxwkZ2))T`5Nhh9Lpl^|%!3DCI7Q{=xS#dCd#q>)&tZg54xsaf3{YMaI&c}q8O-8d^BE(>Qj!Wl>*(bo&Hqpj5}@%RZfh+7unlRftbEWy%#e}QJ&Cnl@i4<fqx!qiKyj(_EA8IkVvR=g7TRlK{%XxL8GCO+zG4aE3zYGAUnqlsu5=LEqZVZB|I@Xq$t}^rNY(H(GVlM!&)S2|2MFF4mp~GXp*%1FZ}>{%(ld0<jpP%9i}BJLB~pPnV~4$}?sg#<n_@_9>t#!2N#v{ic<%_qdyp#56xen!{Xo6}{}&Iw21YyK=1siOql9kB5VsLEen<9r_A_)ij>N)-6OvD~{AdZ2z0KS^CJf41uQ2;dn*ci1rg7kIIlwg-=^JktZgkqLfkaviXq@_-z(St?+<3S$D2h?@B|#sji_<9itq6l`gR}1tCTKootGl;Zs_z5p7vK(wztTT0Pz!$d5lAb#v4kbTG{_Sg>22)ZJvms2DqL&29t2N;SK*0+YHy!bj(fB+OQCK%=~v8|!}UT!Q^u7T`TOCa8N8YT@v;j3Oi*RU&;Z7^v?_&w1K?$7Ge}BV_Z$olYVcaACD8{Obd2$2%q|gxuul--icfH$wsmc-b`Fvtph}aveEXn}%GeyR#^|>U--r);yyyRZImR?p^k3ywk%~SX6G8T%Xi%f&5t70|3ogH^_cx<N=xF5mZdFVkm2MYsI~PfgF4|<4Pc{HaDCKJSlvY9lro<l?>p*-Snrr^wbyCl{-a2Fcon*e}a84~C0<M&nI^$GxT(wM=4~7Bu)<?JDsA;n&gjEdA)?7E#nz^2oKN@3zyVRxuJN{>0dToR$XBl0xa!|ByR~rJW4h16DJ%ME|Av&6qgEgH5LFqR*>f$TTq9wl!dPijAXV?snWU!Hq0FkHEyDp@!95#w)gjYG)DOpxt2$UHs-z*LFZJUc~h@?9Klj8wIiZ<Y-etncXwq)B@A2YMliy}&$P9W0#SM!chRM3&M`E$940(Hg*LE-r5v5c_t8g4aalyi4R^gAUNMF3?39n|>D8CbkN)HRW*VgKlKX@|_D^m%sI7I?kFrE~_>yf(sGXG29_m)m{#C7slDwJ2f4mZPfLlQKc=yeF?Tl5|EY(8A6cc-d2ooWZiwUL8?ke^(>9xWyyp|A4>Np1Ao=l1oe+s!ODjVEZUVi?bWjYhZL`et<w%X~(?NLGzybN?3LLClXBCq_0;B9k8skdKEE>H9V}8YWrsnkJlz>5(-i}x{%I7xE38`8}4KL!yQ^P6f|eGgD#@vnr0lX8X7H^mEI#)dC2|1Oj6$nd0gyMSA7700qc4mXchH06Bn`wx|UKy>@J_fvqS~<SuM}zw0$v3IALl764?s`>O1rf()(M(_%|FG<bM88TbAoho*=~+I6Whd;#?fR|Fq5d)*9vz*un+BxJ9kQVqlZ!>!+oZDd0H}jvTjjhX5!Rtot!+4Z;|n&nlyT&wM8q<fvKEp{@%sy-7go;6)9ukbsVYYAKBpL?J%C`fsteKP#UWo8KoXHl|-Vg~qu6b3KI>Wm&B%^<mb|oL+0dj9@+*n{Azj!#i|b|L#8=slBFC@XbwMeai(E+O!oIpPWI3j;b{rmH$If(qe~v5__+T&Exubgx6e&J{YAu97NQ1OgJygHF4xLH<DbTjp)L<k(K(51@J_hHi*TUQK){-AXH||oFE~7Jt%szPDq^R;Th2t*Z_bPAm&BfX~n<BF`NQ&WOEAv53TP4>@4ex&SRGGvNBHJ-6>rN_&VE<2b!>MDuVD>M{{h2MKsWMOo%dJ3}j2;Yr~cLWKvMbW3PC`EgXb=?`mlJB&TbvG+(R|=X7R$Gw=47yv@m-d&mHjI%J!CGull2qMpoTk@D<DsgBW!%hH=Ea&?bMa~txCz{4I|@1S~D3VZM3t)VK5C_HnJC5}&E9L(^h?bR6Z&{He9NDeR!j|D=@RasYd;%{WTc&_kOafn7y`#25}{BU4;RDFG%D1FZ(ChUTUtTH*z`VVX}-OoFYsmXd0IB>XSWs4iBy@q5X;*A>~A!pz9U#5vo+oJSpEM+zH)c7k-AmL0K{hPEkZtVFv!8wXxi@H*l>7q(&0KJ9ZdvXy6$h+2koH{0t^-5?Q9~XLwM8h1D-&=F|hX|xDW+vSI9yXw0rBek`PW+Vx;HUp}?VAs)r}R_b)4s!Mqh_=w-u>BDBTWN{q!cU(VRK^h4PJ4vfdi5B8TxD#?akukplCJXJ4h}qE2xu5f42p7;VYfOTB(xr78t<JYsDg7?r#$^<VL7bHGcme>vv|b|H!9W6au;yeOnEk->iGr7U~)Y6N@Cm_K0(7$|JFoDt~2-&#TgfmFnmQT`srf28QyC9gD7cXmSjl9Ka<p&{EtRd(V~L9*!rgtoT<B?uEckz*ZjnD)Hs@$m%?GE(A&FjpCN`IPBj-`3{NNFNG78u_sff))oA4!(+|HPZ635SK#&mPhK7Vq4pttm|#|yL-Cm9RPGF}x#>m_7NR1_0;#N;71~Yc=Cl)7z{$|H9CfcSU>GM&fzdp9oyGGY#^*Lz&(TSHr>Pt}*l!X;7<v|eoT|(`yFT`h|DjirPQSbkmVuk`<B^2HnZ&#z*%l?r$VQ_V+=vgG75@T);qM&=rFdF-u?eLE`zDv=ggHOozQm%mMglqR!5U?o6HF8APk=SJ?%hRyh6r{l(8aa#HrCM19gTWkcr2B1E(VywNF|r~;(pG@WHEBd#H*hP*d(hJ{nTU;*+vuQMTxf-g!fLf3Hx<0A*!NFd08~aWRR0PhWAJm%AXb@4R+{9>um(o|GZb5`MELkdIE6R`0j=oPQ{>2nyiAKCcCI>*1yPMm12j6N@p+9(<koTU>x?<hiYAh&|YQOoc*}`m?HCT9x`b1uTu#K(4EVXKLKvH*n|g5BA&S217^#FZ)Nko9s}KgO4Snm9VkHqe2-d3q6yQn21o>x`oOld(af*Cxu%;@rkpG(UR`nSJHT{|RR9zVBer=!SG5w>5-JD{AidqQXHtx&l{qsZ6wvDK!U{ESMyxvz@;}0uMsMw)qocFC7X%(g`RwO(*236fzfNTq7M!LlpI#DOyoo`Ao^g!hE@KnNghkMY#ZFIeB4f}xf6Rzzd>)aXw*-If(Nl;@8?QQy1y!XIe3RgoO&WmbVm0rN>X9E12?CXDLae;B00000$n3(Eup=wL00D&}^;!S`Az-@ZvBYQl0ssI200dcD')).decode(), 'fg_block', 'exec'))

if __name__ != 'c2_test':
    try:
        _c2_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[c2] unexpected error: submission.csv left as the 0.527 wrote it', flush=True)
    try:                                                              # ours (XF): FIORA rule after the swap; own fallback
        _fio_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[fio] unexpected error: submission.csv left as the C2 cell wrote it', flush=True)
    try:                                                              # ours (XW): FIORA per-group rules after the FIORA rule; own fallback
        _fg_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[fg] unexpected error: submission.csv left as the FIORA step wrote it', flush=True)
