"""XH smoke (Kaggle CPU, no submission): score a few cohort molecules with the notebook's OWN e160 scoring body (the ABCV2 harness),
but with our hard-negative tuned V10 checkpoint (hn_v10_cv_s10402.pt from the hosen42/casmi26-hnt-cv kernel output) as the only V10
checkpoint. Proves that the pipeline's loader accepts our file; scores are compared locally with the HNT kernel's own evaluation.
usage: .venv/bin/python work/hn/build_xh_smoke.py [n_molecules]"""
import ast, base64, hashlib, json, lzma, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); os.chdir(ROOT)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
g = {'__name__': 'x', '__file__': os.path.join(ROOT, 'work/abcv/build_abcv2.py')}
exec(compile(open('work/abcv/build_abcv2.py').read(), 'build_abcv2.py', 'exec'), g)   # rewrites the ABCV2 notebooks with identical content
os.chdir(ROOT)
body, H2 = g['body'], g['H2']
OLD = "_v10_ckpts = [_v10_cv_hits[0]]"; assert body.count(OLD) == 1
body = body.replace(OLD, "_v10_ckpts = sorted(_ig_glob.glob('/kaggle/input/**/hn_v10_cv_s10402.pt', recursive=True))[:1]\n        assert _v10_ckpts, 'XH smoke: our V10 checkpoint is missing'")
ast.parse(body)
A_OLD = "assert all('best' in str(p) for p in [*A['ckpts']['v10'], "; assert H2.count(A_OLD) == 1
code = (H2.replace(A_OLD, "assert 'hn_v10_cv_s10402' in str(A['ckpts']['v10']), A['ckpts']\nassert all('best' in str(p) for p in [")
        .replace('__SMOKE__', str(N)).replace('__B85__', base64.b85encode(lzma.compress(body.encode())).decode()).replace('__SHA__', hashlib.sha256(body.encode()).hexdigest())
        .replace("/kaggle/working/abcv2_scores.json", "/kaggle/working/xh_smoke_scores.json"))
ast.parse(code)
json.dump({"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
           "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}, open('experiment/XHS_smoke.ipynb', 'w'))
src = json.load(open('experiment/sources_ABCV2.json')); src['kernelDataSources'] = sorted(set(src.get('kernelDataSources', []) + ['hosen42/casmi26-hnt-cv']))
json.dump(src, open('experiment/sources_XHS.json', 'w'))
print('ok xh smoke', N, os.path.getsize('experiment/XHS_smoke.ipynb'))
