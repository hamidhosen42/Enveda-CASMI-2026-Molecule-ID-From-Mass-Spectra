#!/bin/zsh
# EG1-EG5 (neural-side probes on v589): push now, submit each after the UTC day turns 2026-11-12 (06:00 +06). User asked 2026-11-12 01:30.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python
typeset -A DESC
DESC=(EG1_w46 "EG1: team 0.487 (v589) + neural ensemble public/v80 0.5/0.5 -> 0.4/0.6 (only change)"
      EG2_w2575 "EG2: team 0.487 (v589) + neural ensemble public/v80 0.5/0.5 -> 0.25/0.75 (only change)"
      EG3_v80only "EG3: team 0.487 (v589) + neural = v80 only (only change)"
      EG4_triple "EG4: team 0.487 (v589) + bgunshui scorer-v2 as 3rd neural member 0.4/0.4/0.2 (only change)"
      EG5_wtop35 "EG5: team 0.487 (v589) + CUSTOM w_top 0.25 -> 0.35 (only change)")
for n in EG1_w46 EG2_w2575 EG3_v80only EG4_triple EG5_wtop35; do
  slug=casmi26-${${n:l}//_/-}
  $PY work/tools/push_when_free.py experiment/$n.ipynb hosen42/$slug "$slug" experiment/sources_$n.json > experiment/runs/push_$n.log 2>&1
  cat experiment/runs/push_$n.log
  ( while [ "$(date -u +%Y-%m-%d)" = "2026-11-11" ]; do sleep 120; done; sleep 60
    $PY work/tools/run_validate_submit.py hosen42 $slug 1 "${DESC[$n]}" experiment/runs/${n:l} > experiment/runs/${n:l}.log 2>&1 ) &
  sleep 30
done
wait
for n in EG1_w46 EG2_w2575 EG3_v80only EG4_triple EG5_wtop35; do echo "== $n"; grep -E "SCORE|run |validate|submit" experiment/runs/${n:l}.log | tail -4; done
