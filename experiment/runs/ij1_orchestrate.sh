#!/bin/zsh
# IJ1 isomer judge: CPU smoke, then full run only if the smoke wrote summary.json. No submission.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python; mkdir -p experiment/runs/ij1s experiment/runs/ij1
$PY work/tools/push_cpu.py experiment/IJ1_isomer_judge_smoke.ipynb hosen42/casmi26-ij1-smoke "casmi26 ij1 smoke" experiment/sources_IJ1_isomer_judge_smoke.json
sleep 30
$PY work/tools/wait_kernel.py hosen42 casmi26-ij1-smoke experiment/runs/ij1s > experiment/runs/ij1s/wait.log 2>&1
ls experiment/runs/ij1s; tail -c 2500 experiment/runs/ij1s/log.txt
if ! ls experiment/runs/ij1s/*summary* >/dev/null 2>&1; then echo "SMOKE FAILED"; exit 1; fi
echo "SMOKE OK"
$PY work/tools/push_cpu.py experiment/IJ1_isomer_judge.ipynb hosen42/casmi26-ij1-isomer-judge "casmi26 ij1 isomer judge" experiment/sources_IJ1_isomer_judge.json
sleep 30
$PY work/tools/wait_kernel.py hosen42 casmi26-ij1-isomer-judge experiment/runs/ij1 > experiment/runs/ij1/wait.log 2>&1
ls experiment/runs/ij1; tail -c 4000 experiment/runs/ij1/log.txt
