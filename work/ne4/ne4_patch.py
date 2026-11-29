        # ---- NE4 (hosen42): add the two VT scorers (x1full, v2) to the main neural ensemble ----
        # neural_score = 0.25 z(public) + 0.25 z(v80) + 0.25 z(x1full) + 0.25 z(v2), per molecule; consensus and the final layer use it as ranks.
        # Fail closed: on any error, or for a molecule where an extra scorer is not ok, the 2-model score above is kept unchanged.
        _ne4 = {'models': [], 'molecules_4': 0, 'molecules_2': 0, 'top1_changed': 0, 'error': None}
        try:
            _ne4_el = (time.time() - NB_T0) / 3600
            assert _ne4_el < TIME_GUARD_HOURS - 1.0, f'time guard {_ne4_el:.2f} h'
            from pathlib import Path as _NP
            def _ne4_stage(_tag, _tok):
                _hits = sorted((p for p in _NP('/kaggle/input').rglob('final_model.pt') if _tok in str(p)), key=lambda p: len(str(p)))
                assert _hits, f'{_tag}: final_model.pt not found'
                _src = _hits[0].parent
                _dst = _NP(f'/kaggle/working/ne4_{_tag}'); _dst.mkdir(parents=True, exist_ok=True)
                for _f in ('model.py', 'features.py'):
                    shutil.copy2(_NP(PUB_BUNDLE) / _f, _dst / _f)
                _cfg = json.loads((_NP(PUB_BUNDLE) / 'config.json').read_text())
                _own = next((_src / _c for _c in ('config_used.json', 'config.json') if (_src / _c).is_file()), None)
                if _own is not None:
                    _cfg.update(json.loads(_own.read_text()))      # the scorer's own settings, as the VT runner loads it
                (_dst / 'config.json').write_text(json.dumps(_cfg))
                shutil.copy2(_src / 'final_model.pt', _dst / 'final_model.pt')
                return _dst, (_own.name if _own is not None else 'public config')
            _ens2 = _a['neural_score'].astype(float)
            _ens4 = 0.5 * _ens2
            _ok4 = pd.Series(True, index=_a.index)
            for _tag, _tok in (('x1full', 'casmi-scorer-x1full'), ('v2', 'casmi26-scorer-v2-model')):
                _dir, _cfgsrc = _ne4_stage(_tag, _tok)
                _out = ROOT / f'neural_{_tag}.parquet'
                run_stage([sys.executable, CODE / 'neural_scores.py', _dir, 'final_model.pt',
                           ROOT / 'frozen_candidate_evidence.parquet', ROOT / 'effective_query_spectra.parquet', _out, 'cuda'],
                          ROOT / f'submission_neural_{_tag}.log', f'Neural scorer · {_tag} (NE4)')
                _c = pd.read_parquet(_out).set_index(['molecule_id', 'smiles']).reindex(_a.index)
                _ens4 = _ens4 + 0.25 * _z(_c['neural_score'].astype(float).fillna(0.0))
                _ok4 &= _c['neural_ok'].fillna(False).astype(bool)
                _ne4['models'].append([_tag, _cfgsrc])
            _m4 = _ok4.groupby(level=0).transform('all') & np.isfinite(_ens4)
            _m4 = _m4.groupby(level=0).transform('all')
            _new = _ens4.where(_m4, _ens2)
            assert np.isfinite(_new).all(), 'non-finite NE4 score'
            _t2 = _ens2.groupby(level=0).idxmax(); _t4 = _new.groupby(level=0).idxmax()
            _a['neural_score'] = _new
            _mm = _m4.groupby(level=0).first()
            _ne4.update(molecules_4=int(_mm.sum()), molecules_2=int((~_mm).sum()), top1_changed=int((_t2 != _t4).sum()))
        except Exception as _e:
            _ne4['error'] = f'{type(_e).__name__}: {str(_e)[:300]}'
        print('[ne4]', json.dumps(_ne4), flush=True)
