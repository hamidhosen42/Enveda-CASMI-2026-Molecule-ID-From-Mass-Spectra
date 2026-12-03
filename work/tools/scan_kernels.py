"""List ALL public kernels of the competition (metadata only) -> csv. usage: python scan_kernels.py <out.csv>"""
import json, os, sys, time, csv, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kaggle_auth import AUTH_HEADER
H = {'Authorization': AUTH_HEADER, 'Content-Type': 'application/json'}
def req(url, body=None):
    for i in range(6):
        try:
            r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers=H, method='POST' if body is not None else 'GET')
            return urllib.request.urlopen(r, timeout=300).read()
        except urllib.error.HTTPError as e:
            if e.code == 429: time.sleep(60 * (i + 1)); continue
            raise
        except Exception: time.sleep(10 * (i + 1))
cid = 143318; rows = []
for sort in ("SCORE_DESCENDING", "DATE_CREATED"):
  for page in range(1, 40):
    body = {"kernelFilterCriteria": {"search": "", "listRequest": {"competitionId": cid, "sortBy": sort, "pageSize": 100, "group": "EVERYONE", "page": page}},
            "detailFilterCriteria": {"deletedAccessBehavior": "RETURN_NOTHING", "unauthorizedAccessBehavior": "RETURN_NOTHING", "excludeResultsFilesOutputs": True,
            "wantOutputFiles": False, "kernelIds": [], "outputFileTypes": [], "includeInvalidDataSources": False}}
    ks = json.loads(req('https://www.kaggle.com/api/i/kernels.KernelsService/ListKernels', body)).get('kernels', [])
    if not ks: break
    for k in ks:
        rows.append(dict(ref=k.get('author', {}).get('userName', '') + '/' + k.get('slug', ''), score=k.get('bestPublicScore'), title=k.get('title'),
                         updated=k.get('scriptVersionDateCreated') or k.get('lastRunTime'), votes=k.get('totalVotes'), ver=k.get('scriptVersionId')))
seen = {}; [seen.setdefault(r['ref'], r) for r in rows]
w = csv.DictWriter(open(sys.argv[1], 'w'), fieldnames=list(rows[0])); w.writeheader(); w.writerows(seen.values())
print('kernels', len(seen))
