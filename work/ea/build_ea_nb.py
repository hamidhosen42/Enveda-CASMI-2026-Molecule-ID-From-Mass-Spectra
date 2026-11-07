"""Build E-A notebooks: EB2 (team 0.480 + mass prior c-0.4, LB 0.481) + learned same-formula reranker overlay.

usage: python build_ea_nb.py   -> experiment/EA1_eb2_isomer_rr_a10.ipynb, experiment/EA2_eb2_isomer_rr_a20.ipynb
The overlay cell is inserted right after the Variant M cell (the cell that writes the final submission.csv).
Model: work/ea/out/ea_model.txt (trained by train_deploy.py on the P-VAL panel; our own code, train.parquet + COCONUT).
"""
import base64, copy, hashlib, json, os, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
BASE = json.load(open(os.path.join(PROJ, "experiment", "EB2_0480_massprior_c04.ipynb")))
model_txt = open(os.path.join(HERE, "out", "ea_model.txt")).read()
meta = json.load(open(os.path.join(HERE, "out", "ea_model.json")))
overlay_src = open(os.path.join(HERE, "ea_overlay.py")).read()
MZ = base64.b64encode(zlib.compress(model_txt.encode(), 9)).decode()
MSHA = hashlib.sha256(model_txt.encode()).hexdigest()
OSHA = hashlib.sha256(overlay_src.encode()).hexdigest()
META = json.dumps(dict(features=meta["features"], zcols=meta["zcols"]))

CELL = '''# ── E-A (hosen42): learned same-formula isomer reranker on ranks 2-25 ─────────────────────────────────────────
# LightGBM lambdarank trained by our own code (work/ea/train_deploy.py) on a same-formula isomer panel built from
# train.parquet + COCONUT (queries held out from sanpier's training). Features: MetFrag-lite explained intensity (5
# settings, per cleavage level, top-10 coverage), RDKit descriptors, sanpier neural score as a within-group z-score.
# Panel OOF MRR on deploy-sized groups 0.707 vs MetFrag-lite 0.638 vs neural 0.586; timsTOF NP transfer 0.677 vs 0.620.
# Rails: leader never moves; library_max >= 0.9 untouched; training-set structures keep their slots (FREEZE);
# per formula group: z(-log position) + EA_ALPHA * z(score). Any error restores the previous submission.csv.
EA_ALPHA, EA_LIB_TAU, EA_BUDGET = %(alpha)r, 0.9, 2400
_EA_OVERLAY_SRC = %(src)r
_EA_MODEL_Z = %(mz)r
_EA_META = %(meta)r
import base64 as _b64, zlib as _zl, hashlib as _hl, json as _js, sys as _sys, shutil as _sh, traceback as _tb, importlib as _il
EA_REPORT = dict(status='off')
_ea_before = ROOT / 'submission_before_ea.csv'
try:
    if not globals().get('PIPELINE_DONE'):
        raise RuntimeError('no pipeline answer in this run')
    _left = 9 * 3600 - 1800 - (time.time() - NB_T0)
    if _left < 300:
        raise RuntimeError('session time')
    assert _hl.sha256(_EA_OVERLAY_SRC.encode()).hexdigest() == %(osha)r
    (ROOT / 'ea_overlay.py').write_text(_EA_OVERLAY_SRC)
    for _p in (str(ROOT), str(CODE)):
        if _p not in _sys.path:
            _sys.path.insert(0, _p)
    _sys.modules.pop('ea_overlay', None)
    _ea = _il.import_module('ea_overlay')
    _txt = _zl.decompress(_b64.b64decode(_EA_MODEL_Z)).decode()
    assert _hl.sha256(_txt.encode()).hexdigest() == %(msha)r, 'model text differs'
    import lightgbm as _lgb
    _bst = _lgb.Booster(model_str=_txt)
    _meta = _js.loads(_EA_META)
    _te = pd.read_parquet(COMP / 'test.parquet', columns=['molecule_id', 'adduct', 'ionization_mode', 'precursor_mz',
                                                          'ms2_mzs', 'ms2_normalized_intensities'])
    _spec = {}
    for _r in _te.itertuples(index=False):
        _spec.setdefault(str(_r.molecule_id), []).append(dict(
            mz=np.asarray(_r.ms2_mzs, np.float64), it=np.asarray(_r.ms2_normalized_intensities, np.float64), adduct=_r.adduct,
            prec=float(_r.precursor_mz), mode=1 if str(_r.ionization_mode).startswith('pos') else -1))
    _nf = pd.read_parquet(ROOT / 'neural_public.parquet', columns=['molecule_id', 'smiles', 'metric_key', 'neural_score'])
    _nn = {(str(m), s): float(v) for m, s, v in zip(_nf.molecule_id, _nf.smiles, _nf.neural_score)}
    _km = {(str(m), s): str(k) for m, s, k in zip(_nf.molecule_id, _nf.smiles, _nf.metric_key)}
    _ev = pd.read_parquet(ROOT / 'frozen_candidate_evidence.parquet', columns=['molecule_id', 'library_max'])
    _lib = {str(m): float(v) for m, v in _ev.groupby('molecule_id').library_max.max().items()}
    _trk = set(pd.read_parquet(COMP / 'train.parquet', columns=['inchikey14']).inchikey14.astype(str))
    _sub = pd.read_csv(ROOT / 'submission.csv', dtype=str, keep_default_na=False)
    _sh.copyfile(ROOT / 'submission.csv', _ea_before)
    _res, _audit = _ea.rerank(_sub, _spec, _nn, _km, _lib, _trk, _bst, _meta['features'], _meta['zcols'],
                              alpha=EA_ALPHA, lib_tau=EA_LIB_TAU, budget_s=min(EA_BUDGET, _left))
    assert list(_res.molecule_id) == list(_sub.molecule_id)
    assert all(sorted(a.split(';')) == sorted(b.split(';')) for a, b in zip(_res.smiles, _sub.smiles))
    assert _res.smiles.str.split(';').map(len).max() <= 25
    _res.to_csv(ROOT / 'submission.tmp.csv', index=False)
    os.replace(ROOT / 'submission.tmp.csv', ROOT / 'submission.csv')
    EA_REPORT = dict(status='on', **_audit)
except Exception as _exc:
    _tb.print_exc()
    EA_REPORT = dict(status='off after an error', exception=repr(_exc)[:300])
    if _ea_before.is_file():
        _sh.copyfile(_ea_before, ROOT / 'submission.csv')
print('E-A REPORT', _js.dumps(EA_REPORT), flush=True)
'''

for name, alpha in (("EA1_eb2_isomer_rr_a10", 1.0), ("EA2_eb2_isomer_rr_a20", 2.0)):
    nb = copy.deepcopy(BASE)
    cells = nb["cells"]
    vm = [i for i, c in enumerate(cells) if c["cell_type"] == "code" and "".join(c["source"]).startswith("LIB_MAX = {}")]
    assert len(vm) == 1
    code = CELL % dict(alpha=alpha, src=overlay_src, mz=MZ, meta=META, osha=OSHA, msha=MSHA)
    cells.insert(vm[0] + 1, dict(cell_type="code", execution_count=None, metadata={}, outputs=[], source=code.splitlines(keepends=True)))
    md = cells[0]
    md["source"] = ("# E-A · %s\n\n**hosen42 experiment.** EB2 (team 0.480 + timsTOF mass prior, LB 0.481) + learned same-formula "
                    "isomer reranker on ranks 2–25 (alpha %.1f, FREEZE, library gate 0.9). Everything below is the EB2 notebook.\n\n---\n\n"
                    % (name, alpha)) + "".join(md["source"])
    out = os.path.join(PROJ, "experiment", name + ".ipynb")
    json.dump(nb, open(out, "w"), indent=1, ensure_ascii=False)
    print("wrote", out, len(cells), "cells", "| overlay cell at", vm[0] + 1, "| model sha", MSHA[:12])
