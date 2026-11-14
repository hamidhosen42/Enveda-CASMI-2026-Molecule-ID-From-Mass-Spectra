#!/bin/zsh
# EI1-EI3 (neural twin swaps on EH1 = v589 + N-1c): push now, submit the pushed version once the UTC day is 2026-11-14. User approved 2026-11-14 00:45.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python
typeset -A DESC
DESC=(EI1_pub16 "EI1: EH1 (v589 + N-1c) + public neural half sanpier v1 -> NN1 ep16 twin (only change)"
      EI2_ours48 "EI2: EH1 (v589 + N-1c) + ours neural half v80 -> NN1 ep48 twin (only change)"
      EI3_ours80 "EI3: EH1 (v589 + N-1c) + ours neural half v80 -> NN1 ep80 (only change)")
for n in EI1_pub16 EI2_ours48 EI3_ours80; do
  slug=casmi26-${${n:l}//_/-}
  if ! grep -q PUSHED experiment/runs/push_$n.log 2>/dev/null; then
    $PY work/tools/push_when_free.py experiment/$n.ipynb hosen42/$slug "$slug" experiment/sources_$n.json > experiment/runs/push_$n.log 2>&1
  fi
  cat experiment/runs/push_$n.log
  ver=$(grep PUSHED experiment/runs/push_$n.log | tail -1 | awk '{print $NF}')
  [ -z "$ver" ] && { echo "$n push failed"; continue; }
  ( while [ "$(date -u +%Y-%m-%d)" = "2026-11-13" ]; do sleep 120; done; sleep 60
    $PY work/tools/run_validate_submit.py hosen42 $slug $ver "${DESC[$n]}" experiment/runs/${n:l} > experiment/runs/${n:l}.log 2>&1 ) &
  sleep 30
done
wait
for n in EI1_pub16 EI2_ours48 EI3_ours80; do echo "== $n"; grep -E "SCORE|run |validate|submit" experiment/runs/${n:l}.log | tail -4; done
