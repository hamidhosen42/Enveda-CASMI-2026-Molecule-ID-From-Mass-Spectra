"""Run variant chains one at a time: wait until no hosen42 kernel is running/queued, start the next chain, wait for its
kernel to leave queued/running, then move on. usage: gpu_sequencer.py ID:slug:desc [ID:slug:desc ...]"""
import sys, os, json, time, subprocess, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kaggle_auth import AUTH_HEADER
H = {"Authorization": AUTH_HEADER}
def log(*a): print(time.strftime("%H:%M"), *a, flush=True)
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60))
def status(slug):
    try: return get(f"https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug={slug}").get("status", "?")
    except Exception as e: return "err"
def busy():
    try: ks = get("https://www.kaggle.com/api/v1/kernels/list?user=hosen42&sortBy=dateRun&pageSize=8")
    except Exception: return "err"
    for k in ks:
        r = k.get("ref", "")
        if "/" in r and status(r.split("/")[1]) in ("running", "queued", "err"):
            try:   # only GPU sessions block a GPU push (CPU kernels run alongside)
                md = get(f"https://www.kaggle.com/api/v1/kernels/pull?userName={r.split('/')[0]}&kernelSlug={r.split('/')[1]}")["metadata"]
                if md.get("enableGpu") is False: continue
            except Exception:
                pass
            return r
    return None
for spec in sys.argv[1:]:
    ID, slug, desc = spec.split(":", 2)
    while True:
        b = busy()
        if not b: break
        log("waiting, busy:", b); time.sleep(180)
    log("START", ID)
    subprocess.Popen(["bash", "work/tools/chain_variant.sh", ID, slug, desc], stdout=open(f"experiment/runs/{ID}.chain.log", "w"), stderr=subprocess.STDOUT)
    time.sleep(240)
    while status(slug) in ("running", "queued", "err"): time.sleep(120)
    log("DONE kernel", ID, status(slug)); time.sleep(60)
log("ALL STARTED")
