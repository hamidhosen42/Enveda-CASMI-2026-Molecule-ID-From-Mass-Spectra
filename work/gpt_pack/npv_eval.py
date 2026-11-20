# ── NPV evaluation (work/npv/npv_eval.py): MRR@25 of every answer file the stages wrote ─────────────────────────
import glob, json, os, shutil, time
from pathlib import Path
import numpy as np
import pandas as pd

_ev_t0 = time.time()
_EV = Path('/kaggle/working/npv_eval'); (_EV / 'answers').mkdir(parents=True, exist_ok=True)
_lab = pd.read_parquet('/kaggle/working/npv_private/labels.parquet')
_truth = dict(zip(_lab.molecule_id.astype(str), _lab.inchikey14.astype(str)))
from rdkit import Chem, RDLogger
RDLogger.DisableLog('rdApp.*')
_k14 = {}


def _key(smi):
    if smi not in _k14:
        try:
            m = Chem.MolFromSmiles(smi)
            _k14[smi] = Chem.MolToInchiKey(m)[:14] if m is not None else ''
        except Exception:
            _k14[smi] = ''
    return _k14[smi]


_rows, _ranks = [], []
for _f in sorted(glob.glob('/kaggle/working/**/*.csv', recursive=True), key=os.path.getmtime):
    if '/npv_comp/' in _f or '/npv_eval/' in _f:
        continue
    try:
        _s = pd.read_csv(_f, dtype=str, keep_default_na=False)
    except Exception:
        continue
    if not {'molecule_id', 'smiles'} <= set(_s.columns):
        continue
    _s = _s[_s.molecule_id.isin(_truth)]
    if len(_s) < 0.5 * len(_truth):
        continue
    _rk = {}
    for _m, _smis in zip(_s.molecule_id, _s.smiles):
        _r = 0
        for _i, _c in enumerate([x for x in str(_smis).split(';') if x][:25], 1):
            if _key(_c) == _truth[_m]:
                _r = _i
                break
        _rk[_m] = _r
    _r = np.array([_rk.get(m, 0) for m in _truth])
    _rel = os.path.relpath(_f, '/kaggle/working')
    _rows.append(dict(file=_rel, n=int(len(_s)), mrr=float(np.where(_r > 0, 1.0 / np.maximum(_r, 1), 0).mean()),
                      top1=float((_r == 1).mean()), top3=float(((_r >= 1) & (_r <= 3)).mean()),
                      top10=float(((_r >= 1) & (_r <= 10)).mean()), recall25=float((_r >= 1).mean()),
                      mtime=time.strftime('%H:%M:%S', time.gmtime(os.path.getmtime(_f)))))
    _ranks += [dict(file=_rel, molecule_id=m, rank=int(v)) for m, v in zip(_truth, _r)]
    shutil.copy(_f, _EV / 'answers' / _rel.replace('/', '__'))
_sum = pd.DataFrame(_rows)
_sum.to_csv(_EV / 'summary.csv', index=False)
pd.DataFrame(_ranks).to_parquet(_EV / 'ranks.parquet', index=False)
_lab.to_csv(_EV / 'labels.csv', index=False)
shutil.copy('/kaggle/working/npv_private/manifest.json', _EV / 'manifest.json')
try:
    json.dump([list(map(str, s)) for s in STAGES], open(_EV / 'stages.json', 'w'), indent=1)
except Exception:
    pass
_sizes = []
for _p in Path('/kaggle/working').iterdir():
    try:
        _b = sum(f.stat().st_size for f in _p.rglob('*') if f.is_file()) if _p.is_dir() else _p.stat().st_size
    except Exception:
        _b = -1
    _sizes.append((_b, _p.name))
open(_EV / 'working_sizes.txt', 'w').write('\n'.join(f'{b / 1e6:12.1f} MB  {n}' for b, n in sorted(_sizes, reverse=True)))
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 90)
print(_sum.to_string(index=False))
print(f'[npv-eval] {len(_sum)} answer files scored on {len(_truth)} molecules in {time.time() - _ev_t0:.0f} s | '
      f'session {(time.time() - NB_T0) / 3600:.2f} h', flush=True)
