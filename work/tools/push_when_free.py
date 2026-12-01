"""Retry a Kaggle notebook push until a GPU session slot is free. usage: python push_when_free.py <ipynb> <slug> <title> <src_owner/src_slug for data sources>"""
import json, os, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kaggle_auth import TOKEN as TOK, AUTH_HEADER; H = {'Authorization': AUTH_HEADER}
nb_path, slug, title, src_ref = sys.argv[1:5]
if src_ref.endswith('.json'):            # local data-source file (works across accounts)
    m = json.load(open(src_ref))
else:
    u, s = src_ref.split('/')
    m = json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.kaggle.com/api/v1/kernels/pull?userName={u}&kernelSlug={s}", headers=H)))['metadata']
body = {"slug": slug, "newTitle": title, "text": open(nb_path).read(), "language": "python", "kernelType": "notebook", "isPrivate": True,
        "enableGpu": True, "enableTpu": False, "enableInternet": bool(m.get("enableInternet", False)), "datasetDataSources": m['datasetDataSources'],
        "competitionDataSources": m['competitionDataSources'], "kernelDataSources": m.get("kernelDataSources") or [], "modelDataSources": [], "categoryIds": [],
        "machineShape": m.get('machineShape') or "NvidiaTeslaT4"}
for i in range(60):
    try:
        r = json.loads(urllib.request.urlopen(urllib.request.Request("https://www.kaggle.com/api/v1/kernels/push", data=json.dumps(body).encode(),
                       method="POST", headers={**H, "Content-Type": "application/json"}), timeout=180).read())
    except urllib.error.HTTPError as e:
        r = {"error": f"HTTP {e.code} {e.read()[:200]}"}
    if not r.get("error"):
        print(time.strftime('%H:%M'), "PUSHED", r.get("url"), "version", r.get("versionNumber"), flush=True); break
    print(time.strftime('%H:%M'), "waiting:", r["error"][:120], flush=True)
    if "quota" in r["error"].lower() or "megabyte" in r["error"].lower(): break
    time.sleep(600)
