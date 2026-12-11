"""Kaggle CPU smoke for the XC C2 cells: installs the pipeline's rdkit wheel, then runs work/xc/test_xc.py on every rule/scope/cap/threshold
combination (rerun + commit modes, missing weak helper, rule error -> arm a only). usage: .venv/bin/python work/xc/build_smoke.py"""
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
files = {n: open(f'work/xc/{n}').read() for n in ['test_xc.py', 'cell40_XR5.py'] + [f'cell40_XCT{i}.py' for i in range(1, 12)]}
cases = [('cell40_XCT1.py', 'm1,m2,m11,m14'), ('cell40_XCT2.py', 'm1,m2,m10,m14'), ('cell40_XCT3.py', 'm1,m2,m8,m11,m14'), ('cell40_XCT4.py', 'm1,m2,m10,m14'),
         ('cell40_XCT5.py', 'm1,m2,m8,m11,m13,m14'), ('cell40_XCT6.py', 'm1,m14'), ('cell40_XCT7.py', 'm1,m2,m9,m10,m11,m14'),
         ('cell40_XCT8.py', 'm1,m2,m8,m11'), ('cell40_XCT9.py', 'm1'), ('cell40_XCT10.py', 'm1,m2'), ('cell40_XCT11.py', 'm1,m8,m11,m14'),
         ('cell40_XCT10.py', 'm1', '--noweak'), ('cell40_XCT11.py', 'm1', '--noweak'), ('cell40_XCT10.py', 'm1,m2', '--commit'),
         ('cell40_XCT1.py', 'm1,m2,m5,m11,m14', '--commit'), ('cell40_XCT3.py', 'm1,m2,m5,m8,m11,m14', '--commit'), ('cell40_XCT5.py', 'm1,m2,m5,m8,m11,m13,m14', '--commit'),
         ('cell40_XCT8.py', 'm1,m2,m5,m8,m11', '--commit'),
         ('cell40_XCT3.py', 'm1', '--boom'), ('cell40_XCT8.py', 'm1', '--boom'), ('cell40_XCT3.py', 'm1,m2,m8,m11,m14', '--noweak'), ('cell40_XR5.py', 'm1', '--xr5')]
code = f'''import glob, json, os, subprocess, sys
whl = sorted(glob.glob('/kaggle/input/**/rdkit-2026.3.3-*cp313*.whl', recursive=True)); print('wheel', whl[:1])
try:
    import rdkit
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
import rdkit; print('python', sys.version.split()[0], 'rdkit', rdkit.__version__)
os.makedirs('/kaggle/working/xc', exist_ok=True); os.chdir('/kaggle/working/xc')
FILES = json.loads({json.dumps(json.dumps(files))})
for n, s in FILES.items():
    open(n, 'w').write(s)
open('test_xr5.py', 'w').write(FILES['test_xc.py'].replace('_c2_nrule', '_x'))
CASES = {cases!r}
ok = 0
for c in CASES:
    flag = c[2] if len(c) > 2 else ''
    args = ['test_xr5.py', c[0], c[1]] if flag == '--xr5' else ['test_xc.py', c[0], c[1]] + ([flag] if flag else [])
    r = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    print(r.stdout.strip()[-500:], r.stderr.strip()[-800:] if r.returncode else '')
    ok += (r.returncode == 0 and r.stdout.strip().endswith('PASS'))
print('passed', ok, 'of', len(CASES))
assert ok == len(CASES)
print('XC SMOKE OK')
'''
import ast; ast.parse(code)
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
      "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
json.dump(nb, open('experiment/XCS_smoke.ipynb', 'w'))
json.dump({"datasetDataSources": ["metric/rdkit-2026-3-3-wheel"], "competitionDataSources": [], "kernelDataSources": []}, open('experiment/sources_XCS.json', 'w'))
print('ok', os.path.getsize('experiment/XCS_smoke.ipynb'))
