"""The one edit that turns the e160 scoring body (cell 37 payload) into XH: seed 2 of V10 becomes our hard-negative tuned
checkpoint. v2 (2026-12-12, after the Codex review): the tuned file is validated with the pipeline's own model class BEFORE the
scoring loop, and on any failure (file not mounted, wrong format, non-finite weights) the body falls back to XR5's original two
checkpoints instead of raising inside the broad try/except of the cell (which would silently switch the neural stages off)."""
OLD = "_v10_ckpts = [_v10_hits[0]] + ([_v10_cv_hits[0]] if _v10_cv_hits else [])"
LOOP = "        for _v10_p in _v10_ckpts:\n"

def apply(body, cv_ck, full_expr="[_v10_hits[0]]"):
    assert body.count(OLD) == 1, 'V10 checkpoint line not found exactly once'
    assert body.count(LOOP) == 1, 'V10 scoring loop not found exactly once'
    new = (f"_v10_ckpts_xr5 = {OLD.split(' = ', 1)[1]}   # XR5's original list, kept as the fallback\n"
           f"        _hn_full = {full_expr}; _hn_cv = sorted(_ig_glob.glob('/kaggle/input/**/{cv_ck}', recursive=True))\n"
           "        _v10_ckpts = ([_hn_full[0], _hn_cv[0]] if (_hn_full and _hn_cv) else _v10_ckpts_xr5)   # ours (XH): seed 2 replaced by our tuned V10")
    chk = ("        _hn_ok = False   # ours (XH): accept the tuned checkpoint only if the pipeline's own loader takes it\n"
           "        try:\n"
           "            _hn_ck = _ig_torch.load(_hn_cv[0], map_location='cpu', weights_only=False)\n"
           "            _hn_net = _v10k.V10TimsFwdFragGPS(_hn_ck['cfg']); _hn_net.load_state_dict(_hn_ck['state_dict'], strict=True)\n"
           "            _hn_ok = bool(_hn_full) and all(bool(_ig_torch.isfinite(_t.float()).all()) for _t in _hn_ck['state_dict'].values() if _t.is_floating_point())\n"
           "            del _hn_ck, _hn_net\n"
           "        except Exception as _hn_e:\n"
           "            print('[XH] tuned V10 checkpoint rejected:', repr(_hn_e)[:300], flush=True)\n"
           "        if not _hn_ok:\n"
           "            _v10_ckpts = _v10_ckpts_xr5\n"
           "        _audit['hn_v10_used'] = bool(_hn_ok); _audit['hn_v10'] = [str(p) for p in _v10_ckpts]; _audit['n_v10_seeds'] = len(_v10_ckpts)\n"
           "        print('[XH] hn_v10_used', _hn_ok, [str(p).split('/')[-1] for p in _v10_ckpts], flush=True)\n")
    return body.replace(OLD, new).replace(LOOP, chk + LOOP)
