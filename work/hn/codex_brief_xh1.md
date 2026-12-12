# Review request: XH1 (verify before any GPU commit or submission)

You are reviewing one candidate submission for the Kaggle competition "Enveda CASMI 2026 - Molecule ID From Mass Spectra"
(metric MRR@25). Please check the claims below against the files in this repository and give a verdict.

## Ground rules for this review

- Read-only. Do not push Kaggle kernels, do not submit, do not start GPU jobs.
- Do not print or copy credentials (`work/tools/kaggle_auth.py` reads them; `kaggle.json`, `token*.txt`, `~/.kaggle/access_token`).
- Everything can be checked locally on CPU with `.venv/bin/python`. Two scripts rewrite a notebook with identical content when
  run (`work/hn/build_xh.py`, `work/hn/build_xh_smoke.py`); that is expected.

## What XH1 is

XH1 is our current best notebook XR5 (public score 0.532) with one change: the second of the two V10 checkpoints that
cell 37 averages is replaced by our own fine-tuned checkpoint.

- XR5: `experiment/XR5.ipynb`, sources `experiment/sources_XR5.json`.
- XH1: `experiment/XH1.ipynb`, sources `experiment/sources_XH1.json`, built by
  `.venv/bin/python work/hn/build_xh.py XH1 experiment/XR5.ipynb keep hn_v10_cv_s10402.pt hosen42/casmi26-hnt-cv`.
- Original checkpoints in XR5: `final_v10_fwdfrag.pt` and `best_validation_v10_fwdfrag.pt` (public, CC0, by another participant).
- New second checkpoint: `hn_v10_cv_s10402.pt`, the final checkpoint of fine-tuning variant A, an output file of our private
  kernel `hosen42/casmi26-hnt-cv`. Training code: `work/hn/build_hnt.py`; training data preparation: `work/hn/build_hnp.py`.
- V10 is one of four neural scorers. The pipeline uses them to reorder ranks 2 to 25 (rank 1 locked) and, on lists without
  simulator scores, in a capped rule that can swap rank 1.

## Claims to verify

1. **Only cells 0 and 37 differ between XR5 and XH1.** Cell 37 holds a compressed payload (`_E160_CELL35_Z`, base64 + zlib).
   Decode both payloads and confirm that the only change is the V10 checkpoint list
   (`_v10_ckpts = [final_v10_fwdfrag.pt, hn_v10_cv_s10402.pt]` plus one audit line).
2. **Data sources:** `sources_XH1.json` equals `sources_XR5.json` plus the kernel source `hosen42/casmi26-hnt-cv`.
3. **Offline evidence** (516 training molecules that neither the fingerprint network nor the original cross-validation
   checkpoints saw; 251 development, 265 confirmation):
   `.venv/bin/python work/hn/select_hn.py A=experiment/runs/HNT_cv/hnt_eval.json B=experiment/runs/HNT_cvB/hnt_eval.json`
   - Expected for candidate `A_avg_s10402` (mean of the original and the tuned score, which is what XH1 deploys):
     confirmation V10 alone +0.026 [0.012, 0.042]; four-scorer combination +0.015 [0.003, 0.027];
     rank 1 locked, all 516 molecules +0.005 [0.002, 0.008].
   - The rule we wrote before the results (`work/hn/DECISION_RULE.md`) returns **NO-GO**: with the tuned scorer, rule N3
     fixes 20 first ranks instead of 21. XR5 does not contain N3. XH1 is therefore a leaderboard probe that overrides our
     own rule, not a confirmed improvement.
   - Per-group breakdown: `.venv/bin/python work/hn/diag_hn.py A=experiment/runs/HNT_cv/hnt_eval.json:s10402`.
     Natural products of the development part: no significant change (tuned alone -0.005 [-0.038, +0.029]).
4. **The pipeline's own scoring code loads our checkpoint.** Kaggle CPU smoke `hosen42/casmi26-xh-smoke`
   (built by `work/hn/build_xh_smoke.py`; log `experiment/runs/XHS/log.txt`, scores `experiment/runs/XHS/xh_smoke_scores.json`).
   Compare `xh_smoke_scores.json` (field `v10`, keyed by SMILES) with `experiment/runs/HNT_cv/hnt_eval.json`
   (`eval.s10402` and `eval.orig`, lists aligned with the first 25 SMILES of each molecule in
   `experiment/runs/ABCV2/abcv2_scores.json`). Expected: 12 of 12 molecules have the same top candidate as `s10402`;
   11 of 12 differ by at most 0.002; one differs by 0.047.
5. **Training data hygiene:** in `work/hn/build_hnp.py`, confirm that none of the 7,718 molecules excluded from the original
   cross-validation checkpoint is used as an anchor or as a negative in the `cv` mode, and that negatives are training
   structures of the same formula only.

## Specific risks to look at

- **Silent fallback.** In the decoded cell 37 body, the whole scoring block sits in `try: ... except Exception` that re-raises
  only when `_is_rerun` is false. During the scoring rerun a failure (for example a missing checkpoint: see the
  `assert _hn_full and _hn_cv` line) would be swallowed and the pipeline would continue without the neural stages.
  A fast commit does not run this block at all. Is the CPU smoke in claim 4 sufficient evidence that the block will run in
  the rerun, given that the smoke loads the same file from the same kernel source on CPU and the rerun uses a T4 GPU with
  bfloat16 inference?
- **Checkpoint format.** `build_hnt.py` saves `{'cfg', 'state_dict' (half precision), 'epoch', 'val', 'hn'}`. Confirm that the
  loader in cell 37 treats it exactly like the original checkpoint (same keys used, dtype handling).
- **Does anything else in the notebook reference `best_validation_v10_fwdfrag.pt`** and therefore still use the original second
  checkpoint in another stage (for example the rank-1 swap in cell 40)?
- **Eligibility.** The competition allows pretrained weights only if the code and permitted data that produced them are
  available. Our checkpoint is a fine-tune of a CC0 model, trained only on the competition's `train.parquet` with the code in
  `work/hn/`. Anything missing for reproducibility?

## What I need back

- For each claim: confirmed / not confirmed, with the command or file you used.
- A verdict: AGREE (safe to commit and worth one of the remaining submissions), AGREE WITH CONDITIONS, or DISAGREE.
- Your expected public-score band for XH1 relative to XR5 (0.532), given that one public molecule moving from rank 2 to
  rank 1 is worth about 0.004 and that changes at ranks 2 to 25 are worth less.
