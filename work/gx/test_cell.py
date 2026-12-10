import sys,os,json,tempfile,io,contextlib; sys.path.insert(0,'work/gx')
import pandas as pd; from make_cell import make_cell
def run(cell,lists,A,lib,weak,pre=None,rerun=False,drop=None):
    w=tempfile.mkdtemp(); df=lambda d:pd.DataFrame(dict(molecule_id=list(d),smiles=[';'.join(v) for v in d.values()]))
    for f in('submission.csv','submission_before_vt.csv','submission_pre_uniq.csv'): df(lists).to_csv(f'{w}/{f}',index=False)
    df({**lists,**(pre or {})}).to_csv(f'{w}/submission_pre_apex_extlib.csv',index=False)
    json.dump(A,open(f'{w}/analog_cands.json','w')); pd.DataFrame(dict(molecule_id=list(lib),library_max=list(lib.values()))).to_parquet(f'{w}/frozen_candidate_evidence.parquet')
    if drop: os.remove(f'{w}/{drop}')
    o=open(f'{w}/submission.csv').read(); g=dict(IS_RERUN=rerun,_weak_group=lambda *_:set(weak)); out=io.StringIO()
    try:
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(out): exec(cell.replace("'/kaggle/working'",repr(w)),g)
        err=None
    except Exception as e: err=repr(e)
    r={a:b.split(';') for a,b in pd.read_csv(f'{w}/submission.csv',dtype=str).values}
    return r,open(f'{w}/submission.csv').read()==o,err,out.getvalue()
X,Y,Z,N='CCO','CCCO','CC(C)O','CCCCO'
L={m:[X,Y,Z] for m in 'abcdefg'}
an=lambda s,p,d=.5:dict(direct=d,cands={'K':p},smiles={'K':s})
A=dict(a=an(Z,9),b=an(Z,-9),c=an(Z,9,.9),d=an(Z,9),e=an(N,9),f=an(X,9),g=an(Z,9))
lib=dict(a=.5,b=.5,c=.5,d=.9,e=.5,f=.5,g=.5)
r,_,err,o=run(make_cell(),L,A,lib,weak='eg'); assert err is None,(err,o)
assert r['a']==[Z,X,Y]; assert all(r[m]==L[m] for m in 'bcdefg'),r; print(o.strip())
r,_,err,o=run(make_cell('all'),L,A,lib,'eg'); assert r['g']==[Z,X,Y] and r['e']==L['e']
r,_,err,o=run(make_cell(b=True),L,A,lib,'eg'); assert r['e']==[N,X,Y,Z] and r['g']==L['g']
r,_,err,o=run(make_cell(),L,A,lib,'',pre={'a':[Y,X,Z]}); assert r['a']==L['a']         # ExtLib moved rank 1
L2={'a':['CCCCCCC'+'C'*i+'O' for i in range(24)]+[Z]}; r,_,err,o=run(make_cell(),L2,{'a':an(Z,9)},{'a':.1},''); assert len(r['a'])==25 and r['a'][0]==Z and len(set(r['a']))==25
r,same,err,o=run(make_cell(),L,A,lib,'',rerun=True,drop='analog_cands.json'); assert same and err is None
r,same,err,o=run(make_cell(),L,A,lib,'',drop='analog_cands.json'); assert same and err
print('all tests passed')
