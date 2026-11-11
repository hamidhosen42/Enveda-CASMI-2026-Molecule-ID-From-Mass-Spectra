#!/bin/zsh
# EF2 (already pushed v1) + EF3-EF5: push and submit. User approved 2026-11-11 20:xx.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python
typeset -A SLUG DESC
SLUG=(EF2_lotus casmi26-ef2-lotus EF3_promos casmi26-ef3-promos EF4_extlib825 casmi26-ef4-extlib825 EF5_massrank24 casmi26-ef5-massrank24)
DESC=(EF2_lotus "EF2: team 0.487 (v589) + zz3 LOTUS np_map augmentation (only change)"
      EF3_promos "EF3: team 0.487 (v589) + zz3 library-leader and NP rank-1 promotions (only change)"
      EF4_extlib825 "EF4: team 0.487 (v589) + ExtLib TAU 0.80->0.825, LIB_TAU 0.90->0.825 (only change)"
      EF5_massrank24 "EF5: team 0.487 (v589) + mass rank-1 rule searches ranks 2-4 instead of 2-3 (only change)")
$PY work/tools/run_validate_submit.py hosen42 casmi26-ef2-lotus 1 "${DESC[EF2_lotus]}" experiment/runs/ef2_lotus > experiment/runs/ef2_lotus.log 2>&1 &
for n in EF3_promos EF4_extlib825 EF5_massrank24; do
  $PY work/tools/push_when_free.py experiment/$n.ipynb hosen42/${SLUG[$n]} "${SLUG[$n]}" experiment/sources_$n.json > experiment/runs/push_$n.log 2>&1
  cat experiment/runs/push_$n.log
  $PY work/tools/run_validate_submit.py hosen42 ${SLUG[$n]} 1 "${DESC[$n]}" experiment/runs/${n:l} > experiment/runs/${n:l}.log 2>&1 &
  sleep 30
done
wait
for n in EF2_lotus EF3_promos EF4_extlib825 EF5_massrank24; do echo "== $n"; grep -E "SCORE|run |validate|submit" experiment/runs/${n:l}.log | tail -4; done
