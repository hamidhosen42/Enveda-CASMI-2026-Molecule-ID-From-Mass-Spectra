"""Build XIW3I = XIW3 (0.532) + in-silico candidate insertion (work/isdbw/ins_block.py) run right after the C2 cell's swap, in the same
cell 40. The C2 code of XIW3 is kept byte-identical; only the insertion functions and one extra guarded call are added.
usage: .venv/bin/python work/isdbw/build_xiw3i.py [NAME=XIW3I] [cos:0.4] [margin:0.2] [pos:3] [cap:40]
-> experiment/NAME.ipynb, work/isdbw/cell40_NAME.py, experiment/sources_NAME.json"""
import ast, json, os, re, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
src = lambda c: ''.join(c['source']) if isinstance(c['source'], list) else c['source']
args = [a for a in sys.argv[1:] if ':' not in a]
NAME = args[0] if args else 'XIW3I'
kw = dict(a.split(':') for a in sys.argv[1:] if ':' in a); assert set(kw) <= {'cos', 'margin', 'pos', 'cap'}, kw
SMI_KERNEL = 'hosen42/casmi26-isdbw-smi'
base = json.load(open('experiment/XIW3.ipynb'))
C40 = src(base['cells'][40])
assert C40 == open('work/isdb/cell40_XIW3.py').read(), 'XIW3 notebook cell 40 differs from work/isdb/cell40_XIW3.py'
block = open('work/isdbw/ins_block.py').read()
for k, n in (('cos', 'INS_COS'), ('margin', 'INS_MARGIN'), ('pos', 'INS_POS'), ('cap', 'INS_CAP')):
    if k in kw:
        block, c = re.subn(rf'^{n} = .*$', f'{n} = {kw[k]}', block, flags=re.M); assert c == 1, n
MAIN_OLD = """

if __name__ != 'c2_test':
    try:
        _c2_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[c2] unexpected error: submission.csv left as the 0.527 wrote it', flush=True)
"""
MAIN_NEW = """

if __name__ != 'c2_test':
    try:
        _c2_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[c2] unexpected error: submission.csv left as the 0.527 wrote it', flush=True)
    try:                                                              # ours (XIW3I): insertion after the swap; own fallback
        _ins_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[ins] unexpected error: submission.csv left as the C2 cell wrote it', flush=True)
"""
assert C40.count(MAIN_OLD) == 1 and C40.endswith(MAIN_OLD), 'main block not found'
cell = C40[:-len(MAIN_OLD)] + '\n' + block.rstrip('\n') + '\n' + MAIN_NEW
P = {n: re.search(rf'^{n} = (.*)$', block, re.M).group(1) for n in ('INS_COS', 'INS_MARGIN', 'INS_KMIN', 'INS_POS', 'INS_CAP', 'INS_TOL')}
cell = (f"# ours (XIW3I, 12-13): XIW3 + in-silico candidate insertion (rank {P['INS_POS']}, cos {P['INS_COS']}, margin {P['INS_MARGIN']}, "
        f"kmin {P['INS_KMIN']}, cap {P['INS_CAP']}, tol {P['INS_TOL']}) after the swap. Everything above the insertion block = XIW3.\n" + cell)
ast.parse(cell)
assert C40 in cell.replace('\n' + block.rstrip('\n') + '\n' + MAIN_NEW, MAIN_OLD).split('\n', 1)[1], 'XIW3 code not preserved'
open(f'work/isdbw/cell40_{NAME}.py', 'w').write(cell)
nb = json.loads(json.dumps(base))
nb['cells'][40]['source'] = cell
nb['cells'][0]['source'] = (f"## {NAME}: XIW3 + in-silico candidate insertion (ISDB v5 LOTUS + Wikidata, CFM-ID 4; Zenodo 14887271, CC BY 4.0; "
                            f"via kernel outputs hosen42/casmi26-isdbw and {SMI_KERNEL}): rank {P['INS_POS']}, cos {P['INS_COS']}, margin {P['INS_MARGIN']}\n\n"
                            + src(base['cells'][0]))
out = f'experiment/{NAME}.ipynb'
json.dump(nb, open(out, 'w'), separators=(',', ':'))
chk = json.load(open(out))
diff = [i for i, (x, y) in enumerate(zip(base['cells'], chk['cells'])) if src(x) != src(y)]
assert len(chk['cells']) == len(base['cells']) and diff == [0, 40], diff
s = json.load(open('experiment/sources_XIW3.json')); assert SMI_KERNEL not in s['kernelDataSources']
s['kernelDataSources'] = list(s['kernelDataSources']) + [SMI_KERNEL]
json.dump(s, open(f'experiment/sources_{NAME}.json', 'w'), indent=1)
print(NAME, P, os.path.getsize(out), 'bytes | only cells 0 and 40 differ from XIW3 | sources', s['kernelDataSources'])
