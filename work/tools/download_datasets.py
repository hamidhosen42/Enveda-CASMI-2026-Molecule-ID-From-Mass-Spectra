"""Download public Kaggle datasets into <dest>/<owner>__<slug>/ via signed storage URLs in parallel byte ranges.
usage: python download_datasets.py <dest> <owner/slug> [...]
"""
import os, sys, time, zipfile, shutil, subprocess, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kaggle_auth import TOKEN as TOK, AUTH_HEADER


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def signed_url(ref):
    opener = urllib.request.build_opener(NoRedirect)
    for _ in range(10):
        try:
            opener.open(urllib.request.Request(f"https://www.kaggle.com/api/v1/datasets/download/{ref}",
                                               headers={"Authorization": AUTH_HEADER}), timeout=60)
            return None
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308):
                return e.headers["Location"]
            if e.code == 429:
                time.sleep(int(e.headers.get("Retry-After") or 60) + 5); continue
            print(ref, "HTTP", e.code, flush=True); return None
    return None


def size_of(url):
    for line in subprocess.run(["curl", "-sI", url], capture_output=True, text=True).stdout.splitlines():
        if line.lower().startswith("content-length:"):
            return int(line.split(":")[1])


def ranged(url, path, total, parts=12):
    chunk = -(-total // parts)
    def get(i):
        s, e = i * chunk, min(total, (i + 1) * chunk) - 1; p = f"{path}.part{i:02d}"
        for _ in range(6):
            subprocess.run(["curl", "-s", "--retry", "5", "-r", f"{s}-{e}", "-o", p, url])
            if os.path.exists(p) and os.path.getsize(p) == e - s + 1:
                return True
        return False
    with ThreadPoolExecutor(parts) as ex:
        if not all(ex.map(get, range(parts))):
            return False
    with open(path, "wb") as out:
        for i in range(parts):
            with open(f"{path}.part{i:02d}", "rb") as f:
                shutil.copyfileobj(f, out, 1 << 24)
            os.remove(f"{path}.part{i:02d}")
    return os.path.getsize(path) == total


if __name__ == "__main__":
    dest, refs = sys.argv[1], sys.argv[2:]
    for n, ref in enumerate(refs, 1):
        folder = os.path.join(dest, ref.replace("/", "__"))
        if os.path.exists(os.path.join(folder, ".complete")):
            print(f"[{n}/{len(refs)}] {ref}: already done", flush=True); continue
        url = signed_url(ref); t0 = time.time()
        if not url:
            print(f"[{n}/{len(refs)}] {ref}: FAILED to resolve", flush=True); continue
        total = size_of(url); z = folder + ".zip"
        if not ranged(url, z, total, 1 if total < 64 << 20 else 12):
            print(f"[{n}/{len(refs)}] {ref}: FAILED download", flush=True); continue
        os.makedirs(folder, exist_ok=True)
        try:
            with zipfile.ZipFile(z) as zz:
                zz.extractall(folder)
            os.remove(z)
        except zipfile.BadZipFile:
            shutil.move(z, os.path.join(folder, os.path.basename(z)[:-4]))
        open(os.path.join(folder, ".complete"), "w").write(ref)
        print(f"[{n}/{len(refs)}] {ref}: {total/1e6:,.0f} MB in {time.time()-t0:.0f}s", flush=True)
    print("ALL DONE", flush=True)
