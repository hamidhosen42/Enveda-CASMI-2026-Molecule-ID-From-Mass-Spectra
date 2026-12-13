"""ISDBW-SMI (CPU, no submission): key -> SMILES table for the ISDB v5 library (LOTUS + Wikidata MGFs; n10705013/casmi26-isdb-predicted-spectra
= CC0 packaging of Zenodo 14887271, CC BY 4.0). Needed by the insertion arm (XIW3I), which writes a library structure that is not in
the list, so it needs its SMILES. Output /kaggle/working/isdbw_smi/key_smiles.tsv: unique (InChIKey-14, SMILES) pairs, first-seen order,
tab-separated, no header; plus manifest.json with counts and a sampled check that RDKit's standard InChIKey-14 of the SMILES equals the key.
usage: .venv/bin/python work/isdbw/build_isdbw_smi.py -> experiment/ISDBWSMI.ipynb, experiment/sources_ISDBWSMI.json"""
import ast, json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CODE = r'''
import os, sys, glob, json, time, subprocess, random
from concurrent.futures import ProcessPoolExecutor
T0 = time.time()
def log(*a): print(f'[smi {time.time() - T0:6.0f}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
OUT = '/kaggle/working/isdbw_smi'; os.makedirs(OUT, exist_ok=True)

def parse(path):
    pairs, k, s, n = [], None, None, 0
    with open(path, 'r', errors='replace') as h:
        for line in h:
            if line.startswith('BEGIN IONS'):
                k, s = None, None
            elif line.startswith('INCHIKEY='):
                k = line[9:23].strip()
            elif line.startswith('SMILES='):
                s = line[7:].strip()
            elif line.startswith('END IONS'):
                n += 1
                if k and s and len(k) == 14 and '\t' not in s:
                    pairs.append((k, s))
    return path, n, pairs

files = find('isdb_*_energySum.mgf'); assert len(files) == 4, files
with ProcessPoolExecutor(4) as ex:
    parts = list(ex.map(parse, files))
seen, rows, keys = set(), [], set()
for path, n, pairs in parts:
    log(os.path.basename(path), 'entries', n, 'with key + SMILES', len(pairs))
    for p in pairs:
        if p not in seen:
            seen.add(p); rows.append(p); keys.add(p[0])
with open(os.path.join(OUT, 'key_smiles.tsv'), 'w') as h:
    for k, s in rows:
        h.write(k + '\t' + s + '\n')
log('unique pairs', len(rows), '| unique keys', len(keys))
try:
    import rdkit
except Exception:
    tag = f'cp{sys.version_info.major}{sys.version_info.minor}'
    whl = [w for w in find('rdkit-2026.3.3-*.whl') if tag in w]; assert whl, 'no rdkit wheel'
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
from rdkit import Chem, RDLogger
RDLogger.DisableLog('rdApp.*')
random.seed(0); smp = random.sample(rows, min(20000, len(rows))); ok = bad = fail = 0
for k, s in smp:
    m = Chem.MolFromSmiles(s)
    if m is None: fail += 1; continue
    if Chem.MolToInchiKey(m)[:14] == k: ok += 1
    else: bad += 1
log('sample', len(smp), '| std key == key', ok, '| other key', bad, '| unparsable', fail)
json.dump(dict(source='Zenodo 14887271 (ISDB v5), packaged by n10705013/casmi26-isdb-predicted-spectra', licence='CC BY 4.0 (Zenodo); packaging CC0',
               files=[os.path.basename(f) for f in files], unique_pairs=len(rows), unique_keys=len(keys),
               sample=dict(n=len(smp), match=ok, other=bad, unparsable=fail)), open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)
log('SMI DONE')
'''
ast.parse(CODE)
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
      "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": CODE}]}
json.dump(nb, open('experiment/ISDBWSMI.ipynb', 'w'))
json.dump({"datasetDataSources": ["n10705013/casmi26-isdb-predicted-spectra", "metric/rdkit-2026-3-3-wheel"],
           "competitionDataSources": [], "kernelDataSources": []}, open('experiment/sources_ISDBWSMI.json', 'w'))
print('ok ISDBWSMI')
