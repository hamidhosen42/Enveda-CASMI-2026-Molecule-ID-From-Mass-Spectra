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
FIO_W2 = None                # union mode (XFU): (margin2, cap2) adds the XF2W rule (rank-2 challenger, FIO_NPOS neural, FIORA >= leader + margin2,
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
