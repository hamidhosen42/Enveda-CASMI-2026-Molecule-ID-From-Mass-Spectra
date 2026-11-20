"""Push a notebook as a private CPU kernel. usage: python push_cpu.py <ipynb> <owner/slug> <title> <sources.json>"""
import json, os, sys, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kaggle_auth import AUTH_HEADER
nb_path, slug, title, src = sys.argv[1:5]; m = json.load(open(src))
body = {"slug": slug, "newTitle": title, "text": open(nb_path).read(), "language": "python", "kernelType": "notebook", "isPrivate": True,
        "enableGpu": False, "enableTpu": False, "enableInternet": False, "datasetDataSources": m.get('datasetDataSources', []),
        "competitionDataSources": m.get('competitionDataSources', []), "kernelDataSources": m.get('kernelDataSources', []),
        "modelDataSources": [], "categoryIds": []}
try:
    r = json.loads(urllib.request.urlopen(urllib.request.Request("https://www.kaggle.com/api/v1/kernels/push", data=json.dumps(body).encode(),
                   method="POST", headers={'Authorization': AUTH_HEADER, "Content-Type": "application/json"}), timeout=180).read())
except urllib.error.HTTPError as e:
    r = {"error": f"HTTP {e.code} {e.read()[:300]}"}
print(r)
