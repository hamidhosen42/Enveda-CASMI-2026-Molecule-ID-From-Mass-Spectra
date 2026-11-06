"""Build the E-B notebooks (timsTOF mass prior on ranks 2-25) from the team 0.480 notebook.

usage: python build_eb.py
Base: hosen42/enveda-casmi-2026-0-480 (pulled to work/eb/base_0480.ipynb). Changes:
  1. config cell: MASS_* knobs (one variant per output notebook)
  2. model-swap cell: prefer the bgunshui scorer-v2-model dataset (the deleted kernel source of the 0.480 run held the
     same final_model.pt, sha256 c08d2101154d0578...) and assert that exact file
  3. new cell before Variant M: per-candidate ppm table -> MASS_PEN {molecule_id: {smiles: penalty <= 0}}
  4. Variant M cell: ranks 2-25 sort key += MASS_PEN (rank 1 untouched, no rank-1 mass rule)
"""
import copy, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
BASE = json.load(open(os.path.join(HERE, "base_0480.ipynb")))

VARIANTS = {
    "EB1_0480_massprior_c15": dict(center=-1.5, free=3.0, full=8.0, w=0.15,
                                   note="romanrozen v9 parameters (centre measured without the electron-mass correction)"),
    "EB2_0480_massprior_c04": dict(center=-0.4, free=3.0, full=8.0, w=0.15,
                                   note="centre after the -0.000548 Da positive-mode correction (train: both modes ~ -0.4 ppm)"),
}

SWAP_OLD = "    _src = _hits[0].parent\n"
SWAP_NEW = (
    "    _hits.sort(key=lambda p: (0 if 'scorer-v2-model' in str(p) else 1, len(str(p))))   # E-B: deterministic pick\n"
    "    _src = _hits[0].parent\n"
    "    import hashlib as _hl\n"
    "    _sha = _hl.sha256((_src / 'final_model.pt').read_bytes()).hexdigest()\n"
    "    print('OURS model sha256', _sha[:16], 'from', _src, '| candidates', [str(p) for p in _hits], flush=True)\n"
    "    assert _sha.startswith('c08d2101154d0578'), 'E-B: ours model differs from the 0.480 run'\n"
)

SORT_OLD = "            rest.sort(key=_score_cand, reverse=True)\n"
SORT_NEW = ("            _mp = globals().get('MASS_PEN', {}).get(str(mid), {})   # E-B: timsTOF mass prior, ranks 2-25 only\n"
            "            rest.sort(key=lambda _s: _score_cand(_s) + _mp.get(_s, 0.0), reverse=True)\n")

MASS_CELL = r'''# ── E-B (hosen42): timsTOF mass-accuracy prior, ranks 2-25 only ─────────────────────────────────────────────
# Rule from romanrozen v9: a candidate whose exact mass is more than MASS_FREE ppm from MASS_CENTER (ppm of
# (exact - neutral) / neutral, neutral from the test precursor m/z and adduct) loses up to MASS_W on the ranks 2-25
# score of the Variant M cell, full at MASS_FULL ppm. Same-formula isomers share a mass, so only other formulas move.
# Rank 1 is never touched (no rank-1 mass rule). Any error leaves MASS_PEN empty = the 0.480 answer.
import json, traceback
MASS_PEN, MASS_PPM, MASS_REPORT = {}, {}, dict(status='off')
try:
    if MASS_ON:
        from rdkit import Chem, RDLogger
        from rdkit.Chem import Descriptors
        RDLogger.DisableLog('rdApp.*')
        # neutral mass = (precursor m/z - A) / n, electron-corrected ion constants
        _ADD = {'[M+H]+': (1.007276, 1), '[M-H]-': (-1.007276, 1), '[M+Na]+': (22.989218, 1), '[M+NH4]+': (18.033823, 1),
                '[M+K]+': (38.963158, 1), '[M+CH2O2-H]-': (44.998201, 1), '[M+Cl]-': (34.969402, 1),
                '[M-H2O+H]+': (1.007276 - 18.010565, 1), '[M-2H2O+H]+': (1.007276 - 2 * 18.010565, 1),
                '[2M+H]+': (1.007276, 2), '[2M+Na]+': (22.989218, 2), '[2M-H]-': (-1.007276, 2)}
        _eq = pd.read_parquet(COMP / 'test.parquet', columns=['molecule_id', 'precursor_mz', 'adduct'])
        _ad = _eq.adduct.astype(str).map(lambda a: _ADD.get(a, (np.nan, 1)))
        _eq['nm'] = (pd.to_numeric(_eq.precursor_mz, errors='coerce') - _ad.map(lambda t: t[0])) / _ad.map(lambda t: t[1])
        _unk = sorted(set(_eq.adduct.astype(str)) - set(_ADD))
        _eq = _eq[np.isfinite(_eq.nm) & (_eq.nm > 50)]
        _nm = {str(k): float(v) for k, v in _eq.groupby('molecule_id').nm.median().items()}
        _lists = {}
        for _f in (ROOT / 'variants/submission_CUSTOM.csv', ROOT / 'variants/submission_V2.csv', ROOT / 'submission.csv'):
            if _f.is_file():
                for _m, _s in pd.read_csv(_f, dtype=str, keep_default_na=False).itertuples(index=False):
                    _lists.setdefault(str(_m), set()).update(x for x in str(_s).split(';') if x)
        _mass, _n_pen, _all = {}, 0, []
        for _mid, _smis in _lists.items():
            nm = _nm.get(_mid)
            if not nm:
                continue
            pens, ppms = {}, {}
            for s in _smis:
                if s not in _mass:
                    m = Chem.MolFromSmiles(s)
                    _mass[s] = float(Descriptors.ExactMolWt(m)) if m is not None else None
                if _mass[s] is None:
                    continue
                ppm = (_mass[s] - nm) / nm * 1e6
                ppms[s] = ppm
                d = abs(ppm - MASS_CENTER)
                _all.append(d)
                if d > MASS_FREE:
                    pens[s] = -MASS_W * min(1.0, (d - MASS_FREE) / (MASS_FULL - MASS_FREE))
                    _n_pen += 1
            MASS_PPM[_mid] = ppms
            if pens:
                MASS_PEN[_mid] = pens
        MASS_REPORT = dict(status='on', center=MASS_CENTER, free=MASS_FREE, full=MASS_FULL, w=MASS_W,
                           molecules=len(MASS_PPM), candidates=len(_all), penalised=_n_pen,
                           beyond_5ppm=int(sum(x > 5 for x in _all)), lists_touched=len(MASS_PEN), unknown_adducts=_unk)
except Exception as exc:
    traceback.print_exc()
    MASS_PEN, MASS_PPM, MASS_REPORT = {}, {}, dict(status='off after an error', exception=repr(exc)[:300])
print('E-B MASS PRIOR', json.dumps(MASS_REPORT), flush=True)
'''


def src(cell):
    return "".join(cell["source"])


def put(cell, text):
    cell["source"] = text.splitlines(keepends=True)


for name, v in VARIANTS.items():
    nb = copy.deepcopy(BASE)
    cells = nb["cells"]
    cfg = cells[4]
    assert "VARIANT = 'CUSTOM'" in src(cfg)
    put(cfg, src(cfg).rstrip("\n") + "\n\n# ── E-B (hosen42): timsTOF mass prior on ranks 2-25 — %s ──\n" % v["note"]
        + "MASS_ON = True\nMASS_CENTER, MASS_FREE, MASS_FULL, MASS_W = %r, %r, %r, %r\n" % (v["center"], v["free"], v["full"], v["w"]))
    sw = cells[14]
    assert src(sw).count(SWAP_OLD) == 1
    put(sw, src(sw).replace(SWAP_OLD, SWAP_NEW))
    vm = cells[18]
    assert src(vm).startswith("LIB_MAX = {}") and src(vm).count(SORT_OLD) == 1
    put(vm, src(vm).replace(SORT_OLD, SORT_NEW))
    cells.insert(18, dict(cell_type="code", execution_count=None, metadata={}, outputs=[], source=MASS_CELL.splitlines(keepends=True)))
    md = cells[0]
    put(md, "# E-B · %s\n\n**hosen42 experiment.** Team 0.480 notebook + timsTOF mass prior on ranks 2–25 "
            "(centre %.1f ppm, free %.1f, full %.1f, weight %.2f; %s). Rank 1 untouched. Everything below is the 0.480 notebook.\n\n---\n\n"
        % (name, v["center"], v["free"], v["full"], v["w"], v["note"]) + src(md))
    for c in cells:
        if c["cell_type"] == "code":
            c["outputs"], c["execution_count"] = [], None
    out = os.path.join(PROJ, "experiment", name + ".ipynb")
    json.dump(nb, open(out, "w"), indent=1, ensure_ascii=False)
    print("wrote", out, len(cells), "cells")

meta = json.load(open(os.path.join(HERE, "base_0480_meta.json")))
ds = [d for d in meta["datasetDataSources"]] + ["bgunshui/casmi26-scorer-v2-model"]
json.dump(dict(datasetDataSources=ds, competitionDataSources=meta["competitionDataSources"], machineShape="NvidiaTeslaT4"),
          open(os.path.join(PROJ, "experiment", "sources_eb.json"), "w"), indent=1)
print("sources:", ds)
