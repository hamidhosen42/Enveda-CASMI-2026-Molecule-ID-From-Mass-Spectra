"""Build XI* = XR5 (0.532) + in-silico rank-1 rule 'i' written next to arm a in the C2 cell (cell 40). Everything else = XR5.
Rule i (frozen on cohort C by work/isdb/eval_isdb2.py, rule A): on a list arm a did not fire on and that is not library-matched,
the candidate of the final top 25 with the best cosine to its ISDB-LOTUS in-silico spectrum (CFM-ID 4; dataset
hemantkumarbk/isdb-np-insilico-msms-library, CC BY 4.0) takes rank 1 and the leader rank 2 when
  cosine >= C2_I_COS (0.30), the leader has no in-silico spectrum or a cosine lower by >= C2_I_MARGIN (0.10),
  it has the leader's formula and another metric key, and at least C2_I_NPOS (4) of V10, V9, CP, V11 score it above the leader.
Query spectrum = the molecule's test spectra of its most frequent adduct among [M+H]+ / [M-H]- (up to 8, merged on a 0.005 Da grid).
Any error in the rule (library not mounted, test file unreadable, ...) -> arm a alone (= XR5).
usage: .venv/bin/python work/isdb/build_xi.py NAME[=base.ipynb] [cos:0.3] [margin:0.1] [npos:4] [cap:30] [maxrank:K]   e.g. XI1   or   XI2=experiment/XH1.ipynb
"""
import ast, json, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
src = lambda c: ''.join(c['source']) if isinstance(c['source'], list) else c['source']
ISDB_DS = 'hemantkumarbk/isdb-np-insilico-msms-library'

IRULE = r'''
_C2_I_POL = {'[M+H]+': 'pos', '[M-H]-': 'neg'}


def _c2_i_prep(mz, it, pmz):
    mz = _c2np.asarray(mz, float); it = _c2np.asarray(it, float); ok = (mz < pmz - 1.5) & (it > 0)
    mz, it = mz[ok], it[ok]
    if len(mz) == 0:
        return mz, it
    it = _c2np.sqrt(it / it.max()); o = _c2np.argsort(mz)
    return mz[o], it[o]


def _c2_i_merge(specs, pmz):   # sum of base-peak-normalised spectra on a 0.005 Da grid (the library sums three collision energies)
    acc = {}
    for mz, it in specs:
        mz = _c2np.asarray(mz, float); it = _c2np.asarray(it, float)
        if len(mz) == 0 or it.max() <= 0:
            continue
        for b, v in zip(_c2np.round(mz / 0.005).astype(_c2np.int64), it / it.max()):
            acc[b] = acc.get(b, 0.0) + float(v)
    if not acc:
        return _c2np.zeros(0), _c2np.zeros(0)
    b = _c2np.array(sorted(acc))
    return _c2_i_prep(b * 0.005, _c2np.array([acc[x] for x in b]), pmz)


def _c2_i_cos(qmz, qi, cmz, ci, tol=0.01):
    if len(qmz) == 0 or len(cmz) == 0:
        return 0.0
    j = _c2np.clip(_c2np.searchsorted(cmz, qmz), 1, len(cmz) - 1) if len(cmz) > 1 else _c2np.zeros(len(qmz), dtype=int)
    if len(cmz) > 1:
        j = _c2np.where(_c2np.abs(cmz[j - 1] - qmz) <= _c2np.abs(cmz[j] - qmz), j - 1, j)
    ok = _c2np.abs(cmz[j] - qmz) <= tol
    if not ok.any():
        return 0.0
    best = {}
    for jj, p in zip(j[ok], (qi * ci[j])[ok]):
        if p > best.get(jj, 0.0):
            best[jj] = p
    return float(sum(best.values()) / (_c2np.linalg.norm(qi) * _c2np.linalg.norm(ci) + 1e-12))


def _c2_i_library(g, wanted):
    """In-silico spectra of the wanted metric keys only: {(key, polarity): [(mz, intensity), ...]} (canonical or file key)."""
    import glob as _gl
    import pyarrow.parquet as _pq
    p = g.get('XI_ISDB_PATH') or next(iter(sorted(_gl.glob('/kaggle/input/**/isdb_spectra.parquet', recursive=True), key=len)), None)
    if not p or not _c2o.path.isfile(p):
        raise RuntimeError('in-silico library not mounted')
    head = _pq.read_table(p, columns=['inchikey14', 'inchikey_file', 'polarity']).to_pandas()
    kf = head.inchikey_file.astype(str).str[:14]
    hit = head.inchikey14.isin(wanted) | kf.isin(wanted)
    rows = _c2np.flatnonzero(hit.values)
    out = {}
    if len(rows):
        sub = _pq.read_table(p, columns=['mz', 'intensity']).take(rows).to_pydict()
        for r, mz, it in zip(rows, sub['mz'], sub['intensity']):
            k, f, pol = head.inchikey14.values[r], kf.values[r], head.polarity.values[r]
            for kk in dict.fromkeys((k, f)):
                if kk and kk in wanted:
                    out.setdefault((kk, pol), []).append((_c2np.asarray(mz, float), _c2np.asarray(it, float)))
    return out, len(head)


def _c2_i_queries(g, mids):
    """Per molecule: (polarity, precursor m/z, merged query spectrum) from its test spectra of the most frequent supported adduct."""
    p = g.get('XI_TEST_PATH') or _c2o.path.join(str(g['COMP']), 'test.parquet')
    te = _c2pd.read_parquet(p, columns=['molecule_id', 'adduct', 'precursor_mz', 'ms2_mzs', 'ms2_normalized_intensities'])
    te = te[te.adduct.isin(list(_C2_I_POL))]
    te['molecule_id'] = te.molecule_id.astype(str)
    out = {}
    for mid, d in te.groupby('molecule_id', sort=False):
        if mid not in mids:
            continue
        n = d.adduct.value_counts()
        a = max(_C2_I_POL, key=lambda x: int(n.get(x, 0)))                    # ties: [M+H]+
        d = d[d.adduct == a]
        pmz = float(_c2np.median(d.precursor_mz))
        q = _c2_i_merge(list(zip(d.ms2_mzs.values, d.ms2_normalized_intensities.values))[:8], pmz)
        out[mid] = (_C2_I_POL[a], pmz, q)
    return out


def _c2_irule(final, S, lib, guard, formula, key, deadline, skip, g):
    """ours (XI): in-silico + neural agreement rank-1 rule (frozen on the leak-free cohort, work/isdb/eval_isdb2.py rule A)."""
    N = [S.get(n) or {} for n in _C2_NEURAL]
    st, out, cand = _c2c.Counter(), [], {}
    for mid, L0 in final.items():
        if mid in skip:
            continue
        L = list(dict.fromkeys(L0[:25]))
        if len(L) < 2 or L[0] in _C2_BAD:
            continue
        st['lists'] += 1
        if guard is not None and lib.get(mid, 0.0) >= guard:
            st['lib_guarded'] += 1
            continue
        if not all(d.get(mid) for d in N):
            st['neural_missing'] += 1
            continue
        fl = formula(L[0])                                                    # cheap pre-filter (no metric keys yet): a same-formula candidate
        Zn = [_c2_z(L, d.get(mid) or {}) for d in N]                          # that enough neural scorers put above the leader must exist
        okc = {c for c in L[1:] if fl and c not in _C2_BAD and formula(c) == fl
               and sum(bool(_c2m.isfinite(z[c] - z[L[0]]) and z[c] > z[L[0]]) for z in Zn) >= C2_I_NPOS}
        if not okc:
            st['no_neural_challenger'] += 1
            continue
        cand[mid] = L
    Q = _c2_i_queries(g, set(cand))
    wanted = {key(s) for mid in Q for s in cand[mid]} - {None, ''}
    LIBR, n_lib = _c2_i_library(g, wanted)
    st['library_rows'] = n_lib; st['library_keys_hit'] = len({k for k, _ in LIBR})
    for mid, L in cand.items():
        if _c2t.time() > deadline:                                            # late session: the fires found so far are dropped, arm a stays
            raise TimeoutError('time guard in arm i')
        if mid not in Q:
            st['no_adduct'] += 1
            continue
        pol, pmz, q = Q[mid]
        if len(q[0]) == 0:
            st['no_query_peaks'] += 1
            continue
        cs = []
        for s in L:
            b = None
            for mz, it in LIBR.get((key(s), pol), ()):
                v = _c2_i_cos(q[0], q[1], *_c2_i_prep(mz, it, pmz))
                if b is None or v > b:
                    b = v
            cs.append(None if b is None else round(b, 4))                      # 4 decimals = the offline evaluation
        if all(v is None for v in cs):
            st['no_library_candidate'] += 1
            continue
        st['with_library_candidate'] += 1
        j = max(range(len(cs)), key=lambda i: (-1.0 if cs[i] is None else cs[i]))
        lead, c = L[0], L[j]
        if j == 0 or cs[j] is None or cs[j] < C2_I_COS:
            st['below_cos'] += 1
            continue
        if cs[0] is not None and cs[0] >= cs[j] - C2_I_MARGIN:
            st['leader_close'] += 1
            continue
        fl, kl = formula(lead), key(lead)
        if c in _C2_BAD or not fl or kl is None or formula(c) != fl or key(c) is None or key(c) == kl:
            st['not_isomer'] += 1
            continue
        if C2_I_MAXRANK is not None and j + 1 > C2_I_MAXRANK:                 # the challenger must already sit at rank <= k of the final list
            st['rank_rejected'] += 1
            continue
        Zn = [_c2_z(L, d.get(mid) or {}) for d in N]
        dz = [z[c] - z[lead] for z in Zn]
        npos = sum(bool(_c2m.isfinite(x) and x > 0) for x in dz)
        if npos < C2_I_NPOS:
            st['neural_disagree'] += 1
            continue
        st['eligible'] += 1
        out.append(dict(mid=mid, lead=lead, chal=c, rank=j + 1, metric=cs[j], second=(None if cs[0] is None else cs[0]), n_pos=npos,
                        lib=round(lib.get(mid, 0.0), 4), branch='i-' + pol))
    out.sort(key=lambda e: (-e['metric'], e['mid']))
    return out, st


def _c2_run('''


ISDBW_KERNEL = 'hosen42/casmi26-isdbw'
LIB_W = r"""
def _c2_i_library(g, wanted):
    '''In-silico spectra of the wanted keys only: {(key, polarity): [(mz, intensity), ...]} from the ISDB v5 npy library (LOTUS +
    Wikidata, CFM-ID 4.4.7 energySum; Zenodo 14887271, CC BY 4.0; arrays built by the casmi26-isdbw kernel); library keys are
    standard InChIKey-14; spectra without a fragment peak (below the library precursor - 1.5 Da) are skipped.'''
    import glob as _gl
    d = g.get('XI_ISDBW_DIR') or next(iter(sorted((_c2o.path.dirname(x) for x in _gl.glob('/kaggle/input/**/isdbw/nfrag.npy', recursive=True)), key=len)), None)
    if not d or not _c2o.path.isfile(_c2o.path.join(d, 'keys.npy')):
        raise RuntimeError('in-silico library not mounted')
    ld = lambda n, **k: _c2np.load(_c2o.path.join(d, n + '.npy'), **k)
    keys, pol, nfrag, off = ld('keys'), ld('pol'), ld('nfrag'), ld('off')
    mz, it = ld('mz', mmap_mode='r'), ld('it', mmap_mode='r')
    assert len(keys) == len(pol) == len(nfrag) == len(off) - 1 and off[-1] == len(mz) == len(it), 'library arrays inconsistent'
    wb = _c2np.array(sorted({k.encode() for k in wanted if k}), dtype='S14')
    rows = _c2np.flatnonzero(_c2np.isin(keys, wb) & (nfrag >= 1)) if len(wb) else _c2np.zeros(0, dtype=_c2np.int64)
    out = {}
    for r in rows:
        k, p = keys[r].decode(), ('pos' if int(pol[r]) == 1 else 'neg')
        out.setdefault((k, p), []).append((_c2np.asarray(mz[off[r]:off[r + 1]], float), _c2np.asarray(it[off[r]:off[r + 1]], float)))
    return out, len(keys)


_C2_I_SK = {}


def _c2_i_stdkey(s):            # standard InChIKey-14 of a SMILES (the library's key); None when RDKit cannot parse it
    if s not in _C2_I_SK:
        try:
            from rdkit import Chem as _Ch
            m = _Ch.MolFromSmiles(s) if s else None
            _C2_I_SK[s] = _Ch.MolToInchiKey(m)[:14] if m is not None else None
        except Exception:
            _C2_I_SK[s] = None
    return _C2_I_SK[s] or None
"""


def use_isdbw(irule):
    """IRULE with the npy library (LOTUS + Wikidata) and key matching by metric key or standard key (= the ISDBW cohort kernel)."""
    a = irule.index('def _c2_i_library(g, wanted):'); b = irule.index('def _c2_i_queries(g, mids):')
    irule = irule[:a] + LIB_W.lstrip('\n') + '\n\n' + irule[b:]
    edits = [("    wanted = {key(s) for mid in Q for s in cand[mid]} - {None, ''}\n",
              "    wanted = {k for mid in Q for s in cand[mid] for k in (key(s), _c2_i_stdkey(s))} - {None, ''}\n"),
             ("            for mz, it in LIBR.get((key(s), pol), ()):\n"
              "                v = _c2_i_cos(q[0], q[1], *_c2_i_prep(mz, it, pmz))\n"
              "                if b is None or v > b:\n"
              "                    b = v\n",
              "            for kk in dict.fromkeys((key(s), _c2_i_stdkey(s))):              # metric key or standard key\n"
              "                for mz, it in LIBR.get((kk, pol), ()):\n"
              "                    cm = _c2_i_prep(mz, it, pmz)\n"
              "                    if len(cm[0]) == 0:                                       # no fragment below this precursor: no spectrum\n"
              "                        continue\n"
              "                    v = _c2_i_cos(q[0], q[1], *cm)\n"
              "                    if b is None or v > b:\n"
              "                        b = v\n")]
    for old, new in edits:
        assert irule.count(old) == 1, old[:70]
        irule = irule.replace(old, new)
    return irule


def patch(cell, cos, margin, npos, cap, maxrank=None, lib='lotus'):
    edits = [
        ("C2_ABORT_H = 8.90           # session hours: the arms stop computing -> list kept unchanged\n",
         "C2_ABORT_H = 8.90           # session hours: the arms stop computing -> list kept unchanged\n"
         f"C2_I_COS = {cos!r}             # ours (XI): in-silico rule, minimum cosine of the challenger to its in-silico spectrum (None = rule off)\n"
         f"C2_I_MARGIN = {margin!r}          # the leader has no in-silico spectrum or a cosine lower by at least this\n"
         f"C2_I_NPOS = {npos!r}              # neural scorers (of V10, V9, CP, V11) that must score the challenger above the leader\n"
         f"C2_I_CAP = {cap!r}              # lists written at most, by cosine (None = every list that passes)\n"
         f"C2_I_MAXRANK = {maxrank!r}          # None = any rank; k = the challenger must already be at rank <= k of the final list\n"),
        ("\n\ndef _c2_run(", use_isdbw(IRULE) if lib == 'isdbw' else IRULE),
        ("        sel = fires[C2_ARM]\n",
         "        sel = list(fires[C2_ARM])\n"
         "        if C2_I_COS is not None and C2_ARM == 'a':                    # ours (XI): rule fires join arm a's (other lists only)\n"
         "            try:\n"
         "                il, is_ = _c2_irule(final, S, lib, guard, formula, key, deadline, {e['mid'] for e in sel}, g)\n"
         "            except Exception as ex:                                   # the rule's failure or time guard: arm a alone (= XR5)\n"
         "                if not rerun and not g.get('XI_SOFT'):\n"
         "                    raise\n"
         "                il, is_ = [], {'error': repr(ex)[:300]}\n"
         "            il = il if C2_I_CAP is None else il[:C2_I_CAP]\n"
         "            for e in il:\n"
         "                e['weak'] = None if wk is None else e['mid'] in wk\n"
         "                e['vt_new'] = [t for t in (e['lead'], e['chal']) if bvt and t not in (bvt.get(e['mid']) or [])]\n"
         "            assert not ({e['mid'] for e in il} & {e['mid'] for e in sel}), 'arm a/i overlap'\n"
         "            audit.update(i_cos=C2_I_COS, i_margin=C2_I_MARGIN, i_npos=C2_I_NPOS, i_cap=C2_I_CAP, i_maxrank=C2_I_MAXRANK, i_stats=dict(is_), fired_i=len(il),\n"
         "                         fired_i_weak=sum(bool(e.get('weak')) for e in il), fired_i_vt_new=sum(bool(e.get('vt_new')) for e in il))\n"
         "            print('[c2i]', _c2j.dumps({k: audit[k] for k in ('i_cos', 'i_margin', 'i_npos', 'i_cap', 'i_maxrank', 'i_stats', 'fired_i')}, default=str), flush=True)\n"
         "            sel = sel + il\n"),
    ]
    for old, new in edits:
        assert cell.count(old) == 1, old[:60]
        cell = cell.replace(old, new)
    cell = (f"# ours (XI, 12-12): in-silico rank-1 rule i (cos {cos}, margin {margin}, neural {npos}/4, cap {cap}, maxrank {maxrank}"
            + (", library ISDB v5 LOTUS + Wikidata" if lib == 'isdbw' else '') + ") written next to arm a. Everything else = the base notebook.\n" + cell)
    ast.parse(cell)
    return cell


if __name__ == '__main__':
    name, _, bp = sys.argv[1].partition('=')
    bp = bp or 'experiment/XR5.ipynb'
    kw = dict(x.split(':') for x in sys.argv[2:])
    assert set(kw) <= {'cos', 'margin', 'npos', 'cap', 'maxrank', 'lib'}, kw
    lib = kw.get('lib', 'lotus'); assert lib in ('lotus', 'isdbw'), lib
    cos, margin, npos = float(kw.get('cos', 0.3)), float(kw.get('margin', 0.1)), int(kw.get('npos', 4))
    cap = None if kw.get('cap') == 'none' else int(kw.get('cap', 30))
    maxrank = int(kw['maxrank']) if 'maxrank' in kw else None
    base = json.load(open(bp))
    C40 = src(base['cells'][40])
    assert C40.startswith('# ===== ours (7 Dec, real attempt from council branch C2, arm a)'), C40[:80]
    cell = patch(C40, cos, margin, npos, cap, maxrank, lib)
    open(f'work/isdb/cell40_{name}.py', 'w').write(cell)
    nb = json.loads(json.dumps(base))
    nb['cells'][40]['source'] = cell
    libtxt = (f"ISDB v5 LOTUS + Wikidata, CFM-ID 4; Zenodo 14887271, CC BY 4.0, via kernel output {ISDBW_KERNEL}" if lib == 'isdbw'
              else f"ISDB-LOTUS, CFM-ID 4; {ISDB_DS}, CC BY 4.0")
    nb['cells'][0]['source'] = (f"## {name}: {os.path.basename(bp)[:-6]} + in-silico ({libtxt}) rank-1 rule i "
                                f"(cos {cos}, margin {margin}, neural {npos}/4, cap {cap}, maxrank {maxrank})\n\n" + src(nb['cells'][0]))
    out = f'experiment/{name}.ipynb'
    json.dump(nb, open(out, 'w'), separators=(',', ':'))
    chk = json.load(open(out))
    diff = [i for i, (x, y) in enumerate(zip(base['cells'], chk['cells'])) if src(x) != src(y)]
    assert len(chk['cells']) == len(base['cells']) and diff == [0, 40], (name, diff)
    sp = f"experiment/sources_{os.path.basename(bp)[:-6]}.json"
    s = json.load(open(sp)); assert ISDB_DS not in s['datasetDataSources']
    if lib == 'isdbw':
        assert ISDBW_KERNEL not in (s.get('kernelDataSources') or [])
        s['kernelDataSources'] = list(s.get('kernelDataSources') or []) + [ISDBW_KERNEL]
    else:
        s['datasetDataSources'] = s['datasetDataSources'] + [ISDB_DS]
    json.dump(s, open(f'experiment/sources_{name}.json', 'w'), indent=1)
    print(name, 'base', bp, 'lib', lib, 'cos', cos, 'margin', margin, 'npos', npos, 'cap', cap, 'maxrank', maxrank, os.path.getsize(out), 'bytes | only cells 0 and 40 differ from the base')
