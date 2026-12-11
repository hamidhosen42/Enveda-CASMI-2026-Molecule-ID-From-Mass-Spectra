#!/bin/bash
# User-approved 12-11 ("আজকে ৪ টা সাবমি বাকি তুমি gpu use করে ভালো করে এক্সপেরিমেন্ট করো। দেন সাবমি দিবা ৪ টা।"; GPU commit < 1 h).
# usage: run_xb.sh XB1 "DESCRIPTION"  -> push once on Kaggle GPU (fast commit), wait, validate, submit once.
cd "$(dirname "$0")/../.."; N=$1; D=$2; SLUG=casmi26-$(echo $N | tr A-Z a-z)
mkdir "experiment/runs/.lock_$N" 2>/dev/null || { echo "$N already started, skipped"; exit 0; }
st() { python3 -c "
import sys,json,urllib.request; sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
print(json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug=$SLUG',headers={'Authorization':AUTH_HEADER}),timeout=60)).get('status',''))" 2>/dev/null; }
out=$(python3 work/tools/push_when_free.py experiment/$N.ipynb hosen42/$SLUG $SLUG experiment/sources_XB.json | tail -1); echo "$(date +%H:%M) $out"
V=$(echo "$out" | grep -oE 'version [0-9]+' | grep -oE '[0-9]+'); [ -n "$V" ] || { echo "NOT PUSHED $N"; exit 1; }
for i in $(seq 1 40); do s=$(st); case "$s" in queued|running|complete) break;; esac; sleep 15; done
echo "$(date +%H:%M) $N v$V status $s"
REQUIRE_LOG='\[fastcommit\] sample submission written' python3 work/tools/run_validate_submit.py hosen42 $SLUG $V "$D" experiment/runs/${N}_submit
