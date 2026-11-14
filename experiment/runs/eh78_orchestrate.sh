#!/bin/zsh
# EH7 (LAM 0.80) + EH8 (LAM 1.00) on v589 + N-1c. User rule 11-14: submit only what is likely to beat 0.490.
# Offline C2 N-1c sweep (pipeline-like lists, Class-2-like truths): LAM 0.8 +0.013 [+0.002,+0.025], 1.0 +0.018 [+0.003,+0.033]
# vs LAM 0.40 (EH2 0.490), flat for popular truths; the same sweep reproduces the LB trend 0.15/0.25/0.40.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python
typeset -A DESC
DESC=(EH7_lam80 "EH7: v589 + N-1c LAM 0.80 (TAU 0.6); EH2 LAM 0.40 = 0.490"
      EH8_lam100 "EH8: v589 + N-1c LAM 1.00 (TAU 0.6); EH2 LAM 0.40 = 0.490")
for n in EH7_lam80 EH8_lam100; do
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
for n in EH7_lam80 EH8_lam100; do echo "== $n"; grep -E "SCORE|run |validate|submit" experiment/runs/${n:l}.log | tail -4; done
