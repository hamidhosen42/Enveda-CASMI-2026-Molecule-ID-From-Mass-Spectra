**Team:** Hack2Publish (Md. Hamid Hosen, Esfer Sami, FOYSAL, Md Kishor Morol)
**Result:** 591st of 7,275 teams (bronze) · 0.376 private MRR@25 · 0.535 public MRR@25
**Code and experiment log:** [GitHub repository](https://github.com/hamidhosen42/Enveda-CASMI-2026-Molecule-ID-From-Mass-Spectra)

Thanks to Enveda and Kaggle for the competition, and to everyone who shared notebooks, models and data. Our solution is built on that public work.

## TL;DR

- **Base:** the public 0.531 notebook, which scored 0.364 on private.
- **Our addition:** rules that move a same-formula candidate from rank 2 or 3 to rank 1, but only when all four neural scorers and an independent spectrum model agree.
- **Gain:** private went from 0.364 to 0.376.
- **Main lesson:** in the last week, our offline test set pointed in the right direction for private more often than the public leaderboard did.

## 1. Validation

Our offline set had 516 training molecules that were held out from the fingerprint model and from the cross-validation checkpoints of the neural scorers. FIORA, which we added later, had seen about 60% of them in training, so we also checked its rule on the unseen part.

For each rule we counted how many lists got better or worse, and computed the change in MRR with a bootstrap interval. Before submitting, we checked that the notebook changed the same lists as the offline code.

## 2. Pipeline

![Pipeline of the final submission: public community steps in grey, our ISDB and FIORA rules in blue](https://raw.githubusercontent.com/hamidhosen42/Enveda-CASMI-2026-Molecule-ID-From-Mass-Spectra/main/docs/assets/architecture.png)

**Base (public work).** We started from sanpier's [Neural Rank-1 Swap notebook](https://www.kaggle.com/code/sanpier/casmi26-lb-0-531-neural-rank-1-swap). It does the following:

1. Generates candidates with two engines, using fingerprint prediction, LightGBM rankers and PubChem.
2. Matches spectra against experimental libraries and a molecular network.
3. Adds virtual natural products and analogs for molecules that may not be in any database.
4. Reranks same-formula isomers with ICEBERG, GLACIER and four neural scorers (V7, V9, V10 and V11).

**Our rank-1 swap rules.** Moving the correct structure from rank 2 to rank 1 gains 0.5 for that molecule, and many of our offline errors were between isomers with the same formula. A challenger takes rank 1 only if it has the same formula as the leader, all four neural scorers prefer it, and one more source agrees:

| Rule | Extra evidence required | Challenger rank | Max lists changed |
|---|---|---|---|
| ISDB | Cosine ≥ 0.30 to its predicted spectrum, and at least 0.10 above the leader's (or the leader has no predicted spectrum) | 2–3 | 30 |
| FIORA | FIORA score at least 0.10 above the leader's | 2–3 | 30 |
| FIORA, wider | FIORA prefers it by any margin; only lists the first FIORA rule left alone | 2 | 40 |

The old leader moves to rank 2. Any error or timeout leaves the list unchanged.

- **ISDB** is a library of CFM-ID 4 predicted spectra for LOTUS and Wikidata structures. We used 2.26 million spectra covering about 1 million structures.
- **FIORA OS v1.0.0** predicts a spectrum for each candidate. We scored candidates by weighted entropy similarity to the measured spectra, on CPU.

**Why FIORA helped.** On its own it was weaker than our existing order (47% vs 55.5% top-1 on the offline set). As a second opinion, it separated good swaps from coin flips:

| All four neural scorers prefer the challenger, and… | Swaps | Better | Worse |
|---|---|---|---|
| FIORA agrees by ≥ 0.10 | 35 | 23 | 1 |
| FIORA disagrees | 37 | 9 | 9 |

These early counts treated a correct answer pushed from rank 2 to rank 3 as neutral. With exact scoring, the final FIORA rule made 30 swaps: 20 better, 3 worse, 7 neutral.

## 3. Score progression

| Version | Change | Public | Private |
|---|---|---|---|
| Base | Public 0.531 notebook, unmodified | 0.531 | 0.364 |
| X531 | Isomer-fusion weights doubled | 0.532 | 0.368 |
| XR4 | Our own analog ranker, trained on structure-disjoint folds | 0.532 | 0.366 |
| XR5 | One scorer with an unknown licence removed | 0.532 | 0.366 |
| XIW3 | ISDB rule | 0.532 | 0.370 |
| XF3 (final 2) | FIORA rule | 0.535 | 0.369 |
| **XFU (final 1)** | Wider FIORA rule | **0.535** | **0.376** |

XR4 and XR5 were made for reproducibility and licensing, not for score.

## 4. Offline vs public vs private

Each row is measured against the submission it was built on.

| Submission | Added rule | Offline Δ | Public Δ | Private Δ |
|---|---|---|---|---|
| XC1 vs XR5 | Neural-only swap | +0.051* | −0.006 | **+0.013** |
| XIW3 vs XR5 | ISDB | +0.023 | 0.000 | +0.004 |
| XF3 vs XIW3 | FIORA | +0.019 | +0.003 | −0.001 |
| XFU vs XIW3 | Both FIORA rules | +0.027 | +0.003 | +0.006 |
| XT3 vs XF3 | timsTOF ICEBERG agreement | +0.013 | −0.005 | +0.005 |
| XTU vs XFU | timsTOF ICEBERG agreement | +0.008 | −0.013 | 0.000 |
| XFUW vs XFU | FIORA by polarity and energy | +0.004 | −0.003 | 0.000 |
| XF3W vs XF3 | FIORA by polarity and energy | +0.005 | −0.003 | +0.003 |

*\*Measured on 265 molecules with a simpler base ranking, so not directly comparable with the other rows.*

All eight looked positive offline. On private, five helped, two were flat and one was slightly negative. On public, five of the eight hurt. We rejected XC1 because it scored 0.526 on public, but at 0.379 it had the best private score of all our 224 submissions. Silver needed about 0.381, so choosing it would not have changed our medal.

These differences are small, and the rules share the same base and scorers, so this is a hint rather than proof. The offline gains were also much larger than the private ones.

## 5. What did not work

- **Quadrupling the isomer-fusion weights:** public fell from 0.532 to 0.527, and private stayed at 0.368.
- **Reordering ranks 2 and below with FIORA:** no measurable gain offline.
- **Inserting ISDB candidates at rank 3:** public fell to 0.531, and private stayed at 0.370.
- **An extra experimental library with 2,740 new structures:** no change on either leaderboard.
- **Fine-tuning a neural scorer on hard negatives:** no change on either leaderboard.

## 6. What we would do differently

1. Trust a leak-free offline set over a small public leaderboard.
2. Work on candidate generation and core models earlier. A rank-1 swap cannot help when the correct structure is missing from the list.
3. Pick two more different finals. Offline, ours had a different rank 1 on only 17 of 516 lists.

## Credits

- **sanpier**: the 0.531 notebook and the public spectrum model
- **jnliang**: the V7, V9, V10 and V11 scorers and the 0.526 fusion notebook
- **omerfarukmerey**: [selective reranking](https://www.kaggle.com/code/omerfarukmerey/casmi26-lb-0-524-rerank-only-where-it-helps)
- **José Pedro Solano** and **dennis6886**: the [V66AG pipeline](https://www.kaggle.com/code/josepedrosolano/casmi26-v66ag) and analog channel, which our analog ranker also uses
- **ahmedberatozer**: the ICEBERG, GLACIER and FIORA packages
- **ishankarnick**: the virtual natural-product tier and the x1full scorer
- **n10705013** and **hemantkumarbk**: ISDB packages; **hjyact**: timsTOF ICEBERG checkpoints
- **dmitriigluzdov**, **taeyangg4**, **samartalwar**, **popwenman**, **koushikrudra**, **kozykappa**, **jiyuhao1213**, **adityaraj0612**, **prvsiyan** and **megayak**: models, libraries, data and ideas in the pipeline

External tools: [FIORA](https://github.com/BAMeScience/fiora) (MIT), [ISDB v5](https://zenodo.org/records/14887271) (CC BY 4.0), CFM-ID 4, and ICEBERG and GLACIER from ms-pred (MIT).
