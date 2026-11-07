"""Train the E-A deploy reranker (LightGBM lambdarank) on the P-VAL isomer panel.

Deploy groups are the leader-formula candidates of one answer list (typically 3-15), so training uses random
subgroups of that size (truth + k-1 same-formula COCONUT decoys, k ~ U{3..15}, 4 draws per query) with features
z-scored inside each subgroup. Neural feature = sanpier score, used only as a within-group z-score (deploy uses
final_model.pt, training used best_validation_model.pt that never saw these structures).
Reports formula-grouped 5-fold OOF MRR on subgroups (vs MetFrag-lite default) and on the NP panel (FR+DS model,
neural left out because sanpier saw the NP structures), then fits on all VAL rows and writes:
  work/ea/out/ea_model.txt, work/ea/out/ea_model.json (feature list, params, OOF metrics)
usage: python train_deploy.py
"""
import json, os
import numpy as np, pandas as pd, lightgbm as lgb
from sklearn.model_selection import GroupKFold

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
rng = np.random.default_rng(1)
P = pd.read_parquet(os.path.join(OUT, "features.parquet")).reset_index(drop=True)
FR = [c for c in P.columns if c.startswith("fr_")]
DS = [c for c in P.columns if c.startswith("ds_")]
ZC = FR + DS + ["nn_sanpier"]
FEATS = FR + DS + ["z_" + c for c in ZC]
PARAMS = dict(objective="lambdarank", metric="map", eval_at=[25], learning_rate=0.05, num_leaves=15, min_data_in_leaf=40,
              feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, lambda_l2=1.0, verbose=-1, seed=0)
ROUNDS = 300


def subgroups(df, draws=4, kmin=3, kmax=15):
    parts, gid = [], 0
    for qid, g in df.groupby("qid", sort=False):
        pos, neg = g[g.label == 1], g[g.label == 0]
        for _ in range(draws):
            k = int(rng.integers(kmin, kmax + 1))
            n = min(k - 1, len(neg))
            if n < 1:
                continue
            s = pd.concat([pos, neg.iloc[rng.choice(len(neg), n, replace=False)]]).assign(gid=gid)
            parts.append(s); gid += 1
    S = pd.concat(parts, ignore_index=True)
    grp = S.groupby("gid")[ZC]
    Z = ((S[ZC] - grp.transform("mean")) / grp.transform("std").replace(0, np.nan)).fillna(0.0).add_prefix("z_")
    return pd.concat([S, Z], axis=1)


def mrr(df, score):
    s = df.assign(_s=score, _t=rng.random(len(df))).sort_values(["gid", "_s", "_t"], ascending=[True, False, False])
    s["rk"] = s.groupby("gid").cumcount() + 1
    r = s[s.label == 1].rk
    return float(np.where(r <= 25, 1 / r, 0).mean())


def cv(S, feats):
    S = S.sort_values("gid").reset_index(drop=True)
    oof = np.zeros(len(S))
    for tr, te in GroupKFold(5).split(S, groups=S.formula):
        a = S.iloc[tr]
        m = lgb.train(PARAMS, lgb.Dataset(a[feats], a.label, group=a.groupby("gid", sort=False).size().values), ROUNDS)
        oof[te] = m.predict(S.iloc[te][feats])
    return S, oof


VAL = subgroups(P[P.panel == "VAL"])
NP = subgroups(P[P.panel == "NP"])
print("subgroups VAL", VAL.gid.nunique(), "NP", NP.gid.nunique(), "| mean size", round(VAL.groupby("gid").size().mean(), 1))
S, oof = cv(VAL, FEATS)
m_val = dict(lgb=mrr(S, oof), fr_def=mrr(S, S.fr_def.values), nn=mrr(S, S.nn_sanpier.values), random=mrr(S, np.zeros(len(S))))
print("VAL subgroups OOF MRR:", {k: round(v, 3) for k, v in m_val.items()})

# NP check: FR+DS model trained on VAL only, applied to the NP subgroups (no neural: sanpier saw these structures)
F2 = FR + DS + ["z_" + c for c in FR + DS]
m2 = lgb.train(PARAMS, lgb.Dataset(VAL.sort_values("gid")[F2], VAL.sort_values("gid").label,
                                   group=VAL.sort_values("gid").groupby("gid", sort=False).size().values), ROUNDS)
NPs = NP.sort_values("gid").reset_index(drop=True)
m_np = dict(lgb_frds_trained_on_val=mrr(NPs, m2.predict(NPs[F2])), fr_def=mrr(NPs, NPs.fr_def.values), random=mrr(NPs, np.zeros(len(NPs))))
print("NP subgroups (transfer from VAL):", {k: round(v, 3) for k, v in m_np.items()})

Vs = VAL.sort_values("gid").reset_index(drop=True)
model = lgb.train(PARAMS, lgb.Dataset(Vs[FEATS], Vs.label, group=Vs.groupby("gid", sort=False).size().values), ROUNDS)
model.save_model(os.path.join(OUT, "ea_model.txt"))
imp = sorted(zip(model.feature_importance("gain"), FEATS), reverse=True)[:12]
print("top gain:", [(f, round(g)) for g, f in imp])
json.dump(dict(features=FEATS, zcols=ZC, params=PARAMS, rounds=ROUNDS, oof_val=m_val, np_transfer=m_np,
               cfgs="see features.CFGS"), open(os.path.join(OUT, "ea_model.json"), "w"), indent=1)
print("saved ea_model.txt")
