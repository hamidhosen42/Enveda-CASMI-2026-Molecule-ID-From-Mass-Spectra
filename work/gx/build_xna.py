"""XN replay of the analog channel (Kaggle CPU): R4 analog top-1 for the 396 XN molecules (structures not in train)."""
import json
nb=json.load(open('experiment/XR4S_smoke.ipynb')); pre=open('work/xn/xn_prelude.py').read()
pre=pre.replace('__XN_KEYS__',json.dumps(json.load(open('work/xn/xn_keys_mass.json'))))
s=''.join(nb['cells'][2]['source'])
def rep(x,y):
    global s; assert s.count(x)==1,(s.count(x),x); s=s.replace(x,y)
rep("COMP = Path(os.path.dirname(sorted(find('test.parquet'), key=len)[0]))","COMP = NPV_DIR\nassert (COMP/'test.parquet').is_file() and (COMP/'train.parquet').is_file()")
i=s.index("    p3 = m3.predict"); j=s.index("R = pd.DataFrame(rows)")
s=s[:i]+"""    x = m4.predict(f[m4.feature_name()]); f['x'] = x; f = f.sort_values('x', ascending=False).drop_duplicates('ik14')
    rows.append(dict(molecule_id=mid, direct=float(dm), n=len(f), top=f.ik14.iloc[0], smiles=f.smiles.iloc[0], s=float(f.x.iloc[0]), s2=float(f.x.iloc[1]) if len(f) > 1 else None))
    aud['ok'] += 1
"""+"pd.DataFrame(rows).to_csv('/kaggle/working/xna.csv', index=False); pd.read_parquet(NPV_PRIV / 'labels.parquet').to_csv('/kaggle/working/xna_labels.csv', index=False); print('XNA', dict(aud), round(time.time() - t0))\n"
nb['cells'][2]['source']=s
nb['cells'].insert(1,{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":pre})
nb['cells'].append({"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":"import shutil\nfor p in ('npv_comp','analog_src','_v66ag_public_analog_input'): shutil.rmtree('/kaggle/working/'+p, ignore_errors=True)\nimport os\nfor p in ('lg.npz',):\n    if os.path.exists('/kaggle/working/'+p): os.remove('/kaggle/working/'+p)"})
import ast
for c in nb['cells']:
    if c['cell_type']=='code': ast.parse(''.join(c['source']))
json.dump(nb,open('experiment/XNA_analog_replay.ipynb','w'),indent=1)
