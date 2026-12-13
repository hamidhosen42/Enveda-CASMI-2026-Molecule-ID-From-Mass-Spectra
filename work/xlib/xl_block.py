# ===== ours (XL, 12-14): extra EXPERIMENTAL reference-library overlay, runs last; reads and rewrites submission.csv =====
# Library = kernel output hosen42/casmi26-xlib (v3): experimental MS/MS spectra of structures absent from train.parquet, from five public
# datasets (Zenodo top128 GNPS+MassSpecGym CC BY 4.0; FragHub March 2026 CC BY 4.0 minus its in-silico MetaboAnalyst/ISDB rows; open
# MassBank/GNPS2/MultiMS2 CC BY-SA 4.0; GNPS community CC0; MassBank 2026.11 + GNPS MULTIPLEX CC BY / CC BY-SA). No NIST rows.
# Per list (library_max < XL_LIB_TAU): every test spectrum of a supported adduct is matched against library spectra of the same
# polarity whose precursor is within XL_TOL Da and whose structure mass + adduct shift is within XL_PPM; score = the cohort search's
# cosine (sqrt intensities, peaks below precursor - 1.5, tol 0.01) with >= XL_KMIN matched peaks. Best hit X:
#   cos >= XL_T1 and X's formula equals a top-5 candidate's formula -> X takes rank 1 (the leader rank 2);
#   XL_T2 <= cos < XL_T1 -> X takes rank 2 (rank 1 kept).
# X already in the list (same metric key) is moved instead of inserted. At most XL_CAP lists (by cosine). Any error / time guard /
# no fire: submission.csv stays as the previous cell wrote it. Cohort C (timsTOF queries, the truth never in the library): false hits
# per molecule ~1 / 189 at cos 0.85; true hit when the truth's spectra are in the library 71 % at 0.85.
XL_T1 = 0.85
XL_T2 = 0.75
XL_KMIN = 6
XL_TOL = 0.01
XL_PPM = 15.0
XL_LIB_TAU = 0.90
XL_CAP = 20
XL_MAX_SPECTRA = 8
XL_START_MAX_H = 8.70
XL_ABORT_H = 8.90
_XL_SHIFT = {'[M+H]+': 1.007276, '[M+Na]+': 22.989218, '[M+NH4]+': 18.033823, '[M+K]+': 38.963158, '[M-H2O+H]+': -17.003289,
             '[M-2H2O+H]+': -35.013854, '[M]+': -0.000549, '[M-H]-': -1.007276, '[M+Cl]-': 34.969402, '[M+HCOO]-': 44.998204,
             '[M+CH2O2-H]-': 44.998204, '[M+FA-H]-': 44.998204, '[M-H2O-H]-': -19.017841, '[M+CH3COO]-': 59.013854}


def _xl_prep(mz, it, pmz):
    mz = _c2np.asarray(mz, float); it = _c2np.asarray(it, float); ok = (mz < pmz - 1.5) & (it > 0)
    mz, it = mz[ok], it[ok]
    if len(mz) == 0:
        return mz, it
    it = _c2np.sqrt(it / it.max()); o = _c2np.argsort(mz)
    return mz[o], it[o]


def _xl_cosn(qmz, qi, cmz, ci, tol=0.01):          # = the cohort search's cosine (same as XIW3I's insertion cosine): nearest peak, best product per library peak
    if len(qmz) == 0 or len(cmz) == 0:
        return 0.0, 0
    j = _c2np.clip(_c2np.searchsorted(cmz, qmz), 1, len(cmz) - 1) if len(cmz) > 1 else _c2np.zeros(len(qmz), dtype=int)
    if len(cmz) > 1:
        j = _c2np.where(_c2np.abs(cmz[j - 1] - qmz) <= _c2np.abs(cmz[j] - qmz), j - 1, j)
    ok = _c2np.abs(cmz[j] - qmz) <= tol
    if not ok.any():
        return 0.0, 0
    best = {}
    for jj, p in zip(j[ok], (qi * ci[j])[ok]):
        if p > best.get(jj, 0.0):
            best[jj] = p
    return float(sum(best.values()) / (_c2np.linalg.norm(qi) * _c2np.linalg.norm(ci) + 1e-12)), len(best)


def _xl_smiles(path, keys):
    want = set(keys); res = {}
    if not want:
        return res
    with open(path) as h:
        for line in h:
            k = line[:14]
            if k in want:
                res.setdefault(k, []).append(line[15:].rstrip('\n'))
    return res


def _xl_lib(g):
    d = g.get('XL_DIR')
    if not d:
        import glob as _gl
        h = sorted(_gl.glob('/kaggle/input/**/xlib/keys.npy', recursive=True), key=len)
        if not h:
            raise RuntimeError('XLIB library not mounted')
        d = _c2o.path.dirname(h[0])
    L = {n: _c2np.load(_c2o.path.join(d, n + '.npy'), mmap_mode='r') for n in ('keys', 'pol', 'pmz', 'mono', 'off', 'mz', 'it')}
    assert len(L['keys']) == len(L['pol']) == len(L['pmz']) == len(L['mono']) == len(L['off']) - 1 and int(L['off'][-1]) == len(L['mz']) == len(L['it'])
    assert bool(_c2np.all(_c2np.diff(_c2np.asarray(L['pmz'])) >= 0)), 'library not sorted by precursor m/z'
    return L, _c2o.path.join(d, 'key_smiles.tsv')


def _xl_queries(g, mids):
    p = g.get('XI_TEST_PATH') or _c2o.path.join(str(g['COMP']), 'test.parquet')
    te = _c2pd.read_parquet(p, columns=['molecule_id', 'adduct', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities'])
    te = te[te.adduct.isin(list(_XL_SHIFT))].copy()
    te['molecule_id'] = te.molecule_id.astype(str)
    out = {}
    for (mid, a), d in te.groupby(['molecule_id', 'adduct'], sort=False):
        if mid not in mids:
            continue
        for r in d.head(XL_MAX_SPECTRA).itertuples():
            q = _xl_prep(r.ms2_mzs, r.ms2_normalized_intensities, float(r.precursor_mz))
            if len(q[0]) >= XL_KMIN:
                out.setdefault(mid, []).append((a, float(r.precursor_mz), q))
    return out


def _xl_select(final, lib, key, deadline, g):
    st = _c2c.Counter()
    todo = {}
    for mid, L0 in final.items():
        L = list(dict.fromkeys(L0[:25]))
        if not L or L[0] in _C2_BAD:
            continue
        st['lists'] += 1
        if lib.get(mid, 0.0) >= XL_LIB_TAU:
            st['lib_guarded'] += 1
            continue
        todo[mid] = L
    Q = _xl_queries(g, set(todo))
    st['with_query'] = len(Q)
    LB, tsv = _xl_lib(g)
    pmz, pol, mono, off = _c2np.asarray(LB['pmz']), _c2np.asarray(LB['pol']), _c2np.asarray(LB['mono']), _c2np.asarray(LB['off'])
    best = {}
    for mid, qs in Q.items():
        if _c2t.time() > deadline:
            raise TimeoutError('time guard in the XLIB overlay')
        b = None
        for a, prec, q in qs:
            p = 1 if a.endswith('+') else 0
            lo, hi = _c2np.searchsorted(pmz, prec - XL_TOL), _c2np.searchsorted(pmz, prec + XL_TOL, 'right')
            for j in range(lo, hi):
                if pol[j] != p or abs(mono[j] + _XL_SHIFT[a] - prec) > XL_PPM * 1e-6 * prec:
                    continue
                c = _xl_prep(LB['mz'][off[j]:off[j + 1]], LB['it'][off[j]:off[j + 1]], prec)
                v, n = _xl_cosn(q[0], q[1], c[0], c[1])
                st['pairs'] += 1
                if n >= XL_KMIN and (b is None or v > b[0]):
                    b = (round(float(v), 4), int(n), LB['keys'][j].decode() if isinstance(LB['keys'][j], bytes) else str(LB['keys'][j]), a)
        if b is not None and b[0] >= XL_T2:
            best[mid] = b
    st['hits_t2'] = len(best); st['hits_t1'] = sum(v[0] >= XL_T1 for v in best.values())
    return todo, best, tsv, st


def _xl_run(work='/kaggle/working', g=None):
    g = globals() if g is None else g
    rerun = bool(g.get('IS_RERUN'))
    t0 = _c2t.time()
    el = (t0 - float(g['NB_T0'])) / 3600
    sub_path = _c2o.path.join(work, 'submission.csv')
    sub = _c2pd.read_csv(sub_path, dtype=str, keep_default_na=False)
    assert list(sub.columns) == ['molecule_id', 'smiles'], list(sub.columns)
    ids = [str(m) for m in sub.molecule_id]
    audit = dict(rule='xlib', rerun=rerun, session_h=round(el, 3), t1=XL_T1, t2=XL_T2, kmin=XL_KMIN, cap=XL_CAP, lib_tau=XL_LIB_TAU, molecules=len(ids))
    picks, reason = {}, None
    try:
        if rerun and el > XL_START_MAX_H:
            raise _C2Abort(f'session {el:.2f} h > {XL_START_MAX_H} h')
        deadline = float(g['NB_T0']) + XL_ABORT_H * 3600 if rerun else float('inf')
        final = {m: [t for t in x.split(';') if t] for m, x in zip(ids, sub.smiles)}
        formula, key = _c2_chem()
        lib = _c2_libmax(work, g)
        todo, best, tsv, st = _xl_select(final, lib, key, deadline, g)
        SM = _xl_smiles(tsv, [v[2] for v in best.values()])
        cand = []
        for mid, (cos, n, xk, a) in best.items():
            L = todo[mid]
            xs = next((s for s in SM.get(xk, []) if s and s not in _C2_BAD and key(s) is not None), None)
            if xs is None:
                st['no_smiles'] += 1
                continue
            xm = key(xs); lk = [key(s) for s in L]
            pos = lk.index(xm) if xm in lk else None
            if cos >= XL_T1:
                fl = {formula(s) for s in L[:5]} - {None}
                if formula(xs) not in fl:
                    st['t1_formula_rejected'] += 1
                    continue
                if pos == 0:
                    st['already_rank1'] += 1
                    continue
                tier = 1
            else:
                if pos is not None and pos <= 1:
                    st['already_top2'] += 1
                    continue
                tier = 2
            cand.append(dict(mid=mid, cos=cos, n_match=n, key=xk, adduct=a, smiles=(L[pos] if pos is not None else xs), in_list=pos, tier=tier))
        cand.sort(key=lambda e: (-e['cos'], e['mid']))
        sel = cand[:XL_CAP]
        audit.update(stats=dict(st), eligible=len(cand), fired=[dict(e) for e in sel])
        for e in sel:
            picks[e['mid']] = e
        if not picks:
            raise _C2Abort('xlib overlay: no molecule fired')
    except _C2Abort as ex:
        reason = str(ex)
    except Exception:
        if not rerun and not g.get('XI_SOFT'):
            raise
        reason = 'error: ' + _c2tb.format_exc()[-1500:]
    if reason is not None:
        picks = {}

    def _put(m, x):
        if m not in picks:
            return x
        L = [t for t in x.split(';') if t]
        e = picks[m]; s = e['smiles']
        rest = [t for t in L if t != s]
        new = ([s] + rest) if e['tier'] == 1 else (rest[:1] + [s] + rest[1:])
        return ';'.join(new[:max(25, len(L)) if e['in_list'] is None else len(L)])
    res = sub.assign(smiles=[_put(m, x) for m, x in zip(ids, sub.smiles)])
    assert len(res) == len(sub) and list(res.molecule_id) == list(sub.molecule_id)
    for m, _a, _b in zip(ids, sub.smiles, res.smiles):
        if _a == _b:
            continue
        la, lb = _a.split(';'), _b.split(';')
        e = picks[m]
        assert len(set(lb)) == len(lb) and all(lb) and len(lb) <= max(25, len(la)), (m, _b[:80])
        assert lb[e['tier'] - 1] == e['smiles'], (m, _b[:80])
        assert [t for t in lb if t != e['smiles']] == [t for t in la if t != e['smiles']][:len(lb) - 1], (m, _b[:80])
    audit['changed'] = int(sum(a != b for a, b in zip(sub.smiles, res.smiles)))
    assert audit['changed'] == len(picks), (audit['changed'], len(picks))
    audit.update(written=len(picks), fallback_unchanged=reason is not None, reason=reason, seconds=round(_c2t.time() - t0, 1))
    _c2j.dump(audit, open(_c2o.path.join(work, 'xl_audit.json'), 'w'), indent=1, default=str)
    if not rerun:
        res.to_csv(_c2o.path.join(work, 'xl_dryrun.csv'), index=False)
        print(f'[xl] commit dry run ok (submission.csv unchanged): would change {len(picks)} | reason {reason}', flush=True)
        return audit
    if not picks:
        print(f'[xl] NO CHANGE (list kept): {reason}', flush=True)
        return audit
    sub.to_csv(_c2o.path.join(work, 'submission_pre_xl.csv'), index=False)
    tmp = sub_path + '.xl_tmp'
    res.to_csv(tmp, index=False)
    assert _c2pd.read_csv(tmp, dtype=str, keep_default_na=False).equals(res)
    _c2o.replace(tmp, sub_path)
    print(f'[xl] overlay written: {len(picks)} | {_c2j.dumps({k: audit[k] for k in audit if k != "fired"}, default=str)}', flush=True)
    for e in audit.get('fired', []):
        print('[xl]', _c2j.dumps(e, default=str), flush=True)
    return audit
