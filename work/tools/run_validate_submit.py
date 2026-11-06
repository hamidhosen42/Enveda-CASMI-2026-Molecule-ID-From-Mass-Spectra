"""Wait for a Kaggle notebook run, validate its submission.csv, submit it, and wait for the public score.
usage: python run_validate_submit.py <owner> <slug> <version> "<description>" <log_dir>
Submits only if the run completed and submission.csv passes the format checks.
"""
import json, os, sys, time, subprocess, urllib.request, urllib.parse, csv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kaggle_auth import TOKEN as TOK, AUTH_HEADER
H = {"Authorization": AUTH_HEADER}
COMP = "enveda-CASMI26-molecule-id-mass-spectra"
owner, slug, version, desc, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
os.makedirs(out, exist_ok=True)


def log(*a):
    print(time.strftime("%m-%d %H:%M"), *a, flush=True)


def get(url, timeout=120):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=timeout))


# 1. wait for the run
while True:
    try:
        st = get(f"https://www.kaggle.com/api/v1/kernels/status?userName={owner}&kernelSlug={slug}")
    except Exception as e:
        log("status error", e); time.sleep(120); continue
    s = st.get("status")
    if s in ("complete", "error", "cancelAcknowledged", "cancelled"):
        log("run", s, st.get("failureMessage", "")); break
    time.sleep(240)
if s != "complete":
    log("NOT SUBMITTED: run did not complete"); sys.exit(1)

# 2. fetch outputs (paginated) + log
tok, got = None, False
for _ in range(80):
    d = get(f"https://www.kaggle.com/api/v1/kernels/output?userName={owner}&kernelSlug={slug}"
            + (f"&pageToken={urllib.parse.quote(tok)}" if tok else ""), timeout=300)
    if d.get("log"):
        try:
            open(os.path.join(out, "log.txt"), "w").write("".join(x.get("data", "") for x in json.loads(d["log"])))
        except Exception:
            pass
    for f in d.get("files", []):
        if f["fileName"] in ("submission.csv", "run_manifest.json"):
            urllib.request.urlretrieve(f["url"], os.path.join(out, f["fileName"])); got |= f["fileName"] == "submission.csv"
    tok = d.get("nextPageToken")
    if not tok:
        break
if not got:
    log("NOT SUBMITTED: no submission.csv in outputs"); sys.exit(1)

# 2b. optional log requirements: REQUIRE_LOG="regex1;;regex2" -> every regex must match the run log
import re
req = [r for r in os.environ.get("REQUIRE_LOG", "").split(";;") if r]
logtxt = open(os.path.join(out, "log.txt")).read() if os.path.exists(os.path.join(out, "log.txt")) else ""
miss = [r for r in req if not re.search(r, logtxt)]
if miss:
    log("NOT SUBMITTED: log requirements not met:", miss); sys.exit(1)

# 3. validate
rows = list(csv.DictReader(open(os.path.join(out, "submission.csv"))))
ids = [r["molecule_id"] for r in rows]
n = [len([x for x in r["smiles"].split(";") if x]) for r in rows]
ok = len(rows) == 400 and len(set(ids)) == 400 and all(r["smiles"] for r in rows) and max(n) <= 25 and min(n) >= 1
log(f"validate: rows={len(rows)} unique={len(set(ids))} guesses min/max={min(n)}/{max(n)} -> {'OK' if ok else 'FAIL'}")
if not ok:
    log("NOT SUBMITTED: validation failed"); sys.exit(1)

# 4. submit (multipart form, camelCase fields)
r = subprocess.run(["curl", "-s", "-X", "POST", "-H", f"Authorization: {AUTH_HEADER}", "-H", "Accept: application/json",
                    "-F", f"competitionName={COMP}", "-F", f"kernelOwner={owner}", "-F", f"kernelSlug={slug}",
                    "-F", f"kernelVersion={version}", "-F", "fileName=submission.csv", "-F", f"submissionDescription={desc}",
                    f"https://www.kaggle.com/api/v1/competitions/submissions/submit-notebook/{COMP}"], capture_output=True, text=True)
log("submit response:", r.stdout[:300])
try:
    ref = json.loads(r.stdout)["ref"]
except Exception:
    log("NOT SUBMITTED: submit failed"); sys.exit(1)

# 5. wait for the score
while True:
    time.sleep(300)
    try:
        subs = get(f"https://www.kaggle.com/api/v1/competitions/submissions/list/{COMP}?page=1")
    except Exception:
        continue
    m = [x for x in subs if x.get("ref") == ref]
    if m and m[0].get("status") in ("complete", "error"):
        log("SCORE", m[0].get("status"), m[0].get("publicScore"), m[0].get("errorDescription", "")); break
