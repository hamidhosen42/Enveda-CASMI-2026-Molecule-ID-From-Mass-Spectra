#!/bin/zsh
# Score the NN4 recipe-sweep checkpoints on C2 and compare with NN2b (same architecture, 120 ep, recipe unchanged).
cd "/Users/md.hamidhosen/Documents/Kaggle/Enveda CASMI 2026 - Molecule ID From Mass Spectra"
PY=.venv/bin/python; R=experiment/runs/nn4
a=()
for v in nn4a_hn64 nn4b_aux1 nn4c_hn64_aux1_pd nn4d_hn64_aux1_pd_l4; do
  t=${v%%_*}
  for f in model_ep096 model_ep112 model_ep120 model_swa; do
    [ -f $R/$v/$f.pt ] && a+=("${t}_${f#model_}=$R/$v/$f.pt")
  done
done
$PY work/c2/eval_c2.py score "${a[@]}" 2>&1 | grep -v Warn
names=(nn2b_e120)
for x in "${a[@]}"; do names+=("${x%%=*}"); done
$PY work/c2/eval_c2.py report "${names[@]}" 2>&1 | grep -v Warn
