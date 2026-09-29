# CASMI26 resource catalog

Catalog of public resources for the Kaggle competition **Enveda CASMI 2026 - Molecule ID From Mass Spectra** (slug `enveda-CASMI26-molecule-id-mass-spectra`, id 143318): predict ranked SMILES (top 25) from LC-MS/MS (timsTOF) spectra; code-only notebooks, internet off, 9 h limit; scored by MRR@25 on RDKit-tautomer-canonical InChIKey first block.

- File: `resources.csv` - 840 unique rows (deduplicated by URL), built 2026-09-27.
- Columns: category, name, url, type, size_or_scale, license, relevance (3 = directly usable in a CASMI notebook), how_to_use, notes.
- `notes = "downloaded"` marks Kaggle datasets already present in `external/datasets/` (owner__slug folders).
- Sources: Kaggle API (dataset search over ~130 queries, model search, competition notebook listing incl. data sources), GitHub API, Crossref/arXiv (DOIs verified), Zenodo and HuggingFace APIs, web search. URLs of databases/tools were checked for reachability; a few bot-blocked (403/406) or unreachable sites are flagged in notes.
- Sizes are Kaggle uncompressed totals where available. Licenses are as reported by the source; check per-record licenses (MassBank/MoNA/GNPS) and NC terms before use.

## Counts

| type | rows |
|---|---|
| kaggle_notebook | 241 |
| kaggle_dataset | 175 |
| github | 131 |
| paper | 121 |
| database | 74 |
| tool | 53 |
| other | 22 |
| kaggle_model | 13 |
| benchmark | 10 |

| relevance | rows |
|---|---|
| 3 | 99 |
| 2 | 224 |
| 1 | 517 |

| category | rows | relevance 3 |
|---|---|---|
| Competition notebooks (CASMI26) | 237 | 43 |
| Structure databases (candidate sources) | 49 | 3 |
| Tools & Python packages | 47 | 3 |
| Spectral libraries & spectra datasets | 31 | 6 |
| Kaggle: structure databases | 30 | 2 |
| GitHub: cheminformatics & ML libraries | 29 | 1 |
| CASMI26 Kaggle: candidate pools & fingerprints | 27 | 8 |
| Offline wheels & environment | 26 | 6 |
| Methods: spectrum-to-fingerprint & retrieval | 23 | 2 |
| CASMI26 Kaggle: model weights | 22 | 6 |
| GitHub: spectrum-to-structure models | 22 | 3 |
| Pretrained weights & model files | 21 | 2 |
| GitHub: spectral similarity & library search | 16 | 2 |
| Methods: forward spectrum prediction / in-silico fragmentation | 16 | 0 |
| CASMI26 Kaggle: submission artifacts & ensembles | 15 | 1 |
| GitHub: datasets, libraries & benchmarks | 15 | 1 |
| GitHub: CASMI26 community repos | 14 | 0 |
| Methods: de novo structure generation | 14 | 0 |
| Competition & challenge context | 13 | 1 |
| Kaggle models | 13 | 1 |
| Methods: spectral similarity & library search | 13 | 2 |
| CASMI26 Kaggle: spectral libraries & indices | 12 | 1 |
| GitHub: formula, classification & NP annotation | 12 | 1 |
| GitHub: forward prediction & in-silico fragmentation | 12 | 0 |
| GitHub: MS data I/O & timsTOF | 11 | 0 |
| Spectral libraries (papers) | 11 | 0 |
| Kaggle: mass spectra & metabolomics datasets | 10 | 0 |
| Methods: compound classes, networking & NP annotation | 10 | 0 |
| Structure databases (papers) | 10 | 0 |
| CASMI26 Kaggle: reference tables & misc | 9 | 0 |
| CASMI26 Kaggle: code bundles | 8 | 0 |
| CASMI26 Kaggle: ranker training features | 7 | 2 |
| Cheminformatics: identifiers, standardization & fingerprints | 6 | 1 |
| Kaggle: chemistry language models | 5 | 0 |
| Methods: molecular formula & adduct annotation | 5 | 0 |
| Benchmarks & evaluation | 4 | 1 |
| Kaggle datasets referenced by notebooks (non-chemistry) | 4 | 0 |
| Kaggle notebooks referenced as inputs | 4 | 0 |
| MS data processing software (papers) | 4 | 0 |
| Candidate expansion (biotransformation / metabolism) | 3 | 0 |

Downloaded locally: 51 rows.

## Top 40 most relevant resources

1. [Enveda CASMI 2026 - Molecule ID From Mass Spectra (competition page)](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra) - `other` - Rules, data and metric (MRR@25 on tautomer-canonical InChIKey14).
2. [COCONUT 2.0 candidates + fingerprints (CASMI26) (prvsiyan/coconut-casmi26-candidates)](https://www.kaggle.com/datasets/prvsiyan/coconut-casmi26-candidates) - `kaggle_dataset` *(downloaded)* - COCONUT 2.0 candidates + 6,930-bit fingerprints + masses; the backbone Class 2/3 pool of most public notebooks.
3. [CASMI26 fingerprint models (single + merged) (prvsiyan/casmi26-fp-models-v2)](https://www.kaggle.com/datasets/prvsiyan/casmi26-fp-models-v2) - `kaggle_dataset` *(downloaded)* - Spectrum->fingerprint transformer checkpoints used by ~90 public notebooks.
4. [CASMI26 fingerprint models v6 ensemble (prvsiyan/casmi26-fp-models-v6)](https://www.kaggle.com/datasets/prvsiyan/casmi26-fp-models-v6) - `kaggle_dataset` *(downloaded)* - Newer spectrum->fingerprint ensemble (v6).
5. [CASMI26 ranker training features (public) (prvsiyan/casmi26-ranker-features)](https://www.kaggle.com/datasets/prvsiyan/casmi26-ranker-features) - `kaggle_dataset` *(downloaded)* - Precomputed candidate features to train a LightGBM re-ranker.
6. [CASMI26 Simulated Ranker Rows (megayak/casmi26-simulated-ranker-rows)](https://www.kaggle.com/datasets/megayak/casmi26-simulated-ranker-rows) - `kaggle_dataset` *(downloaded)* - Extra simulated ranker rows for Class-2/3-like conditions.
7. [ChEBI + LIPID MAPS candidates for CASMI26 (prvsiyan/chebi-lipidmaps-casmi26)](https://www.kaggle.com/datasets/prvsiyan/chebi-lipidmaps-casmi26) - `kaggle_dataset` *(downloaded)* - ChEBI + LIPID MAPS candidate extension (same fingerprint layout).
8. [rdkit 2026.3.3 wheel (metric/rdkit-2026-3-3-wheel)](https://www.kaggle.com/datasets/metric/rdkit-2026-3-3-wheel) - `kaggle_dataset` *(downloaded)* - RDKit 2026.3.3 offline wheel matching the metric environment.
9. [CASMI 2026: Scoring Keys & Contamination Map (kitopl/casmi-2026-scoring-keys-and-contamination-map)](https://www.kaggle.com/datasets/kitopl/casmi-2026-scoring-keys-and-contamination-map) - `kaggle_dataset` *(downloaded)* - Metric-exact InChIKey14 keys + library-overlap map for honest validation.
10. [CASMI26: COCONUT scorer keys (RDKit 2026.03.3) (dariushafshar/casmi26-coconut-scorer-keys-rdkit-2026-03-3)](https://www.kaggle.com/datasets/dariushafshar/casmi26-coconut-scorer-keys-rdkit-2026-03-3) - `kaggle_dataset` *(downloaded)* - COCONUT keyed exactly like the scorer (tautomer-canonical InChIKey14).
11. [CASMI 2026: Candidate Pool & Fingerprints (kitopl/casmi-2026-candidate-pool-fingerprints)](https://www.kaggle.com/datasets/kitopl/casmi-2026-candidate-pool-fingerprints) - `kaggle_dataset` - 706k NPs keyed by scoring key, mass-sorted and pre-fingerprinted.
12. [CASMI26 PubChemLite CC0 Candidate Fingerprints (franciscoangulo/casmi26-pubchemlite-cc0-candidate-fingerprints)](https://www.kaggle.com/datasets/franciscoangulo/casmi26-pubchemlite-cc0-candidate-fingerprints) - `kaggle_dataset` *(downloaded)* - 386k PubChemLite candidates absent from COCONUT, fingerprinted.
13. [PubChem NP-formula mass index (prvsiyan/pubchem-npformula-massindex)](https://www.kaggle.com/datasets/prvsiyan/pubchem-npformula-massindex) - `kaggle_dataset` *(downloaded)* - PubChem NP-formula mass index (Class 2 tier behind COCONUT).
14. [casmi26-artifacts (casua132/casmi26-artifacts)](https://www.kaggle.com/datasets/casua132/casmi26-artifacts) - `kaggle_dataset` - Sparse index over 2.54M train spectra + neutral-mass index + 726k-compound DB.
15. [CASMI26 MIST + msbuddy reproducibility assets (franciscoangulo/casmi26-mist-msbuddy-assets)](https://www.kaggle.com/datasets/franciscoangulo/casmi26-mist-msbuddy-assets) - `kaggle_dataset` *(downloaded)* - Offline MIST fingerprints + msbuddy formula annotation assets.
16. [CASMI26 DreaMS (smhbrolikefr/casmi26-dreams)](https://www.kaggle.com/datasets/smhbrolikefr/casmi26-dreams) - `kaggle_dataset` - DreaMS source + pretrained weights packaged for offline CASMI26 use.
17. [skarin/dreams](https://www.kaggle.com/models/skarin/dreams) - `kaggle_model` - DreaMS weights as a Kaggle Model (attach directly).
18. [CASMI26 Open Model and Candidate Resources (dmitriigluzdov/casmi26-open-model-and-candidate-resources)](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-open-model-and-candidate-resources) - `kaggle_dataset` *(downloaded)* - Reproducibility bundle (pools, weights, ranker rows, RDKit) for a 0.341 notebook.
19. [COCONUT Natural Products DB (Sept 2026) (pri2si17/coconut-natural-products-2026-09)](https://www.kaggle.com/datasets/pri2si17/coconut-natural-products-2026-09) - `kaggle_dataset` - Fresh COCONUT Sept-2026 csv_lite export (CC0) to rebuild your own pool.
20. [CASMI26 ISDB Predicted Spectra (n10705013/casmi26-isdb-predicted-spectra)](https://www.kaggle.com/datasets/n10705013/casmi26-isdb-predicted-spectra) - `kaggle_dataset` - CFM-ID 4 predicted spectra (ISDB) to score Class 2 candidates lacking reference spectra.
21. [casmi26-v4f-inference](https://www.kaggle.com/code/ahmedberatozer/casmi26-v4f-inference) - `kaggle_notebook` - Top public notebook (LB 0.362).
22. [CASMI 26: EDA, Search, Model](https://www.kaggle.com/code/dmitriigluzdov/casmi-26-eda-search-model) - `kaggle_notebook` - Well-documented EDA + search + model notebook (LB 0.341).
23. [Enveda CASMI 2026](https://www.kaggle.com/code/evgendvorkin/enveda-casmi-2026) - `kaggle_notebook` - Most-forked two-ranker pipeline family (LB 0.342).
24. [Enveda CASMI 2026 - Fast Spectral Cosine Baseline](https://www.kaggle.com/code/haideptry/enveda-casmi-2026-fast-spectral-cosine-baseline) - `kaggle_notebook` - Most-viewed strong baseline (LB 0.339).
25. [Analog Propagation - CASMI 2026 baseline](https://www.kaggle.com/code/prvsiyan/analog-propagation-casmi-2026-baseline) - `kaggle_notebook` - Analog-propagation baseline by the author of the core datasets (LB 0.335).
26. [MassSpecGym dataset (HuggingFace)](https://huggingface.co/datasets/roman-bushuiev/MassSpecGym) - `benchmark` - MassSpecGym data + candidate sets for pretraining/validating retrieval and de novo models.
27. [pluskal-lab/MassSpecGym](https://github.com/pluskal-lab/MassSpecGym) - `github` - MassSpecGym code: loaders, metrics, retrieval and de novo baselines.
28. [DreaMS pre-trained model weights (Zenodo 10997887)](https://zenodo.org/records/10997887) - `other` - DreaMS pretrained weights (Zenodo).
29. [samgoldman97/mist](https://github.com/samgoldman97/mist) - `github` - MIST spectrum->fingerprint model code.
30. [YuanyueLi/MSEntropy](https://github.com/YuanyueLi/MSEntropy) - `github` - ms_entropy: entropy similarity + Flash entropy search for Class 1 library matching.
31. [Spectral entropy outperforms MS/MS dot product similarity (Li et al. 2021)](https://doi.org/10.1038/s41592-021-01331-z) - `paper` - Spectral entropy paper (why entropy beats cosine).
32. [Flash entropy search to query all mass spectral libraries in real time (Li & Fiehn 2023)](https://doi.org/10.1038/s41592-023-02012-9) - `paper` - Flash entropy search paper (search millions of spectra fast).
33. [matchms/matchms](https://github.com/matchms/matchms) - `github` - Spectrum cleaning/harmonization and cosine/modified-cosine scoring.
34. [Philipbear/msbuddy](https://github.com/Philipbear/msbuddy) - `github` - Formula annotation to constrain candidate masses/formulas.
35. [RDKit MolStandardize (TautomerEnumerator) documentation](https://www.rdkit.org/docs/source/rdkit.Chem.MolStandardize.rdMolStandardize.html) - `tool` - RDKit TautomerEnumerator: canonicalize exactly like the metric before deduplicating candidates.
36. [COCONUT 2.0 downloads (CSV/SDF/DB dumps)](https://coconut.naturalproducts.net/download) - `database` - Official COCONUT 2.0 dumps (CC0).
37. [PubChemLite for Exposomics (Zenodo 22953038, 2026-09-25 release)](https://zenodo.org/records/22953038) - `database` - PubChemLite for Exposomics, 2026-09-25 release (Class 2 pool with annotation priors).
38. [MSnLib spectral libraries (Zenodo 21105617)](https://zenodo.org/records/21105617) - `database` - MSnLib open MS2/MSn library of NP/bioactive standards.
39. [GNPS spectral library downloads (GNPS2 external)](https://external.gnps2.org/gnpslibrary) - `database` - GNPS public spectral libraries (NP-rich) for extra references.
40. [MassBank/MassBank-data](https://github.com/MassBank/MassBank-data) - `github` - Open MassBank records (versioned releases).

## Notes on use

- Everything must run offline: attach Kaggle datasets/models as notebook inputs; for GitHub/Zenodo/HF assets, download beforehand and upload them as your own Kaggle dataset (respect licenses).
- Always key candidates with the metric recipe (RDKit TautomerEnumerator.Canonicalize -> InChIKey -> first 14 chars) and deduplicate before filling the 25 slots.
- Class 1: library search over train (+ cleaned MassBank/MoNA/GNPS/MSnLib) with entropy/modified cosine. Class 2: mass/formula-filtered COCONUT/PubChemLite/ChEBI/LIPID MAPS pools ranked by predicted fingerprints (+ ISDB/forward models). Class 3: analog propagation, biotransformation expansion, de novo generators (DiffMS, MADGEN, MS-BART, FlowMS).
- External public libraries may overlap competition train/test; use the contamination map (kitopl) to keep validation honest.
