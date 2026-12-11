"""Build XH* = a base pipeline notebook (XR5 / XC1 / XC2 ...) whose two V10 'seeds' (final + Stage-1 CV checkpoint, averaged by the
e160 cell 37) are replaced by OUR hard-negative tuned checkpoints (HNT full + HNT cv kernel outputs). Only cell 0 (title) and
cell 37 (V10 checkpoint list + an audit line) change; every other cell, the C2 rules and the data flow stay as in the base.
usage: .venv/bin/python work/hn/build_xh.py NAME BASE_NB FULL_CKPT_NAME|keep CV_CKPT_NAME CV_KERNEL [FULL_KERNEL]
  FULL_CKPT_NAME 'keep' = keep jnliang's final_v10_fwdfrag.pt as seed 1 and replace only the Stage-1 CV seed by ours
  (= the leak-free 'avg' analog: one original + one tuned V10, measured on the ABCV2 cohort)
  e.g. .venv/bin/python work/hn/build_xh.py XH1 experiment/XR5.ipynb keep hn_v10_cv_s10402.pt hosen42/casmi26-hnt-cv
writes experiment/NAME.ipynb and experiment/sources_NAME.json (base sources + the HNT kernel output(s))."""
import ast, base64, json, os, re, sys, zlib
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
NAME, BASE, FULL_CK, CV_CK, CV_KERNEL = sys.argv[1:6]; FULL_KERNEL = sys.argv[6] if len(sys.argv) > 6 else None
src = lambda c: ''.join(c['source']) if isinstance(c['source'], list) else c['source']
nb = json.load(open(BASE))
c37 = src(nb['cells'][37])
m = re.search(r"_E160_CELL35_Z = '([A-Za-z0-9+/=]+)'", c37); assert m, 'cell 37 payload not found'
body = zlib.decompress(base64.b64decode(m.group(1))).decode()
OLD = "_v10_ckpts = [_v10_hits[0]] + ([_v10_cv_hits[0]] if _v10_cv_hits else [])"
assert body.count(OLD) == 1, 'V10 checkpoint line not found exactly once'
FULL_EXPR = "[_v10_hits[0]]" if FULL_CK == 'keep' else f"sorted(_ig_glob.glob('/kaggle/input/**/{FULL_CK}', recursive=True))"
NEW = (f"_hn_full = {FULL_EXPR}; "
       f"_hn_cv = sorted(_ig_glob.glob('/kaggle/input/**/{CV_CK}', recursive=True))\n"
       "        assert _hn_full and _hn_cv, 'ours (XH): hard-negative V10 checkpoints missing'\n"
       "        _v10_ckpts = [_hn_full[0], _hn_cv[0]]   # ours (XH): seed 2 (Stage-1 CV) replaced by our hard-negative tuned V10\n"
       "        _audit['hn_v10'] = [str(p) for p in _v10_ckpts]")
body2 = body.replace(OLD, NEW); ast.parse(body2)
z = base64.b64encode(zlib.compress(body2.encode('utf-8'), 9)).decode()
c37n = c37.replace(m.group(1), z); assert c37n != c37
nb['cells'][37]['source'] = c37n
c0 = src(nb['cells'][0])
nb['cells'][0]['source'] = (f"## {NAME}: {os.path.basename(BASE)[:-6]} with V10 seeds = [{'jnliang final_v10_fwdfrag.pt' if FULL_CK == 'keep' else FULL_CK}, OUR hard-negative tuned {CV_CK}]\n"
                            "Listwise fine-tune of jnliang's public V10 (CC0) on same-formula train-molecule negatives; recipe validated leak-free on "
                            "the 516-molecule ABCV2 cohort (Stage-1 protocol). Only cell 37's V10 checkpoint list changes.\n\n" + c0)
json.dump(nb, open(f'experiment/{NAME}.ipynb', 'w'))
bs = os.path.basename(BASE)[:-6]
sp = f'experiment/sources_{bs}.json' if os.path.exists(f'experiment/sources_{bs}.json') else 'experiment/sources_XC.json'
s = json.load(open(sp)); s['kernelDataSources'] = list(dict.fromkeys((s.get('kernelDataSources') or []) + [CV_KERNEL] + ([FULL_KERNEL] if FULL_KERNEL else [])))
json.dump(s, open(f'experiment/sources_{NAME}.json', 'w'), indent=1)
diff = [i for i, (a, b) in enumerate(zip(json.load(open(BASE))['cells'], nb['cells'])) if src(a) != src(b)]
print('ok', NAME, 'changed cells', diff, 'sources from', sp)
