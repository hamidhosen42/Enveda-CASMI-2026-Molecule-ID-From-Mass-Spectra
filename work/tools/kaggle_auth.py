"""Kaggle token used by the project tools. Default: first line of <project>/token1.txt (account esfersami50).
Override with KAGGLE_TOKEN_FILE=/path/to/file (e.g. ~/.kaggle/access_token for hosen42)."""
import os
PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TOKEN_FILE = os.environ.get("KAGGLE_TOKEN_FILE", os.path.join(PROJ, "token1.txt"))
TOKEN = open(os.path.expanduser(TOKEN_FILE)).read().splitlines()[0].strip()
