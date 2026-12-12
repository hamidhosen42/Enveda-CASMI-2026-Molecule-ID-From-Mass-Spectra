"""XH smoke (Kaggle CPU, no submission): score a few cohort molecules with the notebook's OWN e160 scoring body (the ABCV2 harness),
but with our hard-negative tuned V10 checkpoint (hn_v10_cv_s10402.pt from the hosen42/casmi26-hnt-cv kernel output) as the only V10
checkpoint. Proves that the pipeline's loader accepts our file; scores are compared locally with the HNT kernel's own evaluation.
usage: .venv/bin/python work/hn/build_xh_smoke.py [n_molecules]"""
import ast, base64, hashlib, json, lzma, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); os.chdir(ROOT)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
CK = sys.argv[2] if len(sys.argv) > 2 else 'hn_v10_cv_s10402.pt'      # pass a name that does not exist to test the fallback path
TAG = sys.argv[3] if len(sys.argv) > 3 else 'XHS'
g = {'__name__': 'x', '__file__': os.path.join(ROOT, 'work/abcv/build_abcv2.py')}
exec(compile(open('work/abcv/build_abcv2.py').read(), 'build_abcv2.py', 'exec'), g)   # rewrites the ABCV2 notebooks with identical content
os.chdir(ROOT); sys.path.insert(0, 'work/hn'); import xh_patch
body, H2 = g['body'], g['H2']
CVLINE = "_v10_ckpts = [_v10_cv_hits[0]]"; assert body.count(CVLINE) == 1
# the harness scores the Stage-1 CV checkpoints; give it back XR5's two-checkpoint line (here both entries are the CV file, because
# the harness also points the "final" glob at the CV file), then apply exactly the XH edit that build_xh.py applies to the notebook
body = body.replace(CVLINE, xh_patch.OLD)
if len(sys.argv) > 4 and sys.argv[4] == 'real':   # the deployment pair: jnliang's FINAL V10 + our tuned checkpoint (the harness had pointed the final glob at the CV file)
    FG = "_v10_hits = sorted(_ig_glob.glob('/kaggle/input/**/best_validation_v10_fwdfrag.pt', recursive=True))"
    assert body.count(FG) == 1; body = body.replace(FG, FG.replace('best_validation_v10_fwdfrag.pt', 'final_v10_fwdfrag.pt'))
body = xh_patch.apply(body, CK)
ast.parse(body)
A_OLD = "assert all('best' in str(p) for p in [*A['ckpts']['v10'], "; assert H2.count(A_OLD) == 1
code = (H2.replace(A_OLD, "log('XH audit', A.get('hn_v10_used'), A.get('hn_v10'))\nassert all('best' in str(p) for p in [")
        .replace('__SMOKE__', str(N)).replace('__B85__', base64.b85encode(lzma.compress(body.encode())).decode()).replace('__SHA__', hashlib.sha256(body.encode()).hexdigest())
        .replace("/kaggle/working/abcv2_scores.json", "/kaggle/working/xh_smoke_scores.json"))
ast.parse(code)
json.dump({"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
           "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}, open(f'experiment/{TAG}_smoke.ipynb', 'w'))
src = json.load(open('experiment/sources_ABCV2.json')); src['kernelDataSources'] = sorted(set(src.get('kernelDataSources', []) + ['hosen42/casmi26-hnt-cv']))
json.dump(src, open('experiment/sources_XHS.json', 'w'))
print('ok xh smoke', N, os.path.getsize(f'experiment/{TAG}_smoke.ipynb'))
