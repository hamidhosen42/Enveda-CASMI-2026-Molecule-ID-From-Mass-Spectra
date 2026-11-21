#!/bin/zsh
# RG2: smoke run first; full B2 training only if the smoke wrote a manifest.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python
mkdir -p experiment/runs/rg2s experiment/runs/rg2
$PY work/tools/push_when_free.py experiment/RG2_b2_encoder_smoke.ipynb hosen42/casmi26-rg2-smoke "casmi26 rg2 smoke" experiment/sources_RG2_b2_encoder_smoke.json
$PY work/tools/wait_kernel_sel.py hosen42 casmi26-rg2-smoke experiment/runs/rg2s rg2/manifest rg2/b2_curve > experiment/runs/rg2s/wait.log 2>&1
grep -h 'RESPLIT\|MANIFEST\|Error\|Traceback' experiment/runs/rg2s/log.txt | cut -c1-600
if ! ls experiment/runs/rg2s/*manifest* >/dev/null 2>&1; then echo "SMOKE FAILED"; exit 1; fi
echo "SMOKE OK"
$PY work/tools/push_when_free.py experiment/RG2_b2_encoder.ipynb hosen42/casmi26-rg2-b2-encoder "casmi26 rg2 b2 encoder" experiment/sources_RG2_b2_encoder.json
$PY work/tools/wait_kernel_sel.py hosen42 casmi26-rg2-b2-encoder experiment/runs/rg2 rg2/ > experiment/runs/rg2/wait.log 2>&1
grep -h 'RESPLIT\|RESULT\|MANIFEST\|Error\|Traceback' experiment/runs/rg2/log.txt | cut -c1-800
ls -la experiment/runs/rg2
