"""Build the self-contained Kaggle CPU notebook for the clean-room analog dataset pipeline."""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

RUNNER_CELL = """import glob, os, subprocess, sys

# 1. Ensure RDKit is available offline from the attached wheel dataset
try:
    import rdkit
    print("RDKit already installed:", rdkit.__version__, flush=True)
except ImportError:
    whls = sorted(glob.glob("/kaggle/input/**/rdkit*.whl", recursive=True))
    assert whls, "rdkit wheel not found in /kaggle/input"
    subprocess.run([sys.executable, "-m", "pip", "install", "--no-index", "--no-deps", whls[0]], check=True)
    import rdkit
    print("Installed RDKit:", rdkit.__version__, flush=True)

# 2. Materialize clean-room pipeline files
PIPE_DIR = "/kaggle/working/analog_pipeline"
OUT_DIR = "/kaggle/working/out"
os.makedirs(PIPE_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)
for fname, content in FILES.items():
    with open(os.path.join(PIPE_DIR, fname), "w", encoding="utf-8") as fh:
        fh.write(content)

# 3. Locate competition train.parquet and test.parquet
trains = sorted(glob.glob("/kaggle/input/**/train.parquet", recursive=True), key=len)
tests = sorted(glob.glob("/kaggle/input/**/test.parquet", recursive=True), key=len)
assert trains, "train.parquet not found in /kaggle/input"
train_path = trains[0]
test_path = tests[0] if tests else "/nonexistent/test.parquet"
print("train_path:", train_path, flush=True)
print("test_path:", test_path, flush=True)

# 4. Run clean-room dataset generation (strict CV fold-safe, enveda-180 & test excluded)
cmd_build = [
    sys.executable, os.path.join(PIPE_DIR, "build_dataset.py"),
    "--source", "train",
    "--train-path", train_path,
    "--test-path", test_path,
    "--max-queries", "5000",
    "--seed", "42",
    "--strict-cv",
    "--budget-hours", "6.0",
    "--out-dir", OUT_DIR,
]
print("Running:", " ".join(cmd_build), flush=True)
subprocess.run(cmd_build, check=True)

# 5. Run full dataset validation (schema, duplicates, missing/finite, split leakage, license)
cmd_val = [
    sys.executable, os.path.join(PIPE_DIR, "validate_dataset.py"),
    "--out-dir", OUT_DIR,
]
print("Running:", " ".join(cmd_val), flush=True)
subprocess.run(cmd_val, check=True)
"""


def main() -> None:
    files = {
        name: open(os.path.join(HERE, name), encoding="utf-8").read()
        for name in ("chemistry.py", "spectra.py", "build_dataset.py", "validate_dataset.py")
    }
    nb = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# CASMI 2026 Clean-Room Analog-Ranking Dataset Pipeline\n",
                    "\n",
                    "Reproducible, strict-CV fold-safe dataset generation from competition `train.parquet` "
                    "(excluding `enveda-180` and `test.parquet`), followed by schema, duplicate, missing-value, "
                    "and split-leakage validation.",
                ],
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": ["FILES = " + json.dumps(files, indent=2) + "\n"],
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [RUNNER_CELL],
            },
        ],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    out_nb = os.path.join(HERE, "kaggle_cleanroom_analog_dataset.ipynb")
    with open(out_nb, "w", encoding="utf-8") as fh:
        json.dump(nb, fh, indent=1)
    print(f"Wrote {out_nb} ({os.path.getsize(out_nb):,} bytes)")


if __name__ == "__main__":
    main()
