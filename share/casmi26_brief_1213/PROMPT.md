# Prompt: find a better model for Enveda CASMI 2026 in the last 31 hours

You are helping a Kaggle team in the Enveda CASMI 2026 competition (molecule identification from MS/MS spectra, metric
MRR@25). The attached zip holds our status, pipeline notes, key notebooks and code. Read `PROGRESS.md` first, then
`docs/pipeline_anatomy.md` and `docs/FINAL_PICKS_1212.md`.

## Situation

- Public score 0.532, rank 532 of 7,327. Silver needs 0.535, which is one more public molecule at rank 1.
- More than a dozen of our variants tie at 0.532; the last one scored 0.531. Rule-level changes on the public stack no longer move
  the score. Teams above us use their own models.
- Deadline 2026-12-14 23:59 UTC. Nine submissions are left; a score takes 7-8 hours. Kaggle notebook, internet off,
  T4 x2, 9 h run limit.

## What I need from you

Propose the **best model or architecture change we can still build, validate and submit in the time left**, in priority
order. For each proposal give:

1. **What it is**: model, input, output, where it plugs into the pipeline (after which cell, which ranks it may change).
2. **Why it should help here**: which row of the loss table in `PROGRESS.md` section 4 it targets (rank 2 → 1,
   ranks 3-5 → 1, or truth missing from the list), and the largest gain it could give in molecules out of 400.
3. **Why it differs** from the closest row of "What was tried" (section 5).
4. **Data and weights**: exact source, licence, whether training code is public, and whether it was trained on
   competition data (if yes, how we validate without leakage).
5. **Cost**: training time on one T4 or a Colab GPU, inference time for 400 molecules x 25 candidates.
6. **Validation plan**: a pre-registered pass/fail rule on our leak-free cohort (516 molecules, dev and confirmation
   halves) that we can run on Kaggle CPU or one GPU session before spending a submission.
7. **Fallback**: what the code does on any error (it must leave the base submission unchanged).

Also answer these directly:

- Is a forward-model voter (FIORA, MSnLib-only weights) likely to add signal that ICEBERG, GLACIER and four neural
  scorers do not already give? What rule would you freeze before seeing the cohort result?
- With two final picks, is XR5 + XIW3 the right pair for the private leaderboard, or should the second pick carry more
  generated or out-of-list candidates as a hedge for novel molecules?
- Is there any published or open-source model (2025-2026) with usable weights and a permissive licence that we have
  missed? We checked JESTR, MVP (no licence), GLMR, SpecBridge, DiffMS, MIST, DreaMS, FIORA, ICEBERG, GLACIER.

## Rules you must respect

- No NIST data, no NIST-trained weights, no weights without a licence or without public training code.
- No use of hidden test labels; no tuning on the public leaderboard beyond accept or reject.
- Do not repeat anything listed in `PROGRESS.md` section 5 or in the "Already tried" section of
  `docs/GPT_BRIEF_beat_0532.md` unless you explain what is different.
- Treat offline gains on train-derived molecules as upper bounds: six earlier offline wins lost on the leaderboard
  (table in `docs/GPT_BRIEF_beat_0532.md` section 4).
- Do not claim a gain. Give an expected range and say what would prove you wrong.

## Output format

Reply in Bangla, with code, model names and technical terms in English. Start with a three-line verdict: the one thing
you would do first, its expected public range, and the time it needs. Then the ranked proposals. Write code only for the
first proposal, as one self-contained notebook cell that runs after the last cell of `notebooks_key/XR5.ipynb`.
