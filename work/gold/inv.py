import pandas as pd,glob,json
for d in('xn_x2','npv_c2'):
    r=pd.read_parquet(f'experiment/runs/{d}/npv_eval__ranks.parquet');print(d,r.shape,r.columns.tolist());print(r.head(2).T.to_string()[:1500])
    print(open(f'experiment/runs/{d}/npv_eval__summary.csv').read()[:2500])
c=pd.read_parquet('experiment/runs/rg1/rg1__cands.parquet');print(c.shape,c.head(3).T)
Q=pd.read_parquet('experiment/runs/rg1/rg1__queries.parquet');print(Q.groupby('set').truth_in_window.mean())
f=pd.read_parquet('experiment/runs/rk1_features.parquet');print(f.shape,f.columns.tolist())
