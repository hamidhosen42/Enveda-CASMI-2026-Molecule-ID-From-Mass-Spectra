#!/bin/bash
# User-approved 12-10 21:1x local ("হ্যাঁ, চালাও ও submit করো"): run XR5N once on Kaggle GPU with fast commit and submit once. usage: run_submit.sh XR5N "DESCRIPTION"
cd "$(dirname "$0")/../.."; N=$1; D=$2; SLUG=casmi26-$(echo $N | tr A-Z a-z)
mkdir "experiment/runs/.lock_$N" 2>/dev/null || { echo "$N already started, skipped"; exit 0; }
st() { python3 -c "
import sys,json,urllib.request; sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
print(json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug=$SLUG',headers={'Authorization':AUTH_HEADER}),timeout=60)).get('status',''))" 2>/dev/null; }
for attempt in 1 2 3 4; do
  out=$(python3 work/tools/push_when_free.py experiment/$N.ipynb hosen42/$SLUG $SLUG experiment/sources_$N.json | tail -1); echo "$out"
  V=$(echo "$out" | grep -oE 'version [0-9]+' | grep -oE '[0-9]+'); sleep 45
  while true; do s=$(st); case "$s" in queued|running|"") sleep 20;; *) break;; esac; done
  echo "$(date +%H:%M) $N status $s"; [ "$s" = complete ] && break; sleep 60
done
[ "$s" = complete ] && [ -n "$V" ] || { echo "NOT SUBMITTED $N: status=$s version=$V"; exit 1; }
REQUIRE_LOG='\[fastcommit\] sample submission written' python3 work/tools/run_validate_submit.py hosen42 $SLUG $V "$D" experiment/runs/${N}_submit
