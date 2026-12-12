"""Wait for a Kaggle kernel run to finish, then save its log + output files.
usage: python wait_kernel.py <owner> <slug> <outdir> [regex: download only output files whose name matches]"""
import sys, os, re, json, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kaggle_auth import AUTH_HEADER
u, s, out = sys.argv[1:4]; H = {'Authorization': AUTH_HEADER}; os.makedirs(out, exist_ok=True)
ONLY = re.compile(sys.argv[4]) if len(sys.argv) > 4 else None
while True:
    st = json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.kaggle.com/api/v1/kernels/status?userName={u}&kernelSlug={s}", headers=H)))['status']
    print(time.strftime('%H:%M'), st, flush=True)
    if not any(x in str(st).lower() for x in ('queued', 'running')): break
    time.sleep(60)
import urllib.parse
files, tok, log = [], None, ''
while True:   # the output API is paginated: walk every page
    o = json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.kaggle.com/api/v1/kernels/output?userName={u}&kernelSlug={s}" + (f"&pageToken={urllib.parse.quote(tok)}" if tok else ''), headers=H)))
    log = log or o.get('log') or ''; files += o.get('files', []); tok = o.get('nextPageToken')
    if not tok: break
open(os.path.join(out, 'log.txt'), 'w').write(log)
for f in files:
    if ONLY and not ONLY.search(os.path.basename(f['fileName'])): continue
    try: open(os.path.join(out, os.path.basename(f['fileName'])), 'wb').write(urllib.request.urlopen(f['url']).read())
    except Exception as e: print('dl fail', f.get('fileName'), e)
try: txt = ''.join(x.get('data', '') for x in json.loads(log))
except Exception: txt = log
print(txt[-8000:])
