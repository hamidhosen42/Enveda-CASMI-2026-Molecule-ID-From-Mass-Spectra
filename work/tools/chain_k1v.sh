#!/bin/bash
# K1V then K1V-AXV (user approved both GPU runs + both submissions, 2026-11-28).
# Each: GPU push -> wait for the commit -> log gates -> validate -> submit once -> wait for score.
# K1V-AXV is pushed only after K1V was submitted (one GPU session at a time on hosen42).
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra" || exit 1
one() {  # ID NB SRC SLUG DESC REQ
  ID=$1; D=experiment/runs/$ID; mkdir -p $D
  python3 work/tools/push_when_free.py "$2" "hosen42/$4" "$4" "$3" > $D/push.log 2>&1
  V=$(grep "PUSHED" $D/push.log | grep -o "version [0-9]*" | tail -1 | awk '{print $2}')
  [ -z "$V" ] && { echo "$(date -u +%H:%M) $ID push failed"; cat $D/push.log; return 1; }
  echo "$(date -u +%H:%M) $ID pushed version $V"
  REQUIRE_LOG="$6" python3 work/tools/run_validate_submit.py hosen42 "$4" "$V" "$5" $D > $D/submit.log 2>&1 &
  echo $! > $D/submit.pid
}
REQ="OURS BUNDLE READY;;neural rerank [0-9]+/[0-9]+ molecules.*3 scorers;;VT OVERLAY \{[^\n]*'kmax': 1,[^\n]*merge failures 0"
one K1V_GPU experiment/K1V_u509_kmax1_v80.ipynb experiment/sources_K1V_u509_kmax1_v80.json casmi26-k1v-u509 \
  "K1V: U509 + VT kmax 10->1 + v80 scorer 0.15 in VT NEURAL (public v80 repro)" "$REQ" || exit 1
# wait until K1V is submitted (or refused)
until grep -qE "submit response|NOT SUBMITTED" experiment/runs/K1V_GPU/submit.log 2>/dev/null; do sleep 120; done
grep -q '"ref"' experiment/runs/K1V_GPU/submit.log || { echo "$(date -u +%H:%M) K1V not submitted -> K1V-AXV NOT started"; tail -3 experiment/runs/K1V_GPU/submit.log; exit 1; }
echo "$(date -u +%H:%M) K1V submitted"; sleep 120
one K1V_AXV_GPU experiment/K1V_AXV_u509_kmax1_v80_axv.ipynb experiment/sources_K1V_AXV_u509_kmax1_v80_axv.json casmi26-k1v-axv-u509 \
  "K1V-AXV: K1V + v168 AXV adduct-evidence gate on VT rank-1 margin c1" "$REQ;;\[axv\] gate \{.*'errors': 0" || exit 1
until grep -qE "submit response|NOT SUBMITTED" experiment/runs/K1V_AXV_GPU/submit.log 2>/dev/null; do sleep 120; done
echo "$(date -u +%H:%M) K1V-AXV: $(grep -E 'submit response|NOT SUBMITTED' experiment/runs/K1V_AXV_GPU/submit.log | tail -1)"
wait
echo "$(date -u +%H:%M) scores:"; grep SCORE experiment/runs/K1V_GPU/submit.log experiment/runs/K1V_AXV_GPU/submit.log
