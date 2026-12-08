"""Build XR4 = X531 (LB 0.532; copy of work/s3/build_s3.py applied to X531) with the analog ranker swapped to our own leak-free R4 model (r4_noab).

Only change vs C1:
  * cell 31: two extra embedded files - analog_ranker_r4.txt (trained by work/analog_r4/train_r4.py on Kaggle run
    hosen42/casmi26-r4-analog-full) and r4_calib.json (monotone quantile map of r4 scores onto the ar3 score scale,
    so the absolute thresholds downstream - AGREE_MIN_PRED, clip(-3, 3), AN2_MIN_PRED - keep their meaning).
  * cell 32: ANALOG_MODEL = 'analog_ranker_r4.txt' and the prediction goes through the calibration map.
Also writes S3S_smoke.ipynb: CPU smoke test of the same embedded files on the 400 visible test molecules that
compares ar3 vs calibrated r4 (schema, NaNs, top-analog agreement, AN2-floor share).
"""
import ast
import base64
import copy
import hashlib
import json
import lzma
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RUN = os.path.join(ROOT, "experiment/runs/R4_full")
c1 = json.load(open(os.path.join(ROOT, "experiment/X531_s531.ipynb")))


def pack(path):
    b = open(path, "rb").read()
    return hashlib.sha256(b).hexdigest(), base64.b85encode(lzma.compress(b, preset=9)).decode()


# Test-domain shift (from the S3 smoke run on the visible test, unlabeled scores only): calibrated r4 top scores sit
# ~0.5 below ar3's (median -2.46 vs -2.02; AN2 floor pass 7.1% vs 17.4%). A constant +0.5 restores ar3's AN2 volume
# (48 vs 49 molecules), so S3 changes which analog is inserted, not how many. NP-panel gating precision is equal.
TEST_SHIFT = 0.5
cal = json.load(open(os.path.join(RUN, "r4_calib.json")))
cal = {"r_q": cal["r_q"], "a_q": [v + TEST_SHIFT for v in cal["a_q"]], "test_shift": TEST_SHIFT}
cal_path = os.path.join(HERE, "r4_calib_xr4.json")
json.dump(cal, open(cal_path, "w"))
new_files = {"analog_ranker_r4.txt": pack(os.path.join(RUN, "analog_ranker_r4.txt")),
             "r4_calib.json": pack(cal_path)}

# ---- S3 ----
nb = copy.deepcopy(c1)
s31 = "".join(nb["cells"][31]["source"])
j = s31.find("}.items()")
assert j > 0 and s31.count("}.items()") == 1
add = "".join(f", {k!r}: {v!r}" for k, v in new_files.items())
s31 = s31[:j] + add + s31[j:]
nb["cells"][31]["source"] = s31
smoke_s31 = s31
# S3 itself does not need the old ranker: drop its entry to keep the notebook at C1's size
i0 = s31.find("{'analog_core.py'")
d = ast.literal_eval(s31[i0:s31.find("}.items()") + 1])
assert "analog_ranker3.txt" in d
del d["analog_ranker3.txt"]
nb["cells"][31]["source"] = s31[:i0] + repr(d) + s31[s31.find("}.items()") + 1:]

s32 = "".join(nb["cells"][32]["source"])
OLD_M = "ANALOG_MODEL = 'analog_ranker3.txt'"
OLD_P = "f['pred'] = model.predict(f[feats])"
OLD_L = "    feats = model.feature_name()\n"
for o in (OLD_M, OLD_P, OLD_L):
    assert s32.count(o) == 1, o
s32 = s32.replace(OLD_M, "ANALOG_MODEL = 'analog_ranker_r4.txt'   # S3: own leak-free R4 ranker (was analog_ranker3.txt)")
s32 = s32.replace(OLD_L, OLD_L + (
    "    _r4c = None\n"
    "    if ANALOG_MODEL.endswith('_r4.txt'):   # S3: map r4 scores onto the ar3 scale (monotone, ranking unchanged)\n"
    "        import json as _json\n"
    "        _r4c = _json.load(open(os.path.join(dst, 'r4_calib.json')))\n"
    "        _rq, _aq = np.asarray(_r4c['r_q']), np.asarray(_r4c['a_q'])\n"
    "        print('[analog] S3 r4 ranker, %d feats, calib %d pts' % (len(feats), len(_rq)))\n"))
s32 = s32.replace(OLD_P, "f['pred'] = model.predict(f[feats])\n"
                         "            if _r4c is not None:\n"
                         "                _x = f['pred'].to_numpy()\n"
                         "                _xc = np.clip(_x, _rq[0], _rq[-1])\n"
                         "                f['pred'] = np.interp(_xc, _rq, _aq) + (_x - _xc)")
nb["cells"][32]["source"] = s32
nb["cells"][0]["source"] = ("## XR4: X531 (0.532) with our own leak-free analog ranker R4 (eligibility: replaces analog_ranker3.txt, which has no public training code)\n\nIdentical to X531 except the analog "
                            "ranker: analog_ranker_r4.txt trained by our own code (structure-disjoint folds, fold-safe FPNet "
                            "fold0 features only) plus a monotone score calibration onto the previous ranker's scale.\n\n"
                            + "".join(nb["cells"][0]["source"]))
json.dump(nb, open(os.path.join(ROOT, "experiment/XR4_s531.ipynb"), "w"), indent=1)

# ---- smoke ----
smoke = r'''import glob, os, sys, shutil, time, json, collections
import numpy as np, pandas as pd, subprocess
try:
    import rdkit  # noqa
except ImportError:
    v = f"cp{sys.version_info.major}{sys.version_info.minor}"
    whl = sorted(glob.glob(f"/kaggle/input/**/rdkit-2026.3.3-{v}-*.whl", recursive=True))
    subprocess.run([sys.executable, "-m", "pip", "install", "--no-index", "--no-deps", whl[0]], check=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True))
from pathlib import Path
COMP = Path(os.path.dirname(sorted(find('test.parquet'), key=len)[0]))
dst = '/kaggle/working/analog_src'
shutil.copytree(str(_v66ag_input), dst, dirs_exist_ok=True)
sys.path.insert(0, dst)
import analog_core as ac, lightgbm as lgb
t0 = time.time()
code = os.path.dirname(os.path.dirname(find('casmi26-v3-models/code/casmi/fpnet.py')[0]))
ab = find('casmi26-v3-models/fpnet_*.pt'); fold0 = find('fpnet_fold0.pt')[0]
bits = np.load(find('casmi26-v2-pool/fp_bits.npy')[0])
r = subprocess.run([sys.executable, os.path.join(dst, 'analog_fpnet.py'), str(COMP / 'test.parquet'), '/kaggle/working/lg.npz', code, fold0, *ab], capture_output=True, text=True)
print((r.stdout + r.stderr)[-500:])
z = np.load('/kaggle/working/lg.npz'); logits = {k: (a.astype(np.float32), b.astype(np.float32)) for k, a, b in zip(z['keys'], z['ab'], z['f0'])}
lib = ac.library_from_parquet(str(COMP / 'train.parquet'))
print('library', len(lib.prec), 'fpnet', len(logits), round(time.time() - t0))
m3 = lgb.Booster(model_file=os.path.join(dst, 'analog_ranker3.txt'))
m4 = lgb.Booster(model_file=os.path.join(dst, 'analog_ranker_r4.txt'))
c = json.load(open(os.path.join(dst, 'r4_calib.json'))); rq, aq = np.asarray(c['r_q']), np.asarray(c['a_q'])
assert set(m4.feature_name()) <= set(m3.feature_name()) | set(), m4.feature_name()
test = pd.read_parquet(COMP / 'test.parquet').sort_values('base_peak_intensity', ascending=False)
qs = {}
for t in test.itertuples(index=False):
    m, i = ac.top_peaks(t.ms2_mzs, t.ms2_normalized_intensities, t.precursor_mz)
    if len(m) >= 3: qs.setdefault(t.molecule_id, []).append((t.adduct, float(t.precursor_mz), m, i))
rows, cache, aud = [], {}, collections.Counter()
for mid in test.molecule_id.unique():
    q = qs.get(mid, [])
    dm, _ = ac.direct_match(lib, q); nb = ac.neighbours(lib, q)
    cands = ac.generate_candidates(lib, nb) if nb else None
    if cands is None or cands.empty: aud['no_cands'] += 1; continue
    f = ac.features(cands, q, frag_cache=cache); zz = logits.get(mid)
    f = ac.add_fp_features(f, zz[0] if zz else None, zz[1] if zz else None, bits)
    p3 = m3.predict(f[m3.feature_name()]); x = m4.predict(f[m4.feature_name()]); xc = np.clip(x, rq[0], rq[-1])
    p4 = np.interp(xc, rq, aq) + (x - xc)
    assert np.isfinite(p3).all() and np.isfinite(p4).all()
    i3, i4 = int(np.argmax(p3)), int(np.argmax(p4))
    rows.append(dict(molecule_id=mid, direct=float(dm), n=len(f), top3=f.ik14.iloc[i3], top4=f.ik14.iloc[i4],
                     p3=float(p3[i3]), p4=float(p4[i4]), r4_raw=float(x.max())))
    aud['ok'] += 1
R = pd.DataFrame(rows); R.to_csv('/kaggle/working/s3_smoke.csv', index=False)
E = R[R.direct < 0.8]
rep = dict(audit=dict(aud), n=len(R), same_top_all=float((R.top3 == R.top4).mean()), n_elig=len(E),
           same_top_elig=float((E.top3 == E.top4).mean()) if len(E) else None,
           floor_share_ar3=float((E.p3 >= -0.5).mean()) if len(E) else None,
           floor_share_r4=float((E.p4 >= -0.5).mean()) if len(E) else None,
           spearman_top=float(R[['p3', 'p4']].corr('spearman').iloc[0, 1]), secs=round(time.time() - t0))
json.dump(rep, open('/kaggle/working/s3_smoke.json', 'w')); print('SMOKE', json.dumps(rep))
'''
cells = [{"cell_type": "markdown", "metadata": {}, "source": "# S3 smoke (CPU): ar3 vs calibrated R4 on visible test"},
         {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": smoke_s31},
         {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": smoke}]
sm = {"nbformat": 4, "nbformat_minor": 5, "metadata": c1["metadata"], "cells": cells}
json.dump(sm, open(os.path.join(ROOT, "experiment/XR4S_smoke.ipynb"), "w"), indent=1)
print("XR4 + smoke written", {k: v[0][:12] for k, v in new_files.items()})
