"""Kaggle credentials for the project tools.

Order: KAGGLE_TOKEN_FILE (KGAT bearer token, first line) -> <project>/token1.txt -> <project>/kaggle.json (classic
username/key, Basic auth) -> ~/.kaggle/access_token. AUTH_HEADER is the value to send as the Authorization header;
TOKEN is kept for scripts that build "Bearer {TOK}" themselves and is only set for bearer tokens.
"""
import base64, json, os

PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TOKEN, AUTH_HEADER, SOURCE = None, None, None
for path in [os.environ.get("KAGGLE_TOKEN_FILE"), os.path.join(PROJ, "token1.txt"), os.path.join(PROJ, "token.txt"), os.path.join(PROJ, "kaggle.json"),
             os.path.expanduser("~/.kaggle/access_token")]:
    if not path or not os.path.exists(os.path.expanduser(path)):
        continue
    raw = open(os.path.expanduser(path)).read()
    if path.endswith(".json"):
        d = json.loads(raw)
        AUTH_HEADER = "Basic " + base64.b64encode(f"{d['username']}:{d['key']}".encode()).decode()
    else:
        TOKEN = raw.splitlines()[0].strip()
        AUTH_HEADER = f"Bearer {TOKEN}"
    SOURCE = os.path.basename(path)
    break
if AUTH_HEADER is None:
    raise RuntimeError("no Kaggle credentials found")
