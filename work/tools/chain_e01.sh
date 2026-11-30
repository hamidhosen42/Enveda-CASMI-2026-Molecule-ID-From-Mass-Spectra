#!/bin/bash
# User 2026-11-29 approved E01 (GPU commit + 1 submission).
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra" || exit 1
BASE="OURS BUNDLE READY;;neural rerank [0-9]+/[0-9]+ molecules.*3 scorers;;merge failures 0"
D=experiment/runs/E01_GPU; mkdir -p $D
python3 work/tools/push_when_free.py experiment/E01_u509_k1v_adductbal.ipynb hosen42/casmi26-e01-u509 casmi26-e01-u509 experiment/sources_E01_u509_k1v_adductbal.json > $D/push.log 2>&1
V=$(grep "PUSHED" $D/push.log | grep -o "version [0-9]*" | tail -1 | awk '{print $2}')
[ -z "$V" ] && { echo "$(date -u +%H:%M) E01 push failed"; cat $D/push.log; exit 1; }
echo "$(date -u +%H:%M) E01 pushed version $V"
REQUIRE_LOG="$BASE;;\[e01\] adduct-balanced[^\n]*\"fallback\": 0" python3 work/tools/run_validate_submit.py hosen42 casmi26-e01-u509 "$V" \
  "E01: K1V + VT neural adduct-balanced spectrum aggregation" $D > $D/submit.log 2>&1
echo "$(date -u +%H:%M) done"; tail -5 $D/submit.log
