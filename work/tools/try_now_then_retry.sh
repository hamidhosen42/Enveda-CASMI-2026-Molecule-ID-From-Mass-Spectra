#!/bin/bash
# User 2026-11-30 "abr submission daw": K1V-P2 v5 pushed by hand; if it really starts -> validate/submit once + E01; else fall back to the 3-hour retry loop.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra" || exit 1
BASE="OURS BUNDLE READY;;neural rerank [0-9]+/[0-9]+ molecules.*3 scorers;;merge failures 0"
st() { python3 - "$1" <<'PY'
import json,urllib.request,sys
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
try: print(json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug={sys.argv[1]}",headers={'Authorization':AUTH_HEADER}),timeout=60)).get('status'))
except Exception: print('err')
PY
}
s=queued
while true; do sleep 120; s=$(st casmi26-k1vp2-u509); [ "$s" = running ] || [ "$s" = complete ] || [ "$s" = cancelAcknowledged ] || [ "$s" = error ] && break; done
echo "$(date -u '+%m-%d %H:%M') K1V-P2 v5: $s"
if [ "$s" = running ] || [ "$s" = complete ]; then
  (REQUIRE_LOG="$BASE;;VT OVERLAY \{[^\n]*'pmin': 2, 'kmax': 1," python3 work/tools/run_validate_submit.py hosen42 casmi26-k1vp2-u509 5 \
    "K1V-P2: K1V with VT pmin 2 (VT never takes rank 1)" experiment/runs/K1VP2_GPU > experiment/runs/K1VP2_GPU/submit.log 2>&1) &
  sleep 60
  python3 work/tools/push_when_free.py experiment/E01_u509_k1v_adductbal.ipynb hosen42/casmi26-e01-u509 casmi26-e01-u509 experiment/sources_E01_u509_k1v_adductbal.json > experiment/runs/E01_GPU/push.log 2>&1
  V=$(grep PUSHED experiment/runs/E01_GPU/push.log | grep -o "version [0-9]*" | tail -1 | awk '{print $2}')
  echo "$(date -u '+%m-%d %H:%M') E01 pushed v$V"
  [ -n "$V" ] && (REQUIRE_LOG="$BASE;;\[e01\] adduct-balanced[^\n]*\"fallback\": 0" python3 work/tools/run_validate_submit.py hosen42 casmi26-e01-u509 "$V" \
    "E01: K1V + VT neural adduct-balanced spectrum aggregation" experiment/runs/E01_GPU > experiment/runs/E01_GPU/submit.log 2>&1) &
  wait
  echo "$(date -u '+%m-%d %H:%M') done"; tail -3 experiment/runs/K1VP2_GPU/submit.log experiment/runs/E01_GPU/submit.log
else
  sleep 10800; exec bash work/tools/retry_after_quota.sh
fi
