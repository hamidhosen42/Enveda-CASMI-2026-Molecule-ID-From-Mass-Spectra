#!/bin/bash
# User-approved 2026-12-11 22:1x local: "হ্যাঁ, XC1 আর XC2 commit করে সকালে submit দাও" (GPU fast commit ~4 min each tonight,
# submit both after the 2026-12-12 00:00 UTC slot reset). Covers XC1 and XC2 ONLY; any other notebook needs a new yes.
# usage: run_xc.sh commit XC1        -> push once on Kaggle GPU (fast commit), wait, download, validate. No submission.
#        run_xc.sh submit XC1 "DESC" -> wait until 2026-12-12 00:02 UTC, then validate again and submit once; waits for the score.
cd "$(dirname "$0")/../.."; MODE=$1; N=$2; D=$3; SLUG=casmi26-$(echo $N | tr A-Z a-z)
case "$N" in XC1|XC2) ;; *) echo "$N is not approved"; exit 1;; esac
[ -f "experiment/$N.ipynb" ] || { echo "no notebook $N"; exit 1; }
if [ "$MODE" = commit ]; then
  mkdir "experiment/runs/.lock_${N}_commit" 2>/dev/null || { echo "$N commit already started, skipped"; exit 0; }
  out=$(python3 work/tools/push_when_free.py experiment/$N.ipynb hosen42/$SLUG $SLUG experiment/sources_XC.json | tail -1); echo "$(date +%H:%M) $out"
  V=$(echo "$out" | grep -oE 'version [0-9]+' | grep -oE '[0-9]+'); [ -n "$V" ] || { echo "NOT PUSHED $N"; exit 1; }
  echo "$V" > experiment/runs/${N}_commit.ver; sleep 30
  python3 work/tools/wait_kernel.py hosen42 $SLUG experiment/runs/${N}_commit > experiment/runs/${N}_commit.wait.log 2>&1
  python3 - "$N" <<'PY'
import csv, sys, re
n = sys.argv[1]; d = f'experiment/runs/{n}_commit'
log = open(f'{d}/log.txt').read(); rows = list(csv.DictReader(open(f'{d}/submission.csv')))
k = [len([x for x in r['smiles'].split(';') if x]) for r in rows]
ok = bool(re.search(r'\[fastcommit\] sample submission written', log)) and len(rows) == 400 and len({r['molecule_id'] for r in rows}) == 400 and min(k) >= 1 and max(k) <= 25
print(n, 'commit check: fastcommit line', bool(re.search(r'\[fastcommit\] sample submission written', log)), '| rows', len(rows), '| guesses', min(k), max(k), '->', 'COMMIT OK' if ok else 'COMMIT FAIL')
PY
elif [ "$MODE" = submit ]; then
  mkdir "experiment/runs/.lock_${N}_submit" 2>/dev/null || { echo "$N submit already started, skipped"; exit 0; }
  while [ "$(date -u +%Y%m%d%H%M)" -lt 202612120002 ]; do sleep 30; done
  V=$(cat experiment/runs/${N}_commit.ver 2>/dev/null); [ -n "$V" ] || { echo "NOT SUBMITTED $N: no committed version"; exit 1; }
  echo "$(date +%m-%d\ %H:%M) slot reset passed, submitting $N v$V"
  REQUIRE_LOG='\[fastcommit\] sample submission written' python3 work/tools/run_validate_submit.py hosen42 $SLUG $V "$D" experiment/runs/${N}_submit
else echo "usage: run_xc.sh commit|submit NAME [DESC]"; exit 1; fi
