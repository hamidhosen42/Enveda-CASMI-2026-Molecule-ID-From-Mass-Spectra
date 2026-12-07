#!/bin/bash
# Wait for siclink's GPU kernel to leave the slot, then run FV1 and FV2 on Kaggle GPU one at a time. Download only, never submits.
cd "$(dirname "$0")/../.."
st() { python3 -c "
import sys,json,urllib.request; sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
print(json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug=$1',headers={'Authorization':AUTH_HEADER})))['status'])" 2>/dev/null; }
echo "$(date +%H:%M) waiting for siclink-real-t12bigreg"
while true; do s=$(st siclink-real-t12bigreg); case "$s" in queued|running|"") sleep 300;; *) break;; esac; done
echo "$(date +%H:%M) siclink status $s"
for T in FV1 FV2; do
  t=$(echo $T | tr A-Z a-z); SLUG=casmi26-$t-v214-fuse
  for attempt in 1 2 3 4 5 6 7 8 9 10; do
    echo "$(date +%H:%M) $T push attempt $attempt"
    python3 work/tools/push_when_free.py experiment/${T}_v214_fuse.ipynb hosen42/$SLUG $SLUG experiment/sources_C1.json | tail -1
    sleep 90
    while true; do s=$(st $SLUG); case "$s" in queued|running) sleep 60;; *) break;; esac; done
    echo "$(date +%H:%M) $T status $s"
    [ "$s" = complete ] && break
    sleep 120
  done
  python3 work/tools/wait_kernel.py hosen42 $SLUG experiment/runs/${T}_GPU > experiment/runs/${T}_GPU.wait.log 2>&1
  echo "$(date +%H:%M) $T DONE $s"
done
