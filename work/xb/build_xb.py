"""Build XB1..XB4 = XR5 (0.532) + the C2 cell's arm b (ICE-covered lists) switched on next to arm a.
Arm b already exists in the C2 cell (sanpier) and runs every time for the audit only; here its fires are also written.
  XB1: arm b as coded (4 neural agree, fused margin > 0), all ICE-covered lists, cap 15
  XB2: arm b strict (also ICE and GL raw scores above the leader), all ICE-covered lists, cap 15
  XB3: strict, weak lists only, cap 15
  XB4: strict, non-weak lists only, cap 15
usage: .venv/bin/python work/xb/build_xb.py   (writes experiment/XB{1..4}.ipynb, sources_XB.json, work/xb/cell40_XB*.py)
"""
import ast, json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
VARIANTS = {'XB1': ('fused', 'all'), 'XB2': ('strict', 'all'), 'XB3': ('strict', 'weak'), 'XB4': ('strict', 'nonweak')}
src = lambda c: ''.join(c['source']) if isinstance(c['source'], list) else c['source']
base = json.load(open('experiment/XR5.ipynb'))
C40 = src(base['cells'][40])
assert C40.startswith('# ===== ours (7 Dec, real attempt from council branch C2, arm a)'), C40[:80]


def patch(cell, mode, scope):
    edits = [
        ("C2_ABORT_H = 8.90           # session hours: the arms stop computing -> list kept unchanged\n",
         "C2_ABORT_H = 8.90           # session hours: the arms stop computing -> list kept unchanged\n"
         f"C2_B_MODE = {mode!r}         # ours (XB): also write arm b's fires. None = arm a only (= XR5); 'fused' = arm b as coded;\n"
         "                            # 'strict' = arm b + the list's ICE and/or GL raw scores also above the leader\n"
         f"C2_B_SCOPE = {scope!r}        # 'all' | 'weak' | 'nonweak' (by _weak_group; if it is unavailable, arm b writes nothing)\n"
         "C2_B_CAP = 15               # arm b lists written at most, by fused margin\n"),
        ("            if arm == 'b' and not fused > 0:\n                continue\n",
         "            if arm == 'b' and not fused > 0:\n                continue\n"
         "            if arm == 'b' and C2_B_MODE == 'strict':                 # ours (XB): ICE/GL must agree as well\n"
         "                _xb = [(_c2_f(d.get(c)), _c2_f(d.get(lead))) for d in ([di] if has_i else []) + ([dg] if has_g else [])]\n"
         "                if not _xb or not all(_c2m.isfinite(x) and _c2m.isfinite(y) and x > y for x, y in _xb):\n"
         "                    continue\n"),
        ("            fires[arm], stats[arm] = e[:C2_CAP], dict(s, eligible=len(e), fired=min(len(e), C2_CAP))\n",
         "            _cap = C2_B_CAP if arm == 'b' else C2_CAP                    # ours (XB): arm b kept whole, cut after the scope filter\n"
         "            fires[arm], stats[arm] = (e if arm == 'b' else e[:_cap]), dict(s, eligible=len(e), fired=min(len(e), _cap))\n"),
        ("        sel = fires[C2_ARM]\n",
         "        sel = list(fires[C2_ARM])\n"
         "        if C2_B_MODE and C2_ARM == 'a':                               # ours (XB): arm b fires join arm a's (disjoint lists)\n"
         "            bl = fires['b']\n"
         "            if C2_B_SCOPE != 'all':\n"
         "                bl = [] if wk is None else [e for e in bl if (e['mid'] in wk) == (C2_B_SCOPE == 'weak')]\n"
         "            bl = bl[:C2_B_CAP]\n"
         "            assert not ({e['mid'] for e in bl} & {e['mid'] for e in sel}), 'arm a/b overlap'\n"
         "            audit.update(b_mode=C2_B_MODE, b_scope=C2_B_SCOPE, fired_b=len(bl), fired_b_weak=sum(bool(e.get('weak')) for e in bl))\n"
         "            sel = sel + bl\n"),
    ]
    for old, new in edits:
        assert cell.count(old) == 1, old[:60]
        cell = cell.replace(old, new)
    cell = (f"# ours (XB, 12-11): XR5 + arm b written next to arm a: mode {mode}, scope {scope}, cap 15. Everything else = XR5.\n" + cell)
    ast.parse(cell)
    return cell


os.makedirs('work/xb', exist_ok=True)
for name, (mode, scope) in VARIANTS.items():
    nb = json.loads(json.dumps(base))
    cell = patch(C40, mode, scope)
    open(f'work/xb/cell40_{name}.py', 'w').write(cell)
    nb['cells'][40]['source'] = cell
    md = src(nb['cells'][0])
    nb['cells'][0]['source'] = (f"## {name}: XR5 (0.532) + C2 arm b rank-1 swap on ICE-covered lists (mode {mode}, scope {scope}, cap 15)\n\n" + md)
    out = f'experiment/{name}.ipynb'
    json.dump(nb, open(out, 'w'), separators=(',', ':'))
    print(name, mode, scope, os.path.getsize(out), 'bytes')
json.dump(json.load(open('experiment/sources_XR5.json')), open('experiment/sources_XB.json', 'w'))
# sanity: every other cell byte-identical to XR5
for name in VARIANTS:
    nb = json.load(open(f'experiment/{name}.ipynb'))
    diff = [i for i, (a, b) in enumerate(zip(base['cells'], nb['cells'])) if src(a) != src(b)]
    assert len(nb['cells']) == len(base['cells']) and diff == [0, 40], (name, diff)
print('ok: only cells 0 (title) and 40 (C2) differ from XR5')
