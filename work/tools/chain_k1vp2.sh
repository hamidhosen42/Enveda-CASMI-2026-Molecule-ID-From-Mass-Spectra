#!/bin/bash
# User 2026-11-29 approved K1V-P2 only (GPU commit + 1 submission). E01 NOT approved.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra" || exit 1
BASE="OURS BUNDLE READY;;neural rerank [0-9]+/[0-9]+ molecules.*3 scorers;;merge failures 0"
D=experiment/runs/K1VP2_GPU; mkdir -p $D
python3 work/tools/push_when_free.py experiment/K1VP2_u509_kmax1_pmin2.ipynb hosen42/casmi26-k1vp2-u509 casmi26-k1vp2-u509 experiment/sources_K1VP2_u509_kmax1_pmin2.json > $D/push.log 2>&1
V=$(grep "PUSHED" $D/push.log | grep -o "version [0-9]*" | tail -1 | awk '{print $2}')
[ -z "$V" ] && { echo "$(date -u +%H:%M) K1VP2 push failed"; cat $D/push.log; exit 1; }
echo "$(date -u +%H:%M) K1VP2 pushed version $V"
REQUIRE_LOG="$BASE;;VT OVERLAY \{[^\n]*'pmin': 2, 'kmax': 1," python3 work/tools/run_validate_submit.py hosen42 casmi26-k1vp2-u509 "$V" \
  "K1V-P2: K1V with VT pmin 2 (VT never takes rank 1)" $D > $D/submit.log 2>&1
echo "$(date -u +%H:%M) done"; tail -5 $D/submit.log
