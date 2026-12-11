# GPT replies to work/xc/gpt_brief.md and the follow-up (ChatGPT project "Enveda CASMI 2026", chat "Review experiment plan", 2026-12-11 ~22:00-22:40 local) — summary by Claude
Reply 1 (to the brief): AGREE with XC and the validation method; CHANGE the slot plan. "You have shown the neural scorers can correct FPNet's
mistakes, not yet XR5's remaining mistakes." Asked for: reconcile 47/42/44 vs 48/43/45; a harder proxy (KEEP1 reorder, post-fusion rank);
N1/N3 overlap; implementation checklist (formula source, finite scores, zero variance, rank movement, duplicate keys, rollback, cell 0).
GPT's own transfer guess: 50-75 % of the offline fix rate, elevated break rate -> +0.002..+0.011 (downside possible); +0.017 = upside case.
Drop "N1 thr 1.5". GPU: hold all training (R-C-Lite, second seed) until XC shows transfer on the LB. R-C-Lite only as a residual
hard-negative pilot afterwards (4 h pilot, extend only with >= +0.005 incremental over XC on a leak-audited proxy, fix:break >= 2:1).
Final-pick thresholds for an XC variant (GPT's own): <= 0.531 reject; 0.532-0.535 keep XR5; 0.536-0.539 conditional; >= 0.540 prefer XC if
audited; S3C stays the second pick. GPT's subjective odds now: public 0.540+ 45-65 %, 0.545+ 25-40 %, 0.549+ 15-25 %, private gold 8-15 %.
Reply 2 (to the follow-up with the checks): AGREE with minor changes. Slots 12-12:
  1 XC1 = N3 covered, no cap: AGREE (no cap: thresholds were frozen and confirmed; a cap would be a new unvalidated selector)
  2 XC2 = N3 covered + challenger already at final rank 2: AGREE (skip if effectively identical to XC1; advantage not shown offline)
  3 XC3 = N3 all lists: CHANGE -> conditional: do not expand scope if XC1 underperforms; an XB3/XB4 gap alone is not scope evidence
  4 best XB arm + N3 on other lists: AGREE if an XB >= 0.536 (disjoint lists, no double swap)
  5 N1 covered: only if XC1 >= 0.536 and nothing stronger; not as a "second draw" on run-to-run noise
Also: investigate score nondeterminism (AMP, multi-spectrum order) before freezing finals; never resubmit for a luckier score;
N3 can pass with one scorer at dz = 0 (intended: 3-of-4). Keep XR5 + S3C as default finals until transfer is shown.
All thresholds, odds and budgets above are GPT's assumptions, not measured facts.
