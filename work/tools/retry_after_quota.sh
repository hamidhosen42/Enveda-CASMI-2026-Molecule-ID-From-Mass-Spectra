#!/bin/bash
# User 2026-11-29: "quota reset hole abar submit dio" -> retry K1V-P2 then E01 until a GPU run actually starts; 1 submission each.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra" || exit 1
BASE="OURS BUNDLE READY;;neural rerank [0-9]+/[0-9]+ molecules.*3 scorers;;merge failures 0"
status() { python3 - "$1" <<'PY'
import json,urllib.request,sys
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
try: print(json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug={sys.argv[1]}",headers={'Authorization':AUTH_HEADER}),timeout=60)).get('status'))
except Exception: print('err')
PY
}
start_when_quota() {  # ID NB SRC SLUG -> echoes version once the run is really running
  D=experiment/runs/$1
  for attempt in $(seq 1 40); do
    python3 work/tools/push_when_free.py "$2" "hosen42/$4" "$4" "$3" > $D/push.log 2>&1
    V=$(grep "PUSHED" $D/push.log | grep -o "version [0-9]*" | tail -1 | awk '{print $2}')
    if [ -n "$V" ]; then
      while true; do sleep 120; s=$(status $4)
        [ "$s" = "running" ] || [ "$s" = "complete" ] && { echo "$(date -u '+%m-%d %H:%M') $1 version $V $s (attempt $attempt)" >&2; echo $V; return 0; }
        [ "$s" = "cancelAcknowledged" ] || [ "$s" = "error" ] && break
      done
      echo "$(date -u '+%m-%d %H:%M') $1 v$V not started ($s), retry in 3h" >&2
    else echo "$(date -u '+%m-%d %H:%M') $1 push failed" >&2; fi
    sleep 10800
  done
  return 1
}
mkdir -p experiment/runs/K1VP2_GPU experiment/runs/E01_GPU
V=$(start_when_quota K1VP2_GPU experiment/K1VP2_u509_kmax1_pmin2.ipynb experiment/sources_K1VP2_u509_kmax1_pmin2.json casmi26-k1vp2-u509) || exit 1
(REQUIRE_LOG="$BASE;;VT OVERLAY \{[^\n]*'pmin': 2, 'kmax': 1," python3 work/tools/run_validate_submit.py hosen42 casmi26-k1vp2-u509 "$V" \
  "K1V-P2: K1V with VT pmin 2 (VT never takes rank 1)" experiment/runs/K1VP2_GPU > experiment/runs/K1VP2_GPU/submit.log 2>&1) &
sleep 120
V2=$(start_when_quota E01_GPU experiment/E01_u509_k1v_adductbal.ipynb experiment/sources_E01_u509_k1v_adductbal.json casmi26-e01-u509) && \
(REQUIRE_LOG="$BASE;;\[e01\] adduct-balanced[^\n]*\"fallback\": 0" python3 work/tools/run_validate_submit.py hosen42 casmi26-e01-u509 "$V2" \
  "E01: K1V + VT neural adduct-balanced spectrum aggregation" experiment/runs/E01_GPU > experiment/runs/E01_GPU/submit.log 2>&1) &
wait
echo "$(date -u '+%m-%d %H:%M') all done"; tail -3 experiment/runs/K1VP2_GPU/submit.log experiment/runs/E01_GPU/submit.log
