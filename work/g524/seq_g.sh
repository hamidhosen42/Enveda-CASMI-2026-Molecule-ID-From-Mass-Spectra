#!/bin/bash
# usage: seq_g.sh G2 G4 ...  Wait for FV1 to leave the GPU slot (download it), then run the given G variants one at a time.
cd "$(dirname "$0")/../.."
st() { python3 -c "
import sys,json,urllib.request; sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
print(json.load(urllib.request.urlopen(urllib.request.Request('https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug=$1',headers={'Authorization':AUTH_HEADER})))['status'])" 2>/dev/null; }
while true; do s=$(st casmi26-fv1-v214-fuse); case "$s" in queued|running|"") sleep 120;; *) break;; esac; done
echo "$(date +%H:%M) FV1 $s"
python3 work/tools/wait_kernel.py hosen42 casmi26-fv1-v214-fuse experiment/runs/FV1_GPU > experiment/runs/FV1_GPU.wait.log 2>&1
for T in "$@"; do
  t=$(echo $T | tr A-Z a-z); SLUG=casmi26-$t-g524
  for attempt in 1 2 3 4 5 6 7 8 9 10; do
    echo "$(date +%H:%M) $T push attempt $attempt"
    python3 work/tools/push_when_free.py experiment/${T}_g524.ipynb hosen42/$SLUG $SLUG experiment/sources_G524.json | tail -1
    sleep 90
    while true; do s=$(st $SLUG); case "$s" in queued|running) sleep 60;; *) break;; esac; done
    echo "$(date +%H:%M) $T status $s"
    [ "$s" = complete ] && break
    sleep 120
  done
  python3 work/tools/wait_kernel.py hosen42 $SLUG experiment/runs/${T}_GPU > experiment/runs/${T}_GPU.wait.log 2>&1
  echo "$(date +%H:%M) $T DONE $s"
done
