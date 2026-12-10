import sys,json,urllib.request
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
def g(u): return json.loads(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/'+u,headers={'Authorization':AUTH_HEADER}),timeout=90).read())
for d in('jnliang/casmi26-scorers-training-code','prvsiyan/casmi26-fp-models-v2','prvsiyan/casmi26-ranker-features','megayak/casmi26-simulated-ranker-rows','dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets'):
    try:
        x=g('datasets/view/'+d); print('\n##',d,x.get('licenseName') or x.get('licenseNameNullable'),x.get('creationDate') or x.get('lastUpdated')); print((x.get('descriptionNullable') or x.get('description') or '')[:1900])
        L=g('datasets/list/'+d); print([(f['name'],f.get('totalBytes')) for f in L['datasetFiles']][:30])
    except Exception as e: print(d,e)
