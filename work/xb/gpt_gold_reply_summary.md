# GPT reply to work/xb/gpt_gold_brief.md (ChatGPT project "Enveda CASMI 2026", chat "Review experiment plan", 2026-12-11 ~21:00 local) — summary by Claude
Ranking: 1 R-A validated arm b (STRONG GO, 3-6 GPU-h) > 2 R-C-Lite hard-negative rank-1 scorer (GO, 10-18 h) > 3 R-B second seed (CONDITIONAL,
one V10 seed only if complementary errors shown) > 4 R-D ISDB-LOTUS (HOLD: CFM-ID 4 trained on METLIN, no host ruling) > 5 R-E ICE/GL fine-tune (REJECT).
R-F finals discipline mandatory. All budgets/thresholds/probabilities are GPT's own assumptions.
R-A protocol: Stage-1 CV checkpoints (V10, V9, CrossPhys, V11; XInst where it feeds the base); FP1 lists as base (no artificial truth insert);
dedupe FP1 / TimNP-CV-500 / val1000 by tautomer InChIKey-14; check whether TimNP was used for early stopping; cache per-candidate scores once,
then test rules on CPU: original arm b, strict, strict weak-only, strict non-weak, margin-filtered strict, 3-of-4 + strong ICE/GL margin;
choose thresholds on dev data only, freeze <= 2 rules, confirm on a locked set. Metrics: dMRR, fixes/breaks, by weak/polarity/lib/ICE coverage,
paired bootstrap CI. Accept: >= 300 molecules, fix:break >= 2:1, precision >= 67 %, dMRR >= +0.005, CI above zero. Stop after 6 GPU-h or 2 failed rules.
ICE/GL leakage: split cohorts (unseen by all / known MassSpecGym overlap / unknown) and report neural-only separately.
Cheaper levers: (A) CPU-learned rank-1 swap gate (logistic / shallow GBM on score differences, ICE/GL margins, lib confidence, rank gap, R4
agreement, NP membership, weak flag), trained on dev molecules, tested on untouched ones; (B) measure candidate oracle (truth at ranks 26-100?);
(C) NP flag as a conditional feature.
Arithmetic: 15 perfect rank-2->1 swaps over 400 = +0.01875, so arm b at cap 15 alone cannot plausibly reach gold; needs R-C or a validated larger cap.
GPT's subjective odds: public 0.540+ 35-55 %, 0.545+ 20-35 %, 0.549+ 10-20 %, private gold 5-12 %; with best XB <= 0.532 -> 5-10 %, 0.536-0.539 -> 15-25 %,
0.540-0.543 -> 25-40 %, >= 0.544 -> 40-60 %.
Schedule: tonight Stage-1 CV inference (<= 5 h GPU before the reset) + cache; 12-12 validated arm-b rules (slots 1-5) and start R-C-Lite;
12-13 R-C-Lite variants; 12-14 integration; stop training 12-14 12:00 local, last planned submission 16:00 local.
Finals: default XR5 + S3C; replace XR5 only with a validated, audited variant; keep S3C until checkpoint sha256s are matched to the public scripts.
Do NOT: fusion-weight searches, three full second seeds, ICE/GL retraining, cap increase without fix/break evidence, finals by public LB alone.
