"""Create a private Kaggle dataset from local files. usage: python create_dataset.py <owner/slug> <title> <file> [file ...]"""
import json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaggle_auth import AUTH_HEADER  # noqa: E402
H = {"Authorization": AUTH_HEADER, "Content-Type": "application/json"}
ref, title, files = sys.argv[1], sys.argv[2], sys.argv[3:]
owner, slug = ref.split("/")


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers=H)
    return json.loads(urllib.request.urlopen(req, timeout=300).read())


toks = []
for f in files:
    st = os.stat(f)
    b = post("https://www.kaggle.com/api/v1/blobs/upload",
             dict(type="dataset", name=os.path.basename(f), contentLength=st.st_size, lastModifiedEpochSeconds=int(st.st_mtime)))
    urllib.request.urlopen(urllib.request.Request(b["createUrl"], data=open(f, "rb").read(), method="PUT",
                                                  headers={"Content-Type": "application/octet-stream"}), timeout=600).read()
    toks.append(dict(token=b["token"]))
    print("uploaded", os.path.basename(f), st.st_size, flush=True)
r = post("https://www.kaggle.com/api/v1/datasets/create/new",
         dict(ownerSlug=owner, slug=slug, title=title, licenseName="CC-BY-SA-4.0", isPrivate=True, convertToCsv=False, files=toks))
print(json.dumps({k: r.get(k) for k in ("ref", "url", "status", "error", "invalidTags")}))
