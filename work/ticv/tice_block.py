# ===== ours (XT, 12-14): triple-agreement rank-1 rule with the timsTOF fine-tuned ICEBERG, runs after the FIORA rule =====
# ICE = dataset hjyact/casmi26-timstof-iceberg (MIT; ICEBERG / ms-pred by Goldman et al., MIT): its own ice_rerank.py runs unchanged in a
# subprocess on a reduced answer file (leader + qualified challengers) and returns per-candidate scores of checkpoints tims_ft3 and tims_ft2.
# Rule (cohort C, work/ticv/analyze_ticv.py T2): on a list the FIORA rule did not change and that is not library-matched, a candidate at
# rank 2..TI_MAXRANK with the leader's formula and another metric key, scored above the leader by >= TI_NPOS of the four neural scorers,
# by FIORA AND by ICE (mean of the two checkpoints) takes rank 1 (largest ICE margin wins); at most TI_CAP lists by ICE margin.
# Cohort (516, XIW3 order, this exact cell on Kaggle T4): 30 fires 13 up / 3 down; XF3 + this rule = 60 changed lists, 33 up / 6 down,
# dMRR +0.032 [+0.020, +0.043] (XF3 alone +0.019); this rule alone on molecules without timsTOF spectra (unseen by the fine-tune) 9 up / 1 down.
# Any error / time guard / low RAM / no fire: submission.csv stays as the previous step wrote it.
TI_NPOS = 3
TI_MAXRANK = 3
TI_CAP = 30
TI_START_MAX_H = 8.45        # session hours: later -> skipped (ICE needs a few GPU minutes)
TI_ABORT_H = 8.85
TI_TIMEOUT_S = 1500
TI_MIN_FREE_GB = 6.0         # free container RAM needed before the ICE subprocess starts; less -> skipped (an OOM must not kill the kernel)


def _ti_free_gb():
    """Free RAM in GB: min(MemAvailable, cgroup limit - (usage - inactive file cache)); None if nothing can be read."""
    vals = []
    try:
        for ln in open('/proc/meminfo'):
            if ln.startswith('MemAvailable:'):
                vals.append(int(ln.split()[1]) / 2 ** 20)
    except Exception:
        pass
    for lim_p, use_p, st_p, key in (('/sys/fs/cgroup/memory.max', '/sys/fs/cgroup/memory.current', '/sys/fs/cgroup/memory.stat', 'inactive_file'),
                                    ('/sys/fs/cgroup/memory/memory.limit_in_bytes', '/sys/fs/cgroup/memory/memory.usage_in_bytes',
                                     '/sys/fs/cgroup/memory/memory.stat', 'total_inactive_file')):
        try:
            lim = open(lim_p).read().strip()
            if lim == 'max' or int(lim) >= 2 ** 60:
                continue
            use = int(open(use_p).read().strip())
            ina = 0
            for ln in open(st_p):
                k, v = ln.split()[:2]
                if k == key:
                    ina = int(v)
            vals.append((int(lim) - max(0, use - ina)) / 2 ** 30)
            break
        except Exception:
            pass
    return round(min(vals), 2) if vals else None


def _ti_select(final, S, lib, guard, formula, key, skip):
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
        for c in L[1:TI_MAXRANK]:
            if c in _C2_BAD or formula(c) != fl or key(c) is None or key(c) == kl:
                continue
            v = sum(bool(_c2m.isfinite(_c2_f((d.get(mid) or {}).get(c))) and _c2m.isfinite(_c2_f((d.get(mid) or {}).get(lead)))
                         and _c2_f((d.get(mid) or {}).get(c)) > _c2_f((d.get(mid) or {}).get(lead))) for d in N)
            if v >= TI_NPOS:
                ch.append(c)
        if ch:
            cand[mid] = (L, [lead] + ch)
    st['prefiltered'] = len(cand)
    return cand, st


def _ti_ice(cand, g, deadline):
    """ICE scores {mid: {smiles: mean(tims_ft3, tims_ft2)}} from the dataset's ice_rerank.py on a reduced answer file."""
    if g.get('TICE_SCORER') is not None:
        return g['TICE_SCORER'](cand)
    import glob as _gl, subprocess as _sp, sys as _sys, tempfile as _tf, shutil as _sh
    ri = sorted(_gl.glob('/kaggle/input/**/run_ice.py', recursive=True), key=len)
    if not ri:
        raise RuntimeError('timsTOF ICEBERG dataset not mounted')
    here = _c2o.path.dirname(ri[0]); R = here + '/ice_tree'
    assert _c2o.path.isdir(R + '/kag'), R
    main = ('einops', 'lightning_utilities', 'pytorch_lightning', 'torchmetrics', 'torch_geometric', 'psutil', 'polars')
    wh = sorted(_gl.glob(here + '/*.whl')); our = [w for w in wh if _c2o.path.basename(w).startswith(main)]; fb = [w for w in wh if w not in our]
    OUR, FB = '/tmp/ti_lib', '/tmp/ti_fb'
    for tgt, ws in ((OUR, our), (FB, fb)):
        if not _c2o.path.isdir(tgt):
            _sp.run([_sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', '--target', tgt] + ws, check=True, capture_output=True)
    try:
        q = _sp.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.split()
        gpu = str(max(range(len(q)), key=lambda i: int(q[i])))
    except Exception:
        gpu = '0'
    try:                                                    # release cached GPU blocks of this process before the subprocess loads ICE
        import gc as _gc
        _gc.collect()
        if 'torch' in _sys.modules and _sys.modules['torch'].cuda.is_available():
            _sys.modules['torch'].cuda.empty_cache()
    except Exception:
        pass
    test = g.get('XI_TEST_PATH') or _c2o.path.join(str(g['COMP']), 'test.parquet')
    td = _tf.mkdtemp(prefix='ti_')
    sub = _c2o.path.join(td, 'sub.csv')
    _c2pd.DataFrame({'molecule_id': list(cand), 'smiles': [';'.join(v[1]) for v in cand.values()]}).to_csv(sub, index=False)
    env = {**_c2o.environ, 'PYTHONPATH': OUR, 'ICE_FALLBACK': FB, 'CASMI_MAIN': R + '/main', 'ICE_TOPN': str(TI_MAXRANK), 'ICE_WEIGHTS': '0.5',
           'ICE_CKPT': 'tims_ft3,tims_ft2', 'CUDA_VISIBLE_DEVICES': gpu}
    left = max(60, min(TI_TIMEOUT_S, deadline - _c2t.time() - 60))
    p = _sp.run([_sys.executable, R + '/kag/ice_rerank.py', test, sub, _c2o.path.join(td, 'out')], env=env, capture_output=True, text=True, timeout=left)
    print('[ti]', ' | '.join(l for l in (p.stdout + p.stderr).splitlines() if 'ice_rerank' in l)[-600:], flush=True)
    if p.returncode != 0 or 'ice_rerank:ok' not in p.stdout:
        raise RuntimeError('ice_rerank failed: ' + (p.stdout + p.stderr)[-500:])
    sc = _c2pd.read_parquet(_c2o.path.join(td, 'out', 'ice_scores.parquet'))
    sc['v'] = sc[['ice_tims_ft3', 'ice_tims_ft2']].mean(axis=1)
    out = {}
    for m, s, v in zip(sc.mol, sc.smiles, sc.v):
        if v is not None and _c2m.isfinite(float(v)):
            out.setdefault(str(m), {})[s] = float(v)
    _sh.rmtree(td, ignore_errors=True)
    return out


def _ti_run(work='/kaggle/working', g=None):
    g = globals() if g is None else g
    rerun = bool(g.get('IS_RERUN'))
    t0 = _c2t.time()
    el = (t0 - float(g['NB_T0'])) / 3600
    sub_path = _c2o.path.join(work, 'submission.csv')
    sub = _c2pd.read_csv(sub_path, dtype=str, keep_default_na=False)
    assert list(sub.columns) == ['molecule_id', 'smiles'], list(sub.columns)
    ids = [str(m) for m in sub.molecule_id]
    audit = dict(rule='tims-ice triple', rerun=rerun, session_h=round(el, 3), npos=TI_NPOS, maxrank=TI_MAXRANK, cap=TI_CAP, molecules=len(ids))
    picks, reason = {}, None
    try:
        if rerun and el > TI_START_MAX_H:
            raise _C2Abort(f'session {el:.2f} h > {TI_START_MAX_H} h')
        deadline = float(g['NB_T0']) + TI_ABORT_H * 3600 if rerun else _c2t.time() + 4 * 3600
        S = g.get('_C2_E160_STATE')
        if not isinstance(S, dict) or not all(isinstance(S.get(n), dict) for n in _C2_NEURAL):
            raise RuntimeError('e160 neural member scores missing')
        skip = set()
        fa = _c2o.path.join(work, 'fio_audit.json')
        if _c2o.path.isfile(fa):
            skip = {e['mid'] for e in (_c2j.load(open(fa)).get('fired') or []) if not _c2j.load(open(fa)).get('fallback_unchanged')}
        final = {m: [t for t in x.split(';') if t] for m, x in zip(ids, sub.smiles)}
        formula, key = _c2_chem()
        lib = _c2_libmax(work, g)
        guard = C2_LIB_GUARD if rerun else None
        cand, st = _ti_select(final, S, lib, guard, formula, key, skip)
        audit['skipped_fiora_lists'] = len(skip)
        if not cand:
            raise _C2Abort('no prefiltered list')
        Q = _fio_queries(g, set(cand))
        C = {m: v[1] for m, v in cand.items() if len(Q) and m in set(Q.molecule_id)}
        fsc = g.get('FIO_SCORER')
        if fsc is None:
            fs = _fio_setup(g)
            fr = fs.score_candidates(Q, C, max_cands=100000, log_every=10 ** 9, deadline=deadline, checkpoint_path=None)
        else:
            fr = fsc(Q, C)
        fg = g['TI_FREE_GB'] if 'TI_FREE_GB' in g else _ti_free_gb()
        audit['free_gb'] = fg
        if fg is not None and fg < TI_MIN_FREE_GB:
            raise _C2Abort(f'free RAM {fg} GB < {TI_MIN_FREE_GB} GB: ICE skipped')
        ice = _ti_ice({m: cand[m] for m in C}, g, deadline)
        st['fiora_scored'] = len(fr); st['ice_scored'] = len(ice)
        el_ = []
        for mid, cs in C.items():
            lead = cs[0]; f, i_ = fr.get(mid) or {}, ice.get(mid) or {}
            f0, i0 = f.get(lead), i_.get(lead)
            if f0 is None or i0 is None:
                st['leader_unscored'] += 1
                continue
            best = None
            for c in cs[1:]:
                fc, ic = f.get(c), i_.get(c)
                if fc is None or ic is None or fc <= f0 or ic <= i0:
                    continue
                if best is None or ic - i0 > best[1]:
                    best = (c, ic - i0, fc - f0)
            if best is None:
                st['no_agreement'] += 1
                continue
            L = cand[mid][0]
            el_.append(dict(mid=mid, lead=lead, chal=best[0], rank=L.index(best[0]) + 1, ice_margin=round(best[1], 6), fiora_margin=round(best[2], 6),
                            lib=round(lib.get(mid, 0.0), 4)))
        el_.sort(key=lambda e: (-e['ice_margin'], e['mid']))
        sel = el_[:TI_CAP]
        audit.update(stats=dict(st), eligible=len(el_), fired=[dict(e) for e in sel])
        if not sel:
            raise _C2Abort('tims-ice rule: no molecule fired')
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
    res = sub.assign(smiles=[_swap(m, x) for m, x in zip(ids, sub.smiles)])
    assert len(res) == len(sub) and list(res.molecule_id) == list(sub.molecule_id)
    for _a, _b in zip(sub.smiles, res.smiles):
        assert _c2c.Counter(_a.split(';')) == _c2c.Counter(_b.split(';')), (_a[:80], _b[:80])
    audit['changed'] = int(sum(a != b for a, b in zip(sub.smiles, res.smiles)))
    assert audit['changed'] == len(picks), (audit['changed'], len(picks))
    audit.update(written=len(picks), fallback_unchanged=reason is not None, reason=reason, seconds=round(_c2t.time() - t0, 1))
    _c2j.dump(audit, open(_c2o.path.join(work, 'ti_audit.json'), 'w'), indent=1, default=str)
    if not rerun:
        res.to_csv(_c2o.path.join(work, 'ti_dryrun.csv'), index=False)
        print(f'[ti] commit dry run ok (submission.csv unchanged): would fire {len(picks)} | reason {reason}', flush=True)
        return audit
    if not picks:
        print(f'[ti] NO CHANGE (list kept): {reason}', flush=True)
        return audit
    sub.to_csv(_c2o.path.join(work, 'submission_pre_ti.csv'), index=False)
    tmp = sub_path + '.ti_tmp'
    res.to_csv(tmp, index=False)
    assert _c2pd.read_csv(tmp, dtype=str, keep_default_na=False).equals(res)
    _c2o.replace(tmp, sub_path)
    print(f'[ti] swap written: fires {len(picks)} | {_c2j.dumps({k: audit[k] for k in audit if k != "fired"}, default=str)}', flush=True)
    for e in audit.get('fired', []):
        print('[ti]', _c2j.dumps(e, default=str), flush=True)
    return audit
