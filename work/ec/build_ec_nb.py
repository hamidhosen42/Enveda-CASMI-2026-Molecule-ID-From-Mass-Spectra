"""EC1: EB2 (LB 0.481) + newer-library overlay (MassBank 2026.03 open + GNPS CC0, structures not in train).

usage: python build_ec_nb.py [base_ipynb] [out_name]
       default base experiment/EB2_0480_massprior_c04.ipynb -> experiment/EC1_eb2_newlib.ipynb
The overlay cell goes right after the Variant M cell (which writes the final submission.csv).
Rule: list untouched when the pipeline's library_max >= 0.9; otherwise the best reference hit (cosine >= TAU with
>= K matched peaks, same ion mode, precursor 10 ppm + 2 mDa) goes to rank 1: moved up if a list member has the same
metric key, else inserted and the list cut to 25.
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
base = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJ, "experiment", "EB2_0480_massprior_c04.ipynb")
name = sys.argv[2] if len(sys.argv) > 2 else "EC1_eb2_newlib"
nb = json.load(open(base))
cfg = json.load(open(os.path.join(HERE, "dataset", "newlib_config.json")))

CELL = r'''# ── E-C (hosen42): newer open library spectra, rank 1 on a strong match ───────────────────────────────────────
# hosen42/casmi26-newlib-refs: MassBank 2026.03 (open-licence records) + GNPS community libraries 2026-10-22 (CC0),
# only structures NOT in train.parquet (1,238 structures, 4,940 spectra). Calibrated on enveda-np-examples:
# 0/250 false hits at TAU 0.80 / K 5 with these references; precision ~0.90 when the truth is in the library.
import json as _js, hashlib as _hl, shutil as _sh, traceback as _tb, sys as _sys, importlib as _il, glob as _gl
EC_REPORT = dict(status='off')
_ec_before = ROOT / 'submission_before_ec.csv'
try:
    if not globals().get('PIPELINE_DONE'):
        raise RuntimeError('no pipeline answer in this run')
    _cf = sorted(_gl.glob('/kaggle/input/**/newlib_config.json', recursive=True), key=len)
    if not _cf:
        raise RuntimeError('hosen42/casmi26-newlib-refs not attached')
    _pkg = os.path.dirname(_cf[0]); _cfg = _js.load(open(_cf[0]))
    _refs_p = os.path.join(_pkg, _cfg['refs'])
    assert _hl.sha256(open(_refs_p, 'rb').read()).hexdigest() == %(sha)r, 'reference file differs'
    _sh.copy(os.path.join(_pkg, 'match.py'), ROOT / 'ec_match.py')
    if str(ROOT) not in _sys.path:
        _sys.path.insert(0, str(ROOT))
    _sys.modules.pop('ec_match', None)
    _m = _il.import_module('ec_match')
    _idx = _m.RefIndex(pd.read_parquet(_refs_p))
    _TAU, _K, _LT = %(tau)r, %(k)r, %(lib_tau)r
    _te = pd.read_parquet(COMP / 'test.parquet', columns=['molecule_id', 'ionization_mode', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities'])
    _spec = {}
    for _r in _te.itertuples(index=False):
        _q = _m.prep_query(_r.ms2_mzs, _r.ms2_normalized_intensities, _r.precursor_mz, _r.ionization_mode)
        if _q is not None:
            _spec.setdefault(str(_r.molecule_id), []).append(_q)
    _ev = pd.read_parquet(ROOT / 'frozen_candidate_evidence.parquet', columns=['molecule_id', 'library_max'])
    _lib = {str(m): float(v) for m, v in _ev.groupby('molecule_id').library_max.max().items()}
    _nf = pd.read_parquet(ROOT / 'neural_public.parquet', columns=['molecule_id', 'smiles', 'metric_key'])
    _km = {(str(m), s): str(k) for m, s, k in zip(_nf.molecule_id, _nf.smiles, _nf.metric_key)}
    _sub = pd.read_csv(ROOT / 'submission.csv', dtype=str, keep_default_na=False)
    _sh.copyfile(ROOT / 'submission.csv', _ec_before)
    _out, _aud = [], dict(molecules=len(_sub), hits=0, moved_up=0, inserted=0, already_rank1=0, skipped_library=0, failed=0, cos=[])
    for _mid, _s in zip(_sub.molecule_id.astype(str), _sub.smiles.astype(str)):
        _L = [x for x in _s.split(';') if x]; _new = _L
        try:
            if _lib.get(_mid, 0.0) >= _LT:
                _aud['skipped_library'] += 1
            elif _spec.get(_mid):
                _c, _n, _key, _smi = _idx.best(_spec[_mid], kmin=_K)
                if _key is not None and _c >= _TAU:
                    _aud['hits'] += 1; _aud['cos'].append(round(_c, 3))
                    _same = [x for x in _L if _km.get((_mid, x)) == _key or x == _smi]
                    if _same:
                        _new = [_same[0]] + [x for x in _L if x != _same[0]]
                        _aud['moved_up' if _L[0] != _same[0] else 'already_rank1'] += 1
                    else:
                        _new = ([_smi] + _L)[:25]; _aud['inserted'] += 1
        except Exception as _e:
            _aud['failed'] += 1; _new = _L
        _out.append(';'.join(_new))
    _res = _sub.copy(); _res['smiles'] = _out
    assert list(_res.molecule_id) == list(_sub.molecule_id) and _res.smiles.str.split(';').map(len).max() <= 25
    assert all(len(set(x.split(';'))) == len(x.split(';')) for x in _res.smiles)
    _res.to_csv(ROOT / 'submission.tmp.csv', index=False)
    os.replace(ROOT / 'submission.tmp.csv', ROOT / 'submission.csv')
    EC_REPORT = dict(status='on', tau=_TAU, k=_K, **_aud)
except Exception as _exc:
    _tb.print_exc()
    EC_REPORT = dict(status='off after an error', exception=repr(_exc)[:300])
    if _ec_before.is_file():
        _sh.copyfile(_ec_before, ROOT / 'submission.csv')
print('E-C REPORT', _js.dumps(EC_REPORT), flush=True)
'''

cells = nb["cells"]
vm = [i for i, c in enumerate(cells) if c["cell_type"] == "code" and "".join(c["source"]).startswith("LIB_MAX = {}")]
assert len(vm) == 1
code = CELL % dict(sha=cfg["refs_sha256"], tau=cfg["tau"], k=cfg["k"], lib_tau=cfg["lib_tau"])
cells.insert(vm[0] + 1, dict(cell_type="code", execution_count=None, metadata={}, outputs=[], source=code.splitlines(keepends=True)))
cells[0]["source"] = ("# %s · + newer open library overlay\n\n**hosen42 experiment.** Base + MassBank 2026.03 (open) / GNPS (CC0) spectra of "
                      "structures not in train: rank 1 on cosine >= %.2f with >= %d peaks when library_max < %.1f.\n\n---\n\n"
                      % (name, cfg["tau"], cfg["k"], cfg["lib_tau"])) + "".join(cells[0]["source"])
json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1, ensure_ascii=False)
print("wrote", name, "| overlay at cell", vm[0] + 1)
