#!/bin/bash
# NE4 (user approved GPU smoke commit + 1 submission, 2026-11-28 ~16:40 UTC). GPU push -> log gates -> validate -> submit once -> score.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra" || exit 1
ID=NE4_GPU; D=experiment/runs/$ID; mkdir -p $D
python3 work/tools/push_when_free.py experiment/NE4_u509_k1v_neural4.ipynb hosen42/casmi26-ne4-u509 casmi26-ne4-u509 \
  experiment/sources_NE4_u509_k1v_neural4.json > $D/push.log 2>&1
V=$(grep "PUSHED" $D/push.log | grep -o "version [0-9]*" | tail -1 | awk '{print $2}')
[ -z "$V" ] && { echo "$(date -u +%H:%M) NE4 push failed"; cat $D/push.log; exit 1; }
echo "$(date -u +%H:%M) NE4 pushed version $V"
REQUIRE_LOG='OURS BUNDLE READY;;\[ne4\] \{"models": \[\["x1full", "config_used.json"\], \["v2", "config_used.json"\]\], "molecules_4": [1-9][0-9]*, "molecules_2": 0,[^\n]*"error": null\};;neural rerank [0-9]+/[0-9]+ molecules.*3 scorers;;VT OVERLAY \{[^\n]*'"'"'kmax'"'"': 1,[^\n]*merge failures 0;;SUBMISSION READY' \
  python3 work/tools/run_validate_submit.py hosen42 casmi26-ne4-u509 "$V" "NE4: K1V (U509 + VT kmax 1 + v80 0.15) + main neural ensemble 0.25 each of public, v80, x1full, v2" $D > $D/submit.log 2>&1
echo "$(date -u +%H:%M) done"; cat $D/submit.log
