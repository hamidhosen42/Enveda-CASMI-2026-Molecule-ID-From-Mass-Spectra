# 591st place (bronze): conservative rank-1 swaps on top of the public pipeline

*Team Hack2Publish: Md. Hamid Hosen, Esfer Sami, FOYSAL, Md Kishor Morol*

**Result:** private 0.376 (591st of 7,275), public 0.535.

## Summary

- Our solution is the public 0.531 notebook plus a few small changes of our own. Most of the score comes from the community's work, credited at the end.
- Our main addition is a set of rules that swap rank 1 with a nearby same-formula candidate. A swap happens only when independent models agree: four neural scorers, plus either in-silico library spectra (ISDB) or a forward fragmentation model (FIORA).
- These changes moved the private score from 0.364 (the unmodified public notebook) to 0.376.
- Our most useful lesson is about validation. In the last week, our offline test set pointed in the right direction for the private score more often than the public leaderboard did, and we trusted the public leaderboard too much.

## Base pipeline

We started from sanpier's [Neural Rank-1 Swap notebook](https://www.kaggle.com/code/sanpier/casmi26-lb-0-531-neural-rank-1-swap), which stacks many public contributions. In brief, it does the following:

1. Generates and ranks candidates with two engines, using fingerprint prediction, LightGBM rankers and PubChem candidates.
2. Matches spectra against experimental libraries and a molecular network.
3. Adds virtual natural products and analogs for molecules that may not be in any database.
4. Reranks same-formula isomers with ICEBERG, GLACIER and four neural scorers (V7, V9, V10 and V11).
5. Swaps rank 1 on a few lists where all four neural scorers prefer another isomer.

## What we changed

| Step | Change | Public | Private |
|---|---|---|---|
| Base | Public 0.531 notebook, unmodified | 0.531 | 0.364 |
| X531 | Isomer-fusion weights doubled | 0.532 | 0.368 |
| XR4 | Analog ranker replaced with our own, trained on structure-disjoint folds | 0.532 | 0.366 |
| XR5 | One scorer with an unknown licence removed | 0.532 | 0.366 |
| XIW3 | ISDB rank-1 rule added | 0.532 | 0.370 |
| XF3 (final pick 2) | FIORA rank-1 rule added | 0.535 | 0.369 |
| **XFU (final pick 1)** | Second, wider FIORA rule added | **0.535** | **0.376** |

XR4 and XR5 were made for reproducibility and licensing, not for score.

### Why rank 1

The metric is MRR@25, so moving the correct structure from rank 2 to rank 1 gains 0.5 for that molecule. Moving it from rank 10 to rank 5 gains only 0.1. Many errors we saw offline were between isomers with the same formula, with the correct one just below the leader.

### The swap rules

All rules share the same constraints:

- The challenger has the same formula as the leader but a different structure (InChIKey14).
- All four neural scorers must prefer the challenger.
- The number of changed lists is capped.
- The old leader moves to rank 2, so a wrong swap costs 0.5 for that molecule instead of losing the answer.
- Any error or timeout leaves the list unchanged.

| Rule | Extra evidence required | Challenger rank | Cap |
|---|---|---|---|
| ISDB (XIW3) | Cosine ≥ 0.30 to the challenger's predicted spectrum, and at least 0.10 above the leader's (or the leader has no predicted spectrum) | 2–3 | 30 |
| FIORA (XF3) | FIORA score at least 0.10 above the leader | 2–3 | 30 |
| FIORA, wider (XFU) | FIORA prefers the challenger by any margin; only lists the first FIORA rule left alone | 2 | 40 |

**ISDB** is a library of CFM-ID 4 predicted spectra for LOTUS and Wikidata structures. Our processed version has 2.26 million spectra covering about 1 million structures.

**FIORA OS v1.0.0** predicts a spectrum for each candidate. We score a candidate by the mean weighted entropy similarity between its predicted spectrum and the measured spectra. We used the open weights trained on MSnLib. The whole step runs on CPU in a few minutes.

FIORA was weak as a standalone ranker: its top choice was correct on 47% of offline lists, against 55.5% for the existing order. It was useful as a second opinion. When all four neural scorers wanted a swap, FIORA separated the good ones from the coin flips (509 offline molecules, challenger at rank 2–3):

| All four neural scorers prefer the challenger, and… | Swaps | Better | Worse |
|---|---|---|---|
| FIORA agrees by ≥ 0.10 | 35 | 23 | 1 |
| FIORA disagrees | 37 | 9 | 9 |

*These early counts treated a swap that pushed a correct rank-2 answer down to rank 3 as neutral. With exact scoring, the final XF3 rule gave 20 better and 3 worse out of 30 swaps.*

## Validation: what we got wrong

Our offline set was 516 training molecules that the neural scorers' cross-validation checkpoints and the fingerprint model had not seen. FIORA had seen about 60% of them, so we also checked its rule on the unseen part: 8 swaps, 7 better and 1 worse.

This table compares each rule's offline estimate with its actual effect on both leaderboards. Each row is measured against the submission it was built on.

| Submission | Added rule | Offline ΔMRR | Public Δ | Private Δ |
|---|---|---|---|---|
| XC1 vs XR5 | Neural-only swap (at least 3 of 4 scorers, large margin) | +0.051* | −0.006 | **+0.013** |
| XIW3 vs XR5 | ISDB rule | +0.023 | 0.000 | +0.004 |
| XF3 vs XIW3 | FIORA rule | +0.019 | +0.003 | −0.001 |
| XFU vs XIW3 | Both FIORA rules | +0.027 | +0.003 | +0.006 |
| XT3 vs XF3 | timsTOF ICEBERG agreement | +0.013 | −0.005 | +0.005 |
| XTU vs XFU | timsTOF ICEBERG agreement | +0.008 | −0.013 | 0.000 |
| XFUW vs XFU | FIORA by polarity and energy | +0.004 | −0.003 | 0.000 |
| XF3W vs XF3 | FIORA by polarity and energy | +0.005 | −0.003 | +0.003 |

*\* Measured on a 265-molecule confirmation subset with a simpler base ranking, so it is not directly comparable with the other rows.*

All eight rules looked positive offline. On private, five helped, two were flat and one was slightly negative. On public, five of the eight hurt.

We rejected XC1 because of its 0.526 public score. It was our best private submission of the last 50, at 0.379. Across the 24 submissions from XR5 onward, the rank correlation between public and private scores was only 0.06.

Some caution is needed here:

- These differences are small. We estimate about 130 public and 270 private molecules, so one molecule moving from rank 2 to rank 1 is worth about 0.004 public and 0.002 private.
- The rules share the same base and scorers, so the eight rows are not independent evidence.
- Offline gains were much larger than the private gains. The offline set was useful for direction, not size.
- Picking XC1 would not have changed our medal. Silver needed about 0.381.

## What did not work

- **More weight on isomer fusion:** doubling the weights helped slightly, but quadrupling them dropped public from 0.532 to 0.527 (private stayed at 0.368).
- **Reordering ranks 2 and below with FIORA:** no measurable gain offline.
- **Adding candidates from ISDB at rank 3:** 0.531 public, and no private gain over XIW3 (both 0.370).
- **Extra experimental library with 2,740 new structures:** no change on either leaderboard.
- **Fine-tuning a neural scorer on hard negatives:** no change on either leaderboard.
- **Letting an adduct-pattern prior change rank 1:** public fell from 0.532 to 0.527.

## What we would do differently

1. **Trust a leak-free offline set over a small public leaderboard**, and use the public score mainly to catch bugs.
2. **Work on candidates and core models earlier.** Rank-1 swaps cannot help when the correct structure is missing from the list. We finished 0.057 below the gold cutoff, and small swaps could not close that gap.
3. **Pick more different finals.** On our offline set, XF3 and XFU had a different rank 1 on only 17 of 516 lists.

## Credits

This solution depends on work the community shared openly. Thank you to:

- **sanpier**: the 0.531 notebook we built on and the public spectrum model
- **jnliang**: the V7, V9, V10 and V11 scorers, their training code and the 0.526 fusion notebook
- **omerfarukmerey**: [selective reranking (0.524)](https://www.kaggle.com/code/omerfarukmerey/casmi26-lb-0-524-rerank-only-where-it-helps)
- **José Pedro Solano** and **dennis6886**: the [V66AG pipeline](https://www.kaggle.com/code/josepedrosolano/casmi26-v66ag) and analog channel, which our own analog ranker also uses
- **ahmedberatozer**: the ICEBERG, GLACIER and FIORA packages and training code
- **ishankarnick**: the virtual natural-product tier and the x1full scorer
- **dmitriigluzdov**, **taeyangg4**, **samartalwar**, **popwenman**, **koushikrudra**, **kozykappa**, **jiyuhao1213**, **adityaraj0612**, **prvsiyan** and **megayak**: models, libraries, data and ideas used in the pipeline
- **n10705013** and **hemantkumarbk**: Kaggle packages of the ISDB spectra
- **hjyact**: the timsTOF ICEBERG checkpoints used in our XT3 and XTU experiments

External tools and data: [FIORA](https://github.com/BAMeScience/fiora) (MIT; weights trained on MSnLib, CC BY 4.0), [ISDB v5](https://zenodo.org/records/14887271) (CC BY 4.0), CFM-ID 4, and ICEBERG and GLACIER from ms-pred (MIT).

Thank you to Enveda and Kaggle for hosting the competition.
