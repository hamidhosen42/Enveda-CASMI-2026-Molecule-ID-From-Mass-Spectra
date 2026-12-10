import json,sys,collections; import numpy as np,pandas as pd
sys.path[:0]=['external/code_v3','/private/tmp/claude-501/s/755875206587/scratchpad/rk1/shim']
from casmi import chem; from rdkit import Chem,RDLogger; RDLogger.DisableLog('rdApp.*')
from rdkit.Chem.Scaffolds.MurckoScaffold import MurckoScaffoldSmiles
O=json.load(open('experiment/runs/gold/gold_out.json')); print(len(O),collections.Counter(x['st'] for x in O)); print([x.get('tb') for x in O if 'tb' in x][:2])
X=[x for x in O if x['st']=='ok']; BA,SC,MX={},{},{}
for tag,d in(('xn','xn_x2'),('c2','npv_c2')):
    B=dict(pd.read_csv(f'experiment/runs/{d}/npv_eval__answers__submission_pre_apex_extlib.csv',dtype=str,keep_default_na=False).values)
    for r in pd.read_parquet(f'experiment/runs/{d}/npv_private__labels.parquet').itertuples():
        m=tag+':'+r.molecule_id; BA[m]=[y for y in B[r.molecule_id].split(';') if y][:25]; SC[m]=MurckoScaffoldSmiles(r.smiles) or r.smiles; MX[m]=str(getattr(r,'src_library','NP')).startswith('MULTIPLEX')
ik=lambda s:Chem.MolToInchiKey(Chem.MolFromSmiles(s))[:14]; rng=np.random.default_rng(0)
for tag in('np','hold','xn','c2'):
    G=[x for x in X if x['mid'].startswith(tag+':')]; print('=====',tag,'queries',len(G),'with >=1 ref',sum(x['n_nb']>0 for x in G),'| refs [M+H]+ strict>=2',sum(x['refs_strict']>=2 for x in G),'relax>=2',sum(x['refs_relax']>=2 for x in G),'| truth in c31',sum(x['in_c31'] for x in G),'truth in GOLD raw edits',sum(x['raw_rank'] is not None for x in G),'(top1 ref',sum(x['raw_rank']==0 for x in G),') and NOT in c31',sum(x['raw_rank'] is not None and not x['in_c31'] for x in G),'| raw not in c31 total',sum(x['n_raw'] and x['raw_not_c31'] for x in G),'nonF',sum(x['raw_not_c31_nonF'] for x in G))
    for p in('g1_strict','g1ref12_strict','g1one_strict','g1_relax','g1ref12_relax','g1one_relax','g2_relax'):
        A=[x for x in G if p in x]; s=sum(x.get(p+'_s',0) for x in G); mx=max([x.get(p+'_s',0) for x in G]+[0])
        line='  %-15s accepted %4d correct %3d correct&new-vs-c31 %d already in base %d | %.0fs max %.1fs'%(p,len(A),sum(x[p]['ok'] for x in A),sum(x[p]['ok'] and not x[p]['c31'] for x in A),sum(x[p]['base'] for x in A),s,mx)
        if tag in('xn','c2'):
            d=[]
            for x in G:
                L=[ik(y) for y in BA[x['mid']]]; t=x['tk']; r0=1/(L.index(t)+1) if t in L else 0; v=0
                if p in x: k=x[p]['k']; N=[L[0],k]+[y for y in L[1:] if y!=k]; N=N[:25] if k!=L[0] else L; v=(1/(N.index(t)+1) if t in N else 0)-r0
                d.append(v)
            d=np.array(d); q=pd.Series(d).groupby([SC[x['mid']] for x in G]).agg(['sum','size']).values; ix=rng.integers(0,len(q),(3000,len(q))); b=q[ix,0].sum(1)/q[ix,1].sum(1)
            nm=np.array([not MX[x['mid']] for x in G]); line+=' | dMRR %+.5f CI [%+.5f,%+.5f] gain %.2f loss %.2f up %d down %d nonMX %+.2f'%(d.mean(),*np.percentile(b,[2.5,97.5]),d[d>0].sum(),-d[d<0].sum(),(d>0).sum(),(d<0).sum(),d[nm].sum())
        print(line)
# vs R4 ranker top-1 on the same queries
import lightgbm as lgb
D=pd.read_parquet('experiment/runs/R4_full/r4_dataset.parquet'); D['path_code']=D.path_code.astype('category')
FE=["n_nb","max_sc","sum_sc","min_rank","max_nm","min_steps","n_alt","frag","frag_rank","frag_gap","n_cands","path_code","q_best_sc","sc_gap","atoms","fp_f0_z","fp_f0_rank"]
pr=dict(objective='lambdarank',learning_rate=.05,num_leaves=31,min_data_in_leaf=40,feature_fraction=.8,bagging_fraction=.8,bagging_freq=1,lambda_l2=1.,verbose=-1,seed=0,lambdarank_truncation_level=25)
def fit(d): d=d[d.qid.isin(d.qid[d.label==1])].sort_values('qid'); return lgb.train(pr,lgb.Dataset(d[FE],d.label,group=d.groupby('qid',sort=False).size().values,categorical_feature=['path_code']),300)
H=D[D.is_np==0].copy(); N=D[D.is_np==1].copy(); H['p']=np.nan
for f in range(5): H.loc[H.fold==f,'p']=fit(H[H.fold!=f]).predict(H.loc[H.fold==f,FE])
N['p']=fit(H).predict(N[FE]); E=pd.concat([H,N]); t1=E.sort_values('p',ascending=False).drop_duplicates('qkey').set_index('qkey')
for tag in('np','hold'):
    for p in('g1_relax','g1ref12_relax','g1one_relax','g2_relax'):
        A=[x for x in X if x['mid'].startswith(tag+':') and p in x and x['mid'].split(':')[1] in t1.index]
        r4=[t1.label[x['mid'].split(':')[1]]==1 for x in A]; g=[x[p]['ok'] for x in A]; dis=[(a,b) for a,b,x in zip(g,r4,A) if x[p]['k']!=t1.ik14[x['mid'].split(':')[1]]]
        print(tag,p,'n',len(A),'GOLD right',sum(g),'R4 top-1 right',sum(r4),'| disagree',len(dis),'GOLD right',sum(a for a,_ in dis),'R4 right',sum(b for _,b in dis))
