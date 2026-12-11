# Deep analysis request: a path to gold (public ~0.549+) in Enveda CASMI 2026 — 2026-12-11 20:30 (UTC+6)

You are our second analyst. Give a ranked, concrete 3-day plan. Be critical: say what you would NOT do. Reply in English. Do not invent scores or file names; mark assumptions as assumptions.

## 1. Hard facts
- Metric MRR@25 on tautomer-canonical InChIKey-14. Hidden test 400 molecules; public LB ~130 (one rank 2->1 = +0.004, absent->1 = +0.0076). Private = the other ~270.
- Deadline 2026-12-14 23:59 UTC. 5 submissions per UTC day (today's 5 are used; 15 left over 12-12..12-14). Two final picks.
- Kaggle GPU: 45 h/week, resets 2026-12-12 00:00 UTC; ~5 h left before the reset. A scoring rerun has a 9 h limit; our pipeline needs ~1 h of it.
- LB 12-11: #1 0.591, #10 0.560, #24 0.549 (gold line), #50 0.544, #100 0.539, #300 0.533. We are #345 at 0.532 (707 teams tied at 0.532). Gap to gold: +0.017 public = roughly 4-5 net rank-1 fixes among ~130 public molecules (~13 among 400).
- Our best: XR5 = 0.532 (sanpier public 0.531 stack + fusion lams x2 + our own R4 analog ranker). Hedge S3C = 0.521 (no jnliang scorers). Pending tonight: XB1-XB4 (the review you agreed to: C2 arm b on XR5; scores ~03:00).
- Pipeline rank-1 control: STRAT reverts the fusion on ~270 weak lists (all-positive, library < 0.825); C2 arm a swaps rank 1 on ICE-blind lists only (cap 15). Fusion is KEEP1 everywhere else.
- Offline benchmarks have not predicted the LB so far, mainly because every public model saw all of train.parquet.

## 2. New intelligence tonight (forum disclosures matched to the leaderboard)
Every team below starts from the SAME public stack we use. What each adds:
| LB rank / score | Team | Added on top of the public stack (their own words, summarised) |
|---|---|---|
| #12 / 0.558 | SpectraAI | Own forward MS/MS fragmentation model: pretrained on MassSpecGym, fine-tuned on train.parquet. Base = public 0.524 notebook |
| #36 / 0.546 | DragonDu | ISDB-LOTUS in-silico spectra v5.0.0 (CFM-ID 4 predictions for LOTUS structures, CC BY 4.0) as an extra candidate source + small own rerankers trained on train.parquet. Base = public 0.531 notebook |
| #59 / 0.543 | bobber | Runs the sanpier swap cell's **arm b path**; own retrains of the 5 jnliang scorers (incl. second seeds "-s2"); **R1X (V12-HN)**: own rank-1 isomer scorer trained on train.parquet spectra with hard-negative structures from train + COCONUT pool + PubChemLite and an NP flag. Candidate names e543bw, e544, e545, e547h, e548wo (look like their LB scores) |
| #90 / 0.540 | kemaloban | 5-fold DreaMS-GINE fine-tunes; FIORA-OS; fine-tuned on train.parquet |
| #99, #101 / 0.539 | yuuuuuub, CHU1PC | GLACIER / ICEBERG fine-tuned on train.parquet from the MassSpecGym checkpoints; DreaMS fingerprint fine-tunes; class-3 data |
| #52 / 0.543 | Shipei Xing | msbuddy formula annotation, DreaMS, FIORA-OS, extra public Kaggle models (wsp spectrum embedder, dn-model) |
Common thread: a **competition-data-trained isomer/rank-1 scorer** (forward model fine-tune or hard-negative scorer), sometimes plus one new candidate source. Nobody in this band reports a pure knob change.

Second finding: `jnliang/casmi26-scorers-training-code` is public (CC0, 2026-12-08): full training scripts for V7 XInst, V7 CrossPhys, V9, V10, V11, data prep, exact configs/seeds, reproduction commands, and held-out split lists. Each scorer dataset also ships **Stage-1 CV checkpoints** that never saw TimNP-CV-500 (500 real Enveda timsTOF natural products, 3,019 spectra) or val1000 (1,000 scaffold-held-out NPs). Reported CV: V11 standalone 0.750, V9+V10(+V11 w=0.08) 0.835 top-25-rerank MRR on TimNP-CV-500 hard candidates. V7 CrossPhys already mines top-16 hard-negative isomers from the 715k train+COCONUT pool.
Consequences: (a) the eligibility risk of the jnliang scorers drops a lot; (b) we finally have a leak-free bed to measure rank-1 swap rules for the neural scorers (the base list would still need a leak-free source: our fold-safe FPNet panel FP1 has 245 enveda-np-examples + 964 held-out molecules with top-25 lists and ICEBERG/GLACIER scores).

## 3. Candidate routes (my draft; rank them, cut them, or replace them)
- **R-A. Arm b, tuned on a leak-free bed.** Score FP1-panel / TimNP-CV-500 lists with the Stage-1 CV checkpoints (Kaggle run, inference only), then measure fix/break counts of arm b rules (4-neural, strict with ICE/GL, margin thresholds, cap, weak vs non-weak) and pick the rule by measured precision instead of by public LB. Cost: 1 inference run + CPU analysis. Feeds 2-3 submissions on 12-12.
- **R-B. Second-seed retrains of V10 / V11 / V7 CrossPhys with jnliang's public scripts** (as bobber did) and blend seeds in the fusion and in C2/arm b. Cost: unknown GPU hours (V10: 22 epochs x 104k samples, 21M params; V11: 18 epochs x 72k anchors); eligibility clean (public CC0 code + train.parquet). Expected gain: small but robust (variance reduction of the 4-vote agreement).
- **R-C. Own R1X-like rank-1 scorer**: V7 CrossPhys / V11 architecture retrained with harder negatives (pool + PubChemLite isomers of the same formula, the candidates our pipeline actually ranks at 1-5), evaluated on TimNP-CV-500 with CV-stage features, then used as a 5th vote or as the arm-b decision model. Cost: highest (code changes + training); this is what the 0.543-0.548 team did.
- **R-D. ISDB-LOTUS in-silico library** (DragonDu, 0.546): match test spectra against CFM-ID-predicted spectra of LOTUS structures as a class-2 evidence/candidate channel on weak lists. Needs: host eligibility check (CFM-ID 4 was trained on METLIN; a participant asked the host about ISDB on 12-04, no visible answer), a ~GB download, a new matching cell. Leak-free validation is possible (predicted spectra never saw our train labels).
- **R-E. GLACIER/ICEBERG fine-tune on train.parquet** (0.539 teams, SpectraAI-like): strongest in theory (timsTOF domain shift), but ms-pred training needs fragment-DAG preprocessing for 275k molecules; probably not feasible in 3 days on 45 GPU-hours.
- **R-F. Finals discipline**: private LB is ~270 other molecules; choose finals by leak-free evidence + eligibility, not by the best of N public scores.

## 4. Questions
1. Rank R-A..R-F by expected private-LB gain per unit of risk and time. Which 2 would you run, in what order, and what is the stop rule for each?
2. For R-A: propose the exact evaluation protocol (which checkpoints, which candidate lists, which metrics, minimum sample size to trust a rule; how to handle that ICEBERG/GLACIER may have seen some molecules via MassSpecGym).
3. For R-B/R-C: is a second seed worth ~10-20 GPU-hours versus spending them on R-C? Give a go/no-go criterion measurable on TimNP-CV-500.
4. Is gold (+0.017 public) realistic from 0.532 in 3 days with these resources? Give an honest probability band and what result tonight (XB1-4) would change your answer.
5. Submission budget: how would you split the 15 remaining slots across 12-12, 12-13, 12-14, and when do we freeze the finals?
6. Anything in the disclosures above that suggests a cheaper lever we are missing?
