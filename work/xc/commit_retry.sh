#!/bin/bash
# Kaggle's GPU queue sometimes cancels a queued run ("cancelAcknowledged"): push again, up to 8 tries. Same approval as run_xc.sh (XC1, XC2 only).
cd "$(dirname "$0")/../.."; N=$1
for t in 1 2 3 4 5 6 7 8; do
  rmdir "experiment/runs/.lock_${N}_commit" 2>/dev/null; rm -f experiment/runs/${N}_commit/submission.csv
  bash work/xc/run_xc.sh commit $N > experiment/runs/${N}_commit.log 2>&1
  if grep -q "COMMIT OK" experiment/runs/${N}_commit.log; then echo "$(date +%H:%M) $N try $t: $(tail -1 experiment/runs/${N}_commit.log)"; exit 0; fi
  echo "$(date +%H:%M) $N try $t failed: $(grep -v queued experiment/runs/${N}_commit.wait.log | head -1 | cut -c1-80)"; sleep 60
done; echo "$N COMMIT NOT DONE after 8 tries"; exit 1
