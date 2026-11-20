"""Like wait_kernel.py, but only downloads output files whose path contains one of the given substrings
(big kernels write GBs to /kaggle/working). usage: python wait_kernel_sel.py <owner> <slug> <outdir> <substr> [...]"""
import sys, os, json, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kaggle_auth import AUTH_HEADER
u, s, out = sys.argv[1:4]; keep = sys.argv[4:]; H = {'Authorization': AUTH_HEADER}; os.makedirs(out, exist_ok=True)
while True:
    try:
        st = json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.kaggle.com/api/v1/kernels/status?userName={u}&kernelSlug={s}", headers=H), timeout=120))['status']
    except Exception as e:
        st = f'queued? ({e})'
    print(time.strftime('%H:%M'), st, flush=True)
    if not any(x in str(st).lower() for x in ('queued', 'running')): break
    time.sleep(120)
files, token, log = [], None, ''
for _ in range(50):
    url = f"https://www.kaggle.com/api/v1/kernels/output?userName={u}&kernelSlug={s}" + (f"&pageToken={token}" if token else '')
    o = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=300))
    log = log or (o.get('log') or ''); files += o.get('files', [])
    token = o.get('nextPageToken')
    if not token: break
open(os.path.join(out, 'log.txt'), 'w').write(log)
open(os.path.join(out, 'files.txt'), 'w').write('\n'.join(f.get('fileName', '') for f in files))
n = 0
for f in files:
    name = f.get('fileName', '')
    if keep and not any(k in name for k in keep): continue
    dest = os.path.join(out, name.replace('/', '__'))
    try: open(dest, 'wb').write(urllib.request.urlopen(f['url'], timeout=600).read()); n += 1
    except Exception as e: print('dl fail', name, e)
print('downloaded', n, 'of', len(files), 'files')
try: txt = ''.join(x.get('data', '') for x in json.loads(log))
except Exception: txt = log
print(txt[-6000:])
