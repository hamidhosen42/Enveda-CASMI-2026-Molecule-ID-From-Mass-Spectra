import sys,json,urllib.request,time
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
src=json.load(open('experiment/sources_S531.json')); g=lambda u: json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/'+u,headers={'Authorization':AUTH_HEADER}),timeout=60))
for d in src['datasetDataSources']:
    try:
        x=g('datasets/view/'+d); desc=(x.get('descriptionNullable') or x.get('description') or ''); fl=[]
        try: fl=[f['name'] for f in g(f'datasets/list/{d}').get('datasetFiles',[])]
        except Exception as e: fl=['?']
        print('%-62s | %s | desc %d | train code: %s | %s'%(d,x.get('licenseNameNullable') or x.get('licenseName'),len(desc),[f for f in fl if f.endswith(('.py','.ipynb'))][:6],[f for f in fl][:6])); print('      ',' '.join(desc.split())[:420])
    except Exception as e: print(d,'ERR',e)
    time.sleep(.5)
for k in src['kernelDataSources']:
    try: x=g('kernels/pull?userName=%s&kernelSlug=%s'%tuple(k.split('/'))); print(k,'kernel code chars',len(x['blob']['source']))
    except Exception as e: print(k,'ERR',e)
