#!/bin/bash
# Submit G5 then G3 once each finished cleanly in G_seq.log (user-approved 12-05). Gates in run_validate_submit (complete, 400 rows, log lines).
cd "$(dirname "$0")/../.."
for T in G5 G3; do
  t=$(echo $T | tr A-Z a-z); SLUG=casmi26-$t-g524
  until grep -q "^.* $T DONE" experiment/runs/G_seq.log; do sleep 60; done
  if ! grep -q "$T DONE complete" experiment/runs/G_seq.log; then echo "$(date +%H:%M) $T not complete, skip"; continue; fi
  V=$(grep "PUSHED .*$SLUG version" experiment/runs/G_seq.log | tail -1 | grep -oE 'version [0-9]+' | grep -oE '[0-9]+')
  REQ='\[strat\] applied;;\[icegl2\] commit dry run ok'
  [ $T = G3 ] && REQ="$REQ;;\[FCLC\]"
  case $T in G5) D="G5: public 0.524 STRAT + fusion lam 1.0/1.0 + KEEP1 (FP1 panel + ChatGPT variant B)";; G3) D="G3: public 0.524 STRAT + fusion lam 1.0/1.0 + KEEP1 + FCLC gated leader release (variant A)";; esac
  echo "$(date +%H:%M) submitting $T v$V"
  REQUIRE_LOG="$REQ" python3 work/tools/run_validate_submit.py hosen42 $SLUG $V "$D" experiment/runs/${T}_submit > experiment/runs/${T}_submit.log 2>&1 &
  sleep 120
done
wait
