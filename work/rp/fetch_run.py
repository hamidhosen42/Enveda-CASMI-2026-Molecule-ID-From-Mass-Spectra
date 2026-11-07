"""Wait for a Kaggle commit run and download all of its outputs (no submission).
usage: python fetch_run.py <owner> <slug> <out_dir>
"""
import json, os, sys, time, urllib.request, urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from kaggle_auth import AUTH_HEADER  # noqa: E402
H = {"Authorization": AUTH_HEADER}
owner, slug, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)


def log(*a):
    print(time.strftime("%m-%d %H:%M"), *a, flush=True)


def get(url, timeout=300):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=timeout))


while True:
    try:
        s = get(f"https://www.kaggle.com/api/v1/kernels/status?userName={owner}&kernelSlug={slug}", 120)
    except Exception as e:
        log("status error", e); time.sleep(120); continue
    if s.get("status") in ("complete", "error", "cancelAcknowledged", "cancelled"):
        log("run", s.get("status"), s.get("failureMessage", "")); break
    time.sleep(240)

tok, n = None, 0
for _ in range(200):
    try:
        d = get(f"https://www.kaggle.com/api/v1/kernels/output?userName={owner}&kernelSlug={slug}"
                + (f"&pageToken={urllib.parse.quote(tok)}" if tok else ""))
    except Exception as e:
        log("output error", e); time.sleep(60); continue
    if d.get("log"):
        try:
            open(os.path.join(out, "log.txt"), "w").write("".join(x.get("data", "") for x in json.loads(d["log"])))
        except Exception:
            open(os.path.join(out, "log_raw.txt"), "w").write(d["log"])
    for f in d.get("files", []):
        dst = os.path.join(out, f["fileName"])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        for k in range(3):
            try:
                urllib.request.urlretrieve(f["url"], dst); n += 1; break
            except Exception as e:
                log("retry", f["fileName"], e); time.sleep(10)
    tok = d.get("nextPageToken")
    if not tok:
        break
log("downloaded", n, "files to", out)
