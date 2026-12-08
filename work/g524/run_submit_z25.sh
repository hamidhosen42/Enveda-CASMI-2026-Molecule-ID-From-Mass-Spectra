#!/bin/bash
# User-approved 12-07 23:3x ("baki duita submit"): Z25 = 0.531 sanpier + 6P lams x2 (X531) + swap arm a cap 25 (Y25).
# run_validate_submit.py (waits for completion; gates: complete, 400 rows, log lines) as soon as its run is pushed.
cd "$(dirname "$0")/../.."
st() { python3 -c "
import sys,json,urllib.request; sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
print(json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug=$1',headers={'Authorization':AUTH_HEADER}),timeout=60))['status'])" 2>/dev/null; }
for T in ${TARGETS:-Z25}; do
  t=$(echo $T | tr A-Z a-z); SLUG=casmi26-z25-s531
  if [ $T = T85 ]; then m=$(python3 work/g524/miles_scored.py 2>/dev/null); [ -n "$m" ] && { echo "$(date +%H:%M) T85 skipped: public tau 0.85 kernel already scored $m"; continue; }; fi
  for attempt in 1 2 3 4 5 6 7 8 9 10; do
    echo "$(date +%H:%M) $T push attempt $attempt"
    out=$(python3 work/tools/push_when_free.py experiment/Z25_s531.ipynb hosen42/$SLUG $SLUG experiment/sources_S531.json | tail -1); echo "$out"
    V=$(echo "$out" | grep -oE 'version [0-9]+' | grep -oE '[0-9]+')
    sleep 90
    while true; do s=$(st $SLUG); case "$s" in queued|running) sleep 60;; *) break;; esac; done
    echo "$(date +%H:%M) $T status $s"
    [ "$s" = complete ] && break
    sleep 120
  done
  if [ "$s" = complete ]; then
    REQ='\[strat\] applied;;\[e160_0524_strat_k1_6p_h1n1\];;\[c2a\]'; [ $T = G3 ] && REQ="$REQ;;\[FCLC\]"
    case $T in G5) D="G5: public 0.524 STRAT + fusion lam 1.0/1.0 + KEEP1 (FP1 panel + ChatGPT variant B)";; G3) D="G3: public 0.524 STRAT + fusion lam 1.0/1.0 + KEEP1 + FCLC gated leader release (variant A)";; Z25) D="Z25: public 0.531 sanpier + 6P fusion lams x2 + neural swap arm a cap 25";; Y25) D="Y25: public 0.531 sanpier, neural rank-1 swap arm a cap 15 -> 25";; X531) D="X531: public 0.531 sanpier neural rank-1 swap with all 6P isomer-fusion lams x2 (as X2 0.527)";; X2) D="X2: public 0.526 jnliang e160 with all 6P isomer-fusion lams x2 (ICE/GL 0.5/0.5, sum 2.0)";; J1) D="J1: exact copy of public 0.526 jnliang e160 (0524 STRAT KEEP1 6P H1N1, ver 378627924)";; T80) D="T80: public 0.524, STRAT weak-group library gate 0.825 -> 0.80";; T85) D="T85: public 0.524, STRAT weak-group library gate 0.825 -> 0.85";; esac
    echo "$(date +%H:%M) submitting $T v$V"
    REQUIRE_LOG="$REQ" python3 work/tools/run_validate_submit.py hosen42 $SLUG $V "$D" experiment/runs/${T}_submit > experiment/runs/${T}_submit.log 2>&1 &
  fi
done
wait
echo "$(date +%H:%M) ALL DONE"
