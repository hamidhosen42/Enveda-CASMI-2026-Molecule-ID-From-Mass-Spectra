"""Diagnostic for the HN fine-tune (CPU, no new scoring): where do the fine-tuned V10 scores move, by cohort group and by
whether a wrong candidate is a training structure (the only kind of negative used in training) or an external structure.
usage: .venv/bin/python work/hn/diag_hn.py A=experiment/runs/HNT_cv/hnt_eval.json:s10402 B=experiment/runs/HNT_cvB/hnt_eval.json:s9683"""
import json, os, sys
import numpy as np, pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
AB = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
DEV = set(json.load(open('experiment/runs/ABCV/abcv_scores.json'))['scores'])
tk = pd.read_parquet('experiment/runs/lx0/train_keys.parquet'); print('train_keys cols', list(tk.columns), len(tk))
TRAIN = set(tk[tk.columns[0]].astype(str).str[:14])
rng = np.random.default_rng(0)
def ci(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) < 5: return (np.nan, np.nan, np.nan, len(x))
    b = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(4000)]
    return (x.mean(), *np.percentile(b, [2.5, 97.5]), len(x))
def fmt(t): return '%+.4f [%+.4f, %+.4f] n=%d' % t
def rr(keys, t, s):
    if t not in keys: return 0.0
    i = keys.index(t); return 1.0 / (1 + int(np.sum(s > s[i])))
for arg in sys.argv[1:]:
    name, rest = arg.split('='); path, step = rest.split(':')
    R = json.load(open(path))['eval']; O, T = R['orig'], R[step]
    rows = []
    for m in O:
        if m not in AB: continue
        a = AB[m]; keys = a['keys'][:25]; t = a['truth']
        o = np.array([np.nan if v is None else v for v in O[m]], float); n = np.array([np.nan if v is None else v for v in T[m]], float)
        if len(o) != len(keys) or t not in keys or not np.isfinite(o).all() or not np.isfinite(n).all(): continue
        ti = keys.index(t); wrong = np.array([k != t for k in keys]); tr = np.array([k in TRAIN for k in keys])
        wt, we = wrong & tr, wrong & ~tr
        d = n - o
        grp = ('np' if a['group'] == 'np' else 'hold') + ('_dev' if m in DEV else '_conf')
        rows.append(dict(m=m, grp=grp, nw_tr=wt.sum(), nw_ex=we.sum(), d_truth=d[ti],
                         d_wtr=d[wt].mean() if wt.any() else np.nan, d_wex=d[we].mean() if we.any() else np.nan,
                         mar_tr_o=(o[ti] - o[wt].max()) if wt.any() else np.nan, mar_tr_n=(n[ti] - n[wt].max()) if wt.any() else np.nan,
                         mar_ex_o=(o[ti] - o[we].max()) if we.any() else np.nan, mar_ex_n=(n[ti] - n[we].max()) if we.any() else np.nan,
                         rr_o=rr(keys, t, o), rr_n=rr(keys, t, n),
                         top_o_ext=bool(~tr[np.argmax(np.where(wrong, o, -9))]) if wrong.any() else np.nan,
                         truth_train=t in TRAIN))
    D = pd.DataFrame(rows); print('\n=====', name, step, 'lists', len(D), 'truth in TRAIN share', D.truth_train.mean().round(3))
    for g, d in D.groupby('grp'):
        print('--', g, 'n', len(d), '| wrong cands per list: train %.1f external %.1f | top wrong (orig) external share %.2f' % (d.nw_tr.mean(), d.nw_ex.mean(), d.top_o_ext.mean()))
        print('   dRR                         ', fmt(ci(d.rr_n - d.rr_o)))
        print('   d score truth               ', fmt(ci(d.d_truth)))
        print('   d score wrong train (mean)  ', fmt(ci(d.d_wtr)))
        print('   d score wrong external(mean)', fmt(ci(d.d_wex)))
        print('   d margin truth - best wrong train   ', fmt(ci(d.mar_tr_n - d.mar_tr_o)))
        print('   d margin truth - best wrong external', fmt(ci(d.mar_ex_n - d.mar_ex_o)))
        # lists split by whether the strongest wrong candidate (original scores) is external
        for lab, sub in (('top wrong = train   ', d[d.top_o_ext == False]), ('top wrong = external', d[d.top_o_ext == True])):
            print('   dRR,', lab, fmt(ci(sub.rr_n - sub.rr_o)))
