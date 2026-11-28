#!/bin/bash
# K1V-AXV only (user 2026-11-28 08:5x UTC: skip the K1V submission, go straight to K1V-AXV; GPU run + 1 submission approved).
# Waits until the queued K1V commit leaves queued/running (one GPU session at a time), then GPU push -> log gates -> validate -> submit once -> score.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra" || exit 1
st() { python3 - "$1" <<'PY' 2>/dev/null || echo err
import sys,json,urllib.request
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
u=f'https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug={sys.argv[1]}'
print(json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'Authorization':AUTH_HEADER}),timeout=60)).get('status'))
PY
}
[ "$SKIP_WAIT" = 1 ] || while true; do s=$(st casmi26-k1v-u509); case "$s" in queued|running|err) sleep 120;; *) break;; esac; done
echo "$(date -u +%H:%M) K1V commit left the queue: $s (K1V is NOT submitted)"
ID=K1V_AXV_GPU; D=experiment/runs/$ID; mkdir -p $D
python3 work/tools/push_when_free.py experiment/K1V_AXV_u509_kmax1_v80_axv.ipynb hosen42/casmi26-k1v-axv-u509 casmi26-k1v-axv-u509 \
  experiment/sources_K1V_AXV_u509_kmax1_v80_axv.json > $D/push.log 2>&1
V=$(grep "PUSHED" $D/push.log | grep -o "version [0-9]*" | tail -1 | awk '{print $2}')
[ -z "$V" ] && { echo "$(date -u +%H:%M) K1V-AXV push failed"; cat $D/push.log; exit 1; }
echo "$(date -u +%H:%M) K1V-AXV pushed version $V"
REQUIRE_LOG="OURS BUNDLE READY;;neural rerank [0-9]+/[0-9]+ molecules.*3 scorers;;VT OVERLAY \{[^\n]*'kmax': 1,[^\n]*merge failures 0;;\[axv\] gate \{.*'errors': 0" \
  python3 work/tools/run_validate_submit.py hosen42 casmi26-k1v-axv-u509 "$V" "K1V-AXV: U509 + VT kmax 1 + v80 scorer 0.15 + v168 AXV adduct gate on VT rank-1 margin c1" $D > $D/submit.log 2>&1
echo "$(date -u +%H:%M) done"; cat $D/submit.log
