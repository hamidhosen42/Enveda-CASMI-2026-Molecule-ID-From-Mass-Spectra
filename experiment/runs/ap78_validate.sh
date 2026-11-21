#!/bin/zsh
# AP7 / AP8: push (GPU commit run), wait, validate submission.csv locally. NO submission.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python
for spec in "AP7_e01b:casmi26-ap7-e01b:casmi26 ap7 e01b" "AP8_apex_win20:casmi26-ap8-apex-win20:casmi26 ap8 apex win20"; do
  f=${spec%%:*}; rest=${spec#*:}; slug=${rest%%:*}; title=${rest#*:}
  mkdir -p experiment/runs/$f
  $PY work/tools/push_when_free.py experiment/$f.ipynb hosen42/$slug "$title" experiment/sources_$f.json | tail -1
done
for spec in AP7_e01b:casmi26-ap7-e01b AP8_apex_win20:casmi26-ap8-apex-win20; do
  f=${spec%%:*}; slug=${spec#*:}
  $PY work/tools/wait_kernel_sel.py hosen42 $slug experiment/runs/$f submission.csv apex > experiment/runs/$f/wait.log 2>&1
  echo "== $f"; tail -1 experiment/runs/$f/wait.log
  grep -o 'apex-e01b[^"]*\|apex-extlib\] SUCCESS[^"]*\|Traceback' experiment/runs/$f/log.txt | head -4
  sub=$(ls experiment/runs/$f/*submission.csv 2>/dev/null | head -1)
  [ -n "$sub" ] && $PY -I -c "
import pandas as pd,sys; d=pd.read_csv('$sub',dtype=str,keep_default_na=False); n=d.smiles.str.split(';').map(len)
print('rows',len(d),'unique',d.molecule_id.nunique(),'guesses min/max',n.min(),n.max(),'empty',int(d.smiles.eq('').sum()))"
done
