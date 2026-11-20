#!/bin/zsh
# AP6 (APEX TAU 0.75): wait for the UTC-day reset (06:00 BD), push when a GPU slot is free, validate, submit (user approved 2026-11-21).
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
until [ "$(TZ=UTC date +%Y%m%d)" -ge 20261121 ]; do sleep 60; done
d=experiment/runs/ap6_apex_tau075; mkdir -p $d
.venv/bin/python work/tools/push_when_free.py experiment/AP6_apex_tau075.ipynb hosen42/casmi26-ap6-apex-tau075 "casmi26 ap6 apex tau075" experiment/sources_AP6_apex_tau075.json > $d/push.log 2>&1
ver=$(grep -o 'PUSHED .* version [0-9]*' $d/push.log | tail -1 | awk '{print $NF}')
[ -z "$ver" ] && { echo "AP6 push failed"; exit 1; }
echo "$(date +%H:%M) AP6 pushed v$ver"
.venv/bin/python work/tools/run_validate_submit.py hosen42 casmi26-ap6-apex-tau075 $ver "AP6: 0.495 fork + APEX TAU 0.75" $d > experiment/runs/ap6_apex_tau075.log 2>&1
echo "$(date +%H:%M) AP6: $(tail -1 experiment/runs/ap6_apex_tau075.log)"
