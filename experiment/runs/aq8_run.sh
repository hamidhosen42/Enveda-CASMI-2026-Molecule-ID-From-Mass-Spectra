#!/bin/zsh
# AQ8: heliosli public 0.508 notebook verbatim, with public DEMO weights (private datasets unavailable). GPU run, validate, NO submit.
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python; f=AQ8_helio508_demo; slug=casmi26-aq8-helio508-demo
$PY work/tools/push_when_free.py experiment/$f.ipynb hosen42/$slug "casmi26 aq8 helio508 demo" experiment/sources_$f.json | tail -1
$PY work/tools/wait_kernel_sel.py hosen42 $slug experiment/runs/$f submission.csv apex > experiment/runs/$f/wait.log 2>&1
tail -1 experiment/runs/$f/wait.log
grep -o 'apex-extlib\] SUCCESS[^"]*\|apex-extlib\] compliance[^"]*\|\[aprior[^"]\{0,160\}\|\[fp5[^"]\{0,200\}\|\[frigid[^"]\{0,200\}\|\[cvjoint[^"]\{0,200\}\|\[rr3[^"]\{0,200\}\|\[m5[^"]\{0,200\}\|\[npx[^"]\{0,200\}\|\[e180x[^"]\{0,200\}\|\[uniq[^"]\{0,160\}\|Traceback' experiment/runs/$f/log.txt | tail -20
sub=$(ls experiment/runs/$f/*submission.csv 2>/dev/null | head -1)
[ -n "$sub" ] && $PY -I -c "
import pandas as pd; d=pd.read_csv('$sub',dtype=str,keep_default_na=False); n=d.smiles.str.split(';').map(len)
print('rows',len(d),'unique',d.molecule_id.nunique(),'guesses min/max',n.min(),n.max(),'empty',int(d.smiles.eq('').sum()))"
