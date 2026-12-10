import sys,json,urllib.request,urllib.error
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
g=lambda u: json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/'+u,headers={'Authorization':AUTH_HEADER}),timeout=60))
for o,s in(('bgunshui','casmi26-scorer-train-public'),('popwenman','casmi26-scorer-train-v80'),('alexchilton','casmi26-scorer-train-v80'),('ishankarnick','casmi26-vt0'),('ahmedberatozer','casmi26-training-code')):
    try: x=g(f'kernels/pull?userName={o}&kernelSlug={s}'); print(o,s,'KERNEL',len(x['blob']['source'])); open(f'work/audit/{o}_{s}.txt','w').write(x['blob']['source'])
    except urllib.error.HTTPError as e: print(o,s,'kernel',e.code)
for d in('ishankarnick/casmi26-vt0','ishankarnick/casmi26-vtlp','ishankarnick/casmi26-vtpid','ishankarnick/casmi-scorer-x1full','bgunshui/casmi26-scorer-v2-model','ahmedberatozer/casmi26-training-code','jnliang/casmi26-scorer-v10-fwdfrag'):
    try:
        x=g('datasets/view/'+d); f=g('datasets/list/'+d).get('datasetFiles',[]); print('\n##',d,x.get('totalBytes') or x.get('totalBytesNullable'),[(i['name'],i.get('totalBytes')) for i in f][:14]); print((x.get('descriptionNullable') or x.get('description') or '')[:1300])
    except Exception as e: print(d,e)
