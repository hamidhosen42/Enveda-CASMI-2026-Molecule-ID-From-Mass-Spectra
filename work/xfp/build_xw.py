"""Build XW variants: base notebook (XF3 or XFU, unchanged copies) + the FIORA per-group rules P2/E2 (work/xfp/fg_block.py), run right after
the FIORA rule. The block is stored lzma + base85 (Kaggle 1 MB source limit). No new data source (same FIORA dataset).
usage: .venv/bin/python work/xfp/build_xw.py NAME BASE(XF3|XFU)"""
import ast, base64, hashlib, json, lzma, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
src = lambda c: ''.join(c['source']) if isinstance(c['source'], list) else c['source']
NAME, BASE = sys.argv[1], sys.argv[2]
base = json.load(open(f'experiment/{BASE}.ipynb')); C40 = src(base['cells'][40])
ref = {'XF3': 'work/fiora/cell40_XF3.py', 'XFU': 'work/fiora/cell40_XFU.py'}[BASE]
assert C40 == open(ref).read(), f'{BASE} cell 40 differs from {ref}'
block = open('work/xfp/fg_block.py').read().rstrip('\n')
blob = base64.b85encode(lzma.compress(block.encode(), preset=9)).decode()
assert lzma.decompress(base64.b85decode(blob)).decode() == block
body = (f"# ours (XW): FIORA per-group rules block stored lzma + base85 (Kaggle 1 MB source limit); sha256 of the source {hashlib.sha256(block.encode()).hexdigest()}\n"
        f"exec(compile(__import__('lzma').decompress(__import__('base64').b85decode('{blob}')).decode(), 'fg_block', 'exec'))")
FIO_CALL = """    try:                                                              # ours (XF): FIORA rule after the swap; own fallback
        _fio_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[fio] unexpected error: submission.csv left as the C2 cell wrote it', flush=True)
"""
FG_CALL = """    try:                                                              # ours (XW): FIORA per-group rules after the FIORA rule; own fallback
        _fg_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[fg] unexpected error: submission.csv left as the FIORA step wrote it', flush=True)
"""
assert C40.count(FIO_CALL) == 1 and C40.endswith(FIO_CALL), 'FIORA call not found at the end of cell 40'
MAIN = "\n\nif __name__ != 'c2_test':\n"
i = C40.rindex(MAIN)
cell = C40[:i] + '\n' + body + C40[i:] + FG_CALL
cell = f"# ours (XW, 12-14): {BASE} + FIORA per-group rank-1 rules P2/E2 (cap 20) after the FIORA rule.\n" + cell
ast.parse(cell)
assert cell.split('\n', 1)[1].replace('\n' + body, '', 1)[:-len(FG_CALL)] == C40, f'{BASE} code not preserved'
open(f'work/xfp/cell40_{NAME}.py', 'w').write(cell)
nb = json.loads(json.dumps(base)); nb['cells'][40]['source'] = cell
nb['cells'][0]['source'] = (f"## {NAME}: {BASE} + FIORA OS v1.0.0 per-spectrum-group rank-1 rules P2 (cross-polarity) / E2 (every energy group), "
                            f"same dataset ahmedberatozer/casmi26-fiora-os-v1 (MIT code; weights trained on MSnLib v7, CC BY 4.0)\n\n" + src(base['cells'][0]))
for c in nb['cells']:                                  # papermill run metadata (no effect on code) dropped for the 1 MB limit
    c['metadata'] = {k: v for k, v in (c.get('metadata') or {}).items() if k not in ('papermill', 'execution')}
out = f'experiment/{NAME}.ipynb'; json.dump(nb, open(out, 'w'), separators=(',', ':'))
assert os.path.getsize(out) <= 999322, os.path.getsize(out)   # XFL (999,322 bytes) was pushed and scored
chk = json.load(open(out)); diff = [k for k, (x, y) in enumerate(zip(base['cells'], chk['cells'])) if src(x) != src(y)]
assert len(chk['cells']) == len(base['cells']) and diff == [0, 40], diff
s = json.load(open(f'experiment/sources_{BASE}.json'))
json.dump(s, open(f'experiment/sources_{NAME}.json', 'w'), indent=1)
print(NAME, 'base', BASE, os.path.getsize(out), 'bytes | only cells 0 and 40 differ | sources = ', BASE)
