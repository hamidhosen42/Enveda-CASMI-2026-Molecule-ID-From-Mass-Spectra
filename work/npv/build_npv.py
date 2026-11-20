"""Build an NPV bench notebook: the public 0.495 notebook (work/tp/t0.ipynb) run in full on a pseudo-test made from
enveda-np-examples (250 timsTOF natural products, same instrument and processing as the hidden test).

usage: python build_npv.py NAME REGIME [N_MOLECULES]
  REGIME c1: drop only the enveda-np-examples rows from train.parquet (other libraries keep their spectra
             of these structures -> simulates Class 1, "structure has public reference spectra")
  REGIME c2: drop every train.parquet row of these structures and their external-library references
             (APEX sources) -> simulates Class 2, "structure known (pool/PubChem), no public spectra"
  N_MOLECULES: optional cap (smoke runs), 0 = all

What changes versus the 0.495 notebook (nothing else):
  * a prelude cell writes /kaggle/working/npv_comp/{train,test}.parquet + sample_submission.csv and keeps the
    labels in /kaggle/working/npv_private/labels.parquet (no pipeline code reads that folder);
  * outer cell 7: COMP -> npv_comp (so the run is a full "rerun", not the fast commit path);
  * frozen pipeline cell 30 (commit/rerun switch): COMP -> npv_comp, IS_RERUN True (FROZEN_B64 / FROZEN_SHA256
    re-encoded so the runner's hash check still holds);
  * outer cells 26 (network) and 27 (APEX): their /kaggle/input globs for train/test -> npv_comp; APEX drops
    held-out structures' external references in regime c2;
  * an evaluation cell at the end scores every answer file the stages wrote (MRR@25, official-style keys).
"""
import ast, base64, hashlib, json, sys
from pathlib import Path

PROJ = Path(__file__).resolve().parents[2]
SRC = PROJ / 'work/tp/t0.ipynb'
NAME, REGIME = sys.argv[1], sys.argv[2]
NMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 0
assert REGIME in ('c1', 'c2', 'x2'), REGIME

nb = json.loads(SRC.read_text())
cells = nb['cells']


def src(i):
    return ''.join(cells[i]['source'])


def set_src(i, s):
    cells[i]['source'] = s.splitlines(keepends=True)


def replace_once(s, old, new, what):
    n = s.count(old)
    assert n == 1, f'{what}: expected 1 occurrence, found {n}'
    return s.replace(old, new)


# ---- 1. frozen pipeline cell 30 patch + re-encode -------------------------------------------------------------
c13 = src(13)
tree = ast.parse(c13)
seg = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ('FROZEN_B64', 'FROZEN_SHA256'):
        seg[node.targets[0].id] = (ast.get_source_segment(c13, node.value), node.value.value)
old_b64_lit, old_b64 = seg['FROZEN_B64']
old_sha_lit, old_sha = seg['FROZEN_SHA256']
frozen_txt = base64.b64decode(old_b64).decode()
assert hashlib.sha256(frozen_txt.encode()).hexdigest() == old_sha
fz = json.loads(frozen_txt)
f30 = ''.join(fz['cells'][30]['source'])
anchor = "IS_RERUN = bool(os.getenv('KAGGLE_IS_COMPETITION_RERUN')) or _sig != '654e030e4173780e945252b4a5adf70b'\n"
f30 = replace_once(f30, anchor, anchor +
                   "if os.environ.get('NPV_COMP'):   # NPV bench: run the full pipeline on the np-examples pseudo-test\n"
                   "    COMP = os.environ['NPV_COMP']; IS_RERUN = True\n"
                   "    # E004 preflight (cell 28) ran on the official COMP; cells 50/54 assert processed ids == its input_ids\n"
                   "    # (the p5tail runner re-executes this cell without cell 28, so E004_PREFLIGHT may be absent)\n"
                   "    if 'E004_PREFLIGHT' in globals(): E004_PREFLIGHT['input_ids'] = sorted(set(__import__('pandas').read_parquet(\n"
                   "        os.path.join(COMP, 'test.parquet'), columns=['molecule_id']).molecule_id.astype(str)))\n",
                   'frozen cell 30')
fz['cells'][30]['source'] = f30.splitlines(keepends=True)
# keep the frozen notebook's own JSON layout as close as possible: compact separators like the original?
new_txt = json.dumps(fz, ensure_ascii=False, separators=(',', ':'))
new_sha = hashlib.sha256(new_txt.encode()).hexdigest()
new_b64 = base64.b64encode(new_txt.encode()).decode()
c13 = replace_once(c13, old_b64_lit, repr(new_b64), 'FROZEN_B64 literal')
set_src(13, c13)
# every place that pins the frozen hash
for c in cells:
    s = ''.join(c['source'])
    if old_sha in s:
        c['source'] = s.replace(old_sha, new_sha).splitlines(keepends=True)

# ---- 2. outer cell 7: COMP override -----------------------------------------------------------------------------
c7 = src(7)
a7 = "assert COMP is not None, 'Attach the competition data (enveda-CASMI26-molecule-id-mass-spectra)'\n"
c7 = replace_once(c7, a7, a7 + "if os.environ.get('NPV_COMP'):\n    COMP = Path(os.environ['NPV_COMP'])   # NPV bench\n", 'cell 7')
set_src(7, c7)

# ---- 3. outer cell 26 (D-L1 network): train/test globs -----------------------------------------------------------
c26 = src(26)
c26 = replace_once(c26, 'sorted(Path(inp).rglob("train.parquet"),', 'sorted(_npv_glob(inp, "train.parquet"),', 'cell 26 train')
c26 = replace_once(c26, 'sorted(Path(inp).rglob("test.parquet"),', 'sorted(_npv_glob(inp, "test.parquet"),', 'cell 26 test')
set_src(26, c26)

# ---- 4. outer cell 27 (APEX): test glob + held-out reference filter ---------------------------------------------
c27 = src(27)
c27 = replace_once(c27, "test_paths = sorted(glob.glob(inp + '/**/test.parquet', recursive=True),",
                   "test_paths = sorted([str(p) for p in _npv_glob(inp, 'test.parquet')],", 'cell 27 test')
c27 = replace_once(c27, "    if not refs:\n        print('[apex-extlib] No external reference spectra available",
                   "    refs = _npv_filter_refs(refs)\n    if not refs:\n        print('[apex-extlib] No external reference spectra available",
                   'cell 27 refs')
set_src(27, c27)

# ---- 5. prelude and evaluation cells ------------------------------------------------------------------------------
if REGIME == 'x2':   # XN bench: extlib structures not in train (work/xn)
    PRELUDE = (PROJ / 'work/xn/xn_prelude.py').read_text().replace('__XN_KEYS__', (PROJ / 'work/xn/xn_keys_mass.json').read_text())
else:
    PRELUDE = (Path(__file__).parent / 'npv_prelude.py').read_text().replace('__REGIME__', REGIME).replace('__NMAX__', str(NMAX))
EVAL = (Path(__file__).parent / 'npv_eval.py').read_text()


def code_cell(s):
    return {'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': s.splitlines(keepends=True)}


cells.insert(7, code_cell(PRELUDE))   # before the session cell (old 7, now 8)
cells.append(code_cell(EVAL))

# slim: drop markdown, clear outputs (Kaggle push limit ~1 MB)
nb['cells'] = [c for c in cells if c['cell_type'] == 'code']
for c in nb['cells']:
    c['outputs'] = []; c['execution_count'] = None
out = PROJ / f'experiment/{NAME}.ipynb'
out.write_text(json.dumps(nb, ensure_ascii=False, separators=(',', ':')))
meta = json.loads((PROJ / 'work/tp/t0.meta.json').read_text())
srcs = {k: meta.get(k) for k in ('datasetDataSources', 'kernelDataSources', 'competitionDataSources', 'machineShape')}
(PROJ / f'experiment/sources_{NAME}.json').write_text(json.dumps(srcs, indent=1))
print(out, out.stat().st_size, 'frozen sha', old_sha[:12], '->', new_sha[:12], 'regime', REGIME, 'nmax', NMAX)
