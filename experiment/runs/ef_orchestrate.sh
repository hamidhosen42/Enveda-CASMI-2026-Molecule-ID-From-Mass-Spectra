#!/bin/zsh
# EF1-EF4: push (max 2 GPU sessions), submit EF1 now, EF2-EF4 after the UTC day resets. User approved 2026-11-11.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python
typeset -A SLUG DESC
SLUG=(EF1_dualmode casmi26-ef1-dualmode EF2_lotus casmi26-ef2-lotus EF3_promos casmi26-ef3-promos EF4_extlib825 casmi26-ef4-extlib825)
DESC=(EF1_dualmode "EF1: team 0.487 (v589) + zz3 dual-mode neutral-mass guard (only change)"
      EF2_lotus "EF2: team 0.487 (v589) + zz3 LOTUS np_map augmentation (only change)"
      EF3_promos "EF3: team 0.487 (v589) + zz3 library-leader and NP rank-1 promotions (only change)"
      EF4_extlib825 "EF4: team 0.487 (v589) + ExtLib TAU 0.80->0.825, LIB_TAU 0.90->0.825 (only change)")
for n in EF1_dualmode EF2_lotus EF3_promos EF4_extlib825; do
  $PY work/tools/push_when_free.py experiment/$n.ipynb hosen42/${SLUG[$n]} "${SLUG[$n]}" experiment/sources_$n.json > experiment/runs/push_$n.log 2>&1
  cat experiment/runs/push_$n.log
  if [ $n = EF1_dualmode ]; then
    $PY work/tools/run_validate_submit.py hosen42 ${SLUG[$n]} 1 "${DESC[$n]}" experiment/runs/${n:l} > experiment/runs/${n:l}.log 2>&1 &
  else
    ( while [ "$(date -u +%Y-%m-%d)" = "2026-11-10" ]; do sleep 300; done; sleep 120
      $PY work/tools/run_validate_submit.py hosen42 ${SLUG[$n]} 1 "${DESC[$n]}" experiment/runs/${n:l} > experiment/runs/${n:l}.log 2>&1 ) &
  fi
  sleep 30
done
wait
for n in EF1_dualmode EF2_lotus EF3_promos EF4_extlib825; do echo "== $n"; grep -E "SCORE|run |validate|submit" experiment/runs/${n:l}.log | tail -4; done
