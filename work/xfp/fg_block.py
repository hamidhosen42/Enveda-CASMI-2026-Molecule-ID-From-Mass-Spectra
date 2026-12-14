# ===== ours (XW, 12-14): FIORA per-spectrum-group rules P2 / E2 (FIO2), run after the FIORA rule =====
# FIORA OS v1.0.0 (same model and scorer as the FIORA rule) scored per spectrum group g = adduct | energy (0.1 eV, 'fb' = no usable
# energy, scored at the 35 eV fallback) | instrument class, both polarities, timsTOF rows first, <= 8 rows per adduct (as kernel
# hosen42/casmi26-fio2). On a list the FIORA rule did not change (and not library-matched), a candidate at rank 2..FG_MAXRANK with the
# leader's formula and another metric key, scored above the leader by >= FG_NPOS of the four neural scorers, takes rank 1 when
#   P2: mean over all groups >= leader's + FG_P2_MARGIN, both polarities present, and in each polarity its mean beats the leader's; or
#   E2: in every group where both are scored (>= FG_E2_MIN groups) it beats the leader.
# Per list the larger mean margin wins; at most FG_CAP lists by mean margin. Rules frozen 12-14 00:46 (work/fiora/analyze_fio2.py).
# Cohort C (516, XIW3 order, ties > 1e-9): on the lists XFU left unchanged 11 swaps, 4 up / 1 down, +0.0039 [+0.0003, +0.0087]; on the lists
# XF3 left unchanged 15 swaps, 6 up / 2 down, +0.0048 (work/xfp/analyze_xfuw.py, analyze_xf3w.py). Any error / guard / no fire: unchanged.
FG_NPOS = 3
FG_MAXRANK = 3
FG_P2_MARGIN = 0.05
FG_E2_MIN = 3
FG_CAP = 20
FG_MAX_ROWS = 8
FG_START_MAX_H = 8.55
FG_ABORT_H = 8.85
FG_EPS = 1e-9               # a challenger must be ahead by > FG_EPS (float-noise ties, e.g. both ~1e-16, are not wins; smoke 12-14 17:50)


def _fg_ev(v):
    """measured energy in eV as fiora_score.energy_ev before the fallback patch (None = no usable energy)"""
    try:
        a = _c2np.atleast_1d(_c2np.asarray(v, float))
        if not len(a) or not _c2np.isfinite(a).all():
            return None
        e = float(a.mean())
    except (ValueError, TypeError):
        return None
    return e if _c2np.isfinite(e) and 1.0 < e <= 100.0 else None


def _fg_queries(g, mids):
    p = g.get('XI_TEST_PATH') or _c2o.path.join(str(g['COMP']), 'test.parquet')
    te = _c2pd.read_parquet(p)
    te = te[te.adduct.isin(list(_FIO_ADDUCTS))].copy()
    te['molecule_id'] = te.molecule_id.astype(str)
    rows = []
    for mid, d in te.groupby('molecule_id', sort=False):
        if mid not in mids:
            continue
        for a in _FIO_ADDUCTS:
            da = d[d.adduct == a]
            if not len(da):
                continue
            it = da.instrument_type if 'instrument_type' in da.columns else _c2pd.Series([''] * len(da), index=da.index)
            use = _c2pd.concat([da[it == 'timsTOF'], da[it != 'timsTOF']]).head(FG_MAX_ROWS)
            for r in use.itertuples():
                ev = _fg_ev(r.collision_energy_ev)
                inst = 'tims' if getattr(r, 'instrument_type', '') == 'timsTOF' else 'other'
                grp = a + '|' + ('fb' if ev is None else str(round(ev, 1))) + '|' + inst
                rows.append(dict(molecule_id=mid + '#' + grp, adduct=a, precursor_mz=float(r.precursor_mz), collision_energy_ev=r.collision_energy_ev,
                                 ms2_mzs=r.ms2_mzs, ms2_normalized_intensities=r.ms2_normalized_intensities))
    return _c2pd.DataFrame(rows, columns=['molecule_id', 'adduct', 'precursor_mz', 'collision_energy_ev', 'ms2_mzs', 'ms2_normalized_intensities'])


def _fg_mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def _fg_rules(cand, G):
    """cand: mid -> (L, [lead] + qualified challengers); G: mid -> {group: {smiles: score or None}} -> list of fires"""
    st, P2, E2 = _c2c.Counter(), [], []
    for mid, (L, cs) in cand.items():
        groups = G.get(mid) or {}
        if not groups:
            st['no_groups'] += 1
            continue
        lead = cs[0]
        gl = {k: v.get(lead) for k, v in groups.items()}
        fl = _fg_mean(gl.values())
        if fl is None:
            st['leader_unscored'] += 1
            continue
        b2 = bE = None
        for c in cs[1:]:
            gc = {k: v.get(c) for k, v in groups.items()}
            fc = _fg_mean(gc.values())
            if fc is None:
                continue
            pols = {k.split('|')[0] for k in gc}
            if fc - fl >= FG_P2_MARGIN and pols >= set(_FIO_ADDUCTS):
                ok = True
                for p in pols:
                    a = _fg_mean(v for k, v in gc.items() if k.startswith(p)); b = _fg_mean(v for k, v in gl.items() if k.startswith(p))
                    if a is None or b is None or a <= b + FG_EPS:
                        ok = False
                if ok and (b2 is None or fc - fl > b2[1]):
                    b2 = (c, fc - fl)
            gg = [k for k in gc if gc[k] is not None and gl.get(k) is not None]
            if len(gg) >= FG_E2_MIN and all(gc[k] > gl[k] + FG_EPS for k in gg) and (bE is None or fc - fl > bE[1]):
                bE = (c, fc - fl)
        for best, lst, tag in ((b2, P2, 'P2'), (bE, E2, 'E2')):
            if best is not None:
                lst.append(dict(mid=mid, lead=lead, chal=best[0], rank=L.index(best[0]) + 1, margin=round(float(best[1]), 6), rule=tag))
    st['p2'], st['e2'] = len(P2), len(E2)
    union = {}
    for e in P2 + E2:
        if e['mid'] not in union or e['margin'] > union[e['mid']]['margin']:
            union[e['mid']] = e
    out = sorted(union.values(), key=lambda e: (-e['margin'], e['mid']))
    return out, st


def _fg_run(work='/kaggle/working', g=None):
    g = globals() if g is None else g
    rerun = bool(g.get('IS_RERUN'))
    t0 = _c2t.time()
    el = (t0 - float(g['NB_T0'])) / 3600
    sub_path = _c2o.path.join(work, 'submission.csv')
    sub = _c2pd.read_csv(sub_path, dtype=str, keep_default_na=False)
    assert list(sub.columns) == ['molecule_id', 'smiles'], list(sub.columns)
    ids = [str(m) for m in sub.molecule_id]
    audit = dict(rule='fiora groups P2|E2', rerun=rerun, session_h=round(el, 3), npos=FG_NPOS, maxrank=FG_MAXRANK, p2_margin=FG_P2_MARGIN,
                 e2_min=FG_E2_MIN, cap=FG_CAP, molecules=len(ids))
    picks, reason = {}, None
    try:
        if rerun and el > FG_START_MAX_H:
            raise _C2Abort(f'session {el:.2f} h > {FG_START_MAX_H} h')
        deadline = float(g['NB_T0']) + FG_ABORT_H * 3600 if rerun else _c2t.time() + 4 * 3600
        S = g.get('_C2_E160_STATE')
        if not isinstance(S, dict) or not all(isinstance(S.get(n), dict) for n in _C2_NEURAL):
            raise RuntimeError('e160 neural member scores missing')
        skip = set()
        fa = _c2o.path.join(work, 'fio_audit.json')
        if _c2o.path.isfile(fa):
            A = _c2j.load(open(fa))
            if not A.get('fallback_unchanged'):
                skip = {e['mid'] for e in (A.get('fired') or [])}
        final = {m: [t for t in x.split(';') if t] for m, x in zip(ids, sub.smiles)}
        formula, key = _c2_chem()
        lib = _c2_libmax(work, g)
        guard = C2_LIB_GUARD if rerun else None
        N = [S.get(n) or {} for n in _C2_NEURAL]
        st, cand = _c2c.Counter(), {}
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
            lead = L[0]; fl, kl = formula(lead), key(lead)
            if not fl or kl is None:
                continue
            ch = []
            for c in L[1:FG_MAXRANK]:
                if c in _C2_BAD or formula(c) != fl or key(c) is None or key(c) == kl:
                    continue
                v = sum(bool(_c2m.isfinite(_c2_f((d.get(mid) or {}).get(c))) and _c2m.isfinite(_c2_f((d.get(mid) or {}).get(lead)))
                             and _c2_f((d.get(mid) or {}).get(c)) > _c2_f((d.get(mid) or {}).get(lead))) for d in N)
                if v >= FG_NPOS:
                    ch.append(c)
            if ch:
                cand[mid] = (L, [lead] + ch)
        st['prefiltered'] = len(cand); audit['skipped_fiora_lists'] = len(skip)
        if not cand:
            raise _C2Abort('no prefiltered list')
        Q = _fg_queries(g, set(cand))
        st['query_rows'] = len(Q)
        C = {}
        for pid in (sorted(set(Q.molecule_id)) if len(Q) else []):
            C[pid] = cand[pid.split('#', 1)[0]][1]
        fsc = g.get('FG_SCORER')
        if fsc is None:
            fs = _fio_setup(g)
            res = fs.score_candidates(Q, C, max_cands=100000, log_every=10 ** 9, deadline=deadline, checkpoint_path=None)
            fst = getattr(fs.score_candidates, 'last_stats', {}) or {}
            st['predictions'] = fst.get('predictions'); st['fiora_errors'] = len(fst.get('errors') or [])
            if fst.get('timed_out'):
                raise TimeoutError('time guard in FIORA group scoring')
        else:
            res = fsc(Q, C)
        G = {}
        for pid, sc in (res or {}).items():
            if sc:
                m, grp = pid.split('#', 1)
                G.setdefault(m, {})[grp] = sc
        st['with_groups'] = len(G)
        el_, st2 = _fg_rules(cand, G)
        st.update(st2)
        sel = el_[:FG_CAP]
        audit.update(stats=dict(st), eligible=len(el_), fired=[dict(e) for e in sel])
        if not sel:
            raise _C2Abort('fiora group rules: no molecule fired')
        for e in sel:
            assert e['lead'] != e['chal'] and key(e['lead']) != key(e['chal']), e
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
    res_ = sub.assign(smiles=[_swap(m, x) for m, x in zip(ids, sub.smiles)])
    assert len(res_) == len(sub) and list(res_.molecule_id) == list(sub.molecule_id)
    for _a, _b in zip(sub.smiles, res_.smiles):
        assert _c2c.Counter(_a.split(';')) == _c2c.Counter(_b.split(';')), (_a[:80], _b[:80])
    audit['changed'] = int(sum(a != b for a, b in zip(sub.smiles, res_.smiles)))
    assert audit['changed'] == len(picks), (audit['changed'], len(picks))
    audit.update(written=len(picks), fallback_unchanged=reason is not None, reason=reason, seconds=round(_c2t.time() - t0, 1))
    _c2j.dump(audit, open(_c2o.path.join(work, 'fg_audit.json'), 'w'), indent=1, default=str)
    if not rerun:
        res_.to_csv(_c2o.path.join(work, 'fg_dryrun.csv'), index=False)
        print(f'[fg] commit dry run ok (submission.csv unchanged): would fire {len(picks)} | reason {reason}', flush=True)
        return audit
    if not picks:
        print(f'[fg] NO CHANGE (list kept): {reason}', flush=True)
        return audit
    sub.to_csv(_c2o.path.join(work, 'submission_pre_fg.csv'), index=False)
    tmp = sub_path + '.fg_tmp'
    res_.to_csv(tmp, index=False)
    assert _c2pd.read_csv(tmp, dtype=str, keep_default_na=False).equals(res_)
    _c2o.replace(tmp, sub_path)
    print(f'[fg] swap written: fires {len(picks)} | {_c2j.dumps({k: audit[k] for k in audit if k != "fired"}, default=str)}', flush=True)
    for e in audit.get('fired', []):
        print('[fg]', _c2j.dumps(e, default=str), flush=True)
    return audit
