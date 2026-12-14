# Brief for GPT: final day of Enveda CASMI 2026 (slots 4–5 and final picks)

Status as of 2026-12-14 10:45 local (UTC+6) = 04:45 UTC. Read all of it before you answer.

## 0. Your job

Review our plan for the last day. Claude, the other assistant, built and tested everything below and runs it. The user decides what is submitted and which two submissions are the final picks.

**Answer three questions:**
1. **Slots 4 and 5.** Two submissions are left for UTC 12-14. Which candidates should fill them, under each score scenario in section 6? Is there a better use than our plan?
2. **Final picks.** Kaggle scores the better of two picks on the private set. Which pair do you recommend under each scenario, and why?
3. **Risks.** Name any risk in the candidates below that we have not covered (runtime, memory, fallback, overfitting the cohort, public/private split).

**Your first reply must contain only this:**
- A scenario table: for each scenario in section 6, give slot 4, slot 5 and the final pick pair, with one line of reasoning.
- Your top 3 risks, ranked.
- Whether you agree with our plan (AGREE / AGREE WITH CONDITIONS / DISAGREE), and the conditions.

Do not propose new model training: no time is left. A new idea is only useful if Claude can build it from existing blocks, smoke-test it on Kaggle and submit it by about 21:00 local. Talk to the user in Bangla; keep tables and technical terms in English.

## 1. Competition facts

| Item | Detail |
|---|---|
| Task | Rank up to 25 SMILES per molecule from MS/MS spectra (mostly natural products, timsTOF) |
| Metric | MRR@25 on the first 14 characters of the tautomer-canonical InChIKey (stereo removed). Rank 1 = 1, rank 2 = 0.5, rank 3 = 0.33 |
| Test | About 400 molecules. Public LB is about 125–133 of them, so private is about 270 |
| Public resolution | Shown to 3 decimals. Moving one public molecule from rank 2 to rank 1 is worth about +0.004 |
| Runtime | Kaggle notebook, internet off, 9 h limit, T4. A full scoring run takes about 7.5 h from submit to score |
| Deadline | 2026-12-14 23:59 UTC = 2026-12-15 05:59 local. So the last submission that can get a score before the deadline is about 21:00–22:00 local |
| Limits | 5 submissions per UTC day. Two final picks, chosen by the user in the Kaggle UI |

## 2. Where we are on the public LB

- **Team best: 0.535** (XF3, XFL and XF2W all scored 0.535). The earlier best was 0.532.
- LB at 12-14 07:20 local, 7,354 teams:

  | Position | Public score |
  |---|---|
  | Tie block at 0.535 | ranks 279–391 |
  | Silver cut (rank 367) | 0.535 |
  | Top 100 | 0.542 |
  | Top 50 | 0.546 |
  | Rank 20 | 0.557 |

- Gold needs about 0.554–0.557 public. Nothing we have tested supports that. Top 100 needs about +0.007, roughly 2 more public molecules at rank 1.

## 3. Notebook lineage and public scores

| Notebook | What it adds | Public |
|---|---|---|
| XR5 | Base: public 0.531 notebook + doubled fusion weights + our analog ranker + C2 rank-1 swap (cell 40) | 0.532 |
| XIW3 | XR5 + ISDB in-silico rank-1 rule i (LOTUS + Wikidata predicted spectra, rank ≤ 3, cos ≥ 0.30, 4/4 neural, cap 30) | 0.532 |
| XL | XIW3 + extra experimental library overlay | 0.532 |
| **XF3** | XIW3 + FIORA rank-1 rule (below) | **0.535** |
| XFL | XF3 + XL overlay | 0.535 |
| XF2W | XIW3 + wider FIORA rule (rank 2 only, margin 0, cap 40) | 0.535 |
| XT3 | XF3 + ICE triple-agreement rule (below) | pending |
| XTU | XFU + ICE rule | pending |
| XFU | FIORA union: XF3 rule, then the XF2W rule on the remaining lists | pending |

Rejected earlier on public: XC1 0.526 (neural-only rank-1 swap), XIW3I 0.531 (ISDB insertion at rank 3), and many 0.532 ties.

## 4. The rules (all change rank 1 only, inside cell 40, after XIW3)

Every rule falls back to the unchanged list on any error.

**FIORA rule (XF3).**
- FIORA OS v1.0.0 (MSnLib-only weights) predicts spectra for the leader and the challengers.
- A challenger at rank ≤ 3 with the same formula and a different InChIKey14 takes rank 1 if:
  - its FIORA score beats the leader's by ≥ 0.10, and
  - all 4 neural scorers prefer it.
- Cap: 30 lists.

**XF2W rule.** Challenger at rank 2 only, FIORA margin ≥ 0, 4/4 neural. Cap: 40 lists.

**XFU.** Applies the XF3 rule first, then the XF2W rule on the lists the XF3 rule did not touch.

**ICE rule (XT3, XTU).**
- Scorer: timsTOF-ICEBERG. Dataset `hjyact/casmi26-timstof-iceberg`, MIT licence. ICE = mean of its two fine-tuned checkpoints, scoring the top 3 only.
- The rule skips lists the FIORA rule already changed.
- A challenger at rank 2–3 with the same formula and a different key takes rank 1 if all three agree that it beats the leader:
  - ≥ 3/4 neural scorers,
  - FIORA,
  - ICE.
- The largest ICE margin wins. Cap: 30 lists, ranked by ICE margin.
- Safety:
  - A free-RAM guard skips ICE if free RAM is below 6 GB.
  - The GPU cache is released before the ICE subprocess.
- Cost: about 5 min.

## 5. Offline evidence (cohort C)

**Cohort C setup.**
- 516 train molecules unseen by the FPNet fold-0 model and the neural checkpoints.
- Lists are in XIW3 order.
- The numbers are exact reciprocal-rank outcomes of the cell's own fires, from Kaggle GPU smoke runs. They are not a simulation.

| Candidate | Lists changed (up / down) | dMRR vs XIW3 [95% CI] | Notes |
|---|---|---|---|
| XF3 | 30 fires: 20 up / 3 down | +0.0193 [+0.0105, +0.0291] | FIORA-unseen molecules: 8 fires 7 up / 1 down |
| XF2W | 40 fires: 27 up / 3 down | similar to XF3 | |
| XFU | 47 fires: 30 up / 5 down | +0.0268 | |
| XT3 | 33 up / 6 down in total; ICE part 13 up / 3 down | +0.0317 [+0.0200, +0.0433] | ICE part alone +0.0126 [+0.0055, +0.0203] |
| XT2W | XF2W + ICE cap 30 (ICE 9 up / 3 down) | +0.0320 [+0.020, +0.044] | |
| XTU | 40 up / 9 down in total; ICE part 10 up / 4 down | +0.0349 [+0.0220, +0.0484] | ICE part alone +0.0081 |
| XT3N | XT3 with ICE uncapped: 64 ICE fires, 25 up / 11 down | +0.0381 [+0.024, +0.053] | offline only |
| XTUN | XTU with ICE uncapped | +0.0394 | offline only |

**Leakage and generalization checks.**
- FIORA weights come from MSnLib, which overlaps the cohort: 305 of 509 molecules are "seen".
- FIORA pairwise accuracy:
  - Leader vs same-formula challenger, one of them true: seen 0.773, unseen 0.791.
  - When FIORA and the ≥ 3/4 neural vote agree, they are right 86.5% of the time.
  - Their errors are correlated.
- ICE fine-tuned on some timsTOF train spectra:
  - ICE pairwise accuracy: no-tims (unseen) 0.862, tims (seen) 0.823. Accuracy does not drop on unseen molecules, so we see no leak inflation.
  - XT3 on the no-tims split: +0.0324.
- ISDB caveat: about 52% of test molecules may be "Class 3", whose truth is not in any database.
  - On those molecules, a rank-1 swap cannot help.
  - It hurts only when the truth is already at rank 1 and gets displaced.
- Cohort C is train molecules, not natural products from the hidden test. Public gains have been much smaller than the cohort predicts:
  - XF3 predicted +0.019 on the cohort; on public it gave about +0.003, roughly one net molecule.

Every candidate passed:
- the local unit tests;
- Kaggle GPU smoke parity:
  - XT3: FIORA 30/30, ICE 30/30 identical across two runs, free RAM 28 GB;
  - XTU: FIORA 47/47; ICE 27 of 30 fires match offline, and the differences are known FIORA near-ties;
- pre-submit checks: pulled code cells equal the local code, GPU on, internet off, correct data sources, 400 rows × 25 guesses.

## 6. Pending scores and our plan

**Submitted on UTC 12-14 (3 of 5 slots used):**

| Slot | Candidate | Ref | Submitted (local) | Score expected (local) |
|---|---|---|---|---|
| 1 | XT3 | 59834538 | 06:02 | about 13:30–14:00 |
| 2 | XTU | 59840032 | 07:58 | about 15:30 |
| 3 | XFU | 59840077 | 08:00 | about 15:30 |

**What each comparison measures:**
- XT3 vs XF3: the effect of ICE on top of XF3.
- XFU vs XF3: the effect of the FIORA union.
- XTU vs XFU: the effect of ICE on top of the union.

**Built and locally tested but not submitted:**
- XTUN (XTU, ICE uncapped)
- XT3N (XT3, ICE uncapped)
- XT2W (XF2W + ICE)
- XTL (XFL + ICE)

**Our current plan (please critique):**
- **If XT3 ≥ 0.535** (ICE does not hurt on public): slot 4 = XTUN. Slot 5 is kept in reserve until XTU and XFU score.
- **If XT3 < 0.535:** stop adding ICE. Slots 4–5 are used only if a candidate is likely to beat 0.535; otherwise they stay unused.
- **Final picks:**
  - Pick 1: XF3 (public 0.535, smallest change, strongest out-of-sample evidence).
  - Pick 2: the best verified candidate of XT3 / XTU / XFU by public score, with cohort evidence breaking ties.
  - If everything ties at 0.535, we lean to XTU for pick 2. It has the largest cohort gain and is a different bet from XF3.

**Scenarios to cover in your table:**
- A: XT3 ≤ 0.533
- B: XT3 = 0.534–0.535
- C: XT3 ≥ 0.536
- Within B and C, the combinations of XFU and XTU each being < 0.535, = 0.535 or > 0.535.

## 7. Hard rules (do not suggest breaking them)

- No submission without the user's explicit permission. The user approved 5 submissions on UTC 12-14; 2 remain. Nothing beyond that.
- No hidden test labels or leakage. The test file inside a normal kernel run is a decoy (train rows), so it must never be used to measure anything.
- No prohibited external data. Respect licences: FIORA OS, the ICEBERG dataset (MIT) and ISDB (CC BY 4.0 / CC0) are already checked.
- Do not claim a public gain that no official score shows. Do not overwrite the best working notebooks (XF3, XR5).
- GPU use and smoke tests are already approved for today.

If you need code, ask Claude for these files:
- `work/fiora/fio_block.py` (FIORA rule, union mode `FIO_W2`)
- `work/ticv/tice_block.py` (ICE rule, RAM guard)
- `work/ticv/build_xt.py`
- `experiment/runs/TICV/FINDINGS.md`
- `experiment/runs/FIO1/FINDINGS.md`
- `experiment/runs/FIO2/FINDINGS.md`
