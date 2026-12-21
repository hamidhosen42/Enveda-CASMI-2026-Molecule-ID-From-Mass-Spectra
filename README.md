# Enveda CASMI 2026: 591st place solution (bronze)

Our team's code and full experiment log for the Kaggle competition [Enveda CASMI 2026 – Molecule ID From Mass Spectra](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra). The task is to predict the 2D structure of a molecule from its MS/MS spectra, with up to 25 ranked guesses per molecule.

| Rank | Private MRR@25 | Public MRR@25 | Submissions |
|---|---|---|---|
| **591 of 7,275** | **0.376** | 0.535 | 224 |

**[Read the write-up on Kaggle](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/writeups/591st-place-rank-1-swaps-backed-by-independent-sp)** · **[Browse all experiments](docs/EXPERIMENTS.md)**

Team Hack2Publish: Md. Hamid Hosen, Esfer Sami, FOYSAL, Md Kishor Morol

## Architecture

![Pipeline of the final submission](docs/assets/architecture.png)

Most of the pipeline is public community work, credited [below](#credits). Our additions are shown in blue: rules that replace the top guess with a same-formula candidate only when all four neural scorers and an independent spectrum model agree.

## Key ideas

- **Work on rank 1.** Moving the correct structure from rank 2 to rank 1 gains 0.5 for that molecule. Many of our offline errors were between isomers with the same formula.
- **Require independent evidence.** The neural scorers alone were often wrong together. FIORA, a forward fragmentation model, separated their good swaps (23 better, 1 worse) from coin flips (9 better, 9 worse) on our offline set.
- **Fail safe.** Every rule is capped, and any error or timeout leaves the list unchanged.

## Results

How the final submission was built:

| Version | Change | Public | Private |
|---|---|---|---|
| Base | Public 0.531 notebook, unmodified | 0.531 | 0.364 |
| X531 | Isomer-fusion weights doubled | 0.532 | 0.368 |
| XR4 | Our own analog ranker | 0.532 | 0.366 |
| XR5 | One scorer with an unknown licence removed | 0.532 | 0.366 |
| XIW3 | ISDB rule | 0.532 | 0.370 |
| XF3 (final pick) | FIORA rule | 0.535 | 0.369 |
| **XFU (final pick)** | Wider FIORA rule | **0.535** | **0.376** |

### What we learned about the leaderboard

![Best public score over time and the private score of the same submission](docs/assets/score_progression.png)

- Between 10 October and 13 December our best public score rose from 0.440 to 0.535. The private score of those same submissions rose only from 0.364 to 0.369. XFU, submitted a day later, tied the public best and scored 0.376.
- Our best private submission was XC1 (0.379). We rejected it because its public score was 0.526. Silver needed about 0.381.
- All eight rank-1 rules we compared in the last week looked positive offline. Five of them improved the private score, while five lowered the public score.

The [experiment log](docs/EXPERIMENTS.md) covers all nine phases, including the ideas that failed.

## Navigating this repo

| Path | Contents |
|---|---|
| [docs/EXPERIMENTS.md](docs/EXPERIMENTS.md) | Every submission by phase: question, findings, scores |
| [docs/submissions.csv](docs/submissions.csv) | The same scores as data |
| [experiment/XFU.ipynb](experiment/XFU.ipynb), [XF3.ipynb](experiment/XF3.ipynb) | The two final notebooks, as submitted |
| `experiment/<ID>.ipynb`, `sources_<ID>.json` | Notebooks for other experiments, with the Kaggle datasets each one needs |
| `experiment/runs/` | Run logs, offline evaluations and findings |
| [work/fiora/](work/fiora) | FIORA rules: scoring, offline evaluation, notebook builder, tests |
| [work/isdb/](work/isdb), [work/isdbw/](work/isdbw) | ISDB rule and the predicted-spectrum library builder |
| [work/abcv/](work/abcv) | Offline test set, with rules frozen before the confirmation run |
| [work/analog_r4/](work/analog_r4) | Training code for our analog ranker |
| [work/ticv/](work/ticv), [work/xfp/](work/xfp), [work/xce/](work/xce) | Later rules: timsTOF ICEBERG, polarity and energy groups, rejected ideas |
| [work/tools/](work/tools) | Helpers to push, check and submit Kaggle notebooks |

## Reproducing the final submission

1. Upload [experiment/XFU.ipynb](experiment/XFU.ipynb) to Kaggle.
2. Attach the competition data and every dataset and notebook output listed in [experiment/sources_XFU.json](experiment/sources_XFU.json).
3. Use a T4 GPU with the internet off, then submit to the competition.

Please note:

- A normal run finishes in about a minute and writes placeholder answers. The full pipeline runs only when Kaggle scores the notebook, which took about 7–8 hours for us.
- The visible `test.parquet` is a sample of training spectra, so the leaderboard score can only be reproduced through a Kaggle submission.
- One input, the notebook output `hosen42/casmi26-isdbw`, is currently private. [work/isdbw/build_isdbw.py](work/isdbw/build_isdbw.py) builds the notebook that creates it from the public ISDB package.

To rebuild the figures and the experiment log from the CSV:

```bash
python docs/build_figures.py
python docs/build_experiments.py
```

## Not in this repo

- Competition data and third-party datasets, which must be downloaded from Kaggle
- Model weights, except small files embedded in the notebooks
- Large run outputs such as `.npz`, `.npy` and `.parquet` files

## Data and models

| Component | Source | Licence |
|---|---|---|
| FIORA OS v1.0.0 | [BAMeScience/fiora](https://github.com/BAMeScience/fiora), weights trained on MSnLib | MIT; MSnLib CC BY 4.0 |
| ISDB v5 predicted spectra (CFM-ID 4) | [Zenodo 14887271](https://zenodo.org/records/14887271) | CC BY 4.0 |
| ICEBERG, GLACIER | ms-pred, packaged by ahmedberatozer | MIT |
| Neural scorers V7, V9, V10, V11 | jnliang on Kaggle | CC0 |
| Other pipeline datasets | Listed in [sources_XFU.json](experiment/sources_XFU.json) | See each Kaggle page |

The external library used in the pipeline drops the rows marked as NIST-derived. See [work/audit/PROVENANCE_XR5.md](work/audit/PROVENANCE_XR5.md) for the component audit.

## Credits

This solution builds on work shared openly by the CASMI 2026 community:

- **sanpier**: the [0.531 notebook](https://www.kaggle.com/code/sanpier/casmi26-lb-0-531-neural-rank-1-swap) we started from, and the public spectrum model
- **jnliang**: the V7, V9, V10 and V11 scorers and the 0.526 fusion notebook
- **omerfarukmerey**: [selective reranking](https://www.kaggle.com/code/omerfarukmerey/casmi26-lb-0-524-rerank-only-where-it-helps)
- **José Pedro Solano** and **dennis6886**: the [V66AG pipeline](https://www.kaggle.com/code/josepedrosolano/casmi26-v66ag) and analog channel
- **ahmedberatozer**, **ishankarnick**, **dmitriigluzdov**, **taeyangg4**, **samartalwar**, **popwenman**, **koushikrudra**, **kozykappa**, **jiyuhao1213**, **adityaraj0612**, **prvsiyan**, **megayak**, **n10705013**, **hemantkumarbk** and **hjyact**: models, libraries, data and ideas

Copyright in third-party notebooks and code kept here stays with their authors.
