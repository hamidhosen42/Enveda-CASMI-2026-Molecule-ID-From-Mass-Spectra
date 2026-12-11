#!/bin/bash
# User-approved 12-11 ("S3C বানাও, smoke করে submit করো"; GPT AGREE 12-11): push S3C once on Kaggle GPU (fast commit), wait, validate, submit once.
cd "$(dirname "$0")/../.."; SLUG=casmi26-s3c; D="S3C: S3 (C1+own R4, 0.520) minus bgunshui scorer-v2; jnliang-free eligibility hedge"
st() { python3 -c "
import sys,json,urllib.request; sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
print(json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug=$SLUG',headers={'Authorization':AUTH_HEADER}),timeout=60)).get('status',''))" 2>/dev/null; }
out=$(python3 work/tools/push_when_free.py experiment/S3C.ipynb hosen42/$SLUG $SLUG experiment/sources_S3C.json | tail -1); echo "$out"
V=$(echo "$out" | grep -oE 'version [0-9]+' | grep -oE '[0-9]+'); [ -n "$V" ] || { echo "NOT PUSHED"; exit 1; }
# the status endpoint can still show the previous version's cancel for a while: wait until it shows the new run
for i in $(seq 1 40); do s=$(st); case "$s" in queued|running|complete) break;; esac; sleep 15; done
echo "$(date +%H:%M) v$V status $s"
REQUIRE_LOG='\[fastcommit\] sample submission written' python3 work/tools/run_validate_submit.py hosen42 $SLUG $V "$D" experiment/runs/S3C_submit
