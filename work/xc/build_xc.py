"""Build XC* = XR5 (0.532) + neural-only margin rank-1 swap rules on top of arm a (rules frozen in work/abcv/FROZEN_RULES.md).
The C2 cell keeps arm a (ICE-blind lists, cap 15) exactly as XR5. A new rule arm 'n' fires on OTHER lists:
  n1: best same-formula challenger by weighted mean z-margin; all four neural scorers above the leader and weighted mean >= 1.0
  n2: the arm-a rule (all four above the leader), agreed margin min_k dz >= 0.5
  n3: best challenger by weighted mean; at least three scorers above the leader and weighted mean >= 1.5
Scope: 'covered' = ICE-covered lists only; 'all' = also ICE-blind lists that arm a did not fire on. Cap None = no cap.
maxrank k = the rule's challenger must already be at rank <= k of the final list, else no swap on that list.
usage: .venv/bin/python work/xc/build_xc.py NAME=rule,scope[,cap:N][,thr:X][,maxrank:K][,weak:weak|nonweak] ...   e.g. XC1=n3,covered XC3=n3,covered,maxrank:2
"""
import ast, json, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
src = lambda c: ''.join(c['source']) if isinstance(c['source'], list) else c['source']
base = json.load(open('experiment/XR5.ipynb'))
C40 = src(base['cells'][40])
assert C40.startswith('# ===== ours (7 Dec, real attempt from council branch C2, arm a)'), C40[:80]

NRULE = '''
_C2_N_RULES = {'n1': (4, 1.0, 'mean'), 'n2': (4, 0.5, 'min'), 'n3': (3, 1.5, 'mean')}   # scorers above the leader, threshold, margin


def _c2_nrule(rule, scope, thr, final, S, lib, guard, formula, key, deadline, skip, maxrank=None):
    """ours (XC): neural-only margin rule (frozen on the leak-free cohort, work/abcv/FROZEN_RULES.md). One entry per fired list."""
    kmin, thr0, by = _C2_N_RULES[rule]
    thr = thr0 if thr is None else float(thr)
    N = [S.get(n) or {} for n in _C2_NEURAL]
    ice, gl = S.get('_ice_out') or {}, S.get('_gl_out') or {}
    st, out = _c2c.Counter(), []
    for mid, L0 in final.items():
        if _c2t.time() > deadline:
            raise _C2Abort('time guard in arm n')
        if mid in skip:
            continue
        L = list(dict.fromkeys(L0[:25]))
        if len(L) < 2 or L[0] in _C2_BAD:
            continue
        di, dg = ice.get(mid) or {}, gl.get(mid) or {}
        cov = any(v is not None for v in di.values()) or any(v is not None for v in dg.values())
        if scope == 'covered' and not cov:
            continue
        st['lists'] += 1
        if guard is not None and lib.get(mid, 0.0) >= guard:
            st['lib_guarded'] += 1
            continue
        N4 = [d.get(mid) or {} for d in N]
        if not all(N4):
            st['neural_missing'] += 1
            continue
        lead = L[0]
        fl, kl = formula(lead), key(lead)
        if not fl or kl is None:
            st['leader_unusable'] += 1
            continue
        same = [s for s in L[1:] if s not in _C2_BAD and formula(s) == fl and key(s) is not None and key(s) != kl]
        if not same:
            st['no_isomer'] += 1
            continue
        Zn = [_c2_z(L, d) for d in N4]
        rows = []
        for c in same:
            dz = [z[c] - z[lead] for z in Zn]
            if all(_c2m.isfinite(x) for x in dz):
                rows.append((c, dz, sum(l * x for l, x in zip(_C2_LAMS_A, dz)), min(dz), sum(x > 0 for x in dz)))
        if not rows:
            st['unscored'] += 1
            continue
        st['with_challenger'] += 1
        if by == 'mean':
            c, dz, mean, mn, npos = max(rows, key=lambda r: r[2])              # first of equals = higher in the list
            metric, second = mean, mn
        else:
            rows = [r for r in rows if r[4] == 4]
            if not rows:
                st['no_agreement'] += 1
                continue
            c, dz, mean, mn, npos = max(rows, key=lambda r: (r[3], r[2]))
            metric, second = mn, mean
        if npos < kmin or not metric >= thr:
            st['below_rule'] += 1
            continue
        if maxrank is not None and L.index(c) + 1 > maxrank:                # the rule's challenger sits too deep in the final list: no swap
            st['rank_rejected'] += 1
            continue
        st['eligible'] += 1
        out.append(dict(mid=mid, lead=lead, chal=c, rank=L.index(c) + 1, metric=round(metric, 6), second=round(second, 6),
                        n_pos=npos, lib=round(lib.get(mid, 0.0), 4), branch='n-' + ('cov' if cov else 'blind')))
    out.sort(key=lambda e: (-e['metric'], -e['second'], e['mid']))
    return out, st


def _c2_run('''


def patch(cell, rule, scope, cap, thr, maxrank, weak):
    edits = [
        ("C2_ABORT_H = 8.90           # session hours: the arms stop computing -> list kept unchanged\n",
         "C2_ABORT_H = 8.90           # session hours: the arms stop computing -> list kept unchanged\n"
         f"C2_N_RULE = {rule!r}            # ours (XC): neural-only margin rule written next to arm a (None = XR5)\n"
         f"C2_N_SCOPE = {scope!r}      # 'covered' = ICE-covered lists only | 'all' = also ICE-blind lists arm a left\n"
         f"C2_N_CAP = {cap!r}            # lists written at most by the rule's margin (None = every list that passes)\n"
         f"C2_N_THR = {thr!r}            # None = the rule's frozen threshold\n"
         f"C2_N_MAXRANK = {maxrank!r}        # None = any rank; k = the rule's challenger must already be at rank <= k of the final list\n"
         f"C2_N_WEAK = {weak!r}           # None = every list | 'weak' | 'nonweak' (by _weak_group; if it is unavailable the rule writes nothing)\n"),
        ("\n\ndef _c2_run(", NRULE),
        ("        sel = fires[C2_ARM]\n",
         "        sel = list(fires[C2_ARM])\n"
         "        if C2_N_RULE and C2_ARM == 'a':                               # ours (XC): rule fires join arm a's (other lists only)\n"
         "            try:\n"
         "                nl, ns_ = _c2_nrule(C2_N_RULE, C2_N_SCOPE, C2_N_THR, final, S, lib, guard, formula, key, deadline, {e['mid'] for e in sel}, C2_N_MAXRANK)\n"
         "            except _C2Abort:\n"
         "                raise\n"
         "            except Exception as ex:                                   # the rule's failure: arm a alone (= XR5)\n"
         "                if not rerun:\n"
         "                    raise\n"
         "                nl, ns_ = [], {'error': repr(ex)[:200]}\n"
         "            if C2_N_WEAK is not None:\n"
         "                nl = [] if wk is None else [e for e in nl if (e['mid'] in wk) == (C2_N_WEAK == 'weak')]\n"
         "            nl = nl if C2_N_CAP is None else nl[:C2_N_CAP]\n"
         "            for e in nl:\n"
         "                e['weak'] = None if wk is None else e['mid'] in wk\n"
         "                e['vt_new'] = [t for t in (e['lead'], e['chal']) if bvt and t not in (bvt.get(e['mid']) or [])]\n"
         "            assert not ({e['mid'] for e in nl} & {e['mid'] for e in sel}), 'arm a/n overlap'\n"
         "            audit.update(n_rule=C2_N_RULE, n_scope=C2_N_SCOPE, n_cap=C2_N_CAP, n_maxrank=C2_N_MAXRANK, n_weak=C2_N_WEAK, n_stats=dict(ns_), fired_n=len(nl),\n"
         "                         fired_n_weak=sum(bool(e.get('weak')) for e in nl), fired_n_cov=sum(e['branch'] == 'n-cov' for e in nl))\n"
         "            sel = sel + nl\n"),
    ]
    for old, new in edits:
        assert cell.count(old) == 1, old[:60]
        cell = cell.replace(old, new)
    cell = (f"# ours (XC, 12-12): XR5 + neural-only margin rule {rule} (scope {scope}, cap {cap}, thr {thr}, maxrank {maxrank}, weak {weak}) written next to arm a. Everything else = XR5.\n" + cell)
    ast.parse(cell)
    return cell


if __name__ == '__main__':
    os.makedirs('work/xc', exist_ok=True)
    for a in sys.argv[1:]:
        name, v = a.split('=')
        p = v.split(',')
        rule, scope = p[0], p[1]
        kw = dict(x.split(':') for x in p[2:])
        assert set(kw) <= {'cap', 'thr', 'maxrank', 'weak'}, kw
        weak = kw.get('weak'); assert weak in (None, 'weak', 'nonweak'), weak
        cap = int(kw['cap']) if 'cap' in kw else None
        thr = float(kw['thr']) if 'thr' in kw else None
        maxrank = int(kw['maxrank']) if 'maxrank' in kw else None
        assert rule in ('n1', 'n2', 'n3') and scope in ('covered', 'all')
        nb = json.loads(json.dumps(base))
        cell = patch(C40, rule, scope, cap, thr, maxrank, weak)
        open(f'work/xc/cell40_{name}.py', 'w').write(cell)
        nb['cells'][40]['source'] = cell
        nb['cells'][0]['source'] = (f"## {name}: XR5 (0.532) + neural-only margin rank-1 swap rule {rule} (scope {scope}, cap {cap}, thr {thr}, maxrank {maxrank}, weak {weak})\n\n" + src(nb['cells'][0]))
        out = f'experiment/{name}.ipynb'
        json.dump(nb, open(out, 'w'), separators=(',', ':'))
        chk = json.load(open(out))
        diff = [i for i, (x, y) in enumerate(zip(base['cells'], chk['cells'])) if src(x) != src(y)]
        assert len(chk['cells']) == len(base['cells']) and diff == [0, 40], (name, diff)
        print(name, rule, scope, cap, thr, maxrank, weak, os.path.getsize(out), 'bytes | only cells 0 and 40 differ from XR5')
    json.dump(json.load(open('experiment/sources_XR5.json')), open('experiment/sources_XC.json', 'w'))
