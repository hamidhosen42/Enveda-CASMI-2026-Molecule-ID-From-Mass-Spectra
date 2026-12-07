"""Print the public score of mileswang070808's 'STRAT weak-group tau 0.85' kernel, or nothing if unscored."""
import json, sys, urllib.request
sys.path.insert(0, 'work/tools'); from kaggle_auth import AUTH_HEADER
body = {"kernelFilterCriteria": {"search": "STRAT weak-group tau 0.85", "listRequest": {"competitionId": 143318, "sortBy": "DATE_CREATED", "pageSize": 50, "group": "EVERYONE", "page": 1}},
        "detailFilterCriteria": {"deletedAccessBehavior": "RETURN_NOTHING", "unauthorizedAccessBehavior": "RETURN_NOTHING", "excludeResultsFilesOutputs": True,
        "wantOutputFiles": False, "kernelIds": [], "outputFileTypes": [], "includeInvalidDataSources": False}}
r = urllib.request.Request('https://www.kaggle.com/api/i/kernels.KernelsService/ListKernels', data=json.dumps(body).encode(), headers={'Authorization': AUTH_HEADER, 'Content-Type': 'application/json'}, method='POST')
for k in json.loads(urllib.request.urlopen(r, timeout=60).read()).get('kernels', []):
    if k.get('author', {}).get('userName') == 'mileswang070808' and 'tau 0.85' in (k.get('title') or '') and k.get('bestPublicScore'):
        print(k['bestPublicScore'])
