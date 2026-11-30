#!/bin/bash
# User 2026-11-29: option 1 -> wait until the account's pod-* kernels finish, then re-run K1V-P2 and E01 (1 submission each).
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra" || exit 1
mkdir -p experiment/runs/K1VP2_GPU/try1 experiment/runs/E01_GPU/try1
mv experiment/runs/K1VP2_GPU/*.log experiment/runs/K1VP2_GPU/try1/ 2>/dev/null; mv experiment/runs/E01_GPU/*.log experiment/runs/E01_GPU/try1/ 2>/dev/null
while true; do
  busy=$(python3 - <<'PY'
import json,urllib.request,sys
sys.path.insert(0,'work/tools'); from kaggle_auth import AUTH_HEADER
n=0
for s in ('pod-league-v2-private','pod-exp11-w20-confirm-private'):
    try:
        st=json.load(urllib.request.urlopen(urllib.request.Request(f"https://www.kaggle.com/api/v1/kernels/status?userName=hosen42&kernelSlug={s}",headers={'Authorization':AUTH_HEADER}),timeout=60)).get('status')
    except Exception: st='running'
    n+= st in ('running','queued')
print(n)
PY
)
  [ "$busy" = "0" ] && break
  sleep 300
done
echo "$(date -u +%H:%M) pod kernels done; starting K1V-P2"
bash work/tools/chain_k1vp2.sh &
sleep 120
echo "$(date -u +%H:%M) starting E01"
bash work/tools/chain_e01.sh &
wait
echo "$(date -u +%H:%M) all done"
grep -h -E "SCORE|submit response|NOT SUBMITTED|score" experiment/runs/K1VP2_GPU/submit.log experiment/runs/E01_GPU/submit.log
