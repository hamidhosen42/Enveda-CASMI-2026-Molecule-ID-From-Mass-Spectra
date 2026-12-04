"""Build the R4 Kaggle notebook: embeds the v66ag analog files (from the C1 notebook cell) and train_r4.py."""
import ast
import base64
import json
import lzma
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
c1 = json.load(open(os.path.join(ROOT, "experiment/C1_as355_an2.ipynb")))
s = "".join(c1["cells"][31]["source"])
files = ast.literal_eval(s[s.find("{'analog_core.py'"):s.find("}.items()") + 1])
train = open(os.path.join(HERE, "train_r4.py")).read()
setup = r'''import glob, os, subprocess, sys, base64, lzma, json, hashlib
v = f"cp{sys.version_info.major}{sys.version_info.minor}"
try:
    import rdkit  # noqa: F401
    print("rdkit present", rdkit.__version__)
except ImportError:
    whl = sorted(glob.glob(f"/kaggle/input/**/rdkit-2026.3.3-{v}-*.whl", recursive=True))
    print("installing", whl[:1])
    subprocess.run([sys.executable, "-m", "pip", "install", "--no-index", "--no-deps", whl[0]], check=True)
SRC = "/kaggle/working/analog_src"
os.makedirs(SRC, exist_ok=True)
FILES = %s
for n, (sha, p) in FILES.items():
    b = lzma.decompress(base64.b85decode(p))
    assert hashlib.sha256(b).hexdigest() == sha, n
    open(os.path.join(SRC, n), "wb").write(b)
open("/kaggle/working/train_r4.py", "w").write(%r)
COMP = os.path.dirname(sorted(glob.glob("/kaggle/input/**/train.parquet", recursive=True), key=len)[0])
print("COMP", COMP, "files", sorted(os.listdir(SRC)))
''' % (repr(files), train)
run = 'import subprocess, sys\nr = subprocess.run([sys.executable, "/kaggle/working/train_r4.py", COMP, SRC, "/kaggle/working/r4", "%s", "%s"])\nprint("exit", r.returncode)\n'
md = ("# R4: leakage-free retraining of the v66ag analog ranker\n\nOwn training code (train_r4.py). Candidate "
      "generation and features use the v66ag analog code published in José Pedro Solano's public casmi26-v66ag "
      "notebook Output (credit). Queries: identity fold 'hold' and NP structures that fpnet_fold0 never saw "
      "(dmitriigluzdov/casmi26-fold-safe-fpnet split). Output: analog_ranker_r4.txt, r4_dataset.parquet, report_r4.json.")
for tag, nh, hrs in (("full", 7000, 6.0), ("pilot", 300, 1.0)):
    nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3",
          "language": "python"}, "language_info": {"name": "python"}},
          "cells": [{"cell_type": "markdown", "metadata": {}, "source": md},
                    {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": setup},
                    {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                     "source": run % (nh, hrs)}]}
    json.dump(nb, open(os.path.join(ROOT, f"experiment/R4_{tag}.ipynb"), "w"), indent=1)
    print(tag, "ok")
