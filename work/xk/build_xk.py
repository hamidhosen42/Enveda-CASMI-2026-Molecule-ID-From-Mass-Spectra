"""Build XK variants on XR4 (own R4 ranker, LB 0.532).
 base change : APRIOR_KEEP1 True -> False (adduct-pattern prior may change rank 1; its own shield stays on: ExtLib-changed
               lists and library >= 0.90 keep their leader). Public arms (alexchilton "79 arms"): +0.004, +0.001, 0.000.
               The weak-group/VT-stratum test compares rank 1 "before UNIQ"; that file is written after APRIOR, so an APRIOR
               move would wrongly look like an ExtLib move. It now reads the list before APRIOR (identical when KEEP1 True).
 --npx X     : NPX_LEAD_MAX 0.02 -> X
 --xa        : work/xk/xa_cell.py after STRAT
 fast commit : commit run (visible test) writes the sample submission and turns the remaining cells into no-ops, so a commit
               costs ~2 min GPU. The scoring rerun (IS_RERUN from cell 2) runs everything.
usage: build_xk.py IN.ipynb OUT.ipynb [--npx X] [--xa] [--keep1]"""
import argparse, ast, base64, hashlib, json, lzma, re
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--npx'); ap.add_argument('--xa', action='store_true'); ap.add_argument('--keep1', action='store_true')
a = ap.parse_args(); nb = json.load(open(a.inp)); C = nb['cells']
src = lambda i: ''.join(C[i]['source'])
def rep(s, x, y):
    assert s.count(x) == 1, (s.count(x), x); return s.replace(x, y)
if not a.keep1:
    C[1]['source'] = rep(src(1), 'APRIOR_KEEP1 = True ', 'APRIOR_KEEP1 = False')
    P = "'submission_pre_uniq.csv'"
    N = "('submission_pre_aprior.csv' if os.path.exists(os.path.join(work, 'submission_pre_aprior.csv')) else 'submission_pre_uniq.csv')"
    C[37]['source'] = rep(src(37), P, N)
    s = src(33); m = re.search(r"b85decode\('([^']+)'\)\)\nassert _v66ag_hash\.sha256\(_v66ag_body\)\.hexdigest\(\) == '([0-9a-f]+)'", s)
    body = lzma.decompress(base64.b85decode(m.group(1))).decode(); assert hashlib.sha256(body.encode()).hexdigest() == m.group(2)
    body = rep(body, P, N); ast.parse(body); b = body.encode()
    C[33]['source'] = s.replace(m.group(1), base64.b85encode(lzma.compress(b, preset=9)).decode()).replace(m.group(2), hashlib.sha256(b).hexdigest())
if a.npx:
    C[1]['source'] = rep(src(1), 'NPX_LEAD_MAX = 0.02', f'NPX_LEAD_MAX = {float(a.npx)}')
code = lambda t: {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t}
ins = []
if a.xa:
    assert 'STRAT_GROUP' in src(38); ins.append((39, code(open('work/xk/xa_cell.py').read())))
ins.append((3, code('''# Fast commit: the visible test file is a format example, so a commit writes the sample answer and skips the remaining cells.
# The scoring rerun (IS_RERUN, set in the cell above) runs the full pipeline.
if not IS_RERUN:
    import shutil as _fc_sh
    _fc_sh.copyfile(str(COMP / 'sample_submission.csv'), '/kaggle/working/submission.csv')
    get_ipython().input_transformers_cleanup.append(lambda lines: ['pass\\n'])
    print('[fastcommit] sample submission written; remaining cells skipped in the commit run', flush=True)
else:
    print('[fastcommit] scoring rerun: full pipeline', flush=True)
''')))
for i, c in sorted(ins, key=lambda t: -t[0]): C.insert(i, c)
for i, c in enumerate(C):
    if c['cell_type'] == 'code':
        c['outputs'] = []; c['execution_count'] = None; ast.parse(''.join(c['source']))
json.dump(nb, open(a.out, 'w'), indent=1); print('wrote', a.out, len(C))
