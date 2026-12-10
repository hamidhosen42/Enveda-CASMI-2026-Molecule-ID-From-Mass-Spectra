"""Build XW = XR4 (LB 0.532) + VT tail fill on WEAK lists (fill-only: ranks 1-2 never change).
Why: STRAT/VT leave weak lists (all-positive, lib<0.825, ExtLib left rank 1) untouched by VT; on those lists the answer is
'first or (mostly) absent' and ranks 2-25 carry ~0.001 of the score, so placing the first N new VT candidates at ranks 3..
costs at most ~0.001 and can only add hits. VT already scores every molecule (vt_runner gets all 400), so no extra compute.
usage: python3 work/xw/build_xw.py IN.ipynb OUT.ipynb FIRST_RANK N"""
import base64, hashlib, json, lzma, re, sys
inp, out, f0, fn = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
nb = json.load(open(inp)); s = ''.join(nb['cells'][33]['source'])
m = re.search(r"b85decode\('([^']+)'\)\)\nassert _v66ag_hash\.sha256\(_v66ag_body\)\.hexdigest\(\) == '([0-9a-f]+)'", s)
body = lzma.decompress(base64.b85decode(m.group(1))).decode()
assert hashlib.sha256(body.encode()).hexdigest() == m.group(2)
def rep(a, b):
    global body
    assert body.count(a) == 1, a; body = body.replace(a, b)
rep("VT_RULE = {'mode': 'score', 'c': 1.0, 'c1': 1.5, 'pmin': 1, 'kmax': 1, 'strat': 'notrestpos', 'fill': [3, 8], 'cmp1': True}",
    f"VT_RULE = {{'mode': 'score', 'c': 1.0, 'c1': 1.5, 'pmin': 1, 'kmax': 1, 'strat': 'notrestpos', 'fill': [3, 8], 'cmp1': True, 'weak_fill': [{f0}, {fn}]}}   # XW: weak_fill added")
rep("""        if strat is not None and str(mid) not in strat:      # outside the stratum: pipeline list (a probe scores only the stratum)
            new.append('C' if _probe else x); continue""",
"""        if strat is not None and str(mid) not in strat:      # outside the stratum: pipeline list (a probe scores only the stratum)
            _wf = VT_RULE.get('weak_fill')                   # XW: weak lists get a fill-only VT block (ranks 1-2 never change)
            if _wf and not _probe and d is not None:
                try:
                    M = vt_core.merge(L, d, {'mode': 'score', 'c': 1e9, 'c1': 1e9, 'pmin': 1, 'kmax': 0, 'fill': list(_wf)})
                    assert 1 <= len(M) <= 25 and all(isinstance(t, str) and t and ';' not in t for t in M), (mid, M[:3])
                    assert M[:min(2, len(L))] == L[:min(2, len(L))], 'weak fill moved ranks 1-2'
                    _xw_n[0] += 1; _xw_n[1] += M != L
                    new.append(';'.join(M)); continue
                except Exception as e:
                    if not is_rerun:
                        raise
                    print('[xw] weak fill failed', mid, repr(e), flush=True)
            new.append('C' if _probe else x); continue""")
rep("    new, changed, firsts, bad = [], 0, [], 0\n", "    new, changed, firsts, bad = [], 0, [], 0\n    _xw_n = [0, 0]                              # XW: weak lists seen / changed by the weak fill\n")
rep("    res = sub.copy(); res['smiles'] = new\n", "    print(f'[xw] weak_fill {VT_RULE.get(\"weak_fill\")}: weak lists scored {_xw_n[0]}, changed {_xw_n[1]}', flush=True)\n    res = sub.copy(); res['smiles'] = new\n")
b = body.encode(); enc = base64.b85encode(lzma.compress(b, preset=9)).decode()
s2 = s.replace(m.group(1), enc).replace(m.group(2), hashlib.sha256(b).hexdigest())
s2 = s2.replace('# Upstream V66AG code cell 31, stored losslessly', f'# XW: VT weak_fill [{f0}, {fn}] added (work/xw/build_xw.py). Upstream V66AG code cell 31, stored losslessly', 1)
nb['cells'][33]['source'] = s2
for c in nb['cells']:
    if c['cell_type'] == 'code': c['outputs'] = []; c['execution_count'] = None
json.dump(nb, open(out, 'w'), indent=1); open(out.replace('.ipynb', '_cell33_decoded.py'), 'w').write(body)
print('wrote', out)
