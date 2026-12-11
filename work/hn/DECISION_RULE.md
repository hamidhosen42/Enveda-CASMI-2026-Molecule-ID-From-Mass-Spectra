# HN decision rule (written 2026-12-12 00:20 local, before any HNT GPU result was seen)

Cohort: the 516 ABCV2 molecules (cv_excluded & FPNet fold-0 holdout). Only Stage-1 checkpoints are used, so the result is leak-free.
- dev = the 251 ABCV ids
- confirm = the other 265

Candidates: variants A and B, each at checkpoint s1/3, s2/3 and final, plus the 'avg' 2-seed analog (mean of orig and tuned).

1. Choose one candidate on **dev** by the fused-4 neural MRR (0.48 V10 + 0.22 V9 + 0.16 CP + 0.14 V11 z-scores).
2. Report it on **confirm** without re-choosing.
3. GO to a FULL refit plus an XH submission candidate only if all of these hold on confirm:
   - V10-alone dMRR ≥ +0.010 vs orig, with the bootstrap 95% CI lower bound > 0
   - fused-4 dMRR ≥ +0.005 vs orig
   - frozen rule N3 on the FPNet base: break count ≤ orig break count + 1, and dMRR ≥ orig dMRR
4. Otherwise: no deployment. Report a null result. V10 stays jnliang's.

Any LB claim needs an official submission, and every submission needs the user's explicit yes.
