"""Probe (CPU, no submission): format, size and parse speed of the ISDB v5 CFM-ID 4 MGF files (LOTUS + Wikidata) in
n10705013/casmi26-isdb-predicted-spectra (CC0 packaging of Zenodo 14887271, CC BY 4.0). usage: .venv/bin/python work/isdbw/build_probe.py"""
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
code = r'''
import glob, os, subprocess, time, re
T0 = time.time()
def log(*a): print(f'[probe {time.time() - T0:6.0f}s]', *a, flush=True)
fs = sorted(glob.glob('/kaggle/input/**/*.mgf', recursive=True)); log('files', fs)
for f in fs:
    log(f, os.path.getsize(f))
    with open(f, 'r', errors='replace') as h:
        head = [next(h) for _ in range(80)]
    print(''.join(head), flush=True)
for f in fs:
    t = time.time(); n = int(subprocess.run(['grep', '-c', 'BEGIN IONS', f], capture_output=True, text=True).stdout.strip() or 0)
    log('entries', os.path.basename(f), n, 'grep s', round(time.time() - t, 1))
# parse speed on the first 200k entries of the biggest file, keeping only the key fields
f = max(fs, key=os.path.getsize); keys = {}; t = time.time(); n = 0; npk = 0; cur = {}; peaks = 0
with open(f, 'r', errors='replace') as h:
    for line in h:
        c = line[0] if line else ''
        if c.isdigit():
            peaks += 1; continue
        if line.startswith('BEGIN IONS'):
            cur = {}; peaks = 0
        elif line.startswith('END IONS'):
            n += 1; npk += peaks
            for k in cur: keys[k] = keys.get(k, 0) + 1
            if n >= 200000: break
        elif '=' in line:
            k, v = line.split('=', 1); cur[k.strip()] = v.strip()
log('parsed', n, 'entries in', round(time.time() - t, 1), 's | mean peaks', round(npk / max(n, 1), 1), '| fields', keys)
log('PROBE DONE')
'''
nb = {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
      "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
json.dump(nb, open('experiment/ISDBW_probe.ipynb', 'w'))
json.dump({"datasetDataSources": ["n10705013/casmi26-isdb-predicted-spectra"], "competitionDataSources": [], "kernelDataSources": []}, open('experiment/sources_ISDBW_probe.json', 'w'))
print('ok')
