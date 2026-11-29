#!/bin/bash
# User 2026-11-28 ~18:05 UTC: use the 2 remaining submissions -> E01 then K1V-P2 (GPU fast commit -> gates -> submit once each).
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra" || exit 1
BASE="OURS BUNDLE READY;;neural rerank [0-9]+/[0-9]+ molecules.*3 scorers;;merge failures 0"
one() {  # ID NB SRC SLUG DESC REQ
  D=experiment/runs/$1; mkdir -p $D
  python3 work/tools/push_when_free.py "$2" "hosen42/$4" "$4" "$3" > $D/push.log 2>&1
  V=$(grep "PUSHED" $D/push.log | grep -o "version [0-9]*" | tail -1 | awk '{print $2}')
  [ -z "$V" ] && { echo "$(date -u +%H:%M) $1 push failed"; cat $D/push.log; return 1; }
  echo "$(date -u +%H:%M) $1 pushed version $V"
  REQUIRE_LOG="$6" python3 work/tools/run_validate_submit.py hosen42 "$4" "$V" "$5" $D > $D/submit.log 2>&1 &
  until grep -qE "submit response|NOT SUBMITTED" $D/submit.log 2>/dev/null; do sleep 60; done
  echo "$(date -u +%H:%M) $1: $(grep -E 'submit response|NOT SUBMITTED' $D/submit.log | tail -1)"
}
one E01_GPU experiment/E01_u509_k1v_adductbal.ipynb experiment/sources_E01_u509_k1v_adductbal.json casmi26-e01-u509 \
  "E01: K1V + VT neural adduct-balanced spectrum aggregation" "$BASE;;\[e01\] adduct-balanced[^\n]*\"fallback\": 0"
sleep 60
one K1VP2_GPU experiment/K1VP2_u509_kmax1_pmin2.ipynb experiment/sources_K1VP2_u509_kmax1_pmin2.json casmi26-k1vp2-u509 \
  "K1V-P2: K1V with VT pmin 2 (VT never takes rank 1)" "$BASE;;VT OVERLAY \{[^\n]*'pmin': 2, 'kmax': 1,"
wait; echo "$(date -u +%H:%M) scores:"; grep -h SCORE experiment/runs/E01_GPU/submit.log experiment/runs/K1VP2_GPU/submit.log
