# ours (XT, 12-14): XFL + tims-ICE triple-agreement rank-1 rule (npos 3, maxrank 3, cap 30) after FIORA.
# ours (XL, 12-14): XF3 + extra experimental reference-library overlay (t1 0.85, t2 0.75, kmin 6, cap 20), last step.
# ours (XF, 12-13): XIW3 + FIORA forward-model rank-1 rule (margin 0.1, neural 4/4, maxrank 3, cap 30, gap3 None) after the swap. Everything above the FIORA block = XIW3.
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
    out = []
    for mid, cs in C.items():
        if _c2t.time() > deadline:
            raise TimeoutError('time guard in the FIORA rule')
        L, lead = cand[mid][0], cs[0]
        r = res.get(mid) or {}
        f0 = r.get(lead)
        if f0 is None:
            st['leader_unscored'] += 1
            continue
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
        el_, st = _fio_select(final, S, lib, guard, formula, key, deadline, g)
        audit.update(stats=dict(st), eligible=len(el_))
        sel = el_ if FIO_CAP is None else el_[:FIO_CAP]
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

# ours (XL): the overlay block is stored lzma + base85 to keep the notebook under Kaggle's 1 MB source limit; sha256 of the source 1be3430a8012d5d024f9213f6a62217d37fe3e06dcf863344ef0b31ede82c549
exec(compile(__import__('lzma').decompress(__import__('base64').b85decode('{Wp48S^xk9=GL@E0stWa8~^|S5YJf5;4AhKFI@l;hy*v}28p!hdkXOAn{4ro1$Q|~Zf-<mzH?TiLih1Rfl#a#3zcxoNvuB6)z3N_PL~%*UM8Ur9NJ~_fyq~JsKA!Q{XetoxT$g{!@E+EJlV!y39>aFg@#uR`lGLqh@R4_1R{}*%nC{-P1iX0?k?S-2GBVXaJg8Oh!{wk(ph?ZdQX4Ju*g4^Go)#ARZw42u1&ZBZ(%YO?WcvsnIQO$5xrW<1!ZNyN$NBIsaB0a+Gz&ufdtosi1cIKNRQI-xO>vTvv(BjF0wNA=lmam5FF($A(RKArKn>?{i#b^_0B9)Y36zmuPA*r^6ET~eA25jGZ85E*IvFRmNf08SUWaB8V()RUJ?)G32+=7dSITR$RtMAVbQ9$^isCKq$5f@1da6hrbme`%#UGyv5@jhh-z!IY<JW<7U$jQ`4+F!IBa#e0!9B}t<0N?8yK)e{Fc|$4ZI~8ZLzrWA`T*Qt+E9xeE$szZbZMKX(Lbxf+cMGIu<#>A~+Y~=7c==tBy)a24_cgG4VWxsi!vJPl05faG<m$xm(Wqex5W|Vn{JaFW$;6I)YA~<R1or$Ugqmbb_DojR(%k%t%;hW<CvU`F@yNH?S#JM(ASjKGaTnPzYV+0A*1fNxP=B(d%0laa~ojz%23IQvH|OQ@m71Y1&1KM|{$-P=-ScpQWx|y39Hud`S^pp=*+TGBn;qD2aT^hEzy(Nsb06fl|Vv>9Gk1VosDi1tNG)oH5li0!Z6bT*LuEE#KdLoegdSP?8ozjQlOwCb_{=wiQhuK}@yLUamBkXNR$nD02X0u(LcmoMKpH9ROHybYWkI>S~D>X|b<)ERls4YKNIuniShDpJcFCrPZ&}m<$RhP_K6|lB6$1-8&5-++tK~nF&^oq*x*6@%#}0rCsT<*0uGeZANkK_r4FBQ)aRTy6Vx;yx<iBE%Zu7bEXvxIzUcgbHvM6&Sd*3zC_)`7}W}`JWGn8-hMv&?GkT9z^yXbPrjjOHL8a(g(awz_wMi9sijr5FNHu->eF(+Re#8dvJF6hTRhW_Q?gz++S@)PT@PpMLD0nP%Mrq*`<Vc04TT5Fo{mC5GnY1TM6Cn}(b981g1}2`z5znXuV)U|=t59f1>lhydIziff8$|0dd-}|fWs=1PC!%IKW1sc?mR2e<myQ$Tq~3;6<f{&3d4qnRms!GM`^XFQBQ=WCz2urx`T-wHGFK4a1bxH`v`G(d%Q`G&M<spZLBIXO2F99I#Rh~v?=w`@wxGcDayv{k4S&cpN<C)0nC<QX#zy>demWsq{&21$Yw>+M|n-USAR?qfv<Qr8%wCPKAdyW(FkI4nBjm}heEzK3)SVyeFo1kR)h~>0k!WH&EGI5r^@kOi*Nm}D|_{W9doisqcOQ){k@gfHk_Jem2`x3>Z7&bbf$@JMUaj^We>z~fpJ?c<xi_md$l=B7dn=k^rk9QWjm&1R^&qhhSk0tw#fEh3NstG%q#>03I93s1_RU|U4Os<N2Sf~`o2seG9;V;zW}@Fy8?AyTfZB10R_$uXpmJEne`vE<;D#^^rG~VF(Qnj1wRl=q=FMCFC$u+;JAw8Q(2mc!Md&$MP~_xEMdwccVjYK+k;98*}&TLtqZ(DF=e>8VY%=r*)*<lW*AEgE<a7}hhN^));Dt7YzEOqu^VVb$O&QQGrJy7^Ze<#Q2*9?fQPRW^=KyDk(qS&AK;wn1Fb8sxb+|olM_&<v`Qw}b;$*{@5I3*3$`EE5oZ1us5{^z_SL`YE{IfHfEh{%JC`Ze2GrfSoGxH&)!eHV#3f<E^rc(pdK5`R*1gzBa*wgONPfw-0=%()4dGi9+R5G1-FAKKLM{6VGl+U%8XqHMABXb)RD#dMq{{4c5^B!X3XxMrsbL8+TFImDc_2n=J_uUBVn=x1NM6;WoNVx**>b!tG_*~{GlqXQtaC8I5(oK|8=oAO$|MBf+p`im=g89j1pbKX^W8C%D4_9A&&5~erfu^k7lO1n@uBAL<G7*)GGs&}UHtMlp2W0Fk{BrbMmCD)-u!M@vkPa;SxsH#Px-155r@g6S=p;Rr<M_n3-0--W6N!xEF~kW&8Q%5kB~~sS|U?zMR>VjEk#jwTUgRkwbpU=MmQ3WzwWB=+K?J?Qvg80L0<;#L+3XD`D;S0xW)&`uWZKUZ+fUS8-&_pnAAAkn}<oSz>icGxRhO%)(eT_kMm*PC$GXCs?%#P>Uxl8v&P^jp-<fAtu5@_J%#VEG)taB55ICQw_pO~M?(P>m)%T+!+#+G@yBubdN;@S7%O|+E{e1p;j|sp5Z*2+6)X~^*sd29;f$#sZi=yA;qjQwtmNNMR~?n#5xHmhB3gD%;Qq>VwgrQQfW5x)Zno=%nC70btevio!}I?r{$~`}T?$hlV+m3U!H+C6%_tJX93vTi=^Ki`Q!ZX%lCJ|7wN5O*mb-6Sr&WS>K8Nnss0)Zk9lyCQU-z3?R5txxn55USI(G{7++q^xTy8zGk`N;XVzC_(Za;PZ$26U#CBp6e_l<1M8EbY!?{iUKRqx2m%7nw#EZP-QR3V-X$FDq5=js!HqQR9mxlp0)Gxq2t(VrGK)(KX8&<=Uqf-I-mCQagW<9jB6fihyLgOS%wXJ-_D88WJmqjPJXASG>@rjVYL@ps<leMHpDzb2WS6}=nX`y+(2@6q@wh>yzkD_93Kru3kc@ck|@^PkyqJ9w!Q1L5_0hISHXnx)%aB=L0cZ01k%vJL_}#xjS*q&<DOK;DXeIaF*d08|GcxpqLG98u~h2E^(^hEb;kvM1sQWND5l4?ymDl-Q*cv23!UFH3y8bQpz@LiGna>VhNQuDM(%*D@u-4%A*V%*xA%9?4ly3*s}1StF`!$k+HCK%bmaTnxfQ9W1hrQ0U;wYIYNe1Aoz36Yp;sH&!|;aotFD_!SY~&I~65Xo$CkSLs)ILkZ=HTo!SsU9fNI_!^$byI1xMwd6%D+v<8~;X*EsMb34|rTxmF7UlEW#46J@<r{C~MA`NINKOxf!`rlfFGkQ)Y$-;62)WaJ7eKYVrY3L|^RL6228*!njSxrFd1OU`1W&K}a}=_NT^fz_{q!B1Y3V23o#FcwGmZlnA<Q0B+w9H%eUBWZFL-baxZkceN`&kF-{?Q}1#fspTjTSPgTi4lpkt~dYK7s&r(2XdKdT0s>kWpQZVJUyD08K$dTtgIEWKBmOmx^n0;ze}j$wtfWi9YJH|YyI*`k{{P1AHvhtqr}`lkv7Sf#E#MhgCVR~wGt-s@;nz%B@$Z>MGy(GSAQAa5smTWVmTWOFp0C<yV@9W9limhe-kW;X!|C-V+sZW7Q66#BBHHN$XHZe914JMG0yn_ND@&A|plEO}QHUJK`_M*<mq%_JcT;g+pV?-F<2`fuzlUZH`)iZh}s*gIZ|Xc2MUSK)EmlDQn75~1aDZ-2lE<MtsP!5}%mTwDJ^$y^=;&S!^Y$!TEmPW^R%1ia&U{*6$X=Ac0i)w&J<P~!Dn92=AyA#CRgro=Q5YKhdvc#j%OTH6Q`+vu0KUqT3Gk|gG^Yc6m_&k>YTY=<>b<=3<g`O>oZdVZ?vo+^~I8dJb=pP3ANN+!F0F3PU}<OaE^5L{&t;w`3OfZ?j^AP248d~7*QdKBF{fm1_gH2bhUGbpj$>EFObB|y1~dA(kg15|DvRt3st(r7!Rhb2B4DG!8tAX4Choal?}JX3vM1#5_-C0x*;xj<pa%u?)y!GuY-#sQmOT>CB$-W)OZ1f|w#tNww!^j!3nERr+Yqn2cVW$)4%#}5diIC1{MTa0!XEewR;dSUL<86dVv5`9)J6eqeYLbvf)N6HSUr2F=iSo#Ef{Wf0}bF+48H0QtcAdKYeE3{wtmmhH`iu(&?WX=9Da88q)ci&!bZO((PTJXzBH>OYzd7MYoN1m@aT-})<%G6w_L#dV{_MGJ0>u+x1WM`A9e%^$9ss`~@Fh6jV{t8_!ri$Ju9tpq86ljLGN4=)|NEd6hAQ1F~VfZWzbS`8MaZkR4q?^Hn82nnw&C7p7YOMPu4WI!^swjRu86&eGLDkyqLEH*af6DeFTe5e8%SYu$S>bo={p1t9n6Y-c<9x*0^oI$K7so@(uQj|cmfYj;yV|5Gue{`&$rj-qmGt1E{7<+@SEKx(iBNs^X-k4EWU&Q_W~u%$nWf~!W#EcJza4=&YFi=-4(!x5i5q?He@qlWULbS=++PM88){baWsdTPlh<d2tCDyP5XfqsKFtVD9{YQgh1o`S=+FA^w{%th_>u4i>(=2!ur(rfb#)N1N~cU9VA(74+RGbDAbGpJn9LjMffV2<*Hg!HF9^c?9EKFqtlkP!4)iDB^5rO~|Cea5k$W}N;%dWb<Z|UW;h#5q1VtK%++g85oGMYQe)lFq#`mn`6(uf~34;2fb3;s`W7CU_IqjF==2<dW)aLx60kfJGGnYZX)C+|wJ*!V6rc@;JbGxAicS*a3(;Wup`1Oa?HE&e0Vax`<pJi?j>&gH~V!}{Eba$QRmT^hC^YRV@f){Gm`4eQ5EP}l&NU5;C+s@&4&-YX|b@bLiR$!B?ptLZu;wIG(RdTqJ3|E2wxPUH>e$q!%;qJ)C{@wW(nSPV>2kw+eK{`k0+QsUqKXPF%WyFkJ5YIHIY=62@8xl2y89raahvo&dPq+<YJQ3vMJ=n-1;DF!6=lP&#lzA|<kp~Ebzk)*mQ{xC|qWa_u)Tck#uEwV&|4*gx=1`p)lDu9deH{!705jJl?6D9vJ0?g%w%v0zySD#q0}U1rM9Y6sbeyM|LZ%}4Bs(<cZTYW``E40|?E@1efd5n*_AnKzyqWeWO|7^VRTgPD95UCJcN(Mxk36UsjDnKRo+e+3ZKLXJwZIIgGM#7lRg;431v93yJ651T)f^mrX<h}LFl*fXtz$a(cykB9l7^{Y<$o^BN?|5_y3hoBa{9ldjrFFB$prh2e8K-Yy!5lsk)!iX=?=X*fsX988YNXw)Qtbn#f17sVVUJCe`GL0=C@#g$7&$<OO)Npw64%hx)2Yg8rKO8Q%8b6$ikEVMO&X%oSR1{*x4xX;Ft&+KTz5hi&DJ5&k(2MMqBjdd_Y{RSBl8Yu?v__JXflUG1rT!g4NgS>vAw0A2g&8VK6cUclq8r3cf!VsyA#Cv|)RF?7ty;y_fDv;`BOEQQ`=F)=NuD&Z?r;0%jTCHZ;ZppM0pp{sCQ0uK-jo;&UD1?0hU;$YOs#1qOwjXwBr3Wl~~x1H`VUyK*jTg-qv5yBM<9&CnU5!;y)r@VoBGE0aPHS8<-cR){(Chc9zeVV%CsfDuHN9GM&IJ?^-<?&Rp0M|;#vP$?viL4Sz#oow+V7QjZQEayc~Yeg?)oJBP_4Cz-4$Q5NE(S7_Bn_85})!AZlC4sUy)TnX4^bIC3p~E@RF%y}x1X0+xNfHK*@jH#o5NARJG}invYp^1Y-TX>E+3%F8DW;B4mXP>yZpEw+jv2ldGHI<*md1cr-}dkiCLR^EFV;shqvyHeqtfyp#XnM0skLyA&q(4$O|c%soeea;l&KMHY%&YcGt|C`@kz?O^;Tkl36Qyr&h^U@qhAZinn{SxEIgY6qg#m;q~#gm2AjWPloAR&`J0&!6ruQZ=XQ0pM)34Ehr$ulj7rRRKLr2)el3-Bh#~l_00GM)_g4S_<xn|svBYQl0ssI200dcD')).decode(), 'xl_block', 'exec'))

# ours (XT): tims-ICE triple-agreement block stored lzma + base85 (Kaggle 1 MB source limit); sha256 of the source db2ab51a369da7a38606223bf54b63d0a708f5681f0a13db56b0612f7678f44f
exec(compile(__import__('lzma').decompress(__import__('base64').b85decode('{Wp48S^xk9=GL@E0stWa8~^|S5YJf5;4zyL{#^hOhy*v}28p!hdkXOAoR*z-{wW~)k!(DdX?5OiEmz%PY`A_>#+w_ZDEuD6HwY_CU^ApUu+d<HL}CLD1q%g-AbNty^vJwbS+2@N7~JeW$%oW?R{W%<-|Pfb)9{=&sQoUX&$3o@iM0t<Q+|T<YS1o48H)D8nXP;tkkW>4kO`f+%Qa`EFDMFjD=HX$3Vp*auzW~Sdt{#oVC-SEb2j}`f)K&MkB8P^9ji`gGuOY~7iV-a_uwfd&3~;0z3cO6rd=$U=sdi6v3iR0F^OkokcD$35?8MJPS`@}SxPx@HVI*=n%A$w`lN+1{9Zo{Al*(3i@p&Gka9z>2&lr}zn~s3MN^U?4Heu9$9uZOe#sj=@ATCJGQ2oax~(oaTlJRG#VB*XQ^5`f`1AylK!4Sj<=p{|pjx5<O?QcPbJLA>dlwkqXfKghD@0PBnPXBH74L50H<T2sF*_4x`wiHcp-^IEKA{?CE~!Z>={Sr0o<f#Lble+Uzi|c^|DEn{Di1etvJROuOpAR3rtJoE%F4_bqY~9?U?hafHr<3w9*5LdcClFpj8UTF4}y`0RCCI+Z(scs$6=DAy=!2XfX2<kg(h`?>Zm8OWIBnARje-34Fz#m09<m$l!KmV6YgNd9A@>HeJwxfWQvv*P&kYoUq_9AZ8uEn?swVo3(yw<7Fyc*!R|4o#a_JsF*hbvVWr<HvuS~n0Z7MKs*6B$Ef@4O@d$ZyouvaHR}E{h?rNqI>Mu}e?^MH?qz~@J)=3VntD*diCj5DN>Ot&@yzf20v!xS#4p5b<#QhH<_K@;t7nmB&;WY~gLnsSceH}Z4wOaVePcqS+5DJo|9dGxVruv(93LeT0@^U$HYP`6OyThLA+#(tX@d>CgtM~DBTuCp5cikTQ{0ZtzK((QTSu5>*!`F`O<TXwYNf(J@JhQcv3M^k%8^U-nQWZQe_CZ9Owz!EaAZMo}$b5>DKcea*9cZ049d+zM8N$n2usaft9_Dx;db}~O?`#RzbhZBGDqnCtk)+de#8dN8?BC=2tvi)J!!xke-pcFTANO-AR^3&j+><%*iu*R;iZ=}-aqY(scjgNUSqwW?E53q&IUP%12ikyol?7SYvjMfprLUCXYO7#`xFb1=b$(nDObQE*c-S^gCJ%+1ftoS~T`29Bbn?o#HivE;1MjJ&XN)1iI2Nhsw;UzIAZ<CSGkxG$gVK+Rs6J&MdNWnKa$VpX^;{wI#T_QX`Y|0^CKt2)_;lwa9+@xI+olF!0%fXbQ0?BlRzk~^Ps>}`H-M{v&!UPjj8JyE6K=V-ZAGxkUWG`)kWcUBq7jklYh3;1@7f~5rYEP2@}k%(M5^ccfS!cx@-&rw^iK#)YA5-bGqgXA-JU}khfGtCQ9A+__7;0#4y_&9KuJ_<L?l~z>;3S5kYKt6-9-<w8=i8w`h%44)XW7Vy?6~gm;cQ$0@|(6ck2RJ!fTwDXyv83MMmiQBi`dy6g~1{l~@1bFq8KIp(e^Z39o9^SMU*7oR>SGL~M|bP%SBnkGX_G#xsJb>_w<0kXQh5dlg5rtlGpy^Y2`nU_=2*bkD9f&T~_NW1r!X>G|DfZ<MB$wG|jdgTIvk>O9_-R+aK=i;w2N-BXL2<b=1ei}idMU$6j0#lAVUZU%P&{Qk|VuubaN>lPR5^W-I=ct<iy!R;~9lV~i#oiAZ!7WXEAL2(r0A5yqfCF+K);f@5B(D|5$oi+d`Hfm+f=XXSqf^)t5OxH`NQANI5NDxDbQ6-EprimCaEitk`v%caBP6d`RhuT;GYiXLW(Y7(@0m8WF>+e064FhmN8XL%^9ZYr9q-Sf2#c>3&m5JfV(Q7^kT(&d;qAG64U;aM5I7`CZ^eHLPPM8HLpGQ7>VL$h*$7(#)`Cy~>?1K0<K;%`in|6dW37G1;K-;@j3FaP3^1Hb!^BAgrW{@3hB+RPgc=ePzFee%^l+wuSuo|gN|AT0YYZUYUcif~MRvw#RvKcTQL-1vg?1MBNxcWtuRk-h;ivZ==R8*3j@e)=|&TRuT2)iwmaCC>EfX+jYg?2{H_3ly=@pmk70<KB{s>{KtkwCX{C)93^khZbbTA6aWxFb2gwc7lwf~*`qj@i=oTv_EyxL+?odqIqtc*PmgMdcS7%E8<&47t#c_`}jxtOd`uGvSHM31NODy9t;eti$USi9FJ(Xn0_QKmtgL3vB}_5GE184*4OJ*|d?4B>Ta-*g$wP4{K4g^T#aHq&MMV-iLt~<(EDOnu(|e3~17187gJ!!}60bmnXWbS;I0?`%C8Zs`hCW9n~ud8IYs&s5Tc$ZoKV*W&<1HNAIiUjCOYqt)`g~LkF><n~qlJn!y3V&GTXb*T@EHcokI@V5r3C?6gMJuF0a9S|>UfYuzROr`(H~v)tyvVz;cx@~X5-&x+SWMy!KBLJ9?`LDZK5sxH(Y$*JQ;l(>kQK==4^09m9MW*~Yv7H?1uTJg`bDBiy$+5pc*oQPs^y_sU0ufH*r<14hGe-(5AGBg$LEWMcxP4$(5I3JV1^4ufxTR&Nfh9v%aLv5h7*3LU;rS(ioB~;6|_VIdGcJTq%{y|UmA)w+1aO_$oM%eWi4|GMH78xO_xtCj0p6tF*!Gaq<b=<yoh80-q#}^1O{Q*y4?q1$5O_**D_Xp+==bae*RW<Av+}$yYX2EP$_fqIlpi!@Wmi}yUS%)kg<{2}uJO-3Avr$pcbVdWm7;v1s__PUF-5&5qX92zpKd(_9Jd-*5#O&gm!@13LBicS?%04Ycxfl8p_lJ8uQgRuy|GIjmKD+q38pM4F*FBaC`6F`M$*KlZ#MMSVvP>^nzS;GLq8GqiL^kJP%-6t0!ZAJ+hlin0k~G!!2s&=RjJ5>&50aO+P(oag0H0n?g(Fu+0E#<U)0rr#hwb~tBY6;-Fj%~*&KHAi3CV$YRr-HqgenPG4fWEfe<R-v_ekBF$dL3p`0a*V`W?#Yw%M%}t^4?jyCQVyTSRDW-qrXM6!ruHt$znNNlHII*0YzF5C$4dJ=`;aJ=Y{KINTa5F9!y1kj%e!Wnk2ABM&xgcVt6BM5Gg|Woa+8r3uJK^9dRK9q4xU=b4futneSMCuyNOn)08m{S?1qhtpFW+J{j&X9P;hD{~!=FFz<5VP}Y>o34^C4b)HvKR`1k<OvH8>ess>bX^G&(^07{km@sTY6I?BP~;_j@Ut)7)db@g#*D3)u6I~r>f&i7NabN1NHdlv_QcMz)jK^=eAZ=!9Sz-4er6J_bRoo$>)X?W9>Pj`G%p)qTb7>PNqd=FgG(>0iP<vGqT$cBMiZ+?<=<pj6*^FwG0T5ak>B-uj%w+Z1lXw9`geUy!bzjA^q?Hgq?{`>d9n?(uvnc*)w+x<*iQF-dj^pDLl~sBV%7>#NIGsT(m2WvK#D#&$h{q=BC1^<LjA~{9rf140cO=v?fEfM7bX4-g3U5nkuA<g=WT$zO6-tu8|s_TMo9Cxdg+jKwB54QEDAx4CJLNgD!6bz*o>@9^=up!FfJUJCYb_yK5+uyui<PU?2>`24f+JMA2>bT!2J;$sw>ZL1is4?3WSmX&>h5&0RVazidD0_gcb_sC}HBOyT&ZmKGuz&ePz<xKjA9R=m6QOX($e4cJkMyqMdpNYiD{h3y+K#RoM9Zrmg86;4T#j9%jp-D^VRG8U~c;nHjt3Y8|bL{g7>y`?WGiI(ke3@O2q5)rr5wd?}iQHv?l1iVr=9*#DVtjFO+;s^{fkL3kzPfbK#x(pp19<%HF0b-{~M?_f2~^Nhim^&qu)YHI-+N_@@h5<>d(VxEVr+N^o1$PJkTQR$<E_}RE_l!JsCOB=F4L-`n%divy||1bpA*Qi<KfYs5zJSZbUxnWW~th)G80<Hs-lAekEe2PH~L|g|$4us)aQIOSUeOctCb~O-Wu_q=Dmsw(YQK%W@!9G{}*p@9>i9x-*Q@%=0c}i+-@*V013<Sz*z&MnMtg0NB*!yP&qAz~g_}`G%P_$TB<fREp98i%vjER;|-p;WxPx3s)m(;xywMK_uLGO~RdM>zRA^C+T2f=9WC!wv51htbH?YLX!`c2M+3e^O9NBT7Lwl@zjXw#w-10_S15@eD<VNbRuy9j5zf>H7*%dd=i)xRybd!vnhcJN9?(?^bW8zKf@{7X}nG4B?^4I7VeI(biyzR{=b_<e9F+R;MeK7q;?(i^Sk&m2_h(|^2?hAQT0hKhV6WdT0EbTD<6q8yk$<>JE#<Z<;%w%;vEeeRxKeQ$S#$B<n9=Psg@1E3cCm8!8;MIImk?-Ij81#hBNKkL=)0lwJ;Wusx={~<+Y7$~MtP08|aAWhT4lMJmi{<H{pH;OB`ulFz;Kdg;&+EO5+P7;kU^kM^o$XyP*EIv7NNPE3C@tsPaCHYW8=us6lK&Jbm3Q31d;)NXCKJR!4jGEWuHs^5<L7qxcwDTiWJ=U4r)Zi8%tcOfJPUrPXm=xLl>vM!6M_%*$qx54voLIs?JG8-?p9Qip6ztyRnuue~4GXWc7FT6FJnp8^P_%(%Tz!hy)MwLUPUd%9u1{$Q!SY%&NTNyn&{&cl&HAIt+K)HEC<Z%Ir@l>f_t$*FsS|P>J0*e-2|PU01y{cXDSmm+E=V4%MT-y(=|=%y)jg)vQOSb(xRxkYQhNAgl_<RD*yGQag4s|l^wt^JCWt*KZXx2>I@a%_#{hm_TF4zrmSOb(v7zc{D<VNewajX_CuFzfhFsjZsH$pJiY(_fvS&<ao10X;F(}UMg{1y8-#>T=cz4U|=*mFZ?rE|2Oe%KFV07oscH!#@NXom{n*>&T(%XdW*YMC-$$hS-NCW<Du9Na~iBNz!l%xEg(wYnx*vq_g&2R^huzGR-fzK~LXamYrmrh$=w~-Ct<s`KT6#@4wB~C6JQ1=|GT_zeiysu#MCgRnnWb8DgM*&fn7V)B{fk=obM&`pvSG3$$6?94PTO;FcHEyou-2b(NdBivk?&P(Vm{<1QT3y7zzpXdzg;^<*S6WXf%6@R$#3q2%63&yl0McSnko5J9KrE`+CWVcwluFV?*0!cY;Ko{PBH+=4c$CqSeqoKq-WWE*Kq<<4m=L4-nmWLq;I_UgpeF2M88J){Z7<YeWx#`Fnjq~J1QoyM06bjC`L8CIP*ly0Pj8+eFrEmdiuB|Ip=~6sr<M1oBUD|+4-AS(|J^Nwb8{TRp3z0?*sN=k8A$<l*J_|Fkqkh2Nv)dP`^9<t%Bii<g&}?D#s&^XiVdRqW=4|UqB`vH<s}XISpCJrJkW~J8<-HGTad;%=6GhQH^>PB7GmwWfvsh-j_P{(86Ju{n?1oee~bm|Of{r}OtXQqKJa=D-0RDVv;a^2Pl#7Mloq#Qc2Xk`lk-{^hW8CBI97qkGf__Cu2l*{-Zeq7=I|cs&LC@)`@uMU=eoXf@cMMyQOkx+2kEz{4~COH_ceS}kGv-Lea7&$=-iRfH%HxZZsmzoRq7p)=~47B<_MCH<uXLBG0um@h_NHbSJr`^%sgNpLwpr+7v*K5kjuqn<|Y+Uw&^_S00umes@Ja{+xoP3W&xBASu}#_LcioPj0>+Q59!RA8FRyR+T(NGX1t9l+c9e-TMd7j-4yng*-6VMdNgUX-jIB$oN)A3{3jlAxX&JUtLwEVjLp4C&n^O7@R3_@WJfIY*!jW#%&k5I1W99v_4MZ?SzPBa#E&B=)A;a8vdo}P+0dRb3a<?vk!NJr*nf3><yd$*rHN}BQyuNM9QXUBtc!qdvum78)I$E1AihXBYcxEp4pPq^o7@6z$lPw`ua4dFX+Q|cvWamKJW$Kxz+;3M=J?lCAT2<lehcyDN|^wW*g=T)+Td@a281~b>e)I37}UW<Pa_fIyCJ}hPTsSM^G1?qtECXU^rcI36buK>i$5u-ibzr$Sj7J4>%~Ba=v`^Jxx&vX=vh-0`?%<E$)1<wNhL>$1Ud_|JJ8Hsk~Ed=&B~&8HUv)mFnVSEqblBcUz6a0R1%afoUtAl=&|4s+ZXP9oF^OE4L!V=F)AyW*VoMcB(XfQHYJUUc_=m6S~D_LU$>x@R3=b`-CkD_2d{7r?VNmkOP{T9N|vvN3rIK8263Dikd_e2aX<?t(`7mJWN&AiHc_(Qr4RQ<C^!Q<XC7o+v(V(zsq{(;u_`5pWDXJN<KyJTtAYo;Ng^r7oilsg5$}%GSsg5kr{^cMd-80)j$G9glApcg1y=7r!Dl`o$AAlBiR4Dr00000h%cUYO9S8200EjNoMQk0IS?+4vBYQl0ssI200dcD')).decode(), 'tice_block', 'exec'))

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
    try:                                                              # ours (XT): tims-ICE triple-agreement rule after FIORA; own fallback
        _ti_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[ti] unexpected error: submission.csv left as the FIORA step wrote it', flush=True)
    try:                                                              # ours (XL): extra experimental library overlay, last; own fallback
        _xl_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[xl] unexpected error: submission.csv left as the previous step wrote it', flush=True)
