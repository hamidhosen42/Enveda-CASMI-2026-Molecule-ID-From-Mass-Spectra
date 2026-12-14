"""Build XT variants: base notebook (XF3 or XFL) + the tims-ICE triple-agreement rule (work/ticv/tice_block.py), run after the FIORA rule
(and before the XL overlay when the base is XFL). The block is stored lzma + base85 (Kaggle 1 MB source limit).
usage: .venv/bin/python work/ticv/build_xt.py NAME BASE(XF3|XFL) [npos:3] [maxrank:3] [cap:30]"""
import ast, base64, hashlib, json, lzma, os, re, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
src = lambda c: ''.join(c['source']) if isinstance(c['source'], list) else c['source']
args = [a for a in sys.argv[1:] if ':' not in a]; NAME, BASE = args[0], args[1]
kw = dict(a.split(':') for a in sys.argv[1:] if ':' in a); assert set(kw) <= {'npos', 'maxrank', 'cap'}, kw
DS = 'hjyact/casmi26-timstof-iceberg'
base = json.load(open(f'experiment/{BASE}.ipynb')); C40 = src(base['cells'][40])
ref = {'XF3': 'work/fiora/cell40_XF3.py', 'XFL': 'work/xlib/cell40_XFL.py', 'XF2W': 'work/fiora/cell40_XF2W.py', 'XFU': 'work/fiora/cell40_XFU.py'}[BASE]
assert C40 == open(ref).read(), f'{BASE} cell 40 differs from {ref}'
block = open('work/ticv/tice_block.py').read().rstrip('\n')
for k, n in (('npos', 'TI_NPOS'), ('maxrank', 'TI_MAXRANK'), ('cap', 'TI_CAP')):
    if k in kw:
        block, c = re.subn(rf'^{n} = .*$', f'{n} = {kw[k]}', block, flags=re.M); assert c == 1, n
blob = base64.b85encode(lzma.compress(block.encode(), preset=9)).decode()
assert lzma.decompress(base64.b85decode(blob)).decode() == block
body = (f"# ours (XT): tims-ICE triple-agreement block stored lzma + base85 (Kaggle 1 MB source limit); sha256 of the source {hashlib.sha256(block.encode()).hexdigest()}\n"
        f"exec(compile(__import__('lzma').decompress(__import__('base64').b85decode('{blob}')).decode(), 'tice_block', 'exec'))")
FIO_CALL = """    try:                                                              # ours (XF): FIORA rule after the swap; own fallback
        _fio_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[fio] unexpected error: submission.csv left as the C2 cell wrote it', flush=True)
"""
TI_CALL = """    try:                                                              # ours (XT): tims-ICE triple-agreement rule after FIORA; own fallback
        _ti_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[ti] unexpected error: submission.csv left as the FIORA step wrote it', flush=True)
"""
assert C40.count(FIO_CALL) == 1, 'FIORA call not found'
MAIN = "\n\nif __name__ != 'c2_test':\n"
i = C40.rindex(MAIN)
cell = C40[:i] + '\n' + body + C40[i:].replace(FIO_CALL, FIO_CALL + TI_CALL)
cell = f"# ours (XT, 12-14): {BASE} + tims-ICE triple-agreement rank-1 rule (npos {kw.get('npos', 3)}, maxrank {kw.get('maxrank', 3)}, cap {kw.get('cap', 30)}) after FIORA.\n" + cell
ast.parse(cell)
assert cell.split('\n', 1)[1].replace('\n' + body, '', 1).replace(TI_CALL, '') == C40, f'{BASE} code not preserved'
open(f'work/ticv/cell40_{NAME}.py', 'w').write(cell)
nb = json.loads(json.dumps(base)); nb['cells'][40]['source'] = cell
nb['cells'][0]['source'] = (f"## {NAME}: {BASE} + tims-ICE triple-agreement rank-1 rule (dataset {DS}, MIT; ICEBERG / ms-pred, Goldman et al., MIT)\n\n" + src(base['cells'][0]))
for c in nb['cells']:                                  # papermill run metadata of the downloaded base (no effect on code) -> dropped for the 1 MB limit
    c['metadata'] = {k: v for k, v in (c.get('metadata') or {}).items() if k not in ('papermill', 'execution')}
out = f'experiment/{NAME}.ipynb'; json.dump(nb, open(out, 'w'), separators=(',', ':'))
assert os.path.getsize(out) <= 999322, os.path.getsize(out)   # XFL (999,322 bytes) was pushed and scored
chk = json.load(open(out)); diff = [k for k, (x, y) in enumerate(zip(base['cells'], chk['cells'])) if src(x) != src(y)]
assert len(chk['cells']) == len(base['cells']) and diff == [0, 40], diff
s = json.load(open(f'experiment/sources_{BASE}.json')); assert DS not in s['datasetDataSources']
s['datasetDataSources'] = list(s['datasetDataSources']) + [DS]
json.dump(s, open(f'experiment/sources_{NAME}.json', 'w'), indent=1)
print(NAME, 'base', BASE, os.path.getsize(out), 'bytes | only cells 0 and 40 differ | +', DS)
