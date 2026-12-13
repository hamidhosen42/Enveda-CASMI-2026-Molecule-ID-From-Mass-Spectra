
# ===== ours (XIW3I, 12-13): in-silico candidate INSERTION, runs after the C2 cell's swap; reads and rewrites submission.csv =====
# For each list (not library-matched, >= 2 entries): query = the same merged test spectrum as rule i; every ISDB v5 (LOTUS + Wikidata,
# CFM-ID 4; Zenodo 14887271, CC BY 4.0) spectrum of the same polarity with precursor within INS_TOL Da is scored; X = the best-scoring
# library structure whose key is not in the list. X is written at rank INS_POS (everything from there moves down one, list cut to 25)
# when cos(X) >= INS_COS, cos(X) >= best in-list in-silico cosine + INS_MARGIN, X matches >= INS_KMIN peaks, and X has a SMILES whose
# standard InChIKey-14 equals its key and whose metric key is not in the list. At most INS_CAP lists (by cosine). Offline (cohort C,
# work/isdbw/eval_isdbr.py, rank 3, cos 0.4, margin 0.2): precision 0.71 when the truth is outside the list but in the library; on real
# lists 18 fires, cost -0.0000. Any error / time guard / no fire: submission.csv stays exactly as the C2 cell wrote it. Commit = dry run.
INS_COS = 0.4
INS_MARGIN = 0.2
INS_KMIN = 3
INS_POS = 3
INS_CAP = 40
INS_TOL = 0.01


def _ins_cosn(qmz, qi, cmz, ci, tol=0.01):          # = _c2_i_cos, plus the number of matched library peaks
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


def _ins_dirs(g):
    import glob as _gl
    d = g.get('XI_ISDBW_DIR') or next(iter(sorted((_c2o.path.dirname(x) for x in _gl.glob('/kaggle/input/**/isdbw/nfrag.npy', recursive=True)), key=len)), None)
    t = g.get('INS_SMI_PATH') or next(iter(sorted(_gl.glob('/kaggle/input/**/isdbw_smi/key_smiles.tsv', recursive=True), key=len)), None)
    if not d or not _c2o.path.isfile(_c2o.path.join(d, 'pmz.npy')):
        raise RuntimeError('in-silico library not mounted')
    if not t or not _c2o.path.isfile(t):
        raise RuntimeError('library SMILES table not mounted')
    return d, t


def _ins_select(final, lib, guard, key, deadline, g):
    st, out = _c2c.Counter(), []
    cand = {}
    for mid, L0 in final.items():
        L = list(dict.fromkeys(L0[:25]))
        if len(L) < 2 or L[0] in _C2_BAD:
            continue
        st['lists'] += 1
        if guard is not None and lib.get(mid, 0.0) >= guard:
            st['lib_guarded'] += 1
            continue
        cand[mid] = L
    Q = _c2_i_queries(g, set(cand))
    d, _t = _ins_dirs(g)
    ld = lambda n, **k: _c2np.load(_c2o.path.join(d, n + '.npy'), **k)
    keys, pol, nfrag, off, pmzl = ld('keys'), ld('pol'), ld('nfrag'), ld('off'), ld('pmz').astype(_c2np.float64)
    mz, it = ld('mz', mmap_mode='r'), ld('it', mmap_mode='r')
    assert len(keys) == len(pol) == len(nfrag) == len(pmzl) == len(off) - 1 and off[-1] == len(mz) == len(it), 'library arrays inconsistent'
    IDX = {}
    for p, pn in ((1, 'pos'), (0, 'neg')):
        r = _c2np.flatnonzero((pol == p) & (nfrag >= 1)); o = _c2np.argsort(pmzl[r], kind='stable'); IDX[pn] = (r[o], pmzl[r[o]])
    wanted = {k for mid in Q for s in cand[mid] for k in (key(s), _c2_i_stdkey(s))} - {None, ''}
    LIBR, n_lib = _c2_i_library(g, wanted)
    st['library_rows'] = n_lib
    W, need = {}, set()                                               # isomer windows first, then one read of all their spectra in file order
    for mid in cand:
        if mid in Q and len(Q[mid][2][0]):
            pn, pmz, _q = Q[mid]; rows, pm = IDX[pn]
            W[mid] = rows[_c2np.searchsorted(pm, pmz - INS_TOL, 'left'):_c2np.searchsorted(pm, pmz + INS_TOL, 'right')]
            need.update(int(r) for r in W[mid])
    SPEC, need, tr = {}, sorted(need), _c2t.time()
    i = 0
    while i < len(need):                                              # sequential block reads (<= 16M peaks per block) instead of random page faults
        if _c2t.time() > deadline:
            raise TimeoutError('time guard in the insertion arm (library read)')
        j = i
        while j + 1 < len(need) and off[need[j + 1] + 1] - off[need[i]] <= 16_000_000:
            j += 1
        a0, a1 = int(off[need[i]]), int(off[need[j] + 1])
        bm, bi = _c2np.array(mz[a0:a1]), _c2np.array(it[a0:a1])       # float32 block (<= 64 MB each), freed after the copies below
        for r in need[i:j + 1]:
            SPEC[r] = (bm[off[r] - a0:off[r + 1] - a0].astype(float), bi[off[r] - a0:off[r + 1] - a0].astype(float))
        del bm, bi
        i = j + 1
    st['window_rows_read'] = len(SPEC); st['read_s'] = round(_c2t.time() - tr, 1); tc = _c2t.time()
    for mid, L in cand.items():
        if _c2t.time() > deadline:
            raise TimeoutError('time guard in the insertion arm')
        if mid not in Q:
            st['no_adduct'] += 1
            continue
        pn, pmz, q = Q[mid]
        if len(q[0]) == 0:
            st['no_query_peaks'] += 1
            continue
        K = {k for s in L for k in (key(s), _c2_i_stdkey(s))} - {None, ''}
        inbest = 0.0
        for k in K:
            for a, b in LIBR.get((k, pn), ()):
                cm = _c2_i_prep(a, b, pmz)
                if len(cm[0]):
                    inbest = max(inbest, round(_c2_i_cos(q[0], q[1], *cm), 4))
        best = {}
        for r in W[mid]:
            k = keys[r].decode()
            if k in K:
                continue
            cm = _c2_i_prep(*SPEC[int(r)], pmz)
            if len(cm[0]) == 0:
                continue
            v, nn = _ins_cosn(q[0], q[1], *cm)
            v = round(v, 4)
            if k not in best or v > best[k][0]:
                best[k] = (v, nn)
        st['window_spectra'] += int(len(W[mid]))
        if not best:
            st['no_library_isomer'] += 1
            continue
        x = max(best, key=lambda k: (best[k][0], k))
        v, nn = best[x]
        if v < INS_COS:
            st['below_cos'] += 1
            continue
        if v < inbest + INS_MARGIN:
            st['list_close'] += 1
            continue
        if nn < INS_KMIN:
            st['few_peaks'] += 1
            continue
        st['passed'] += 1
        out.append(dict(mid=mid, key=x, cos=v, n_match=nn, inbest=inbest, pol=pn))
    st['score_s'] = round(_c2t.time() - tc, 1)
    out.sort(key=lambda e: (-e['cos'], e['mid']))
    return out, st, cand


def _ins_smiles(path, keys):
    want = set(keys); res = {}
    if not want:
        return res
    with open(path) as h:
        for line in h:
            k = line[:14]
            if k in want:
                res.setdefault(k, []).append(line[15:].rstrip('\n'))
    return res


def _ins_run(work='/kaggle/working', g=None):
    g = globals() if g is None else g
    rerun = bool(g.get('IS_RERUN'))
    t0 = _c2t.time()
    el = (t0 - float(g['NB_T0'])) / 3600
    sub_path = _c2o.path.join(work, 'submission.csv')
    sub = _c2pd.read_csv(sub_path, dtype=str, keep_default_na=False)
    assert list(sub.columns) == ['molecule_id', 'smiles'], list(sub.columns)
    ids = [str(m) for m in sub.molecule_id]
    audit = dict(rerun=rerun, session_h=round(el, 3), cos=INS_COS, margin=INS_MARGIN, kmin=INS_KMIN, pos=INS_POS, cap=INS_CAP, tol=INS_TOL)
    picks, reason = {}, None
    try:
        if rerun and el > C2_START_MAX_H:
            raise _C2Abort(f'session {el:.2f} h > {C2_START_MAX_H} h')
        deadline = float(g['NB_T0']) + C2_ABORT_H * 3600 if rerun else float('inf')
        final = {m: [t for t in x.split(';') if t] for m, x in zip(ids, sub.smiles)}
        formula, key = _c2_chem()
        lib = _c2_libmax(work, g)
        guard = C2_LIB_GUARD if rerun else None
        sel, st, cand = _ins_select(final, lib, guard, key, deadline, g)
        _d, tsv = _ins_dirs(g)
        SM = _ins_smiles(tsv, [e['key'] for e in sel])
        for e in sel:
            L = cand[e['mid']]
            lk = {key(s) for s in L} - {None}
            s = next((s for s in SM.get(e['key'], []) if s and s not in _C2_BAD and s not in L and _c2_i_stdkey(s) == e['key']
                      and key(s) is not None and key(s) not in lk), None)
            if s is None:
                st['no_smiles'] += 1
                continue
            e['smiles'] = s
            picks[e['mid']] = e
            if len(picks) >= INS_CAP:
                break
        audit.update(stats=dict(st), eligible=len(sel), eligible_list=[[e['mid'], e['key'], e['cos'], e['n_match'], e['inbest']] for e in sel],
                     fired=[dict(e) for e in picks.values()])
        if not picks:
            raise _C2Abort('no molecule fired')
    except _C2Abort as ex:
        reason = str(ex)
    except Exception:
        if not rerun and not g.get('XI_SOFT'):
            raise
        reason = 'error: ' + _c2tb.format_exc()[-1500:]
    if reason is not None:
        picks = {}

    def _ins_put(m, x):
        if m not in picks:
            return x
        L = [t for t in x.split(';') if t]
        assert len(L) >= 2 and picks[m]['smiles'] not in L, m
        return ';'.join((L[:INS_POS - 1] + [picks[m]['smiles']] + L[INS_POS - 1:])[:max(25, len(L))])
    out = [_ins_put(m, x) for m, x in zip(ids, sub.smiles)]
    res = sub.assign(smiles=out)
    assert len(res) == len(sub) and list(res.molecule_id) == list(sub.molecule_id)
    for m, _a, _b in zip(ids, sub.smiles, res.smiles):
        if _a == _b:
            continue
        la, lb = _a.split(';'), _b.split(';')
        assert m in picks and len(lb) <= max(25, len(la)) and len(set(lb)) == len(lb) and all(lb), (m, _b[:80])
        assert lb[INS_POS - 1] == picks[m]['smiles'] and [t for t in lb if t != picks[m]['smiles']] == la[:len(lb) - 1], (m, _b[:80])
    audit['changed'] = int(sum(a != b for a, b in zip(sub.smiles, res.smiles)))
    assert audit['changed'] == len(picks), (audit['changed'], len(picks))
    audit.update(written=len(picks), fallback_unchanged=reason is not None, reason=reason, seconds=round(_c2t.time() - t0, 1))
    _c2j.dump(audit, open(_c2o.path.join(work, 'ins_audit.json'), 'w'), indent=1, default=str)
    if not rerun:
        res.to_csv(_c2o.path.join(work, 'ins_dryrun.csv'), index=False)
        print(f'[ins] commit dry run ok (submission.csv unchanged): would insert {len(picks)} | reason {reason} | '
              f'{_c2j.dumps({k: audit[k] for k in audit if k != "fired"}, default=str)}', flush=True)
        return audit
    if not picks:
        print(f'[ins] NO CHANGE (list kept): {reason}', flush=True)
        return audit
    tmp = sub_path + '.ins_tmp'
    res.to_csv(tmp, index=False)
    assert _c2pd.read_csv(tmp, dtype=str, keep_default_na=False).equals(res)
    sub.to_csv(_c2o.path.join(work, 'submission_pre_ins.csv'), index=False)
    _c2o.replace(tmp, sub_path)
    print(f'[ins] inserted: {len(picks)} | {_c2j.dumps({k: audit[k] for k in audit if k != "fired"}, default=str)}', flush=True)
    for e in audit.get('fired', []):
        print('[ins]', _c2j.dumps(e, default=str), flush=True)
    return audit

