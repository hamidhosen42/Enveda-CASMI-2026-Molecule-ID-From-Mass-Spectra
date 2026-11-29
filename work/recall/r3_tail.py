# ---- R3: one vt_runner run, K 300, neural scores for all 300; knob variants are re-scored offline from the raw parts ----
nB = 0
src = (VDIR / 'vt_runner.py').read_text()
anchor = "first = d['smiles'][0]; wts = [w for _, _, w in nets]"
assert src.count(anchor) == 1, 'runner anchor not found'
ind = src[:src.find(anchor)].rsplit('\n', 1)[1]
src = src.replace(ind + anchor, ind + "d['raw'] = dict(keys=list(d['keys']), fz=[float(x) for x in d['fz']], prior=[float(x) for x in d['prior']], "
                  "sc=[[float(v) for v in x] for x in scores])\n" + ind + anchor)
(VDIR / 'vt_runner.py').write_text(src)
KN = 300
out = W / 'r3_vt.json'
cfg = {'W_TF': 0, 'W_NP': 0, 'W_LP': 0.25, 'LP_PATH': lp_path, 'NEURAL': NEURAL, 'NEURAL_K': KN, 'K': KN,
       'EXTRA': [[str(TD / 'probe_mass.npy'), str(TD / 'probe_lp.npy')]], 'BUDGET_S': 5 * 3600}
cmd = [sys.executable, str(VDIR / 'vt_runner.py'), v3code, v3mod, str(PD), vt, fold0, str(W / 'r2_queries.parquet'), str(out),
       str(os.cpu_count() or 4), json.dumps(cfg), '-']
p = subprocess.run(cmd, capture_output=True, text=True)
log('run rc', p.returncode, (p.stdout + p.stderr).strip().splitlines()[-6:])
R = json.load(open(out))

cls = {}
for r in R1.itertuples():
    cls[r.key] = 'vt1' if r.vt1 else 'ext1' if r.ext1 else 'two45' if r.two45 else 'two_all' if r.two_all else 'none'
WN = [w for _, w in NEURAL]
def zs(x):
    x = np.asarray(x, np.float64); ok = np.isfinite(x); o = np.full(len(x), -5.0)
    if ok.sum() > 1:
        o[ok] = (x[ok] - x[ok].mean()) / (x[ok].std() or 1.0)
    return o
# variant = (name, W_LP, rerank depth, neural weight scale, use first-stage s in the rerank)
V = [('base', .25, 40, 1, 1), ('kn100', .25, 100, 1, 1), ('kn200', .25, 200, 1, 1), ('kn300', .25, 300, 1, 1),
     ('x2', .25, 40, 2, 1), ('x4', .25, 40, 4, 1), ('kn100x2', .25, 100, 2, 1), ('kn300x2', .25, 300, 2, 1), ('kn300x4', .25, 300, 4, 1),
     ('neural_only300', .25, 300, 1, 0), ('neural_only100', .25, 100, 1, 0),
     ('lp0', 0, 40, 1, 1), ('lp0.5', .5, 40, 1, 1), ('lp1', 1, 40, 1, 1), ('lp0_kn300x2', 0, 300, 2, 1), ('fz_only', 0, 1, 0, 1)]
recs = []
for m in truth:
    d = R.get(m); k = tkey[m]
    rec = dict(mol=m, set=m[:2], cls=cls.get(k, '?'))
    if d is None or 'raw' not in d:
        recs.append(rec); continue
    raw = d['raw']; keys = np.array(raw['keys']); n = len(keys)
    fz = (np.asarray(raw['fz']) - d['fz_mean']) / (d['fz_sd'] or 1.0); lp = np.asarray(raw['prior']) / 0.25
    sc = [np.asarray(x[:n], np.float64) for x in raw['sc']]
    sc = [np.concatenate([x, np.full(n - len(x), np.nan)]) if len(x) < n else x for x in sc]
    rec['in300'] = bool(k in set(keys)); rec['win'] = d.get('n_window')
    for name, wlp, kn, ws, use_s in V:
        s = fz + wlp * lp; o = np.argsort(-s, kind='stable'); top = o[:min(kn, n)]
        comb = use_s * s[top] + sum(ws * w * zs(x[top]) for x, w in zip(sc, WN))
        order = list(top[np.argsort(-comb, kind='stable')]) + list(o[len(top):])
        ks = list(keys[order]); rec[name] = ks.index(k) + 1 if k in ks else 999
    recs.append(rec)
D = pd.DataFrame(recs); D.to_parquet(W / 'r3_ranks.parquet', index=False)
def summ(g):
    e = {'n': int(len(g)), 'in300': round(float(g['in300'].mean()), 3) if 'in300' in g else None}
    for name, *_ in V:
        r = g[name].dropna() if name in g else pd.Series(dtype=float)
        if len(r):
            e[name] = dict(top1=round(float((r == 1).mean()), 3), top8=round(float((r <= 8).mean()), 3), in50=round(float((r <= 50).mean()), 3),
                           mrr50=round(float(np.where(r <= 50, 1 / r, 0).mean()), 4))
    return e
S = {'elapsed_s': round(time.time() - T0), 'groups': {'NP_vt1': summ(D[(D.set == 'NP') & (D.cls == 'vt1')]), 'NP_all': summ(D[D.set == 'NP']),
                                                    'EX_all': summ(D[D.set == 'EX'])}}
print('[r3]', json.dumps(S), flush=True)
json.dump(S, open(W / 'r3_summary.json', 'w'), indent=1)
