#!/bin/bash
# Generic: push GPU (retry on cancel) -> gates -> submit once. User 2026-11-30: 4 submissions approved (K1V-PS, P512, K1VPS-W2, K1VPS-G).
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra" || exit 1
BASE="OURS BUNDLE READY;;neural rerank [0-9]+/[0-9]+ molecules.*3 scorers;;merge failures 0"
ID=$1; NB=$2; SRC=$3; SLUG=$4; DESC=$5; GATES=$6
D=experiment/runs/$ID; mkdir -p $D
st() { python3 - "$1" <<'PY'
import json,urllib.request,sys
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
try: print(json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug={sys.argv[1]}",headers={'Authorization':AUTH_HEADER}),timeout=60)).get('status'))
except Exception: print('err')
PY
}
for attempt in $(seq 1 30); do
  python3 work/tools/push_when_free.py "$NB" "hosen42/$SLUG" "$SLUG" "$SRC" > $D/push.log 2>&1
  V=$(grep "PUSHED" $D/push.log | grep -o "version [0-9]*" | tail -1 | awk '{print $2}')
  [ -z "$V" ] && { echo "$(date -u '+%m-%d %H:%M') push failed"; cat $D/push.log; exit 1; }
  echo "$(date -u '+%m-%d %H:%M') $ID pushed v$V (attempt $attempt)"
  while true; do sleep 120; s=$(st $SLUG); [ "$s" = running ] || [ "$s" = complete ] || [ "$s" = cancelAcknowledged ] || [ "$s" = error ] && break; done
  echo "$(date -u '+%m-%d %H:%M') status $s"
  [ "$s" = running ] || [ "$s" = complete ] && break
  [ "$s" = error ] && { echo "run error, not retrying"; exit 1; }
  sleep 10800
done
REQUIRE_LOG="$GATES" python3 work/tools/run_validate_submit.py hosen42 "$SLUG" "$V" "$DESC" $D > $D/submit.log 2>&1
echo "$(date -u '+%m-%d %H:%M') done"; tail -4 $D/submit.log
