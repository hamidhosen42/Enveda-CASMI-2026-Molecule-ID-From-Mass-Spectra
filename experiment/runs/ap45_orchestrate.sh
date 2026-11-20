#!/bin/zsh
# AP4 / AP5: push when a GPU slot is free, then wait, validate, submit (user approved 2026-11-20), wait for the score.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
for spec in "AP4_apex_off|casmi26-ap4-apex-off|AP4: 0.495 fork + APEX promotions off (TAU 1.01)" \
            "AP5_apex_tau085_lib085|casmi26-ap5-apex-tau085-lib085|AP5: 0.495 fork + APEX TAU 0.85 + LIB_TAU 0.85"; do
  name=${spec%%|*}; rest=${spec#*|}; slug=${rest%%|*}; desc=${rest#*|}
  d=experiment/runs/${name:l}; mkdir -p $d
  .venv/bin/python work/tools/push_when_free.py experiment/$name.ipynb hosen42/$slug "${slug//-/ }" experiment/sources_$name.json > $d/push.log 2>&1
  ver=$(grep -o 'PUSHED .* version [0-9]*' $d/push.log | tail -1 | awk '{print $NF}')
  [ -z "$ver" ] && { echo "$name push failed"; continue; }
  echo "$(date +%H:%M) $name pushed v$ver"
  (.venv/bin/python work/tools/run_validate_submit.py hosen42 $slug $ver "$desc" $d > experiment/runs/${name:l}.log 2>&1; echo "$(date +%H:%M) $name: $(tail -1 experiment/runs/${name:l}.log)") &
  sleep 120
done
wait
