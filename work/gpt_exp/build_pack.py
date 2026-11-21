"""Build the GPT experiment pack: fork_code.py (code cells of the 0.495 fork, '# ===== CELL i =====' = notebook cell
index, long base64 lines elided), diff_index.csv, selected diffs, notebook index. usage: python -I build_pack.py"""
import csv, hashlib, json, os, shutil, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
nb = json.load(open(os.path.join(PROJ, 'work/tp/t0.ipynb')))
out = []
for i, c in enumerate(nb['cells']):
    if c['cell_type'] != 'code': continue
    out.append(f'# ===== CELL {i} =====')
    for l in ''.join(c['source']).splitlines():
        out.append(l if len(l) <= 400 else f'<LONG {len(l)} chars sha {hashlib.sha1(l.encode()).hexdigest()[:10]}>')
open(os.path.join(HERE, 'fork_code.py'), 'w').write('\n'.join(out) + '\n')
idx = list(csv.DictReader(open(os.path.join(PROJ, 'work/top1121/diff_index.csv'))))
shutil.copy2(os.path.join(PROJ, 'work/top1121/diff_index.csv'), HERE)
shutil.copy2(os.path.join(PROJ, 'external/notebooks/top_1121/_sources.csv'), os.path.join(HERE, 'notebooks_ge0490.csv'))
D = os.path.join(HERE, 'diffs'); shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
seen = set(); n = 0
for r in sorted(idx, key=lambda r: (-float(r['score']), -int(r['added']) - int(r['removed']))):
    if r['content_sha'] in seen or (int(r['added']) + int(r['removed'])) == 0: continue
    seen.add(r['content_sha'])
    shutil.copy2(os.path.join(PROJ, 'work/top1121/diffs', r['file'] + '.diff'), D); n += 1
z = os.path.join(HERE, 'gpt_exp_pack.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, _, files in os.walk(HERE):
        for f in files:
            if f.endswith('.zip') or f == 'build_pack.py': continue
            p = os.path.join(root, f); zf.write(p, os.path.relpath(p, HERE))
print('fork_code lines', len(out), '| unique diffs', n, '| zip MB', round(os.path.getsize(z) / 2**20, 2))
