"""Build XL variants: base notebook (XIW3 or XF3) + the extra-library overlay (work/xlib/xl_block.py) run last in cell 40.
usage: .venv/bin/python work/xlib/build_xl.py NAME BASE(XIW3|XF3) [t1:0.85] [t2:0.75] [kmin:6] [cap:20]
-> experiment/NAME.ipynb, work/xlib/cell40_NAME.py, experiment/sources_NAME.json (+ kernel hosen42/casmi26-xlib)"""
import ast, json, os, re, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
src = lambda c: ''.join(c['source']) if isinstance(c['source'], list) else c['source']
args = [a for a in sys.argv[1:] if ':' not in a]; NAME, BASE = args[0], args[1]
kw = dict(a.split(':') for a in sys.argv[1:] if ':' in a); assert set(kw) <= {'t1', 't2', 'kmin', 'cap', 'pack'}, kw
XK = 'hosen42/casmi26-xlib'
base = json.load(open(f'experiment/{BASE}.ipynb')); C40 = src(base['cells'][40])
ref = {'XIW3': 'work/isdb/cell40_XIW3.py', 'XF3': 'work/fiora/cell40_XF3.py'}[BASE]
assert C40 == open(ref).read(), f'{BASE} cell 40 differs from {ref}'
block = open('work/xlib/xl_block.py').read()
for k, n in (('t1', 'XL_T1'), ('t2', 'XL_T2'), ('kmin', 'XL_KMIN'), ('cap', 'XL_CAP')):
    if k in kw:
        block, c = re.subn(rf'^{n} = .*$', f'{n} = {kw[k]}', block, flags=re.M); assert c == 1, n
MAIN = "\n\nif __name__ != 'c2_test':\n"
i = C40.rindex(MAIN)
head, tail = C40[:i], C40[i:]
call = """    try:                                                              # ours (XL): extra experimental library overlay, last; own fallback
        _xl_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[xl] unexpected error: submission.csv left as the previous step wrote it', flush=True)
"""
import base64, lzma, hashlib
body = block.rstrip('\n')
if len(json.dumps(C40)) + len(json.dumps(body)) > 990000 - (len(json.dumps(base)) - len(json.dumps(C40))) or 'pack' in kw:
    blob = base64.b85encode(lzma.compress(body.encode(), preset=9)).decode()
    body = (f"# ours (XL): the overlay block is stored lzma + base85 to keep the notebook under Kaggle's 1 MB source limit; sha256 of the source "
            f"{hashlib.sha256(block.rstrip(chr(10)).encode()).hexdigest()}\nexec(compile(__import__('lzma').decompress(__import__('base64').b85decode('{blob}')).decode(), 'xl_block', 'exec'))")
    assert lzma.decompress(base64.b85decode(blob)).decode() == block.rstrip('\n')
cell = head + '\n' + body + '\n' + tail.rstrip('\n') + '\n' + call
P = {n: re.search(rf'^{n} = (\S+)', block, re.M).group(1) for n in ('XL_T1', 'XL_T2', 'XL_KMIN', 'XL_CAP')}
cell = f"# ours (XL, 12-14): {BASE} + extra experimental reference-library overlay (t1 {P['XL_T1']}, t2 {P['XL_T2']}, kmin {P['XL_KMIN']}, cap {P['XL_CAP']}), last step.\n" + cell
ast.parse(cell)
assert cell.split('\n', 1)[1].replace('\n' + body + '\n', '', 1).replace(call, '').rstrip('\n') == C40.rstrip('\n'), f'{BASE} code not preserved'
open(f'work/xlib/cell40_{NAME}.py', 'w').write(cell)
nb = json.loads(json.dumps(base)); nb['cells'][40]['source'] = cell
nb['cells'][0]['source'] = (f"## {NAME}: {BASE} + extra experimental reference-library overlay (kernel output {XK}; public CC BY / CC BY-SA / CC0 spectra of "
                            f"structures absent from train): t1 {P['XL_T1']}, t2 {P['XL_T2']}, kmin {P['XL_KMIN']}, cap {P['XL_CAP']}\n\n" + src(base['cells'][0]))
out = f'experiment/{NAME}.ipynb'; json.dump(nb, open(out, 'w'), separators=(',', ':'))
chk = json.load(open(out)); diff = [i for i, (x, y) in enumerate(zip(base['cells'], chk['cells'])) if src(x) != src(y)]
assert len(chk['cells']) == len(base['cells']) and diff == [0, 40], diff
s = json.load(open(f'experiment/sources_{BASE}.json')); assert XK not in s['kernelDataSources']
s['kernelDataSources'] = list(s['kernelDataSources']) + [XK]
json.dump(s, open(f'experiment/sources_{NAME}.json', 'w'), indent=1)
print(NAME, 'base', BASE, P, os.path.getsize(out), 'bytes | only cells 0 and 40 differ |', s['kernelDataSources'])
