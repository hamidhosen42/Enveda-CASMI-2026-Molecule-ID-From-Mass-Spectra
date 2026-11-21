"""E01b: APEX MassBank precursor fix that cannot lose existing references.
Original cell 27 (Source B) places every MassBank spectrum at exact_mass +/- H, so [M+Na]+, [M+NH4]+, formate, [M]+ ...
references sit at the wrong precursor and never match. GPT's E01 used the recorded precursor_mz, but ~15.8k [M+H]+/[M-H]-
records carry nominal/rounded precursors (median 633 ppm off) and would drop out of the 10 ppm window.
E01b: keep exact_mass +/- H for [M+H]+/[M-H]- (and unknown adducts) exactly as today; for recognised other adducts use
exact_mass + theoretical offset, only when the polarity agrees and the recorded precursor (if any) is within 0.5 Da of it.
Writes a NEW notebook; never touches work/tp/t0.ipynb; never runs anything.
usage: python -I work/casmi_0495_probes/build_e01b.py
"""
import difflib, hashlib, json, os

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
BASE = os.path.join(PROJ, 'work/tp/t0.ipynb'); OUT = os.path.join(HERE, 'E01b_massbank_adduct_precursor.ipynb')
BASE_SHA = '50fdafc36ce77406dd400aa07bfd1d8b7d431b2092d7275ffb63dc4135d1d4a3'
APEX_SHA = '2ee1ffffe891c7813047ca262a0536747d3ec30445aa82f2c3bce3e2aabc1b33'

raw = open(BASE, 'rb').read()
assert hashlib.sha256(raw).hexdigest() == BASE_SHA, 'base notebook changed'
nb = json.loads(raw)
idx = [i for i, c in enumerate(nb['cells']) if c['cell_type'] == 'code' and 'def _apex_extlib_overlay(' in ''.join(c['source'])]
assert len(idx) == 1
ci = idx[0]; src = ''.join(nb['cells'][ci]['source'])
assert hashlib.sha256((src.replace('\r\n', '\n').strip() + '\n').encode()).hexdigest() == APEX_SHA, 'APEX cell changed'

OLD_COLS = "            mb_df = pd.read_parquet(mb_hits[0], columns=['smiles', 'exact_mass', 'ion_mode', 'mzs', 'intensities', 'is_casmi_subset'])\n"
NEW_COLS = """            import pyarrow.parquet as _e01b_pq
            _e01b_have = set(_e01b_pq.ParquetFile(mb_hits[0]).schema_arrow.names)
            _e01b_extra = [c for c in ('precursor_mz', 'adduct') if c in _e01b_have]
            mb_df = pd.read_parquet(mb_hits[0], columns=['smiles', 'exact_mass', 'ion_mode', 'mzs', 'intensities', 'is_casmi_subset'] + _e01b_extra)
            # E01b: theoretical precursor for recognised non-[M+H]+/[M-H]- adducts (sign = polarity)
            _E01B_OFF = {'[M+Na]+': 22.989218, '[M+K]+': 38.963158, '[M+NH4]+': 18.033823, '[M-H2O+H]+': -17.003289,
                         '[M+H-H2O]+': -17.003289, '[M]+': -0.000549, '[M+HCOO]-': 44.998201, '[M+FA-H]-': 44.998201,
                         '[M+CH2O2-H]-': 44.998201, '[M+CH3COO]-': 59.013851, '[M+CH3COOH-H]-': 59.013851,
                         '[M+Cl]-': 34.969402, '[M-H2O-H]-': -19.017841}
            _e01b_n = 0
"""
OLD_PREC = "                    prec = nm + (1.007276 * mode)\n"
NEW_PREC = """                    prec = nm + (1.007276 * mode)
                    _e01b_ad = str(getattr(row, 'adduct', '') or '').strip()
                    if _e01b_ad in _E01B_OFF and (1 if _e01b_ad.endswith('+') else -1) == mode:
                        _e01b_theo = nm + _E01B_OFF[_e01b_ad]
                        try:
                            _e01b_meas = float(getattr(row, 'precursor_mz', float('nan')))
                        except (TypeError, ValueError):
                            _e01b_meas = float('nan')
                        if not math.isfinite(_e01b_meas) or abs(_e01b_meas - _e01b_theo) <= 0.5:
                            prec = _e01b_theo
                            _e01b_n += 1
"""
OLD_PRINT = "            print(f'[apex-extlib] Total references after Source B: {len(refs)} spectra.')\n"
NEW_PRINT = OLD_PRINT + "            print(f'[apex-e01b] MassBank references re-placed at adduct precursor: {_e01b_n}', flush=True)\n"

new = src
for old, rep in ((OLD_COLS, NEW_COLS), (OLD_PREC, NEW_PREC), (OLD_PRINT, NEW_PRINT)):
    assert new.count(old) == 1, old[:60]
    new = new.replace(old, rep)
compile(new, '<e01b-cell27>', 'exec')
assert 'import os, sys, glob, time, json, shutil, math' in new   # math is imported inside the function
nb['cells'][ci]['source'] = new.splitlines(True); nb['cells'][ci]['outputs'] = []; nb['cells'][ci]['execution_count'] = None
json.dump(nb, open(OUT, 'w'), ensure_ascii=False, indent=1)
others_same = all(''.join(a['source']) == ''.join(b['source']) for k, (a, b) in enumerate(zip(json.loads(raw)['cells'], nb['cells'])) if k != ci)
print('wrote', OUT, '| cell', ci, '| other cells identical:', others_same, '| base sha still', hashlib.sha256(open(BASE, 'rb').read()).hexdigest()[:8])
print(''.join(difflib.unified_diff(src.splitlines(True), new.splitlines(True), 'cell27_original', 'cell27_E01b', n=1)))
