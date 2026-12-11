#!/bin/bash
# User-approved 12-10 ~23:00 local ("XR5N-J বানাও, smoke করে আজই submit করো"): push XR5NJ once on Kaggle GPU (fast commit), wait, validate, submit once.
cd "$(dirname "$0")/../.."; SLUG=casmi26-xr5nj; D="XR5N-J: XR5 (0.532) + neon17 ranks 2-25 KEEP1 fusion using only jnliang V10/V9/CP/V11 (no cosmorin checkpoints)"
st() { python3 -c "
import sys,json,urllib.request; sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
print(json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug=$SLUG',headers={'Authorization':AUTH_HEADER}),timeout=60)).get('status',''))" 2>/dev/null; }
out=$(python3 work/tools/push_when_free.py experiment/XR5NJ.ipynb hosen42/$SLUG $SLUG experiment/sources_XR5NJ.json | tail -1); echo "$out"
V=$(echo "$out" | grep -oE 'version [0-9]+' | grep -oE '[0-9]+'); [ -n "$V" ] || { echo "NOT PUSHED"; exit 1; }
# the status endpoint can still show the previous version's cancel for a while: wait until it shows the new run
for i in $(seq 1 40); do s=$(st); case "$s" in queued|running|complete) break;; esac; sleep 15; done
echo "$(date +%H:%M) v$V status $s"
REQUIRE_LOG='\[fastcommit\] sample submission written' python3 work/tools/run_validate_submit.py hosen42 $SLUG $V "$D" experiment/runs/XR5NJ_submit
