import sys,json,urllib.request,urllib.parse
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
def g(u): return json.loads(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/'+u,headers={'Authorization':AUTH_HEADER}),timeout=90).read())
for u in('jnliang','prvsiyan','ishankarnick'):
    seen=[]
    for p in(1,2,3):
        try: r=g(f'kernels/list?user={u}&pageSize=50&page={p}')
        except Exception as e: print(u,e); break
        if not r: break
        seen+=[(k['ref'],k['title'],k.get('lastRunTime','')[:10]) for k in r]
    print('\n##',u,len(seen)); [print(s) for s in seen[:70]]
    try: print('datasets',[(d['ref'],d.get('title')) for d in g(f'datasets/list?user={u}&page=1')])
    except Exception as e: print(e)
for q in('casmi26 scorer v10 training','jnliang train','v11 isomer train'):
    try: print(q,[k['ref'] for k in g('kernels/list?competition=enveda-CASMI26-molecule-id-mass-spectra&pageSize=20&search='+urllib.parse.quote(q))])
    except Exception as e: print(e)
