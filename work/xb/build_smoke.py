"""Kaggle CPU smoke for XB1..XB4: installs the pipeline's rdkit wheel, then runs work/xb/test_xb.py on the XR5 and XB C2 cells
(rerun + commit modes, missing weak helper, arm b error). usage: .venv/bin/python work/xb/build_smoke.py"""
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
files = {n: open(f'work/xb/{n}').read() for n in ['test_xb.py'] + [f'cell40_{v}.py' for v in ('XR5', 'XB1', 'XB2', 'XB3', 'XB4')]}
cases = [('cell40_XR5.py', 'm1', ''), ('cell40_XB1.py', 'm1,m2,m3,m4,m7', ''), ('cell40_XB2.py', 'm1,m2,m4,m7', ''),
         ('cell40_XB3.py', 'm1,m2', ''), ('cell40_XB4.py', 'm1,m4,m7', ''), ('cell40_XB1.py', 'm1,m2,m3,m4,m5,m7', '--commit'),
         ('cell40_XB2.py', 'm1,m2,m4,m5,m7', '--commit'), ('cell40_XB3.py', 'm1,m2', '--commit'), ('cell40_XB4.py', 'm1,m4,m5,m7', '--commit')]
code = f'''import glob, json, os, subprocess, sys
whl = sorted(glob.glob('/kaggle/input/**/rdkit-2026.3.3-*cp313*.whl', recursive=True)); print('wheel', whl[:1])
try:
    import rdkit
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
import rdkit; print('python', sys.version.split()[0], 'rdkit', rdkit.__version__)
os.makedirs('/kaggle/working/xb', exist_ok=True); os.chdir('/kaggle/working/xb')
FILES = json.loads({json.dumps(json.dumps(files))})
for n, s in FILES.items():
    open(n, 'w').write(s)
CASES = {cases!r}
ok = 0
for cell, exp, flag in CASES:
    r = subprocess.run([sys.executable, 'test_xb.py', cell, exp] + ([flag] if flag else []), capture_output=True, text=True)
    print(r.stdout.strip()[-600:], r.stderr.strip()[-800:] if r.returncode else '')
    ok += (r.returncode == 0 and 'PASS' in r.stdout)
nowk = FILES['test_xb.py'].replace("_weak_group=lambda w: ['m1', 'm2', 'm3', 'm6'])", ")")
assert nowk != FILES['test_xb.py']; open('test_nowk.py', 'w').write(nowk)
boom = FILES['cell40_XB2.py'].replace("    st, out = _c2c.Counter(), []\\n", "    st, out = _c2c.Counter(), []\\n    if arm == 'b': raise ValueError('boom')\\n", 1)
assert boom != FILES['cell40_XB2.py']; open('cell_boom.py', 'w').write(boom)
for args in (['test_nowk.py', 'cell40_XB3.py', 'm1'], ['test_nowk.py', 'cell40_XB4.py', 'm1'], ['test_xb.py', 'cell_boom.py', 'm1']):
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    print(r.stdout.strip()[-600:], r.stderr.strip()[-800:] if r.returncode else '')
    ok += (r.returncode == 0 and 'PASS' in r.stdout)
print('passed', ok, 'of', len(CASES) + 3)
assert ok == len(CASES) + 3
print('XB SMOKE OK')
'''
import ast; ast.parse(code)
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
      "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
json.dump(nb, open('experiment/XBS_smoke.ipynb', 'w'))
json.dump({"datasetDataSources": ["metric/rdkit-2026-3-3-wheel"], "competitionDataSources": [], "kernelDataSources": []},
          open('experiment/sources_XBS.json', 'w'))
print('ok', os.path.getsize('experiment/XBS_smoke.ipynb'))
