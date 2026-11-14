#!/bin/zsh
# NN4 recipe sweep (user approved GPU training 2026-11-14 02:xx): Kaggle smoke first, full run only if the smoke is clean.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python
ts() { date +%H:%M; }
$PY work/tools/push_when_free.py experiment/NN4S_recipe_smoke.ipynb hosen42/casmi26-nn4s-recipe-smoke "casmi26-nn4s-recipe-smoke" experiment/sources_NN4S_recipe_smoke.json > experiment/runs/push_nn4s.log 2>&1
grep -q PUSHED experiment/runs/push_nn4s.log || { echo "$(ts) smoke push failed"; cat experiment/runs/push_nn4s.log; exit 1; }
echo "$(ts) smoke pushed"
$PY work/rp/fetch_run.py hosen42 casmi26-nn4s-recipe-smoke experiment/runs/nn4s > experiment/runs/nn4s.log 2>&1
L=experiment/runs/nn4s/log.txt
n_ok=$(grep -c "^RESULT nn4" $L); n_swa=$(grep -c "^SWA saved" $L); n_tb=$(grep -c "Traceback" $L)
echo "$(ts) smoke: $(grep '^.. ...... run' experiment/runs/nn4s.log | tail -1) | RESULT=$n_ok SWA=$n_swa Traceback=$n_tb"
if [ "$n_ok" != 4 ] || [ "$n_swa" != 4 ] || [ "$n_tb" != 0 ]; then echo "$(ts) SMOKE FAILED - full run not pushed"; exit 1; fi
$PY work/tools/push_when_free.py experiment/NN4_recipe_sweep.ipynb hosen42/casmi26-nn4-recipe-sweep "casmi26-nn4-recipe-sweep" experiment/sources_NN4_recipe_sweep.json > experiment/runs/push_nn4.log 2>&1
grep -q PUSHED experiment/runs/push_nn4.log || { echo "$(ts) full push failed"; cat experiment/runs/push_nn4.log; exit 1; }
echo "$(ts) full run pushed: $(grep PUSHED experiment/runs/push_nn4.log)"
$PY work/rp/fetch_run.py hosen42 casmi26-nn4-recipe-sweep experiment/runs/nn4 > experiment/runs/nn4.log 2>&1
echo "$(ts) full run fetched: $(tail -1 experiment/runs/nn4.log)"
grep "^RESULT\|^SWA saved" experiment/runs/nn4/log.txt
