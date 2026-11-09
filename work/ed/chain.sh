#!/bin/zsh
# push each probe, wait for its commit run, then submit it in the background (one GPU session at a time)
cd "$(dirname $0)/../.."
for spec in "ED3_eb2_np012:casmi26-ed3-np012:NP_W 0.02->0.12" "ED4_eb2_spec010:casmi26-ed4-spec010:SPEC_W 0.05->0.10" \
            "ED5_eb2_gate078:casmi26-ed5-gate078:LIB_HIT_GATE 0.87->0.78" "ED6_eb2_pop005:casmi26-ed6-pop005:POP_W 0.10->0.05"; do
  nb=${spec%%:*}; rest=${spec#*:}; slug=${rest%%:*}; note=${rest#*:}; tag=${nb%%_*}; tag=${tag:l}
  .venv/bin/python -I work/tools/push_when_free.py experiment/$nb.ipynb hosen42/$slug "$slug" experiment/sources_eb.json > experiment/runs/push_$tag.log 2>&1
  tail -1 experiment/runs/push_$tag.log
  ( for i in 1 2 3; do .venv/bin/python -I work/tools/run_validate_submit.py hosen42 $slug 1 "$tag: EB2 + $note (only change)" experiment/runs/$tag > experiment/runs/$tag.log 2>&1 && break; grep -q "submit response" experiment/runs/$tag.log && break; sleep 60; done ) &
  # wait until this commit run has finished before pushing the next one
  while true; do sleep 120; grep -q "run complete\|run error\|run cancel" experiment/runs/$tag.log 2>/dev/null && break; done
  echo "$(date +%H:%M) $tag: $(grep -m1 'run ' experiment/runs/$tag.log)"
done
wait
for t in ed3 ed4 ed5 ed6; do echo "$t: $(grep -E 'SCORE|NOT SUBMITTED' experiment/runs/$t.log | tail -1)"; done
