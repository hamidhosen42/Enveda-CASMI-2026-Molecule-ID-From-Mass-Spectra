#!/bin/bash
# usage: chain_variant.sh <ID> <slug> "<description>"   (push -> wait -> require log -> validate -> submit once -> score)
ID=$1; SLUG=$2; DESC=$3; D=experiment/runs/$ID; mkdir -p $D
python3 work/tools/push_when_free.py experiment/${ID}_u509.ipynb hosen42/$SLUG "$SLUG" experiment/sources_${ID}_u509.json > $D/push.log 2>&1
V=$(grep "PUSHED" $D/push.log | grep -o "version [0-9]*" | tail -1 | awk '{print $2}')
[ -z "$V" ] && { echo "$ID push failed"; cat $D/push.log; exit 1; }
REQUIRE_LOG='VT OVERLAY' python3 work/tools/run_validate_submit.py hosen42 $SLUG "$V" "$DESC" $D > $D/submit.log 2>&1
echo "$ID"; tail -4 $D/submit.log
