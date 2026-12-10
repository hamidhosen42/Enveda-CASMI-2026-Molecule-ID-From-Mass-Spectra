# GOLD-01..04 validation (written 2026-12-10 ~11:40 local, before any number below existed)
Gates are the notebook's own (real_policy / real_g4). Panels XN (396, not in train) and npv_c2 (250 timsTOF NPs) have been used many
times, so they can REJECT but a pass would need a fresh panel. Lists are 0.495-era, not XR4. Order of tests, cheapest first:
A. Ceiling: an oracle version of each policy (it always picks the truth when the policy could). If even the oracle misses a required
   count (>=15 decisive unseen, >=10 decisive NP, new correct candidate vs prior pool) the experiment is REJECTed.
B. Duplicate: share of GOLD edit products that XR4's own generator (c31 analog_gen) already makes from the same parent.
C. Real run of G1/G2 on Kaggle CPU only if A leaves room. Relaxations that can only help GOLD (no weak filter, any CE) are reported apart.
D. G3: if per-adduct calibrated scores do not exist -> BLOCKED, unless A rejects it first. G4: needs full replay; XNICE is only a partial check.
Kaggle CPU run (hosen42/casmi26-gold12-cpu): 247 NP + 1500 fold-0 hold queries from train (own structure never a reference), XN + C2 lists.
ACCEPT needs accepted-correct candidates outside c31's pool (notebook gate) ; otherwise REJECT. Secondary: accepted-correct precision vs R4 top-1 on the same queries.
## GOLD-05 attrition audit (diagnostic, no pass/fail, no ranking change)
Loss per molecule = 1-RR of the list. Classes: GENERATION (truth not in the candidate pool), POOL-RANK (in the pool, FPNet rank too low so it never enters
the top 25 of any stage), SELECTION (in the top 25 of some stage, missing at the end), ORDER (in the final top 25 but not rank 1).
Raw and deduplicated (first occurrence) lists both scored, with the pipeline's score_key.

GOLD-05 RESULT 2026-12-10 (gold05.py -> experiment/runs/gold/gold05.txt). XN 396, last clean stage (pre APEX): MRR 0.603, lost RR 157.2 = ORDER 113.2 (72%),
POOL-RANK 42, SELECTION 1, not in pool 1. All 44 absent truths are MULTIPLEX; the 82 others have R@25 1.000. XN truths were chosen to be in the pool, so it cannot
measure generation. The drop after APEX (0.603->0.481, 64 of 68 broken leaders MULTIPLEX) is a bench artifact: the truth's own references are removed, and
LB says APEX helps (AP4 off 0.488 vs 0.495). Analog leave-one-out: NP raw recall 0.704, R@1 0.389, R@5 0.591, R@25 0.676; hold 0.276/0.140/0.224/0.263.

GOLD-01/02 RESULT 2026-12-10 (eval12.py -> experiment/runs/gold/eval12.txt; kernel hosen42/casmi26-gold12-cpu, 1872 s): **REJECT both**. G1 accepted 0 of 2,328
queries (strict and relaxed CE, 4 or 12 refs); G2 accepted 7 (hold), 1 right, 0 new vs c31. XN/C2 dMRR 0. Truths in GOLD edits outside c31: 0.
One-reference G1 (relaxed diagnostic): NP 1/5, hold 2/30 right; where it disagrees with R4 top-1: GOLD 1 right, R4 11 right (31 cases). GOLD-06 rejected on room.
Caveat: fragment atom sets are in-silico (1-2 bond cuts); XN/C2 spectra here carry no collision energy, so strict G1 is untestable there.

GOLD-07 (inverse glycoside catalogue) 2026-12-10: **REJECT_CEILING**, 0 new truths (needs 10). g7.py -> experiment/runs/gold/g7.txt. Its catalogue is the window XR4 already scans.
Same argument caps any catalogue-retrieval idea (GOLD-09/10). GOLD-08: R1 audit (11-29) had two-step = +0.8% of 251 NPs (~2), also under 10.
