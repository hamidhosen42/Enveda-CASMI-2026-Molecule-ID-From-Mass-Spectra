#!/bin/bash
# User 2026-11-30 approved K1V-PS (GPU commit + 1 submission): K1V + public 0.512 parent-spectrum evidence in VT.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra" || exit 1
BASE="OURS BUNDLE READY;;neural rerank [0-9]+/[0-9]+ molecules.*3 scorers;;merge failures 0"
D=experiment/runs/K1VPS_GPU; mkdir -p $D
st() { python3 - "$1" <<'PY'
import json,urllib.request,sys
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
try: print(json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug={sys.argv[1]}",headers={'Authorization':AUTH_HEADER}),timeout=60)).get('status'))
except Exception: print('err')
PY
}
for attempt in $(seq 1 30); do
  python3 work/tools/push_when_free.py experiment/K1VPS_u509_kmax1_v80_ps.ipynb hosen42/casmi26-k1vps-u509 casmi26-k1vps-u509 experiment/sources_K1VPS_u509_kmax1_v80_ps.json > $D/push.log 2>&1
  V=$(grep "PUSHED" $D/push.log | grep -o "version [0-9]*" | tail -1 | awk '{print $2}')
  [ -z "$V" ] && { echo "$(date -u '+%m-%d %H:%M') push failed"; cat $D/push.log; exit 1; }
  echo "$(date -u '+%m-%d %H:%M') K1VPS pushed v$V (attempt $attempt)"
  while true; do sleep 120; s=$(st casmi26-k1vps-u509); [ "$s" = running ] || [ "$s" = complete ] || [ "$s" = cancelAcknowledged ] || [ "$s" = error ] && break; done
  echo "$(date -u '+%m-%d %H:%M') status $s"
  [ "$s" = running ] || [ "$s" = complete ] && break
  [ "$s" = error ] && { echo "run error, not retrying"; exit 1; }
  sleep 10800
done
REQUIRE_LOG="$BASE;;VT OVERLAY \{[^\n]*'kmax': 1,;;parent-spectrum evidence non-zero for [1-9]" python3 work/tools/run_validate_submit.py hosen42 casmi26-k1vps-u509 "$V" \
  "K1V-PS: K1V + VT parent-spectrum evidence (public 0.512 PS, w 1.0 minm 4)" $D > $D/submit.log 2>&1
echo "$(date -u '+%m-%d %H:%M') done"; tail -4 $D/submit.log
