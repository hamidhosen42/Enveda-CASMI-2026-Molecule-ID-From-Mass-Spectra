"""RP1/RP2: replay the EB2 pipeline (LB 0.481) on a labelled panel (hosen42/casmi26-replay-r3) in a commit run.

The panel's test.parquet / sample_submission.csv replace the visible test exactly the way the pipeline's own smoke
switch replaces it (cell 30 of the frozen 0.465 notebook sets COMP to another folder); train.parquet stays the
competition's. With CASMI_REPLAY_DIR set, the frozen cell 30 also sets IS_RERUN (every molecule, full budgets) and
the preflight id list. Nothing is submitted: the outputs (lists, evidence, neural scores, variants) are scored offline
against work/rp/out/truth.parquet.

usage: python build_rp_nb.py [base] [name] [smoke_n=0] -> experiment/<name>.ipynb + experiment/sources_<name>.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
base = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJ, "experiment", "EB2_0480_massprior_c04.ipynb")
name = sys.argv[2] if len(sys.argv) > 2 else "RP3_eb2_replay_pool"
SMOKE_N = int(sys.argv[3]) if len(sys.argv) > 3 else 0     # >0: a mass-spread subset of the panel (end-to-end smoke test)
PANEL = sys.argv[4] if len(sys.argv) > 4 else "dataset"     # 'dataset' (R1-R3, hosen42/casmi26-replay-rN) | 'np' (R4, built at run time)
nb = json.load(open(base))
if PANEL == "np":
    cfg = dict(test_sha256="", panel="R4_np_examples_train_excluded (built at run time)", molecules=243)
    SOURCE = ("RP_DIR = Path('/tmp/replay_comp'); RP_DIR.mkdir(parents=True, exist_ok=True)\n"
              "_npsrc = %r\n" % open(os.path.join(HERE, "np_panel.py")).read()
              + "_npns = {}; exec(compile(_npsrc, 'np_panel.py', 'exec'), _npns)\n"
              "_np_truth = _npns['build'](str(COMP / 'train.parquet'), str(RP_DIR), max_mass=900.0, write_train=True)\n"
              "_cfg = dict(panel='R4', molecules=len(_np_truth))\n"
              "del _np_truth   # the truth never leaves the notebook; molecule ids are md5(IK14)\n")
else:
    cfg = json.load(open(os.path.join(HERE, "panel", "REPLAY.json")))
    SOURCE = ("_m = sorted(_g.glob('/kaggle/input/**/REPLAY.json', recursive=True), key=len)\n"
              "assert _m, 'attach the replay dataset'\n"
              "_src = Path(_m[0]).parent; _cfg = _js.load(open(_m[0]))\n"
              "assert _hl.sha256((_src / 'replay_test.parquet').read_bytes()).hexdigest() == %r, 'replay panel differs'\n"
              "RP_DIR = Path('/tmp/replay_comp'); RP_DIR.mkdir(parents=True, exist_ok=True)\n"
              "for _f in ('test.parquet', 'sample_submission.csv'):      # renamed in the dataset so the pipeline's find() never sees them\n"
              "    _sh.copyfile(_src / ('replay_' + _f), RP_DIR / _f)\n" % cfg["test_sha256"])

SETUP = r'''# ── RP (hosen42): pipeline replay on a labelled panel, commit run only ───────────────────────────────────────
import glob as _g, base64 as _b64, json as _js, hashlib as _hl, shutil as _sh
%(source)sif %(smoke)d:                                              # smoke: every k-th molecule by neutral mass
    _t = pd.read_parquet(RP_DIR / 'test.parquet')
    _o = _t.groupby('molecule_id').precursor_mz.median().sort_values()
    _keep = set(_o.index[np.linspace(0, len(_o) - 1, %(smoke)d).round().astype(int)])
    _t[_t.molecule_id.isin(_keep)].to_parquet(RP_DIR / 'test.parquet', index=False)
    _ss = pd.read_csv(RP_DIR / 'sample_submission.csv', dtype=str)
    _ss[_ss.molecule_id.isin(_keep)].to_csv(RP_DIR / 'sample_submission.csv', index=False)
    print('RP SMOKE subset', len(_keep), 'molecules', flush=True)
if not (RP_DIR / 'train.parquet').exists():
    os.symlink(COMP / 'train.parquet', RP_DIR / 'train.parquet')
_cfg = globals().get('_cfg', {})
os.environ['CASMI_REPLAY_DIR'] = str(RP_DIR)
COMP = RP_DIR
SAMPLE_IDS = pd.read_csv(COMP / 'sample_submission.csv', dtype=str).molecule_id.tolist()
IS_RERUN, SHOW = True, False
_nb = _js.loads(_b64.b64decode(FROZEN_B64))
_c = ''.join(_nb['cells'][30]['source'])
_old = "IS_RERUN = bool(os.getenv('KAGGLE_IS_COMPETITION_RERUN')) or _sig != '654e030e4173780e945252b4a5adf70b'"
assert _c.count(_old) == 1, 'frozen cell 30 differs'
_c = _c.replace(_old, _old + " or bool(os.environ.get('CASMI_REPLAY_DIR'))")
_c += ("\nif os.environ.get('CASMI_REPLAY_DIR'):\n"
       "    COMP = os.environ['CASMI_REPLAY_DIR']\n"
       "    E004_PREFLIGHT['input_ids'] = sorted(set(pd.read_parquet(os.path.join(COMP, 'test.parquet'), columns=['molecule_id']).molecule_id.astype(str)))\n"
       "    print('REPLAY COMP', COMP, '| molecules', len(E004_PREFLIGHT['input_ids']), '| ICE_BUDGET', ICE_BUDGET, flush=True)\n")
_nb['cells'][30]['source'] = _c
_raw = _js.dumps(_nb).encode()
FROZEN_B64 = _b64.b64encode(_raw).decode(); FROZEN_SHA256 = _hl.sha256(_raw).hexdigest()
print('REPLAY', _cfg, '| molecules', len(SAMPLE_IDS), '| frozen patched', FROZEN_SHA256[:12], flush=True)
'''

CLEAN = r'''# ── RP (hosen42): keep the small outputs only (lists, evidence, neural scores, reports) ─────────────────────
import shutil as _sh
_keep = {'variants', 'variants_check'}
for _p in list(ROOT.iterdir()):
    try:
        if _p.is_dir() and _p.name not in _keep:
            _sh.rmtree(_p, ignore_errors=True)
        elif _p.is_file() and _p.stat().st_size > 300 << 20:
            _p.unlink()
    except Exception as _e:
        print('clean', _p, _e)
print('RP OUTPUTS', sorted(p.name for p in ROOT.iterdir()), flush=True)
'''

cells = nb["cells"]
i14 = [i for i, c in enumerate(cells) if c["cell_type"] == "code" and "".join(c["source"]).startswith("BUNDLE = materialise_sources()")]
assert len(i14) == 1
cells.insert(i14[0], dict(cell_type="code", execution_count=None, metadata={}, outputs=[], source=(SETUP.replace("%(source)s", SOURCE.replace("%", "%%")) % dict(smoke=SMOKE_N)).splitlines(keepends=True)))
cells.append(dict(cell_type="code", execution_count=None, metadata={}, outputs=[], source=CLEAN.splitlines(keepends=True)))
cells[0]["source"] = ("# %s · pipeline replay (no submission)\n\n**hosen42 experiment.** The EB2 pipeline (LB 0.481) run on a labelled replay "
                      "panel (%s, %d molecules) instead of the visible test, for offline validation of re-ranking rules.\n\n---\n\n"
                      % (name, cfg["panel"], cfg["molecules"])) + "".join(cells[0]["source"])
json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1, ensure_ascii=False)
src = json.load(open(os.path.join(PROJ, "experiment", "sources_eb.json")))
if PANEL != "np":
    src["datasetDataSources"] = src["datasetDataSources"] + ["hosen42/casmi26-replay-r3"]
json.dump(src, open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
print("wrote", name, "| setup cell at", i14[0], "| cells", len(cells))
