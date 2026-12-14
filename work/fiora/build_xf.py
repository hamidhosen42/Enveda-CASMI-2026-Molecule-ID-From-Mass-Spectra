"""Build XF = XIW3 (0.532) + FIORA forward-model rank-1 rule (work/fiora/fio_block.py), run right after the C2 cell's swap in cell 40.
The C2 code of XIW3 stays byte-identical; only the FIORA functions and one extra guarded call are added.
usage: .venv/bin/python work/fiora/build_xf.py [NAME=XF3] [margin:0.1] [npos:4] [maxrank:3] [cap:30]
-> experiment/NAME.ipynb, work/fiora/cell40_NAME.py, experiment/sources_NAME.json"""
import ast, json, os, re, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
src = lambda c: ''.join(c['source']) if isinstance(c['source'], list) else c['source']
args = [a for a in sys.argv[1:] if ':' not in a]
NAME = args[0] if args else 'XF3'
kw = dict(a.split(':') for a in sys.argv[1:] if ':' in a); assert set(kw) <= {'margin', 'npos', 'maxrank', 'cap', 'gap3', 'w2'}, kw
if 'w2' in kw: kw['w2'] = '(' + kw['w2'] + ')'   # w2:0.0,40 -> FIO_W2 = (0.0,40) (union with the XF2W rule)
FIO_DS = 'ahmedberatozer/casmi26-fiora-os-v1'
base = json.load(open('experiment/XIW3.ipynb'))
C40 = src(base['cells'][40])
assert C40 == open('work/isdb/cell40_XIW3.py').read(), 'XIW3 notebook cell 40 differs from work/isdb/cell40_XIW3.py'
block = open('work/fiora/fio_block.py').read()
for k, n in (('margin', 'FIO_MARGIN'), ('npos', 'FIO_NPOS'), ('maxrank', 'FIO_MAXRANK'), ('cap', 'FIO_CAP'), ('gap3', 'FIO_GAP3'), ('w2', 'FIO_W2')):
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
MAIN_NEW = MAIN_OLD + """    try:                                                              # ours (XF): FIORA rule after the swap; own fallback
        _fio_run()
    except Exception:
        _c2tb.print_exc()
        if not IS_RERUN:
            raise
        print('[fio] unexpected error: submission.csv left as the C2 cell wrote it', flush=True)
"""
assert C40.count(MAIN_OLD) == 1 and C40.endswith(MAIN_OLD), 'main block not found'
cell = C40[:-len(MAIN_OLD)] + '\n' + block.rstrip('\n') + '\n' + MAIN_NEW
P = {n: re.search(rf'^{n} = (\S+)', block, re.M).group(1) for n in ('FIO_MARGIN', 'FIO_NPOS', 'FIO_MAXRANK', 'FIO_CAP', 'FIO_GAP3', 'FIO_W2')}
cell = (f"# ours (XF, 12-13): XIW3 + FIORA forward-model rank-1 rule (margin {P['FIO_MARGIN']}, neural {P['FIO_NPOS']}/4, maxrank {P['FIO_MAXRANK']}, "
        f"cap {P['FIO_CAP']}, gap3 {P['FIO_GAP3']}, w2 {P['FIO_W2']}) after the swap. Everything above the FIORA block = XIW3.\n" + cell)
ast.parse(cell)
assert C40 in cell.replace('\n' + block.rstrip('\n') + '\n' + MAIN_NEW, MAIN_OLD).split('\n', 1)[1], 'XIW3 code not preserved'
open(f'work/fiora/cell40_{NAME}.py', 'w').write(cell)
nb = json.loads(json.dumps(base))
nb['cells'][40]['source'] = cell
nb['cells'][0]['source'] = (f"## {NAME}: XIW3 + FIORA OS v1.0.0 forward-model rank-1 rule (BAMeScience/fiora, MIT; weights trained on MSnLib v7, CC BY 4.0; "
                            f"dataset {FIO_DS}): margin {P['FIO_MARGIN']}, neural {P['FIO_NPOS']}/4, maxrank {P['FIO_MAXRANK']}, cap {P['FIO_CAP']}, gap3 {P['FIO_GAP3']}, w2 {P['FIO_W2']}\n\n" + src(base['cells'][0]))
out = f'experiment/{NAME}.ipynb'
json.dump(nb, open(out, 'w'), separators=(',', ':'))
chk = json.load(open(out))
diff = [i for i, (x, y) in enumerate(zip(base['cells'], chk['cells'])) if src(x) != src(y)]
assert len(chk['cells']) == len(base['cells']) and diff == [0, 40], diff
s = json.load(open('experiment/sources_XIW3.json')); assert FIO_DS not in s['datasetDataSources']
s['datasetDataSources'] = list(s['datasetDataSources']) + [FIO_DS]
json.dump(s, open(f'experiment/sources_{NAME}.json', 'w'), indent=1)
print(NAME, P, os.path.getsize(out), 'bytes | only cells 0 and 40 differ from XIW3 | +dataset', FIO_DS)
