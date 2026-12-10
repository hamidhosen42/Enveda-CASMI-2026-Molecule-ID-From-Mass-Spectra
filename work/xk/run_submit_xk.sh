#!/bin/bash
# User-approved 12-09 22:50 ("baki 3 ta ... jma dia daw, GPU kom use kore"): XK variants, fast commit (~2 min GPU each), run + submit.
# usage: run_submit_xk.sh N "DESCRIPTION"
cd "$(dirname "$0")/../.."; N=$1; D=$2; SLUG=casmi26-xk$N
st() { python3 -c "
import sys,json,urllib.request; sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
print(json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug=$SLUG',headers={'Authorization':AUTH_HEADER}),timeout=60)).get('status',''))" 2>/dev/null; }
for attempt in 1 2 3 4 5 6; do
  out=$(python3 work/tools/push_when_free.py experiment/XK$N.ipynb hosen42/$SLUG $SLUG experiment/sources_S531.json | tail -1); echo "$out"
  V=$(echo "$out" | grep -oE 'version [0-9]+' | grep -oE '[0-9]+'); sleep 45
  while true; do s=$(st); case "$s" in queued|running|"") sleep 20;; *) break;; esac; done
  echo "$(date +%H:%M) status $s"; [ "$s" = complete ] && break; sleep 60
done
[ "$s" = complete ] || { echo "NOT SUBMITTED: $s"; exit 1; }
REQUIRE_LOG='\[fastcommit\] sample submission written' python3 work/tools/run_validate_submit.py hosen42 $SLUG $V "$D" experiment/runs/XK${N}_submit
