#!/bin/zsh
# EH1-EH5 (N-1c molecular-network rerank on v589): push, then submit the version just pushed.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python
typeset -A DESC
DESC=(EH1_n1c "EH1: team 0.487 (v589) + N-1c test-set network rerank LAM 0.25 TAU 0.6 (= public 0.488, verbatim)"
      EH2_lam40 "EH2: v589 + N-1c LAM 0.25 -> 0.40 (TAU 0.6)"
      EH3_lam15 "EH3: v589 + N-1c LAM 0.25 -> 0.15 (TAU 0.6)"
      EH4_tau50 "EH4: v589 + N-1c TAU 0.6 -> 0.5 (LAM 0.25)"
      EH5_tau70 "EH5: v589 + N-1c TAU 0.6 -> 0.7 (LAM 0.25)")
for n in EH1_n1c EH2_lam40 EH3_lam15 EH4_tau50 EH5_tau70; do
  slug=casmi26-${${n:l}//_/-}
  if ! grep -q PUSHED experiment/runs/push_$n.log 2>/dev/null; then
    $PY work/tools/push_when_free.py experiment/$n.ipynb hosen42/$slug "$slug" experiment/sources_$n.json > experiment/runs/push_$n.log 2>&1
  fi
  cat experiment/runs/push_$n.log
  ver=$(grep PUSHED experiment/runs/push_$n.log | tail -1 | awk '{print $NF}')
  [ -z "$ver" ] && { echo "$n push failed"; continue; }
  $PY work/tools/run_validate_submit.py hosen42 $slug $ver "${DESC[$n]}" experiment/runs/${n:l} > experiment/runs/${n:l}.log 2>&1 &
  sleep 30
done
wait
for n in EH1_n1c EH2_lam40 EH3_lam15 EH4_tau50 EH5_tau70; do echo "== $n"; grep -E "SCORE|run |validate|submit" experiment/runs/${n:l}.log | tail -4; done
