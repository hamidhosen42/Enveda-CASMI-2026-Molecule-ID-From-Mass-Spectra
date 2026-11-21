"""List public notebooks of the CASMI26 competition with public score >= MIN; download their source.
usage: python list_top_kernels.py <min_score> <outdir>"""
import json, os, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kaggle_auth import AUTH_HEADER
MIN, OUT = float(sys.argv[1]), sys.argv[2]; os.makedirs(OUT, exist_ok=True)
H = {'Authorization': AUTH_HEADER, 'Content-Type': 'application/json'}
def req(url, body=None):
    for i in range(6):
        try:
            r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers=H, method='POST' if body is not None else 'GET')
            return urllib.request.urlopen(r, timeout=300).read()
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(60 * (i + 1)); continue
            raise
        except Exception as e:
            print('retry', type(e).__name__, flush=True); time.sleep(10 * (i + 1))
comp = [c for c in json.loads(req('https://www.kaggle.com/api/v1/competitions/list?search=casmi'))
        if 'enveda' in c.get('ref', '').lower() or 'casmi' in c.get('ref', '').lower()][0]
cid = comp['id']; print('competition', comp['ref'], cid, flush=True)
rows = []
for page in range(1, 30):
    body = {"kernelFilterCriteria": {"search": "", "listRequest": {"competitionId": cid, "sortBy": "SCORE_DESCENDING", "pageSize": 100,
            "group": "EVERYONE", "page": page}}, "detailFilterCriteria": {"deletedAccessBehavior": "RETURN_NOTHING", "unauthorizedAccessBehavior": "RETURN_NOTHING",
            "excludeResultsFilesOutputs": True, "wantOutputFiles": False, "kernelIds": [], "outputFileTypes": [], "includeInvalidDataSources": False}}
    ks = json.loads(req('https://www.kaggle.com/api/i/kernels.KernelsService/ListKernels', body)).get('kernels', [])
    if not ks: break
    stop = False
    for k in ks:
        sc = k.get('bestPublicScore')
        if sc is None: continue
        if sc < MIN: stop = True; continue
        rows.append(k)
    if stop: break
print('kernels >=', MIN, ':', len(rows), flush=True)
idx = []
for k in rows:
    ref = k.get('scriptUrl', '').strip('/').replace('code/', '') or f"{k.get('author',{}).get('userName')}/{k.get('slug')}"
    owner, slug = (k['author']['userName'] if isinstance(k.get('author'), dict) else ref.split('/')[0]), ref.split('/')[-1]
    vid = k.get('scriptVersionId'); sc = k['bestPublicScore']
    fn = f"{sc:.3f}__{owner}__{slug}"
    have = [x for x in os.listdir(OUT) if x.startswith(fn + '.')]
    src = open(os.path.join(OUT, have[0]), 'rb').read() if have else req(f'https://www.kaggle.com/kernels/scriptcontent/{vid}/download')
    ext = '.ipynb' if src.lstrip()[:1] == b'{' else '.py'
    open(os.path.join(OUT, fn + ext), 'wb').write(src)
    def _dn(d):
        if not isinstance(d, dict): return str(d)
        for key in ('reference', 'ref', 'slug', 'name', 'url'):
            v = d.get(key)
            if isinstance(v, str) and v: return v
            if isinstance(v, dict):
                return '/'.join(str(x) for x in v.values() if isinstance(x, str))
        return json.dumps(d)[:120]
    ds = ' ; '.join(_dn(d) for d in (k.get('dataSources') or []))
    idx.append(dict(score=sc, notebook=f'{owner}/{slug}', file=fn + ext, version=vid, title=k.get('title'),
                    updated=str(k.get('lastRunTime') or k.get('scriptVersionDateCreated') or '')[:10], data_sources=ds))
    print(f'{sc:.3f} {owner}/{slug}', flush=True); time.sleep(1)
import csv
with open(os.path.join(OUT, '_sources.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(idx[0]) if idx else ['score']); w.writeheader(); w.writerows(idx)
