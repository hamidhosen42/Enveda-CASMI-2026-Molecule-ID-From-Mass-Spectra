"""Build a J526 (jnliang 0.526) variant with every isomer-fusion lam multiplied by SCALE.
usage: python3 work/g524/build_x.py NAME SCALE   -> experiment/NAME_j526.ipynb
Only the packed 6P fusion cell changes: the four lam lists in step 6 (and the audit copy) are scaled."""
import base64, json, re, sys, zlib
name, scale = sys.argv[1], float(sys.argv[2])
import os
nb = json.load(open(os.environ.get('SRC', 'experiment/J1_j526.ipynb')))
for c in nb['cells']:
    if c['cell_type'] == 'code': c['outputs'], c['execution_count'] = [], None
cells = [c for c in nb['cells'] if c['cell_type'] == 'code']
tgt = [c for c in cells if '_E160_CELL35_Z' in ''.join(c['source'])]
assert len(tgt) == 1
s = ''.join(tgt[0]['source'])
z = re.search(r"_E160_CELL35_Z = '([^']+)'", s).group(1)
body = zlib.decompress(base64.b64decode(z)).decode('utf-8')
lists = ['[0.25, 0.25, 0.22, 0.10, 0.10, 0.08]', '[0.34, 0.26, 0.14, 0.14, 0.12]', '[0.48, 0.22, 0.16, 0.14]']
new = body
for L in lists:
    vals = json.loads(L)
    rep = '[' + ', '.join(f'{v * scale:.2f}' for v in vals) + ']'
    n = new.count(L)
    assert n >= 1, L
    new = new.replace(L, rep)
    print(f'{L} x{n} -> {rep}')
assert new.count('_lams = [') == 4
na = new.count(') - 1.0) < 1e-9')
assert na == 3, na
new = new.replace(') - 1.0) < 1e-9', f') - {scale}) < 1e-9')
z2 = base64.b64encode(zlib.compress(new.encode('utf-8'), 9)).decode()
assert zlib.decompress(base64.b64decode(z2)).decode() == new
tgt[0]['source'] = s.replace(z, z2).replace('# Cell 36: e160_0524_strat_k1_6p_h1n1', f'# Cell 36 ({name}: all fusion lams x{scale}): e160_0524_strat_k1_6p_h1n1', 1)
out = os.environ.get('OUT', f'experiment/{name}_j526.ipynb')
json.dump(nb, open(out, 'w'), indent=1)
print('wrote', out)
