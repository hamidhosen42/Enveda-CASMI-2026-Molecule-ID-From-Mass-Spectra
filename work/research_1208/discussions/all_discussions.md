# All discussions (214 topics, 537 comments), newest first


---

## [765989] Clarification on Eligibility of Public Notebook Assets (ICEBERG, GLACIER, analog_ranker3)

Ahmad Abdul Aziz · posted 2026-12-08 10:33 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765989

Hi organizers,

Before finalizing our submissions, could you please clarify the eligibility of the following pretrained assets commonly used in public notebooks under the competition rules (specifically regarding non-NIST training data and reproducibility)?


casmi26-iceberg
casmi26-glacier
analog_ranker3.txt (and pretrained scorer weights attached to the public V66AG / 6-Scorer pipelines)

Thank you!


---

## [765986] External data & pretrained model disclosure — zhenruiweng (CASMI 2026)

Zhenrui.Weng · posted 2026-12-08 10:11 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765986

Dear organizers and community,

This is my external data and pretrained model disclosure for Enveda CASMI 2026 — Molecule ID From Mass Spectra, filed after the December 7 disclosure deadline that I missed (apologies for the delay).

1. Open-source pretrained models



Model
Source
License
Training data




ICEBERG 2.1 / GLACIER
coleygroup/ms-pred (github.com/coleygroup/ms-pred), checkpoints republished as Kaggle datasets ahmedberatozer/casmi26-iceberg / -glacier
MIT
MassSpecGym (no NIST / METLIN)


GLACIER variant, fine-tuned by me
My private Kaggle notebook, checkpoint derived from the above
MIT (upstream)
Competition train.parquet only — Enveda-180 timsTOF, ingest_lib != NIST, 0 NIST rows asserted in code


CASMI26 spectrum–structure scorers (v1 / x1full / v2 / v80)
Public Kaggle datasets sanpier/casmi-spectrum-model-v1, ishankarnick/casmi-scorer-x1full, bgunshui/casmi26-scorer-v2-model; notebook popwenman/casmi26-scorer-train-v80
as stated on each dataset card
Competition training spectra



These models are used only as candidate re-ranking signals. No LLM-generated structures are used in any submission.

2. External spectral libraries (non-NIST)

MassBank (harmonized) — samartalwar/casmi-2026-spectral-library-massbankharmonized (CC BY)
GNPS rebuilt spectral library — taeyangg4/casmi26-extlib-gnps-full (CC0)
Competition train.parquet spectra, including the Enveda-180 timsTOF acquisitions

All spectral overlay stages run with EXTLIB_NIST_CLEAN = True, which drops NIST-derived rows whenever a source_library field is present. No NIST, METLIN, or commercially licensed spectra are used.

3. Chemical structure catalogs (non-spectral)

COCONUT 2.0 (CC BY 4.0) — candidate pool
PubChem / PubChemLite (public downloads) — candidate pool
LOTUS (CC BY 4.0), ChEBI (CC BY 4.0), LIPID MAPS — candidate pool
Natural-product prior tables: dmitriigluzdov/casmi26-natural-product-knowledge-table, dmitriigluzdov/casmi26-natural-product-panel-benchmark, dmitriigluzdov/casmi26-pubchem-popularity-prior

4. Reproducible community assets

dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets — an attributed, byte-identical aggregation of public Kaggle datasets. My notebook reads only three folders from it: casmi26-v2-pool (candidate pool), casmi26-v3-models (FPNet), casmi26-v4b-models (mass/adduct helpers). Each of these is also published separately by the same author. The aggregation’s other folders are not used by my final pipeline.
Virtual natural-product tier: ishankarnick/casmi26-vt0, ishankarnick/casmi26-vtlp, ishankarnick/casmi26-vtpid
dmitriigluzdov/casmi26-fold-safe-fpnet, taeyangg4/casmi26-fr3to25-clean
RDKit wheel: metric/rdkit-2026-3-3-wheel (BSD-3-Clause); RDKit 2D depiction only

Every pipeline stage is code inside my own notebook (several helper modules are embedded in the notebook source as checksummed payloads). No unpublished intermediate product is required to reproduce my submission.

5. Compliance and reproducibility statement

No NIST-, METLIN-, or commercially licensed spectra are used anywhere in the solution.
No test-set answer lookup: predictions are computed from the test spectra; the visible test.parquet is used as input, not as an answer key.
No hard-coded molecule_id → SMILES mapping is used.
All external assets are public Kaggle datasets or public repositories with stated licenses, equally accessible to every participant.
The complete inference code and the fine-tuned checkpoint can be shared with the organizers on request.

Happy to provide any further detail the organizers need.


---

## [765915] External Data & Pretrained Model Disclosure - [TsingyuL]

jinanzhi · posted 2026-12-08 02:58 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765915

In accordance with the competition rules regarding external data and pretrained models, we are disclosing all publicly available external datasets, libraries, and pretrained model weights used in our training and inference pipelines:

1. Public Natural Product & Chemical Databases

COCONUT (COlleCtion of Open Natural prodUcTs) — used for same-formula natural-product isomer candidate pools and negative sampling.
LOTUS (Natural Products Occurrence Database) — used for same-formula natural-product isomer candidate pools and negative sampling.
PubChem / PubChemLite (including public Kaggle PubChem Popularity Prior & catalogue datasets).
Public Spectral Libraries (GNPS, MassBank, MoNA / RIKEN, MassSpecGym, and the public Kaggle CASMI 2026 Spectral Library & CASMI26 extlib rebuilt from GNPS datasets).

2. Publicly Shared Kaggle Datasets, Virtual Libraries & Pretrained Models
All pretrained weights and auxiliary datasets below are publicly available on Kaggle under the Enveda CASMI 2026 competition:


casmi26-iceberg (ICEBERG forward MS/MS model)
casmi26-glacier (GLACIER forward MS/MS model)
CASMI26 Virtual Natural-Product Library & CASMI26 Virtual Tier (Parent Structures & Learned Priors)
CASMI26 Fold-Safe FPNet, CASMI26 Public Models and Candidates, CASMI26 Natural Product Knowledge Base & Panel B
CASMI26 Catalogue Experiment A, CASMI26 FR 3-25 reranker
Public scoring models: casmi_spectrum_model_v1, CASMI26 scorer v2 model, CASMI26 Scorer V7 CrossPhys, CASMI26 Scorer V7-XInst, CASMI26 scorer-v9-fwdfrag, CASMI26 Scorer V10 FwdFrag, CASMI26 Scorer V11 MultiSpec, CASMI26 Spectrum-Structure Scorer, and CASMI26 scorer train v80
Offline utility wheel: rdkit 2026.3.3 wheel

All additional feature engineering, pure-physics rankers (LightGBM / CatBoost), and post-processing pipelines are trained exclusively on the competition train.parquet and the publicly available sources listed above.


---

## [765910] External Data & Pretrained Model Disclosure: team vumaniacom

VUMANIAcom · posted 2026-12-08 02:25 · last comment None · votes -3 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765910

Hi @davidhealeyenveda @mariekillian, this is the external data and pretrained model disclosure for team vumaniacom (Enveda CASMI 2026).

Summary


We use no NIST spectra and have trained no model on NIST data ourselves.
One upstream source is trained on NIST: the public ICEBERG PubChem atlas (predicted spectra, https://iceberg-ms.mit.edu, no login). The hosts allowed it as a spectral library and as training data in topic 745134 (Oct 14, Oct 28 and Nov 17 answers), provided the retrieval code is included. Three of our scorers (section 1) are trained on atlas spectra we fetched with atlas_fetch.py (repository below).
Every model with our own weights is trained by our code on train.parquet and, for those three scorers, on atlas spectra.
This disclosure covers the submissions built from our own pipeline (section 1).

1. Our own pipeline (kernels k01-k10, repository casmi26-scratch)
Inputs of the last notebook (k09, vumaniacom/casmi26-scratch-k09):


train.parquet (library search) and metric/rdkit-2026-3-3-wheel.
casmi26-scratch-assets: scorer e2.pt trained on train.parquet only; natural-product table from the COCONUT CSV dump of Dec 2026 and the LOTUS frozen set of 2026-04-13 (both CC0).
casmi26-scratch-w-bigsim: scorer trained on train.parquet plus predicted ICEBERG-atlas spectra of PubChem structures (November fetch).
casmi26-scratch-xs: scorers s4 and s6a, trained on train.parquet plus predicted atlas spectra we fetched on Dec 6 (1,600 molecular formulas, at most 800 structures per formula, [M+H]+).
casmi26-scratch-fwd3: three structure-to-spectrum models trained on the training split of train.parquet.
casmi26-scratch-pubchem: PubChem Compound Extras (CID-InChI-Key, CID-Mass, CID-SMILES, CID-Parent, CID-PMID), downloaded 2026-12-05, md5 checked; public domain.
casmi26-scratch-syn: counts of distinct PubChem synonym strings per 2D skeleton (PubChem CID-Synonym).
casmi26-scratch-bc, casmi26-scratch-e1: structures generated by our own 1- and 2-edit derivatisation of train.parquet and COCONUT/LOTUS structures. No spectra.
The k01-k10 notebooks mount no third-party model weights.

2. Other public data we downloaded for experiments
COCONUT, LOTUS, NPAtlas v2024_09 (CC BY-NC 4.0), PubChemLite, ChEBI, LIPID MAPS, ChEMBL 37, Rhea, FooDB, MassBank 2026.03, MoNA LC-MS/MS export, GNPS ALL_GNPS_NO_PROPOGATED.mgf, MassSpecGym, ISDB-UNPD, MARINA-DB (CC BY-NC 4.0; not used in any submission), MSnLib v8, BindingDB, SwissLipids, EPA CompTox. Public checkpoints we downloaded and used in experiments: ICEBERG 2.1, GLACIER, DreaMS, MassSpecGym checkpoints (MIT), JESTR, MIST.

3. Reproducibility
Training and build code for every file with our own weights is in the repository casmi26-scratch, with commit hashes in each notebook's build record and a run list with data, seed and date.


---

## [765886] External Data & Pretrained Model Disclosure — Bharath Varma (bharath111l)

Bharath Varma · posted 2026-12-07 23:41 · last comment None · votes -4 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765886

Following the host's external data guidance (discussion 750330 and the host replies on reproducibility), this lists every external dataset, pretrained model and public notebook used by our final-candidate submissions.

Pipeline. All our final candidates are versions of the public notebook sanpier/casmi26-lb-0-531-neural-rank-1-swap (https://www.kaggle.com/code/sanpier/casmi26-lb-0-531-neural-rank-1-swap). Lineage: josepedrosolano V66AG → dennis6886 V66AG reproduction → kozykappa formula-consensus overlay + ICEBERG/GLACIER fusion → omerfarukmerey STRAT → jnliang e160 six-scorer fusion → analog neighbours 12 → sanpier neural rank-1 swap. Our changes are code-only (rank-1 swap settings, a weak-list guard, the fusion rank-1 lock). We add no new data, spectra or model weights.

Attached Kaggle datasets (used as published by their authors)


https://www.kaggle.com/datasets/samartalwar/casmi-2026-spectral-library-massbankharmonized
https://www.kaggle.com/datasets/sanpier/casmi-spectrum-model-v1
https://www.kaggle.com/datasets/sanpier/catalogue-experiment-saner
https://www.kaggle.com/datasets/taeyangg4/casmi26-extlib-gnps-full
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-fold-safe-fpnet
https://www.kaggle.com/datasets/taeyangg4/casmi26-fr3to25-clean
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-knowledge-table
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-panel-benchmark
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-pubchem-popularity-prior
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets
https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v10-fwdfrag
https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v11-isomercross
https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v9-fwdfrag
https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v7-crossphys
https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v7-xinst
https://www.kaggle.com/datasets/bgunshui/casmi26-scorer-v2-model
https://www.kaggle.com/datasets/ishankarnick/casmi-scorer-x1full
https://www.kaggle.com/datasets/ishankarnick/casmi26-vt0
https://www.kaggle.com/datasets/ishankarnick/casmi26-vtlp
https://www.kaggle.com/datasets/ishankarnick/casmi26-vtpid
https://www.kaggle.com/datasets/ahmedberatozer/casmi26-iceberg (ICEBERG 2.1 MassSpecGym checkpoint, coleygroup/ms-pred, MIT)
https://www.kaggle.com/datasets/ahmedberatozer/casmi26-glacier (GLACIER MassSpecGym checkpoint, coleygroup/ms-pred, MIT)
https://www.kaggle.com/datasets/metric/rdkit-2026-3-3-wheel

Attached notebook output


https://www.kaggle.com/code/popwenman/casmi26-scorer-train-v80 (scorer trained on the official train.parquet)

Embedded in the notebook code


V66AG analog-channel code and LightGBM weights from the public output of https://www.kaggle.com/code/josepedrosolano/casmi26-v66ag, as packaged in dennis6886's public reproduction.

Not added by us: no NIST (any version), METLIN, mzCloud, Wiley or other proprietary library. Third-party artifacts above are used unchanged; their provenance is as documented by their authors.


---

## [765883] External data and pretrained models used (mikemordetsky)

Mike Mordetsky · posted 2026-12-07 23:20 · last comment None · votes -4 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765883

Several teams are posting what their submissions use before the December 7 deadline, so here is my list.

No NIST data, NIST spectra, or NIST-derived weights are used anywhere in my training or inference.

1. Public notebooks
My submissions build on the public V66AG line of notebooks, run with their public inputs unchanged: omerfarukmerey's "Rerank only where it helps" (0.524); kozykappa's "6-Scorer Fusion + Analog N12" (0.527), which uses jnliang's six-scorer cell; banany338's public variant of that notebook; and the neutral-loss consistency cell from panyizhouhahaha's public notebook. Thank you to those authors and to everyone they credit.

2. Public Kaggle datasets those notebooks mount

samartalwar/casmi-2026-spectral-library-massbankharmonized
sanpier/casmi-spectrum-model-v1
sanpier/catalogue-experiment-saner
taeyangg4/casmi26-extlib-gnps-full
taeyangg4/casmi26-fr3to25-clean
dmitriigluzdov/casmi26-fold-safe-fpnet
dmitriigluzdov/casmi26-natural-product-knowledge-table
dmitriigluzdov/casmi26-natural-product-panel-benchmark
dmitriigluzdov/casmi26-pubchem-popularity-prior
dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets
bgunshui/casmi26-scorer-v2-model
ishankarnick/casmi-scorer-x1full
ishankarnick/casmi26-vt0
ishankarnick/casmi26-vtlp
ishankarnick/casmi26-vtpid
ahmedberatozer/casmi26-glacier
ahmedberatozer/casmi26-iceberg
jnliang/casmi26-scorer-v7-xinst
jnliang/casmi26-scorer-v7-crossphys
jnliang/casmi26-scorer-v9-fwdfrag
jnliang/casmi26-scorer-v10-fwdfrag
jnliang/casmi26-scorer-v11-isomercross
metric/rdkit-2026-3-3-wheel
the output of the public notebook popwenman/casmi26-scorer-train-v80

I did not build these files, and I rely on their authors' descriptions of how they were made.

3. My own additions
A final submission may also include any of these:


V10 and V9 forward-fragmentation scorer weights trained by me on the competition's train.parquet only, using jnliang's published CC0 kit code (model, features, and loss) with my own data preparation and training loop. These replace the matching public weight files.
A negative-mode forward model trained by me on the competition's train.parquet only, using the public ms-pred code (MIT license).
The official MIST checkpoint (MIT license, Zenodo record 23303289), used unchanged.
A candidate generator of my own that edits structures from the competition's train.parquet with reaction rules. The rules are ones I wrote, and may also include the MetaCyc generalized reaction rules from the public MINE-Database repository (tyo-nu, MIT license).
The public DualLGD structure generator (code under MIT license; checkpoints from Zenodo record 20281201, CC BY), used unchanged.

Training code and settings for anything of mine that reaches a final submission are available to the hosts on request.


---

## [765880]  External Data & Pretrained Model Disclosure

Bik War · posted 2026-12-07 23:00 · last comment None · votes -4 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765880

In compliance with the competition rules and Host rulings (discussions 750330, 761105, 765066), below are all external datasets, open
   chemical databases, open MS/MS spectral libraries, and public pretrained models that are or may be used in our final submissions.
   ## Compliance Summary


All resources are open-license (CC0 1.0, CC BY 4.0, CC BY-SA 3.0, CC BY-NC 4.0 per Host ruling 750330, MIT, Apache-2.0, Public Domain).
Strictly excluded: NIST (any version, including NIST20/23 and NIST-trained weights), METLIN, mzCloud, Wiley, DrugBank, MarinLit,
HMDB/YMDB/ECMDB, and DEREPLICATOR_IDENTIFIED_LIBRARY.


## 1. Open MS/MS Spectral Libraries (Strictly NIST-Free)


Enveda-180 (Zenodo open release, host-permitted, incl.
https://www.kaggle.com/datasets/aryanawasthiteykik/casmi26-e180-not-in-train)
MassBank (https://massbank.eu/, incl. MassBank 2026.11 https://zenodo.org/records/24082491,
https://www.kaggle.com/datasets/samartalwar/casmi-2026-spectral-library-massbankharmonized,
https://www.kaggle.com/datasets/develuse/casmi26-own-extclean-primary, NIST/Wiley excluded)
GNPS / GNPS-MULTIPLEX / GNPS Community CC0 / GNPS timsTOF & REFRAME (https://external.gnps2.org/gnpslibrary, incl.
https://www.kaggle.com/datasets/taeyangg4/casmi26-extlib-gnps-full,
https://www.kaggle.com/datasets/aryanawasthiteykik/casmi26-gnps-community-cc0,
https://www.kaggle.com/datasets/develuse/casmi26-own-extclean-primary, NIST/DEREPLICATOR excluded)
MSnLib v7 & v8 (CC BY 4.0, https://zenodo.org/records/23494858, incl. https://www.kaggle.com/datasets/giamyy/msnlib-ms,
NIST/DrugBank/METLIN/Wiley excluded)
MassSpecGym (MIT, https://huggingface.co/datasets/roman-bushuiev/MassSpecGym)
MoNA (MassBank of North America) open subset (CC0/CC BY only; NIST/METLIN/Wiley/proprietary excluded)
TIMS-Bench (CC BY 4.0, https://zenodo.org/records/20816379, NIST SRM spike-in file excluded)
ISDB-LOTUS v5.0.0 (CFM-ID 4 in-silico spectra for LOTUS, CC BY 4.0 — prospective, contingent on Host confirmation)
## 2. Open Chemical Structure Databases, Candidate Pools & Priors
PubChem / PubChem Open Bulk FTP / PubChemLite for Exposomics (Public Domain / CC BY 4.0,
https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/, https://zenodo.org/records/22953038,
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-pubchem-popularity-prior)
COCONUT 2.0 (CC0 1.0, https://coconut.naturalproducts.net, incl.
https://www.kaggle.com/datasets/christianakenyeres/coconut-external-pool,
https://www.kaggle.com/datasets/prvsiyan/coconut-casmi26-candidates)
LOTUS Natural Products (CC0 1.0 / CC BY 4.0, https://zenodo.org/records/19360665, incl.
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-knowledge-table,
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-panel-benchmark,
https://www.kaggle.com/datasets/qwertykeypadapple/casmi26-lotus-candidates)
NPAtlas v2024_09 (CC BY-NC 4.0, https://www.npatlas.org/download, permitted per Host ruling 750330)
ChEBI (CC BY 4.0, https://www.ebi.ac.uk/chebi) & LIPID MAPS (LMSD) (CC0 / CC BY 4.0, https://www.lipidmaps.org, incl.
https://www.kaggle.com/datasets/nawapbastola/casmi26-b4plus-banks)
ChEMBL 37 (CC BY-SA 3.0, https://www.ebi.ac.uk/chembl/), BindingDB (CC BY 4.0 / CC BY-SA 3.0, https://www.bindingdb.org),
ZINC20 (https://zinc20.docking.org), SwissLipids (CC BY 4.0, HMDB excluded), Rhea Reaction Knowledgebase (CC BY 4.0,
https://www.rhea-db.org), EPA CompTox DSSTox (CC BY 4.0), Wikidata Compounds (CC0 1.0), Edible Plant Metabolites MasterTable
(https://zenodo.org/records/7860346, CC BY 4.0), Blood Exposome DB (https://zenodo.org/records/3564602, CC BY 4.0), Phytochemical
Identities (https://zenodo.org/records/21888225, CC BY 4.0)
Virtual Natural Products & Utilities: ishankarnick/casmi26-vt0, ishankarnick/casmi26-vtlp, ishankarnick/casmi26-vtpid,
sanpier/catalogue-experiment-saner, metric/rdkit-2026-3-3-wheel
## 3. Public Pretrained Models & Pipeline Assets (All NIST-Free)
ICEBERG 2.1 & GLACIER (https://github.com/coleygroup/ms-pred, MIT MassSpecGym checkpoints per Host ruling 761105;
ahmedberatozer/casmi26-iceberg, ahmedberatozer/casmi26-glacier)
FIORA OS v1.0.0 (MIT, MSnLib v7 only, ahmedberatozer/casmi26-fiora-os-v1)
DreaMS (https://github.com/pluskal-lab/DreaMS, MIT self-supervised GNPS/MassIVE checkpoint)
MS2DeepScore (https://github.com/matchms/ms2deepscore, Apache-2.0) & Spec2Vec (https://github.com/iomega/spec2vec,
Apache-2.0)
MIST, CFM-ID 4, JESTR, GLMR, DiffMS, MADGEN (open-source NIST-free / MassSpecGym / NPLIB1 checkpoints only)
NPClassifier (https://github.com/mwang87/NPClassifier, MIT) & open molecular encoders (ChemBERTa / MolFormer / Uni-Mol /
Chemprop, MIT/Apache-2.0)
Public competition checkpoints & pipelines: sanpier/casmi-spectrum-model-v1, popwenman/casmi26-scorer-train-v80,
ishankarnick/casmi-scorer-x1full, taeyangg4/casmi26-fr3to25-clean, dmitriigluzdov/casmi26-fold-safe-fpnet,
dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, bgunshui/casmi26-scorer-v2-model, bgunshui/casmi26-scorer-v8-model,
youyouwou/casmi26-v9large-bundle, youyouwou/casmi26-v9np-bundle, odyssey189/casmi26-c-derrf-pack-d1ld2-v1, and
jnliang/casmi26-scorer-v7-xinst, -v7-crossphys, -v9-fwdfrag, -v10-fwdfrag, -v11-isomercross (CC0-1.0).
## 4. Private Team-Trained Models & Bundles (Strictly NIST-Free)
Private team dataset bundle: bikwar/casmi26-set-transformer-bundle (contains only our team-trained checkpoints, code, and derived
indices built exclusively from official train.parquet + the NIST-free open sources listed above).
Models trained from scratch or fine-tuned exclusively on official train.parquet + permitted NIST-free external datasets listed above:
FLARE-GNN (2D Graphormer + Peak-to-Atom Cross-Attention)
QK-Norm Multi-Spectrum Set Transformer
Mol2Spec Forward FP & Graph Spectrum Simulators
timsTOF-fine-tuned GLACIER / ICEBERG (from MIT MassSpecGym checkpoints)
Out-of-fold LambdaRank / GBDT meta-stackers and Numba Class-1 spectral retrieval indices


---

## [765814] External Data & Pretrained Models Disclosure

Mohmed Hafez · posted 2026-12-07 18:17 · last comment None · votes -4 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765814

External Data & Pretrained Models Disclosure (Updated)

Following the host guidance in #750330, we disclose every external resource used in our submissions so far (submissions 1-5) as well as additional publicly available, host-permitted resources disclosed for evaluation and potential inclusion in our final submissions.

Competition data: the official train.parquet / test.parquet only. No NIST (any version), METLIN, mzCloud, Wiley, HMDB, DrugBank, or NIST-derived weights.


External datasets and models used in submissions 1-5 (public on Kaggle):


metric/rdkit-2026-3-3-wheel: official-metric RDKit 2026.03.3 wheel (BSD-3).
kitopl/casmi-2026-candidate-pool-fingerprints: COCONUT-based candidate pool (pool.parquet; COCONUT is CC0).
franciscoangulo/casmi26-pubchemlite-cc0-candidate-fingerprints: PubChemLite candidate structures (CC0).
hemantkumarbk/isdb-np-insilico-msms-library: ISDB-NP in-silico MS/MS for LOTUS structures (CFM-ID 4 generated; host-approved in #743774; CC BY 4.0).
dmitriigluzdov/casmi26-pubchem-popularity-prior: PubChem popularity / documentation counts (Public Domain) plus a copy of the PubChem mass-sorted structure tier (ahmedberatozer/casmi26-pubchem-tier; NCBI PubChem public data; NPAtlas bit excluded).
dmitriigluzdov/casmi26-fold-safe-fpnet: fingerprint-network checkpoints trained on official train.parquet only, with Apache-2.0 training code in the dataset.
dmitriigluzdov/casmi26-identity-disjoint-validation-folds: structure-to-fold table built from train.parquet (validation only).
ahmedberatozer/casmi26-v3-models: model code (casmi/fpnet.py, casmi/chem.py, casmi/frag.py; MIT).


Additional public datasets and pretrained models disclosed for evaluation and potential inclusion in final submissions (all publicly available, non-NIST, and subject to license and training-code verification before use):


Open chemical catalogs: LOTUS frozen 2026-04-13 (Zenodo 19360665, CC BY 4.0), ChEBI structures.tsv (CC BY 4.0), LIPID MAPS LMSD (CC0).
Open experimental spectral libraries: GNPS open CC0 libraries (e.g., taeyangg4/casmi26-extlib-gnps-full or direct GNPS CC0 exports) and MassBank open records strictly filtered to CC0 / CC BY licenses only (no CC-BY-NC-SA or non-open records).
Open mass-spectrometry foundation and forward-simulation models (MIT / MassSpecGym, host-permitted): enveda/DreaMS (MIT), MassSpecGym-trained ICEBERG / GLACIER forward MS/MS simulators (e.g., public casmi26-iceberg offline packages, MassSpecGym non-NIST checkpoints only).
Public competition checkpoints with public training code (evaluated only where training code and permitted data provenance are verified per #750330): sanpier/casmi-spectrum-model-v1, popwenman/casmi26-scorer-train-v80, bgunshui/casmi26-scorer-v2-model, ishankarnick/casmi-scorer-x1full, dmitriigluzdov/casmi26-natural-product-knowledge-table, and public virtual natural-product / analog assets (ishankarnick/casmi26-vt0, casmi26-vtlp, casmi26-vtpid) if verified compliant.


Our own models: all private rankers (LightGBM / CatBoost / XGBoost) and any neural encoders or fine-tuned models trained by us are trained solely on train.parquet plus the disclosed permitted resources above. Full training and inference code will be released under MIT with the final solution.

Strictly not used: NIST (any version), METLIN, mzCloud, Wiley, HMDB, DrugBank, NPAtlas (CC BY-NC), any CC-BY-NC-SA records, or unverified non-reproducible weights.

> **Mohmed Hafez** (2026-12-07 22:34, votes -1): Update (7 Dec): completing the list above with every additional external resource that our final-candidate pipeline may use. All of them are open-licence and freely available.
> 
> 
> COCONUT 2.0 (CC0), already used through item 2.
> PubChem (NCBI, public domain) and PubChemLite (CC0), already used through items 3 and 5.
> ISDB-NP v5 in-silico MS/MS for LOTUS structures (CFM-ID 4 generated, CC BY 4.0, Zenodo 14887271), already used through item 4.
> LOTUS frozen 2026-04-13 (CC BY 4.0, Zenodo 19360665): development analysis so far.
> ChEBI structures (CC BY 4.0): development analysis so far.
> LIPID MAPS LMSD (CC0): development analysis so far.
> GNPS public spectral libraries, CC0 records only: development analysis so far.
> MassBank Europe open records (CC0 / CC BY only): development analysis so far.
> enveda/DreaMS (MIT): may be evaluated; not used in any submission so far.
> 
> Still excluded: NIST (any version) and NIST-derived weights, direct METLIN data, HMDB, DrugBank, mzCloud, Wiley.


---

## [765794] External Data & Pretrained Models Disclosure

Dezhen Lu · posted 2026-12-07 17:39 · last comment None · votes -3 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765794

Our team discloses the public external data and pretrained models that we use or may use in this competition.

Used in our current or planned submissions:


COCONUT natural-product structure database (2.0 and later releases), including a supplement we built from it
LOTUS and NPAtlas natural-product annotations (as packaged in the public Kaggle datasets below)
CASMI26 Scorer V7 CrossPhys, V7-XInst, V9 FwdFrag, V10 FwdFrag and V11 IsomerCrossPhys checkpoints (jnliang; training code: jnliang/casmi26-scorers-training-code)
ICEBERG 2.1 and GLACIER forward-model checkpoints (ahmedberatozer/casmi26-iceberg, ahmedberatozer/casmi26-glacier; coleygroup/ms-pred, MassSpecGym checkpoints, MIT)
CASMI 2026 Spectral Library (MassBank, harmonized), samartalwar, CC BY-NC-SA 4.0
casmi_spectrum_model_v1, sanpier, Apache-2.0
CASMI26 extlib rebuilt from GNPS (provenance)
CASMI26 Fold-Safe FPNet: Training and Checkpoints
CASMI26 FR 3-25 reranker (train-set weights)
CASMI26 Natural Product Knowledge Table
CASMI26 Natural-Product Panel Benchmark
CASMI26 PubChem Popularity Prior
CASMI26 Public Models and Candidate Sets
CASMI26 scorer v2 model
CASMI26 Spectrum-Structure Scorer (x1full)
CASMI26 Virtual Natural-Product Tier (47.7M)
CASMI26 Virtual Tier: Learned Prior
CASMI26 Virtual Tier: Parent Structures
CASMI26 Catalogue Experiment Artifacts
CASMI26 scorer train v80 (notebook output)
RDKit 2026.3.3 wheel

May also use:


DreaMS pretrained weights (Zenodo record 10997887; code under MIT)
PubChem structure database
Public GNPS, MassBank and MoNA spectral libraries
MassSpecGym
CFM-ID 4


---

## [765782] External Data & Pretrained Model Disclosure

HongTaeYang · posted 2026-12-07 17:19 · last comment None · votes -4 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765782

Disclosure of the external data and pretrained models that my submissions use or may use. Everything below is a public Kaggle dataset or a public notebook output, free and available to every participant. No private data or private models are used.

Public Kaggle datasets


ahmedberatozer/casmi26-glacier
ahmedberatozer/casmi26-iceberg
arsen123/casmi26-fraghub-novel-refs
aryanawasthiteykik/casmi26-gnps-community-cc0
bgunshui/casmi26-scorer-v2-model
dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets
dmitriigluzdov/casmi26-fold-safe-fpnet
dmitriigluzdov/casmi26-natural-product-knowledge-table
dmitriigluzdov/casmi26-natural-product-panel-benchmark
dmitriigluzdov/casmi26-pubchem-popularity-prior
ishankarnick/casmi-scorer-x1full
ishankarnick/casmi26-vt0
ishankarnick/casmi26-vtlp
ishankarnick/casmi26-vtpid
jnliang/casmi26-scorer-v10-fwdfrag
jnliang/casmi26-scorer-v11-isomercross
jnliang/casmi26-scorer-v7-crossphys
jnliang/casmi26-scorer-v7-xinst
jnliang/casmi26-scorer-v9-fwdfrag
metric/rdkit-2026-3-3-wheel
n10705013/casmi26-align-train-inputs-1014
n10705013/casmi26-align-weights-1011
samartalwar/casmi-2026-spectral-library-massbankharmonized
sanpier/casmi-spectrum-model-v1
sanpier/catalogue-experiment-saner
sergiomalv/casmi-open-msms-spectra
taeyangg4/casmi26-extlib-gnps-full
taeyangg4/casmi26-fr3to25-clean
yehudaitkin/casmi-zenodo-top128-novel-spectra

Public notebook output


popwenman/casmi26-scorer-train-v80

Pretrained models

Only the models shipped inside the datasets and the notebook output above, as published by their authors. Among them are the public MassSpecGym ICEBERG and GLACIER checkpoints (ms-pred) and a DreaMS checkpoint (pluskal-lab/DreaMS).

Upstream sources

As documented by the dataset authors, the upstream sources include GNPS, MassBank, MoNA, MSnLib, MassSpecGym, MultiMS2, FragHub, LOTUS, NPAtlas, COCONUT, PubChem / PubChemLite, ChEBI and LIPID MAPS.

NIST

No NIST library is used. The only NIST-related content I know of is GNPS-NIST14-MATCHES rows inside GNPS-derived sets, which the hosts allow (discussion 745832). My notebooks drop the rows that are labelled as NIST; unlabelled ones may remain.


---

## [765765] External data declaration — public Kaggle datasets/models used in our final submissions

Pang1101 · posted 2026-12-07 16:38 · last comment None · votes -4 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765765

Declaring all external data and pretrained models used in our submissions, per the
competition's external-data clarifications (incl. discussion 750330). Everything listed is
public on Kaggle (or public upstream), free, and equally accessible to all participants.
No NIST data is used directly, and we do not knowingly use any model trained on NIST data.

Spectral libraries


samartalwar/casmi-2026-spectral-library-massbankharmonized — MassBank public MS/MS (CC BY family, per-record attribution)
taeyangg4/casmi26-extlib-gnps-full — public GNPS / MassBank / MoNA / MSnLib / MassSpecGym rows, per-row licence column kept

Models


sanpier/casmi-spectrum-model-v1 (Apache-2.0)
popwenman/casmi26-scorer-train-v80 (kernel output; trained on competition train.parquet only)
bgunshui/casmi26-scorer-v2-model (trained on competition train.parquet)
ishankarnick/casmi-scorer-x1full (competition train.parquet only)
dmitriigluzdov/casmi26-fold-safe-fpnet (competition train folds)
taeyangg4/casmi26-fr3to25-clean (competition train; negatives from public structure DBs)
ahmedberatozer/casmi26-iceberg — ICEBERG (ms-pred, MIT), MassSpecGym checkpoint
ahmedberatozer/casmi26-glacier — GLACIER (ms-pred, MIT), MassSpecGym checkpoint
jnliang/casmi26-scorer-v7-crossphys, casmi26-scorer-v7-xinst, casmi26-scorer-v9-fwdfrag,
casmi26-scorer-v10-fwdfrag, casmi26-scorer-v11-isomercross (CC0)
hjyact/casmi26-timstof-iceberg: see item 28 below
hukumjailer/casmi26-timstof-glacier-fold0: see item 26 below
aideesis/casmi26-dn-model-v1 (trained on competition train spectra)
hukumjailer models: see items 26-27 below

Structure sources, priors and tables


ishankarnick/casmi26-vt0, casmi26-vtlp, casmi26-vtpid (derived from train / COCONUT / LOTUS)
dmitriigluzdov/casmi26-natural-product-knowledge-table (LOTUS + NPAtlas)
dmitriigluzdov/casmi26-pubchem-popularity-prior (PubChem annotation counts)
dmitriigluzdov/casmi26-natural-product-panel-benchmark
dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets (FPNet/LightGBM on competition data;
prvsiyan FP models CC BY-NC-SA 4.0; ICEBERG/GLACIER; COCONUT / PubChem / ChEBI / LIPID MAPS / PubChemLite)
sanpier/catalogue-experiment-saner
metric/rdkit-2026-3-3-wheel (RDKit software)

Structure generators (fingerprint + formula -> structure) and other assets we may use


FRIGID / MIST (fingerprint + formula -> structure, MassSpecGym / NPLIB1 training, no NIST):
heliosli/casmi26-frigid-e1, kvswim/frigidckpts-casmi26, kvswim/frigiddeps-casmi26,
kvswim/frigidsrc-casmi26, gloriachen0816/frigidarm-runner-assets
asifmuddin/frigid-checkpoints-casmi2026 (public FRIGID DLM.ckpt and the MIST encoder mist_msg_aug.ckpt,
MassSpecGym checkpoint, as in FRIGID's MassSpecGym benchmark; heliosli's e1.ckpt is not used)
DiffMS (MIT; formula-conditioned structure generation), if used
takumuhata/casmi26-extlib (public GNPS + MassBank + MoNA MS/MS library, CC0)
hukumjailer timsTOF / GLACIER / forward models (MIT base; competition train):
casmi26-timstof-glacier-fold0, casmi26-timstof-glacier-fold0-np, casmi26-glacier-posneg-fold0,
casmi26-forward-ms2-alladduct-fold0, casmi26-forward-ms2-alladduct-fold1
hukumjailer DreaMS-based models (DreaMS SSL weights, Zenodo 10997887, CC BY 4.0 + competition train):
casmi26-dreams-v1-multifp-dual-encoder, casmi26-dreams-v2-isomer-hardened-dual-encoder,
casmi26-dreams-v3-fold1-isomer-hardened, casmi26-dreams-gine-fold0, casmi26-dreams-gine-fold1,
casmi26-dreams-gine-neg-fold0, casmi26-dual-encoder-vt-v55, casmi26-step-b-timstof-dual-encoder,
casmi26-step-b-v2-multifp-timstof-dual-encoder, casmi26-step-b-v3-fold1-isomer-hardened,
casmi26-phase4-oof-meta-ranker
hjyact/casmi26-timstof-iceberg (MIT; MassSpecGym base, fine-tuned on competition timsTOF spectra)

Public competition notebooks our submissions build on (code and their public outputs)


sanpier/casmi26-lb-0-531-neural-rank-1-swap, jnliang/casmi-e160-0524-strat-keep1-6p-h1n1,
omerfarukmerey/casmi26-lb-0-524-rerank-only-where-it-helps, josepedrosolano/casmi26-v66ag,
kozykappa/casmi26-lb-0-527-6-scorer-fusion-analog-n12, adityaraj0612/casmi26-exp355-0511-icegl-only

Additional public Kaggle datasets we may use


Spectral libraries: aryanawasthiteykik/casmi26-e180-not-in-train (Enveda-180 out-of-train part, CC BY 4.0),
aryanawasthiteykik/casmi26-gnps-community-cc0 (CC0), kyuoma45/casmi26-t-extlib,
sergiomalv/casmi-open-msms-spectra (open-licence MassBank / GNPS2 / MultiMS2 spectra; NC/ND/NIST excluded)
Candidate tables and models: prvsiyan/coconut-casmi26-candidates (COCONUT, CC0),
xjoannax88/casmi-pubchemlite-candidates (PubChemLite), prvsiyan/casmi26-fp-models-v2,
ahmedberatozer/casmi26-v4b-models, casmi26-v3-models, casmi26-fpnet-full1, casmi26-v2-pool, casmi26-pubchem-tier

Additional public upstream data and open models we may use (no NIST; NIST-derived rows excluded where present)


Data: ISDB-LOTUS in-silico spectra v5.0.0 (Zenodo 14887271, CC BY 4.0);
Enveda-180 (Zenodo 10.5281/zenodo.20436851 and v2 21346580, CC BY 4.0); MSnLib v7 / v8 (Zenodo 16984129 / 21105617);
MassSpecGym (Hugging Face roman-bushuiev/MassSpecGym, MIT); MultiMS2 (Zenodo 17417089, MIT);
MassBank-data release 2026.11; PubChem (NCBI FTP CID-SMILES / CID-Mass, public domain);
PubChemLite for Exposomics (Zenodo 4183801, CC BY 4.0); COCONUT 2.0 (CC0); LOTUS (Zenodo 7534071, CC0);
NPAtlas (CC BY-NC 4.0); ChEBI (CC BY 4.0); LIPID MAPS; ChEMBL (CC BY-SA 3.0); Rhea (CC BY 4.0);
67M natural-product-like compounds (Tay et al. 2023, figshare 10.6084/m9.figshare.c.6482266.v1, CC0);
ICEBERG PubChem in-silico spectra (iceberg-ms.mit.edu)
Models: FIORA-OS (github.com/BAMeScience/fiora, MIT code / CC BY 4.0 weights, open MSnLib / MassBank / GNPS training);
MIST public checkpoints (Zenodo 8316682 CANOPUS/NPLIB1; MassSpecGym checkpoint); DiffMS public checkpoints
(Zenodo 15122968, MIT); UltraMS (huggingface.co/dsadd4, Apache-2.0); MS2DeepScore 2.0 open (non-NIST)
checkpoints (Apache-2.0); NPClassifier (Zenodo 5068687)

Happy to provide further detail if the hosts need it.


---

## [765748] External Data & Pretrained Model Disclosure

Yelarys Yertaiuly · posted 2026-12-07 15:49 · last comment None · votes -3 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765748

External Data & Pretrained Model Disclosure

Hi organizers (@davidhealeyenveda @mariekillian),

In compliance with the competition rules (Section 2.6) and the December 7, 2026 (23:59 UTC) disclosure deadline, I plan to use only competition data and publicly available, non-NIST open-source external datasets and pretrained models already shared publicly on Kaggle/Zenodo/HuggingFace, including those consolidated in Discussion #765273 as well as the following public Kaggle datasets/models:

Public External Datasets & Spectral Libraries (all non-NIST):

https://www.kaggle.com/datasets/taeyangg4/casmi26-extlib-gnps-full
https://www.kaggle.com/datasets/samartalwar/casmi-2026-spectral-library-massbankharmonized
https://www.kaggle.com/datasets/xiangjiangzhou/casmi26-permitted-massbank-20261115
https://www.kaggle.com/datasets/giamyy/massbank-msnlib-v2
https://www.kaggle.com/datasets/aryanawasthiteykik/casmi26-gnps-community-cc0
https://www.kaggle.com/datasets/keithtyser/casmi26-open-pubchem-tier-v1
https://www.kaggle.com/datasets/ishankarnick/casmi26-vt0
https://www.kaggle.com/datasets/ishankarnick/casmi26-vtlp
https://www.kaggle.com/datasets/ishankarnick/casmi26-vtpid
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-knowledge-table
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-panel-benchmark
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-pubchem-popularity-prior
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-identity-disjoint-validation-folds
https://www.kaggle.com/datasets/taeyangg4/casmi26-fr3to25-clean
https://www.kaggle.com/datasets/sanpier/catalogue-experiment-saner

Public Pretrained Models & Open Community Checkpoints (all non-NIST):

https://www.kaggle.com/datasets/ahmedberatozer/casmi26-iceberg
https://www.kaggle.com/datasets/odyssey189/casmi26-c-timsice-t1v5-dens20-v1
https://www.kaggle.com/datasets/ahmedberatozer/casmi26-glacier
https://www.kaggle.com/code/hukumjailer/casmi26-glacier-posneg-fold0
https://www.kaggle.com/datasets/ahmedberatozer/casmi26-fiora-os-v1
https://www.kaggle.com/datasets/ahmedberatozer/casmi26-dreamsfp-d2
https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v10-fwdfrag
https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v9-fwdfrag
https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v7-crossphys
https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v7-xinst
https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v11-isomercross
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-fold-safe-fpnet
https://www.kaggle.com/datasets/sanpier/casmi-spectrum-model-v1
https://www.kaggle.com/code/popwenman/casmi26-scorer-train-v80
https://www.kaggle.com/datasets/bgunshui/casmi26-scorer-v2-model
https://www.kaggle.com/datasets/ishankarnick/casmi-scorer-x1full
https://www.kaggle.com/datasets/aideesis/casmi26-dn-model-v1
https://www.kaggle.com/datasets/metric/rdkit-2026-3-3-wheel

Additional Open / Non-NIST Public Resources Under Evaluation (all publicly available, zero NIST):

Open chemical structure databases: PubChem (NLM Public Domain), LOTUS (CC0), COCONUT 2.0 (CC0 / CC-BY 4.0), HMDB, ChEBI, MassSpecGym, GNPS / MassBank / MoNA / MSnLib open non-NIST spectra, ISDB-LOTUS (Zenodo).
Open-source pretrained MS/MS models already disclosed in Discussion #765273 (e.g., DreaMS ssl_model.ckpt, ICEBERG 2.1, GLACIER, FIORA-OS, MIST mist_msg_noaug.ckpt, FRIGID, DiffMS / DualLGD, CFM-ID 4, MS2DeepScore 2.0, ChemBERTa) and any public non-NIST Kaggle checkpoints disclosed prior to Dec 7, 23:59 UTC.

No proprietary NIST data or NIST-trained weights are used.


---

## [765745] External Data & Pretrained Model Disclosure — Hemanth Chengi

HEMANTH · posted 2026-12-07 15:42 · last comment None · votes -3 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765745

External Data & Pretrained Model Disclosure — Hemanth Chengi
In accordance with the CASMI 2026 external data and pretrained model disclosure rules (deadline: December 7, 2026, 23:59 UTC), below is the complete list of public external datasets, structure-only reference libraries, and pretrained model checkpoints currently used or prospectively planned for use through December 14, 2026 by Hemanth Chengi (hemanthchengi).

Zero-NIST Compliance Confirmation:
No NIST mass spectral libraries (e.g., NIST20, NIST23) or NIST-derived/commercial weights are used in our pipeline. All external spectral overlays explicitly enforce EXTLIB_NIST_CLEAN = True to filter out any source_library entries matching NIST before matching (matched_rows_from_excluded = 0).


1. Pretrained Models & Checkpoints



Asset
Kaggle / Upstream Source
License
Usage / Status




ICEBERG 2.1 (forward MS/MS simulator)
ahmedberatozer/casmi26-iceberg (upstream: https://github.com/coleygroup/ms-pred)
MIT (code) / public competition mount
Active candidate forward-simulation reranker


GLACIER (forward MS/MS fragment predictor)
ahmedberatozer/casmi26-glacier (upstream: https://github.com/coleygroup/ms-pred)
MIT (code) / public competition mount
Active candidate forward-simulation reranker


DreaMS (1024-d MS/MS transformer embedder + Enveda180 train-library embeddings)
hengck23/hengck23-dreams-enveda-casmi26 & hemanthchengi/casmi26-v9-external-models (upstream: https://github.com/pluskal-lab/DreaMS, yehudaitkin/casmi-dreams-minimal-asset-mirror)
MIT (source & hengck23 dataset) / Apache-2.0 (weights & casmi26-v9-external-models)
Active spectral retrieval channel (Enveda180_DreaMS_embeddings.npy train-library embeddings + query embedding cosine)


MIST (mist_nplib1.pt 4096-bit fingerprint encoder)
hemanthchengi/casmi26-v9-external-models (mirrored from flyfish666/casmi26-ms-gpt-20261031-public-assets / https://github.com/samgoldman97/mist; NPLIB1 / MassSpecGym-pretrained per ruling 742991)
MIT
Active 4096-bit fingerprint posterior Tanimoto channel


MS-GPT (ms_gpt_mlm.pt, nplib1 r8 LoRA, safe_gpt_base)
hemanthchengi/casmi26-v9-external-models (upstream: https://github.com/VIKI623/MS-GPT, reuse license confirmed at https://github.com/VIKI623/MS-GPT/issues/1)
Apache-2.0
Mounted (currently weight 0.0); prospective de-novo SMILES candidate generation through Dec 14


WSP Spectrum Embedder (wsp-scorer-tpu-v1)
Kaggle Model: kingdamon/casmi26-wsp-spectrum-embedder (pyTorch/wsp-scorer-tpu-v1/1)
Apache-2.0
Mounted (currently weight 0.0); prospective 256-d metric embedding channel through Dec 14


Dual-Band FP Projector (v1-dual-band-4096bit)
Kaggle Model: thivnti/msms-spectral-fingerprint-projector (pyTorch/v1-dual-band-4096bit/1)
Apache-2.0
Mounted (currently inactive); prospective FP projection channel through Dec 14


FIORA (GNN MS/MS, RT & CCS predictor)
Upstream: https://github.com/BAMeScience/fiora
MIT
Prospective only (not currently mounted): only permissive MIT / non-NIST checkpoints if evaluated before Dec 14


Public Competition Ranker / Scorer Baselines
sanpier/casmi-spectrum-model-v1, ozertuu/casmi26-analog-channel, dmitriigluzdov/casmi26-fold-safe-fpnet, taeyangg4/casmi26-fr3to25-clean, dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, bgunshui/casmi26-scorer-v2-model, ishankarnick/casmi-scorer-x1full, ishankarnick/casmi26-vt0, ishankarnick/casmi26-vtlp, ishankarnick/casmi26-vtpid, sanpier/catalogue-experiment-saner, popwenman/casmi26-scorer-train-v80
Public Kaggle competition assets
Active baseline ranker, analog, FR3-25, VT, and neural scorer channels




2. Public Reference Spectral & Structure-Only Libraries



Library / Dataset
Kaggle / Upstream Source
License
Role & Compliance




MassSpecGym
Upstream: https://github.com/roman-bushuiev/MassSpecGym (and huggingface.co/datasets/roman-bushuiev/MassSpecGym)
MIT (code) / CC BY 4.0 (dataset)
Permitted public MS/MS benchmark & pretraining corpus (per host ruling 742991); prospective CV/pretraining use through Dec 14


MassBank / MoNA (Harmonized)
samartalwar/casmi-2026-spectral-library-massbankharmonized (upstream: MassBank / MoNA)
CC BY 4.0 / CC BY-SA / open community
Public spectral reference overlay


GNPS (NIST-Clean)
taeyangg4/casmi26-extlib-gnps-full (upstream: GNPS public libraries)
CC0 / CC BY
Public spectral reference overlay; strictly filtered via EXTLIB_NIST_CLEAN = True to drop any NIST rows


LOTUS
dmitriigluzdov/casmi26-natural-product-knowledge-table, dmitriigluzdov/casmi26-natural-product-panel-benchmark (candidates_lotus.parquet, lotus_structure_genus.parquet)
CC0
Structure-only natural-product & taxonomy candidate/prior library


COCONUT
np_coconut annotations within dmitriigluzdov/casmi26-natural-product-knowledge-table / casmi26-v2-pool
CC0
Structure-only natural-product annotation library


PubChem / PubChemLite
dmitriigluzdov/casmi26-pubchem-popularity-prior (pubchemlite_annotations.parquet, pool_meta.parquet)
Public Domain / CC0
Structure-only candidate pool & documentation/popularity prior


RDKit Offline Wheel
metric/rdkit-2026-3-3-wheel
BSD-3-Clause
Offline cheminformatics / InChIKey-14 canonicalization


---

## [765732] External Data & Pretrained Models Disclosure — YUANHAO JIANG

YUANHAO JIANG · posted 2026-12-07 15:03 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765732

Hi organizers,

Ahead of the December 7 disclosure deadline, below is the complete list of public external datasets, open-license pretrained models, and public third-party code that team YUANHAO JIANG (riochiang) may use in our candidate final submissions. All resources are publicly and freely available to all participants, and to the best of our knowledge contain no proprietary NIST / METLIN / vendor spectral libraries.

1. Open-License External Spectral & Structure Databases

develuse/casmi26-own-extclean-primary (CC0 / CC-BY / CC-BY-SA: GNPS-MULTIPLEX + MassBank 2026.11, NIST-free)
keithtyser/casmi26-open-pubchem-tier-v1 (U.S. NLM Public Domain PubChem + CC0 LOTUS + CC-BY 4.0 COCONUT + MIT code)
prvsiyan/coconut-casmi26-candidates (COCONUT 2.0 candidates)
qwertykeypadapple/casmi26-lotus-candidates (CC0 LOTUS candidates)
samartalwar/casmi-2026-spectral-library-massbankharmonized (MassBank harmonized MS/MS library)
taeyangg4/casmi26-extlib-gnps-full (GNPS/MassBank/MoNA/MSnLib; GNPS-NIST14-MATCHES confirmed permitted in Topic #763616)
arsen123/casmi26-fraghub-novel-refs (CC-BY 4.0 FragHub, excluding untagged ALL_GNPS.json)
yehudaitkin/casmi-zenodo-top128-novel-spectra (CC-BY 4.0 Zenodo GNPS + MassSpecGym novel spectra)

2. Public Pretrained Models, Checkpoints & Training Code

keithtyser/casmi26-ver30-frontier-trainers-src (MIT clean-room training scripts used by us to train FIORA-v2 and IsoCross-v1 on competition train.parquet + develuse/casmi26-own-extclean-primary)
sanpier/casmi-spectrum-model-v1 (Apache-2.0), sanpier/catalogue-experiment-saner, popwenman/casmi26-scorer-train-v80
jnliang/casmi26-scorer-v7-crossphys, jnliang/casmi26-scorer-v7-xinst, jnliang/casmi26-scorer-v9-fwdfrag, jnliang/casmi26-scorer-v10-fwdfrag, jnliang/casmi26-scorer-v11-isomercross
dmitriigluzdov/casmi26-fold-safe-fpnet, dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, dmitriigluzdov/casmi26-pubchem-popularity-prior, dmitriigluzdov/casmi26-natural-product-knowledge-table, dmitriigluzdov/casmi26-natural-product-panel-benchmark
taeyangg4/casmi26-fr3to25-clean, bgunshui/casmi26-scorer-v2-model, ishankarnick/casmi-scorer-x1full, ishankarnick/casmi26-vt0, ishankarnick/casmi26-vtlp, ishankarnick/casmi26-vtpid
ahmedberatozer/casmi26-iceberg, ahmedberatozer/casmi26-glacier, hjyact/casmi26-timstof-iceberg (MIT)
yunlong/casmi26-v27-timstof-specialist, prvsiyan/casmi26-cr1-contrastive-weights, deepernet/casmi26-c3gen
Official MIT MIST / MassSpecGym checkpoints (Zenodo 23303289, if used) and metric/rdkit-2026-3-3-wheel

3. Self-Trained Models (Trained by Team YUANHAO JIANG)

FIORA-v2 (multi-adduct, multi-CE, dual-polarity forward MS/MS simulator) and IsoCross-v1 (peak-to-atom set-isomer reranker), trained exclusively on competition train.parquet + develuse/casmi26-own-extclean-primary (monomer-only, zero synthetic spectra, strict tautomer-canonical zero-leak splits).


---

## [765727] External data and pretrained model disclosure

Vishy · posted 2026-12-07 14:58 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765727

My solution uses, or may use in its final form, only the public resources below. No NIST or NIST-derived data or weights, no METLIN, no vendor libraries, no SIRIUS / CSI:FingerID.


Structures (candidates and priors): PubChem (Compound Extras: CID-SMILES, CID-Mass, CID-PMID), COCONUT 2.0, ChEBI, LIPID MAPS Structure Database, PubChemLite.
Reference spectra: MassBank (MassBank-data release; no-derivatives and NIST-named records excluded), public GNPS libraries (CC0, non-NIST, including MULTIPLEX-SYNTHESIS-LIBRARY-ALL), MoNA (open, non-NIST records) and MassSpecGym.
Pretrained models: GLACIER and ICEBERG (coleygroup/ms-pred, the official MassSpecGym checkpoints); MIST (coleygroup/MIST, mist_msg_aug.ckpt, Zenodo 23303289), fine-tuned by me on train.parquet with the record's MassSpecGym caches.
Trained by me on train.parquet with my own code: a spectrum-to-fingerprint model, a FLARE-style peak-to-atom scorer (decoys from my PubChem and COCONUT tables), ion-form models and a natural-product-likeness prior (COCONUT against PubChem).
Local validation only: the host's Enveda-180 release.

Every table is rebuilt by my own scripts from the original downloads (versions, dates and checksums recorded)


---

## [765726] External Data & Pretrained Model Disclosure — flagg111

flagg111 · posted 2026-12-07 14:50 · last comment None · votes -3 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765726

Hi @davidhealey and fellow competitors,

Ahead of the December 7 (23:59 UTC) external data and pretrained model disclosure deadline, I disclose the external resources used in my CASMI 2026 solution.

My solution forks the public kozykappa "CASMI26 LB 0.521 isomer fusion AS355" notebook (V66AG public lineage) and adds one piece of own work: an analog-channel LightGBM ranker retrained on molecule-disjoint cross-validation of the competition training data. No hidden-test labels, no hardcoded molecule_id→structure mappings, and no leaderboard probing are used.

No NIST data, NIST-derived spectra, or NIST-derived pretrained weights are used. The GNPS external library load filters GNPS-NIST14-MATCHES rows (EXTLIB_NIST_CLEAN), consistent with the public stack.

Open-source / public pretrained models

FPNet fingerprint-prediction models — dmitriigluzdov/casmi26-fold-safe-fpnet (public training code, fold-safe checkpoints) and the FPNet checkpoints in dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets. Trained on publicly available competition training spectra.
ICEBERG 2.1 and GLACIER (coleygroup/ms-pred, MIT License) — forward MS/MS prediction used by the isomer-fusion layer.
Neural spectrum–structure scorers — public competition resources trained on the CASMI 2026 training data: sanpier/casmi-spectrum-model-v1, popwenman/casmi26-scorer-train-v80, bgunshui/casmi26-scorer-v2-model, ishankarnick/casmi-scorer-x1full.
RDKit 2026.03.3 (metric/rdkit-2026-3-3-wheel) — structure standardisation / scoring-key tool, BSD license.

Open chemical & spectral databases

PubChem / PubChemLite — dmitriigluzdov/casmi26-pubchem-popularity-prior (depositor / literature metadata).
COCONUT, LOTUS, NPAtlas — natural-product structures and knowledge: dmitriigluzdov/casmi26-natural-product-knowledge-table and the virtual-NP candidate tiers (ishankarnick/casmi26-vt0, casmi26-vtlp, casmi26-vtpid).
GNPS, MassBank, MoNA — taeyangg4/casmi26-extlib-gnps-full (NIST14 rows filtered) and samartalwar/casmi-2026-spectral-library-massbankharmonized.
Enveda-180 and the remaining reference libraries — competition-provided training data.

Public competition resources
Public resources derived solely from the CASMI 2026 training data and shared within the competition community (validation folds, fragment rerankers, candidate pools, scorer checkpoints) are referenced where permitted: dmitriigluzdov/casmi26-identity-disjoint-validation-folds, casmi26-natural-product-panel-benchmark, taeyangg4/casmi26-fr3to25-clean, sanpier/catalogue-experiment-saner, and the v4g reproduction assets.

Own work
The analog-channel LightGBM ranker is retrained by me on competition training data using molecule-disjoint folds (identity + Tanimoto≥0.7 components kept whole), with the held-out fold excluded from the reference library and fold-safe FPNet checkpoints. Training code and the resulting model are available on request.

All resources listed above are publicly accessible to all participants under their respective licenses. I am happy to provide further detail for compliance verification.

Thank you, and good luck to everyone in the final week!

> **flagg111** (2026-12-07 16:56, votes 0): Hi @davidhealey and fellow competitors,
> 
> Ahead of the December 7 (23:59 UTC) external data and pretrained model disclosure deadline, I disclose the external resources used in my CASMI 2026 candidate solutions.
> 
> My solution builds on the public V66AG / kozykappa lineage. I use the public kozykappa "CASMI26 LB 0.521 isomer fusion AS355" notebook, jnliang's public e160 six-scorer fusion notebook (LB 0.526), and sanpier's public "Neural Rank-1 Swap" notebook (LB 0.531) as candidate bases. My own contribution is an analog-channel LightGBM ranker retrained on molecule-disjoint cross-validation of the competition training data, which I am testing as an addition to this public stack. No hidden-test labels, no hardcoded molecule_id→structure mappings, and no leaderboard probing are used.
> 
> No NIST data, NIST-derived spectra, or NIST-derived pretrained weights are used. The GNPS external library load sets EXTLIB_NIST_CLEAN = True and filters GNPS-NIST14-MATCHES / NIST-derived rows, consistent with host rule 750330 and the public stack.
> 
> Open-source / public pretrained models
> 
> FPNet fingerprint-prediction models — dmitriigluzdov/casmi26-fold-safe-fpnet (public training code, fold-safe checkpoints) and the FPNet checkpoints in dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets. Trained on publicly available competition training spectra.
> ICEBERG 2.1 and GLACIER (coleygroup/ms-pred, MIT License; public competition copies ahmedberatozer/casmi26-iceberg and casmi26-glacier) — forward MS/MS prediction used by the isomer-fusion layer.
> Neural spectrum–structure scorers — public competition resources trained on the CASMI 2026 training data: sanpier/casmi-spectrum-model-v1, popwenman/casmi26-scorer-train-v80, bgunshui/casmi26-scorer-v2-model, ishankarnick/casmi-scorer-x1full, and jnliang/casmi26-scorer-v7-crossphys, casmi26-scorer-v7-xinst, casmi26-scorer-v9-fwdfrag, casmi26-scorer-v10-fwdfrag, casmi26-scorer-v11-isomercross.
> RDKit 2026.03.3 (metric/rdkit-2026-3-3-wheel) — structure standardisation / scoring-key tool, BSD license.
> 
> Open chemical & spectral databases
> 
> PubChem / PubChemLite — dmitriigluzdov/casmi26-pubchem-popularity-prior (depositor / literature metadata).
> COCONUT, LOTUS, NPAtlas — natural-product structures and knowledge: dmitriigluzdov/casmi26-natural-product-knowledge-table and the virtual-NP candidate tiers (ishankarnick/casmi26-vt0, casmi26-vtlp, casmi26-vtpid).
> GNPS, MassBank, MoNA — taeyangg4/casmi26-extlib-gnps-full (NIST14 rows filtered) and samartalwar/casmi-2026-spectral-library-massbankharmonized.
> Enveda-180 and the remaining reference libraries — competition-provided training data.
> 
> Public competition resources
> Public resources derived solely from the CASMI 2026 training data and shared within the competition community (validation folds, fragment rerankers, candidate pools, scorer checkpoints, and public notebooks) are referenced where permitted: dmitriigluzdov/casmi26-identity-disjoint-validation-folds, casmi26-natural-product-panel-benchmark, taeyangg4/casmi26-fr3to25-clean, sanpier/catalogue-experiment-saner, the v4g reproduction assets, and the public notebooks listed above.
> 
> Own work
> The analog-channel LightGBM ranker is retrained by me on competition training data using molecule-disjoint folds (identity + Tanimoto≥0.7 components kept whole), with the held-out fold excluded from the reference library and fold-safe FPNet checkpoints. Training code and the resulting model are available on request.
> 
> All resources listed above are publicly accessible to all participants under their respective licenses. I am happy to provide further detail for compliance verification.
> 
> Thank you, and good luck to everyone in the final week!


---

## [765711] External Data, Pretrained Models & Public Assets Disclosure - Xiaoning Yu3

Xiaoning Yu3 · posted 2026-12-07 14:17 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765711

Hi @davidhealeyenveda, @mariekillian, and fellow competitors,

Ahead of the December 7, 2026 (23:59 UTC) deadline window, below is a precautionary disclosure of all publicly available external datasets, pretrained model checkpoints, and public Kaggle community competition assets currently used in—or potentially evaluated for—submissions by Xiaoning Yu3 (@xiaoningyu3) in Enveda CASMI 2026.

1. Team & Compliance Declaration

Team / Kaggle Username: Xiaoning Yu3 (@xiaoningyu3)
Zero Commercial / Restricted Spectral Libraries: We do not knowingly use any proprietary or commercial mass spectral libraries (including NIST 17/20/23, METLIN, Wiley, mzCloud, or vendor-only libraries), nor any NIST-derived pretrained checkpoints, nor non-redistributable/non-commercial datasets (such as ZINC/ChemBERTa or NPAtlas 2024_09 under CC BY-NC 4.0).
Runtime Clean-Library Guard: All active pipeline submissions enforce EXTLIB_NIST_CLEAN = True in accordance with host clarification #750330 (verified in commit checks with excluded_rows = 117 and matched_rows_from_excluded = 0).
Equal Public Accessibility & Reproducibility: Every resource listed below is freely and publicly available to all participants under its published license. If selected for final review, we will provide complete reproduction code and asset provenance in accordance with #746430, #762314, and #764288.


2. Active Pipeline — Public Kaggle Upstream Notebooks & Attached Kernel Source
Our current active submissions build upon the following public Kaggle competition notebooks (credited to their respective authors):


sanpier/casmi26-lb-0-531-neural-rank-1-swap — https://www.kaggle.com/code/sanpier/casmi26-lb-0-531-neural-rank-1-swap
yunlong/casmi26-v111-v524-nb12 — https://www.kaggle.com/code/yunlong/casmi26-v111-v524-nb12
jnliang/casmi-e160-0524-strat-keep1-6p-h1n1 — https://www.kaggle.com/code/jnliang/casmi-e160-0524-strat-keep1-6p-h1n1
Attached Kernel Source: popwenman/casmi26-scorer-train-v80 — https://www.kaggle.com/code/popwenman/casmi26-scorer-train-v80


3. Exact 23 Public Kaggle Datasets Attached to Active Submissions
A. Open Spectral Libraries & Clean Reference Tables

samartalwar/casmi-2026-spectral-library-massbankharmonized — https://www.kaggle.com/datasets/samartalwar/casmi-2026-spectral-library-massbankharmonized
taeyangg4/casmi26-extlib-gnps-full — https://www.kaggle.com/datasets/taeyangg4/casmi26-extlib-gnps-full (filtered with EXTLIB_NIST_CLEAN = True)
taeyangg4/casmi26-fr3to25-clean — https://www.kaggle.com/datasets/taeyangg4/casmi26-fr3to25-clean

B. Open-Source Spectrum Simulators (Non-NIST / MassSpecGym Checkpoints Only)

ahmedberatozer/casmi26-iceberg — https://www.kaggle.com/datasets/ahmedberatozer/casmi26-iceberg (ICEBERG 2.1, coleygroup/ms-pred, MIT)
ahmedberatozer/casmi26-glacier — https://www.kaggle.com/datasets/ahmedberatozer/casmi26-glacier (GLACIER, coleygroup/ms-pred, MIT)

C. Public Community Scorers, Encoders & Intermediate Models

jnliang/casmi26-scorer-v7-crossphys — https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v7-crossphys
jnliang/casmi26-scorer-v7-xinst — https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v7-xinst
jnliang/casmi26-scorer-v9-fwdfrag — https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v9-fwdfrag
jnliang/casmi26-scorer-v10-fwdfrag — https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v10-fwdfrag
jnliang/casmi26-scorer-v11-isomercross — https://www.kaggle.com/datasets/jnliang/casmi26-scorer-v11-isomercross
bgunshui/casmi26-scorer-v2-model — https://www.kaggle.com/datasets/bgunshui/casmi26-scorer-v2-model
ishankarnick/casmi-scorer-x1full — https://www.kaggle.com/datasets/ishankarnick/casmi-scorer-x1full
ishankarnick/casmi26-vt0 — https://www.kaggle.com/datasets/ishankarnick/casmi26-vt0
ishankarnick/casmi26-vtlp — https://www.kaggle.com/datasets/ishankarnick/casmi26-vtlp
ishankarnick/casmi26-vtpid — https://www.kaggle.com/datasets/ishankarnick/casmi26-vtpid
dmitriigluzdov/casmi26-fold-safe-fpnet — https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-fold-safe-fpnet
dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets — https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets
sanpier/casmi-spectrum-model-v1 — https://www.kaggle.com/datasets/sanpier/casmi-spectrum-model-v1
sanpier/catalogue-experiment-saner — https://www.kaggle.com/datasets/sanpier/catalogue-experiment-saner

D. Open Chemical / Natural Product Knowledge Priors

dmitriigluzdov/casmi26-natural-product-knowledge-table — https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-knowledge-table
dmitriigluzdov/casmi26-natural-product-panel-benchmark — https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-panel-benchmark
dmitriigluzdov/casmi26-pubchem-popularity-prior — https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-pubchem-popularity-prior

E. Software Utility Package

metric/rdkit-2026-3-3-wheel — https://www.kaggle.com/datasets/metric/rdkit-2026-3-3-wheel (RDKit open-source wheel, BSD-3-Clause)


4. Additional Public Assets Used Only in Earlier Exploratory Runs (Not Selected / Inactive)

cosmicbe/casmi26-pubchemlite — https://www.kaggle.com/datasets/cosmicbe/casmi26-pubchemlite
xjoannax88/casmi-coconut-candidates — https://www.kaggle.com/datasets/xjoannax88/casmi-coconut-candidates
ranjithch/casmi26-ms2deepscore-model — https://www.kaggle.com/datasets/ranjithch/casmi26-ms2deepscore-model
n10705013/casmi26-align-train-inputs-1014 — https://www.kaggle.com/datasets/n10705013/casmi26-align-train-inputs-1014
n10705013/casmi26-align-weights-1011 — https://www.kaggle.com/datasets/n10705013/casmi26-align-weights-1011
An offline wheel/checkpoint mirror of the official public DreaMS self-supervised checkpoint (ssl_model.ckpt, https://zenodo.org/records/10997887, MIT / CC-BY 4.0), used only in an earlier abandoned baseline run.


5. Additional Open-Access Resources Under Optional Evaluation Before December 14, 2026
We may also evaluate (or retrain strictly on) the following freely accessible, permissive, non-NIST external models and databases during the final week (all excluding NIST / commercial / CC-BY-NC data):

Open Pretrained Models

DreaMS (ssl_model.ckpt) — https://zenodo.org/records/10997887 / https://huggingface.co/roman-bushuiev/DreaMS (MIT / CC-BY 4.0)
ICEBERG 2.1 & GLACIER (coleygroup/ms-pred, MassSpecGym checkpoints only) — https://github.com/coleygroup/ms-pred (MIT)
MIST (canopus / MassSpecGym noaug checkpoints only) — https://github.com/samgoldman97/mist, https://github.com/coleygroup/MIST (MIT)
FIORA-OS (fiora_OS_v1.0.0 / v0.1.0, MSnLib v7 & open MassBank/GNPS) — https://github.com/BAMeScience/fiora / https://www.kaggle.com/datasets/lowasitgoes/casmi26-fiora-os-pkt (MIT code / CC-BY 4.0 weights)
UltraMS (UltraMS-Unsupervised / UltraMS-Search, dual-polarity GNPS/MassIVE) — https://github.com/Dsadd4/UltraMS (Apache-2.0)
DiffMS (official public checkpoints) — https://github.com/coleygroup/DiffMS (MIT)
MS2DeepScore 2.0 (open non-NIST checkpoints only) — https://github.com/matchms/ms2deepscore (Apache-2.0)
CFM-ID 4 (open-source fragmentation predictor) — https://cfmid.wishartlab.com/
NPClassifier — https://zenodo.org/records/5068687 (MIT / CC0)

Open Spectral & Chemical Structure Databases

MassSpecGym — https://github.com/pluskal-lab/MassSpecGym (MIT / CC-BY 4.0)
MassBank / MassBankEU — https://massbank.eu/ (CC-BY 4.0 / CC0)
GNPS / MassIVE Public Open Libraries — https://gnps.ucsd.edu/ (non-NIST subset only, CC0 / CC-BY)
MSnLib (open non-NIST tandem spectra) — https://zenodo.org/
NCBI PubChem (CID-SMILES, CID-InChI-Key, CID-Mass, literature/substance counts) — https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/ (Public Domain)
PubChemLite for Exposomics (incl. 2026-11-27 release) — https://zenodo.org/records/24777699 (CC-BY 4.0)
COCONUT 2.0 — https://coconut.naturalproducts.net/download (CC0 1.0)
LOTUS — https://zenodo.org/records/7534071 (CC0 1.0 / CC-BY 4.0)
ChEBI — https://www.ebi.ac.uk/chebi/ (CC-BY 4.0)
LIPID MAPS — https://www.lipidmaps.org/ (CC-BY 4.0)

Standard public open-source Python packages (PyTorch, RDKit, LightGBM, XGBoost, CatBoost, scikit-learn, SciPy, NumPy, pandas, matchms) are used. If any additional third-party external dataset is deemed non-compliant by the organizers, it will be excluded from our final selected submissions prior to December 14, 2026.

Thank you to the organizers and community for hosting CASMI 2026!


---

## [765708] External Data, Pretrained Models & Public Assets Disclosure — Team raoshehan

Rao Shehan · posted 2026-12-07 13:55 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765708

Team raoshehan discloses all open-source pretrained models, external databases, public Kaggle assets, and open-source software used (or evaluated as candidate components) in Enveda CASMI 2026.

Zero-NIST & Compliance: Zero proprietary NIST libraries (NIST17/20/23), SIRIUS/CSI:FingerID, or NIST-trained weights are used. Public spectral libraries are filtered at load time to drop NIST SRM, GNPS-NIST14-MATCHES, CC-*-ND, and historical CASMI subset records. All external assets are publicly available under open-source or host-permitted non-commercial licenses (Topics 750330, 760397). Custom team-trained weights are trained strictly on train.parquet and disclosed open sources.

1. Open-Source Pretrained Models (Zero-NIST)


DreaMS (ssl_model.ckpt, MIT/CC-BY 4.0, GeMS): github.com/pluskal-lab/DreaMS | zenodo.org/records/10997887
FIORA-OS v1.0.0 (MIT, MSnLib v7): github.com/BAMeScience/fiora (21dc75bf)
UltraMS-Unsupervised + U-head (Apache-2.0, UltraMSdata): github.com/Dsadd4/UltraMS | huggingface.co/dsadd4/UltraMS-Unsupervised
ICEBERG 2.1 & GLACIER (MIT, MassSpecGym only): github.com/coleygroup/ms-pred
MIST (mist_msg_noaug.ckpt, MIT, MassSpecGym): github.com/coleygroup/MIST | zenodo.org/records/23303289
FRIGID (Apache-2.0/CC-BY-NC 4.0, MassSpecGym+NPLIB1): github.com/coleygroup/FRIGID | zenodo.org/records/19685145
DiffMS / DualLGD (MIT/CC-BY 4.0, MassSpecGym+HMDB) & MS2DeepScore 2.0 (Apache-2.0, GNPS/MassBank/MoNA)

2. Open External Databases


Structures: PubChem (NCBI, Public Domain), PubChemLite (Zenodo 22953038/24777699, CC-BY 4.0), COCONUT 2.0 (CC0), LOTUS (Zenodo 7534071/19360665, CC0/CC-BY 4.0), NPAtlas (Zenodo 13756408, CC-BY 4.0), ChEBI & LIPID MAPS (CC-BY 4.0), HMDB (CC-BY-NC 4.0).
Spectra: MassSpecGym (HF roman-bushuiev/MassSpecGym, MIT), Enveda-180 (Zenodo 20436851/21346580, CC-BY 4.0), MSnLib v7/v8 (Zenodo 16984129/21105617, CC-BY 4.0), GNPS / MassBank (MassBank/MassBank-data) / MoNA / Zenodo 20042904 (CC0/CC-BY-SA, NIST-filtered).

3. Public Kaggle Datasets & Kernel Assets


Models & Feature/Library Bundles: ahmedberatozer/ (casmi26-training-code, casmi26-v4b-models, casmi26-dreamsfp-d2, casmi26-iceberg, casmi26-glacier, casmi26-fiora-os-v1, casmi26-mist-msg-v1); dmitriigluzdov/ (casmi26-fold-safe-fpnet, casmi26-attributed-v4g-reproduction-assets, casmi26-pubchem-popularity-prior, casmi26-natural-product-knowledge-table, casmi26-natural-product-panel-benchmark); sanpier/ (casmi-spectrum-model-v1, catalogue-experiment-saner); popwenman/casmi26-scorer-train-v80; ryotakaki/casmi26-own-scorer-v80; taeyangg4/ (casmi26-fr3to25-clean, casmi26-extlib-gnps-full); samartalwar/casmi-2026-spectral-library-massbankharmonized; develuse/casmi26-ultrams-head-20261206; heliosli/casmi26-frigid-e1; aideesis/casmi26-dn-model-v1; jnliang/ (casmi26-scorer-v7-crossphys, casmi26-scorer-v7-xinst, casmi26-scorer-v9-fwdfrag, casmi26-scorer-v10-fwdfrag, casmi26-scorer-v11-isomercross); n10705013/ (casmi26-align-weights-1011, casmi26-align-train-inputs-1014); hukumjailer/ (casmi26-dreams-gine-fold0, casmi26-dreams-gine-fold1, casmi26-dreams-gine-neg-fold0, casmi26-step-b-v2-multifp-timstof-dual-encoder, casmi26-step-b-v3-fold1-isomer-hardened, casmi26-dreams-v2-isomer-hardened-dual-encoder, casmi26-dreams-v3-fold1-isomer-hardened, casmi26-forward-ms2-alladduct-fold0, casmi26-forward-ms2-alladduct-fold1, casmi26-timstof-glacier-fold0-np, casmi26-timstof-glacier-fold0, casmi26-phase4-oof-meta-ranker); bgunshui/ (casmi26-scorer-v2-model, casmi26-scorer-v8-model); ishankarnick/casmi-scorer-x1full; josepedrosolano/casmi26-v66ag (v1).
Candidate Shards & Wheels: keithtyser/casmi26-open-pubchem-tier-v1; ishankarnick/ (casmi26-vt0, casmi26-vtlp, casmi26-vtpid); prvsiyan/coconut-casmi26-candidates; qwertykeypadapple/casmi26-lotus-candidates; metric/rdkit-2026-3-3-wheel.

4. Software: RDKit (2026.03.3/2025.03.6), PyTorch, LightGBM, scikit-learn, NumPy, SciPy, Pandas, PyArrow, Numba, MatchMS, tokenizers, zstandard, PyTorch Geometric.

Best regards,
Team raoshehan


---

## [765703] Your CV is lying to you: MRR 0.887 locally vs 0.514 on the LB (free kit + the leakage trap)

Mohammed Hasan Abdullah · posted 2026-12-07 13:20 · last comment None · votes 2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765703

Everyone wants a local CV here: 5 submissions a day and ~130 public molecules make the LB very noisy (one rank-1 flip is about 0.0076).

So we built a kit that runs any unmodified public notebook end-to-end on the 250 enveda-np-examples molecules with known answers. It builds a fake test set and a matching sample_submission, masks those molecules out of train.parquet, redirects every file read (pandas, pyarrow, polars, open, and subprocesses), forces the full rerun path, then scores MRR@25 / top-1 / top-5.

The result surprised us: the 0.514 public pipeline scored MRR@25 = 0.887 (207/250 top-1) locally.

Why: masking train.parquet is not enough. The example molecules still sit in the external spectral libraries (GNPS/MassBank), the PubChem popularity priors and the candidate tables that every strong public notebook uses. Your "validation" is mostly a lookup.

Takeaways:


If your local CV looks great, check whether your validation molecules are in any external library or prior.
For an honest CV, remove them from every external source, not just train.
The kit is still useful for crash tests and relative A/B checks.

Free and open (Apache 2.0):
Dataset: https://www.kaggle.com/datasets/mohammedhasanabdulla/enveda-plan13-valkit
Example run: https://www.kaggle.com/code/mohammedhasanabdulla/enveda-exp-20261203-plan13-val-m2
Scorer: https://www.kaggle.com/code/mohammedhasanabdulla/enveda-exp-20261203-plan13-score
GitHub: https://github.com/1234567890206h/casmi26-validation-kit

Has anyone built a leak-free CV for this competition? How did you handle the external libraries?


---

## [765678] External Data & Pretrained Models Disclosure — Team CHU1PC (Precautionary Dec-7 Update)

Christoffer Thimsen · posted 2026-12-07 11:21 · last comment None · votes -3 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765678

Hi @davidhealeyenveda, @mariekillian, and fellow competitors,

Ahead of December 7 (23:59 UTC), below is our precautionary disclosure of publicly available external datasets, pretrained model checkpoints, and public community competition resources that Team CHU1PC (lowasitgoes, tadashikato) uses or may evaluate for our Enveda CASMI 2026 submissions.

No proprietary or commercial spectral libraries (such as NIST or vendor libraries), no NIST-derived pretrained weights, and no non-redistributable datasets (such as ZINC / ChemBERTa) are used anywhere in our training or inference pipeline. Every resource below is freely and publicly accessible to all participants under its published license.


1. Third-Party Open-Source Pretrained Models

DreaMS Self-Supervised Checkpoint (ssl_model.ckpt)


Source: https://zenodo.org/records/10997887 / https://huggingface.co/roman-bushuiev/DreaMS
License: MIT / CC-BY 4.0
Notes: Self-supervised model pretrained on unlabeled GeMS / MassIVE spectra; fine-tuned only on permitted data (allowed per threads 745604, 754610, 760397).
ICEBERG 2.1 (gen.pt, inten.pt) & GLACIER (glacier.pt, glacier_msg.ckpt) — coleygroup/ms-pred


Source: https://github.com/coleygroup/ms-pred (MassSpecGym checkpoints only; Kaggle packages ahmedberatozer/casmi26-iceberg, ahmedberatozer/casmi26-glacier)
License: MIT License
Notes: MassSpecGym-trained checkpoints only (no NIST'23 checkpoints); fine-tuned only on permitted competition/open data (allowed per threads 742991, 744338, 761105).
MIST (mist_contrastive_canopus_pretrain.ckpt / mist_msg_noaug.ckpt)


Source: https://github.com/samgoldman97/mist (Zenodo 8316682, CANOPUS/NPLIB1 pretrain) and https://github.com/coleygroup/MIST (Zenodo 23303289, MassSpecGym noaug)
License: MIT License
Notes: Public open-library checkpoints only (allowed per thread 757307).
FIORA-OS (fiora_OS_v1.0.0 and fiora_OS_v0.1.0)


Source: https://github.com/BAMeScience/fiora (packaged in lowasitgoes/casmi26-fiora-os-pkt)
License: MIT code / CC-BY 4.0 weights
Notes: Open-source checkpoints (v1.0.0 trained on open MSnLib v7 and v0.1.0 trained on public open MassBank/GNPS spectra; zero NIST; allowed per thread 751373).
UltraMS (UltraMS-Unsupervised & UltraMS-Search, optional evaluated candidate)


Source: https://github.com/Dsadd4/UltraMS / https://huggingface.co/dsadd4/UltraMS-Unsupervised / https://huggingface.co/dsadd4/UltraMS-Search (corpus manifest: https://zenodo.org/records/23966051)
License: Apache-2.0
Notes: Dual-polarity (positive + negative) self-supervised model pretrained on public GNPS/MassIVE spectra (aligned with host clarification in thread 763616).
FRIGID (optional evaluated candidate for Class 3 generation)


Source: https://github.com/coleygroup/FRIGID / https://zenodo.org/records/19685145
License: Apache-2.0 code / CC-BY-NC 4.0 weights
Notes: Official MassSpecGym + NPLIB1 checkpoints (allowed per thread 746430).
DiffMS (optional evaluated candidate)


Source: https://github.com/coleygroup/DiffMS / https://zenodo.org/records/15122968
License: MIT License
Notes: Official public checkpoints only (allowed per thread 750252).
Additional Cleared Open Models Under Optional Evaluation:


DualLGD (https://zenodo.org/records/20281201)
MS2DeepScore 2.0 (https://github.com/matchms/ms2deepscore, Apache-2.0, open non-NIST checkpoints only)
NPClassifier (https://zenodo.org/records/5068687, MIT / CC0)


2. Non-Spectral Chemical Structure, Taxonomy, Reaction & Metadata Databases

NCBI PubChem Compound Structure & Metadata Catalog (CID-SMILES.gz, CID-InChI-Key.gz, CID-Mass.gz, substance lsid & PubMed article lpmid counts) — Public Domain (https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/)
PubChemLite for Exposomics (Schymanski et al.; pubchemlite_annotations.parquet: candidate_key, ik14, lpmid literature counts only; and current release PubChemLite 2026-11-27, https://zenodo.org/records/24777699) — CC-BY 4.0 (https://zenodo.org/records/20439729 / DOI 10.5281/zenodo.4183801; explicitly allowed per thread 751373)
COCONUT 2.0 Natural Products Database — CC0 1.0 (https://coconut.naturalproducts.net/download)
LOTUS Natural Products & Taxonomy Database — CC0 1.0 / CC-BY 4.0 (https://zenodo.org/records/7534071 and https://zenodo.org/records/19360665)
Natural Products Atlas (NPAtlas) — CC-BY-NC 4.0 (https://www.npatlas.org/)
ChEBI — CC-BY 4.0 (https://www.ebi.ac.uk/chebi/)
LIPID MAPS Structure Database — CC-BY 4.0 (https://www.lipidmaps.org/)
ChEMBL 35 / 37 (optional structure/bioactivity catalog) — CC-BY-SA 3.0 (https://www.ebi.ac.uk/chembl/)
Rhea Reaction Database (rhea-reaction-smiles, optional enzymatic biotransformation rules) — CC-BY 4.0 (https://www.rhea-db.org/)
67M Natural Product-Like Compound Database (Tay et al., Sci. Data 2023) — CC0 1.0 (Figshare DOI: 10.6084/m9.figshare.c.6482266.v1, article 22639369) — chemical structure retrieval/prior catalog only.


3. Open-Source MS/MS Spectral Libraries & In-Silico Atlases (Zero Proprietary NIST)

MassBank Harmonized & MassBank Europe 2026.11 — samartalwar/casmi-2026-spectral-library-massbankharmonized (CC-BY-NC-SA 4.0; CC-*-ND excluded; cleared in thread 760376) and upstream MassBank-data release 2026.11 (https://github.com/MassBank/MassBank-data/releases/tag/2026.11).
GNPS Harmonized / Community Spectral Libraries — taeyangg4/casmi26-extlib-gnps-full (CC-BY-NC-SA 4.0; cleared in threads 760376 & 763616, which explicitly confirmed GNPS-NIST14-MATCHES is permitted), aryanawasthiteykik/casmi26-gnps-community-cc0 (CC0 1.0), and kyuoma45/casmi26-t-extlib v2 (CC-BY-NC-SA 4.0, includes trackT_extlib.py, ND/unknown-license rows removed).
Enveda-180 Open timsTOF Library (out-of-train structures & Zenodo v2) — aryanawasthiteykik/casmi26-e180-not-in-train and standalone Zenodo v2 release (doi.org/10.5281/zenodo.21346580, CC-BY 4.0, including out-of-train structures and ccs/retention_time metadata).
Open-Licence LC-ESI MS/MS Spectra (MassBank, GNPS2, MultiMS2) — sergiomalv/casmi-open-msms-spectra (CC-BY-SA 4.0; NC/ND/NIST excluded) and upstream MultiMS2 (https://zenodo.org/records/17417089, MIT License).
MSnLib v7 / v8 (optional training/matching) — https://zenodo.org/records/16984129 / https://zenodo.org/records/21105617 (CC-BY 4.0 / CC0).
MassSpecGym (optional open benchmark/training) — https://huggingface.co/datasets/roman-bushuiev/MassSpecGym (MIT License; allowed per threads 748882, 757307, 761105).
MIT ICEBERG PubChem In-Silico Atlas (optional training/distillation) — https://iceberg-ms.mit.edu (explicitly allowed as training data with retrieval code per host ruling in thread 745134).
Optional libraries pending/conditional on host clearance: TIMS-Bench v1.0.0 (https://zenodo.org/records/20816379, CC-BY 4.0, strictly excluding the NIST SRM spike-in file), ISDB-LOTUS v5.0.0 (CFM-ID 4 in-silico LOTUS spectra), and GNPS timsTOF ion-mobility / REFRAME public libraries — used only if consistent with host rulings in thread 750330.


4. Public Competition Datasets, Code & Team-Trained Assets

Engine 1 & Candidate Pool Assets (ahmedberatozer): casmi26-v4b-models, casmi26-v3-models, casmi26-fpnet-full1, casmi26-v2-pool, casmi26-pubchem-tier (MIT training code ahmedberatozer/casmi26-training-code addressed in thread 760397; casmi26-pubchem-tier reproducible from public-domain NCBI PubChem CID-SMILES.gz / CID-Mass.gz with our deterministic builder script included in our winner repo).
Natural Product, PubChem Popularity & PubChemLite Tables (dmitriigluzdov):
casmi26-natural-product-knowledge-table (only natural_products.parquet built by public build_np.py from LOTUS CC0 + NPAtlas CC-BY-NC 4.0 is loaded; external_reference_spectra/ is NOT loaded or used, per host clarification in thread 761460).
casmi26-pubchem-popularity-prior (we use only PubChem substance counts lsid, PubMed article counts lpmid, and pubchemlite_annotations.parquet (candidate_key, ik14, lpmid); the src_spectral_library bit is NOT used).
Fragment Reranker (taeyangg4): taeyangg4/casmi26-fr3to25-clean (CC-BY-NC-SA 4.0; includes fr_train_clean_v1.py, train_provenance.json, trained on train.parquet and public structure DBs).
COCONUT Candidates & Engine-2 FP Models (prvsiyan): prvsiyan/coconut-casmi26-candidates (COCONUT 2.0 CC0 + deterministic 6,930-bit RDKit fingerprints) and prvsiyan/casmi26-fp-models-v2 (CC-BY-NC-SA 4.0; Apache-2.0 training scripts published at https://github.com/cubres/enveda-casmi-2026; addressed under the "reasonable delta" standard in threads 753900 / 750330). Ahead of our final submission freeze, we are also evaluating replacing casmi26-fp-models-v2 with our own freshly retrained models from the public Apache-2.0 scripts on train.parquet for zero provenance ambiguity.
Competition Metric Utility: metric/rdkit-2026-3-3-wheel (RDKit 2026.03.3, BSD-3-Clause).
Team-Trained Models & Derived Tables (lowasitgoes/*, tadashikato/*): Trained or built exclusively from competition train.parquet and the permitted open sources listed above, with complete training and build scripts retained for final reproducibility verification:
tadashikato/*: casmi26-class3-data, casmi26-class3-v1i, casmi26-glacier-c7 (GLACIER fine-tuned from MIT ms-pred MassSpecGym checkpoint on train.parquet), casmi26-mist (mist_contrastive_canopus_pretrain.ckpt, MIT Zenodo 8316682), casmi26-models, casmi26-pubchem-fp-table, casmi26-pubchem-key-table, casmi26-single-mix6.
lowasitgoes/*: casmi26-eng2-tables-c200 (our clean reproducible rebuild of Engine-2 training/simulation tables with generator/gen_tables.py included), casmi26-chebi-lipidmaps-c200, casmi26-eng2-cache, casmi26-m4c-seeds, casmi26-c330-v10-v2-pkt, casmi26-fiora-os-pkt (fiora_OS_v1.0.0 + v0.1.0, MIT/CC-BY 4.0), casmi26-c315-opennull-model (trained on train.parquet + open MassBank/GNPS libraries above, zero NIST), casmi26-vt-own-v2 (biosynthetic transforms of casmi26-v2-pool), casmi26-conj-np-v2-parts (acyclic & NP conjugate fragments from train.parquet + casmi26-v2-pool), and casmi26-c458-xl-prod-v1 (native Subformula-Single XL/XXL models trained from scratch on competition train.parquet + GLACIER-C synthetic spectra over public COCONUT 2.0 / LOTUS / NPAtlas / ChEBI / LIPID MAPS / PubChem structures + public-domain NCBI PubChem same-formula decoys), plus any additional Dec 7–14 team checkpoints trained strictly on these same disclosed sources.


5. Explicitly Excluded Resources (Zero Usage)
Not used in any final submission:


Proprietary/commercial NIST spectral libraries or NIST-derived pretrained weights
SIRIUS / CSI:FingerID
ChemBERTa / ZINC (non-redistributable per thread 765273)
prvsiyan/casmi26-ranker-features (replaced by our reproducible lowasitgoes/casmi26-eng2-tables-c200)
megayak/casmi26-simulated-ranker-rows (replaced by our reproducible lowasitgoes/casmi26-eng2-tables-c200)
bgunshui/casmi26-scorer-v2-model
analog_ranker3.txt (inaccessible training dataset per thread 765140)
dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets
dmitriigluzdov/casmi26-natural-product-knowledge-table/external_reference_spectra/ (never loaded)
src_spectral_library bit in dmitriigluzdov/casmi26-pubchem-popularity-prior (never loaded)

Thank you to the Enveda and Kaggle teams for organizing the competition and for the clear guidance throughout!


---

## [765672] External Data & Pretrained Models Disclosure - DragonDu

DragonDu · posted 2026-12-07 10:32 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765672

Hi @davidhealeyenveda @mariekillian and all,

Disclosure for team DragonDu (solo participant), covering every candidate final submission. To the best of my knowledge, no NIST data and no NIST-trained weights are used anywhere. Everything listed below is public and free to all participants.


Public competition notebooks my pipeline builds on (Apache-2.0)


adityaraj0612/casmi26-exp355-0511-icegl-only
omerfarukmerey/casmi26-lb-0-524-rerank-only-where-it-helps
kozykappa/casmi26-lb-0-527-6-scorer-fusion-analog-n12
sanpier/casmi26-lb-0-531-neural-rank-1-swap
their public upstream notebooks, including josepedrosolano/casmi26-v66ag (analog-channel code and analog_ranker3.txt from its public output, as embedded in the notebooks above) and jnliang/casmi-e160-0524-strat-keep1-6p-h1n1
popwenman/casmi26-scorer-train-v80 (kernel output: spectrum scorer trained on train.parquet)


Public Kaggle datasets attached


samartalwar/casmi-2026-spectral-library-massbankharmonized
taeyangg4/casmi26-extlib-gnps-full, taeyangg4/casmi26-fr3to25-clean
sanpier/casmi-spectrum-model-v1, sanpier/catalogue-experiment-saner
dmitriigluzdov/casmi26-fold-safe-fpnet, casmi26-natural-product-knowledge-table, casmi26-natural-product-panel-benchmark, casmi26-pubchem-popularity-prior, casmi26-attributed-v4g-reproduction-assets
bgunshui/casmi26-scorer-v2-model
ishankarnick/casmi-scorer-x1full, casmi26-vt0, casmi26-vtlp, casmi26-vtpid
ahmedberatozer/casmi26-glacier, ahmedberatozer/casmi26-iceberg
jnliang/casmi26-scorer-v7-crossphys, -v7-xinst, -v9-fwdfrag, -v10-fwdfrag, -v11-isomercross
metric/rdkit-2026-3-3-wheel


Open models and data added by me


ICEBERG 2.1 and GLACIER, MassSpecGym checkpoints (coleygroup/ms-pred, MIT), run offline
ISDB-LOTUS in-silico spectra v5.0.0 (Zenodo 14887271, CC BY 4.0; CFM-ID 4 predictions for LOTUS structures), used as an extra candidate source
Small re-ranking models of my own, trained only on the competition train.parquet (training code kept for reproduction)


Note
Provenance of third-party checkpoints and tables is as stated by their authors on the dataset and notebook pages. I will follow any host ruling on them.

Thank you, and good luck to everyone in the final week.


---

## [765641] External Data & Pretrained Models Disclosure - komilparmar

Komil Parmar · posted 2026-12-07 06:57 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765641

Hi Enveda hosts,

I am disclosing external data and pretrained models under consideration for my final solution. I will use only versions with permitted data and documented training or generation code. I will exclude proprietary NIST data, models derived from prohibited data, and SIRIUS/CSI:FingerID. My earlier competition notebook experiments are separate from my final selection.

Competition data: train.parquet, test.parquet.

Spectral data (non-NIST): Enveda-180 standalone Zenodo release (records 20436851, 21346580); MassBank Europe open releases; GNPS / GNPS2 public libraries (incl. taeyangg4/casmi26-extlib-gnps-full); MSnLib v7 (Zenodo 16984129); MassSpecGym; ReFRAME-specific spectra from TIMS-Bench (Zenodo 20816379, limited to files with traceable permitted provenance).

Structure-only catalogues: PubChem / PubChemLite (prvsiyan/pubchem-npformula-massindex if provenance is verified, else rebuilt directly from NCBI PubChem FTP), COCONUT 2026-09 / 2026-11, LOTUS, NPAtlas v2024_09, ChEBI, LIPID MAPS, Rhea, Virtual Natural Products (Figshare 22639369).

Pretrained models (official public checkpoints): ICEBERG 2.1 and GLACIER MassSpecGym checkpoints (coleygroup/ms-pred, MIT; Kaggle packaging ahmedberatozer/casmi26-iceberg, ahmedberatozer/casmi26-glacier); FIORA-OS v1.0.0 (BAMeScience/fiora, MIT; Kaggle packaging ahmedberatozer/casmi26-fiora-os-v1); DreaMS ssl_model.ckpt (Zenodo 10997887); MIST mist_msg_noaug.ckpt (Zenodo 23303289); CFM-ID 4 stock weights.

Models trained by me: I may train spectrum-to-fingerprint networks, neural spectrum-structure / forward MS/MS fragmentation scorers (including fine-tunes of disclosed MIT/open models above), and LightGBM rankers on the competition training data and disclosed permitted inputs. Code is available to the hosts on request.

Community Kaggle assets under consideration: sanpier/casmi-spectrum-model-v1 (codebase; retrained weights only), dmitriigluzdov/casmi26-fold-safe-fpnet, taeyangg4/casmi26-fr3to25-clean, popwenman/casmi26-scorer-train-v80, ishankarnick/casmi26-vt0 / vtlp / vtpid (with ishankarnick/casmi26-vt-training-code), metric/rdkit-2026-3-3-wheel.

The prebuilt PubChem mass index, virtual-tier artifacts and related intermediate tables remain under provenance review. I will identify the exact releases and source or build references used in my final solution.

LLM coding assistants (Claude, Codex, Gemini) were used for development, as permitted in topic 760683. No LLM is part of the inference pipeline or of label generation. If a final uses anything not listed here I will add it to this topic.


---

## [765575] External Data & Pretrained Models Disclosure — holeon

Holeon · posted 2026-12-07 02:39 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765575

In accordance with the competition rules and the official external data clarification thread (/discussion/750330), we disclose all public external datasets, chemical structure catalogs, open spectral libraries, and publicly available pretrained model checkpoints used (or evaluated as candidate components) in our pipeline.

Zero-NIST & License Attestation

No NIST data or NIST-trained checkpoints (including NIST20/NIST23 commercial libraries or NIST-trained forward/inverse model weights) are used anywhere in training, retrieval, candidate generation, or reranking.
When training custom neural scorers on harmonized open spectral libraries, any GNPS-NIST14-MATCHES records and any CC-*-ND restricted records are explicitly filtered out.


1. Open Spectral Libraries & Mass-Spectrometry Benchmarks

MassBank Harmonized (Open-Access Subset, excluding CC-*-ND)
Upstream: MassBank Consortium (https://github.com/MassBank/MassBank-data, CC0 / CC-BY / CC-BY-SA)
Public Kaggle dataset: samartalwar/casmi-2026-spectral-library-massbankharmonized
GNPS Public Spectral Libraries (Open-Access Harmonized Subset)
Upstream: GNPS (https://gnps-external.ucsd.edu/gnpslibrary, CC0 / open community contributions; GNPS-NIST14-MATCHES excluded in custom model training)
Public Kaggle dataset: taeyangg4/casmi26-extlib-gnps-full
MassSpecGym Public Benchmark
Upstream: Bushuiev et al., NeurIPS 2024 (https://huggingface.co/datasets/roman-bushuiev/MassSpecGym, MIT License)


2. Public Chemical Structure Catalogs & Metadata Priors

PubChem & PubChemLite for Exposomics — NCBI / Zenodo (Public Domain / CC0)
Public Kaggle datasets: dmitriigluzdov/casmi26-pubchem-popularity-prior, dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, sanpier/catalogue-experiment-saner
COCONUT (Collection of Open Natural Products) — https://coconut.naturalproducts.net (CC0)
LOTUS (Natural Products Occurrence Database) — Rutz et al. / Zenodo (CC0)
NPAtlas (Natural Products Atlas) — https://www.npatlas.org (CC-BY 4.0 / CC-BY-NC 4.0)
ChEBI & LIPID MAPS — EMBL-EBI (CC-BY 4.0) & LIPID MAPS Consortium (Open Access)
Curated natural-product & candidate tables packaged on Kaggle:
dmitriigluzdov/casmi26-natural-product-knowledge-table
dmitriigluzdov/casmi26-natural-product-panel-benchmark
taeyangg4/casmi26-fr3to25-clean
ishankarnick/casmi26-vt0, ishankarnick/casmi26-vtlp, ishankarnick/casmi26-vtpid


3. Publicly Available Pretrained Checkpoints & Community Reproductions

ICEBERG 2.1 (MassSpecGym-only Checkpoint) — Goldman et al., MIT Coley Group (https://github.com/coleygroup/ms-pred, MIT License; strictly MassSpecGym-trained checkpoint, never NIST)
Public Kaggle datasets: dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, ahmedberatozer/casmi26-iceberg
GLACIER (MassSpecGym-trained Forward MS/MS Simulator) — Publicly shared forward simulator checkpoint
Public Kaggle datasets: dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, ahmedberatozer/casmi26-glacier
MIST (mist_msg_noaug.ckpt, MassSpecGym-only) & DreaMS (ssl_model.ckpt, GeMS SSL) — MIT Coley Group (https://github.com/coleygroup/mist) & Pluskal Lab (https://github.com/pluskal-lab/DreaMS, MIT License) (disclosed as candidate open backbones)
Publicly Shared CASMI 2026 Kaggle Model/Asset Bundles:
sanpier/casmi-spectrum-model-v1 (public baseline spectrum-fingerprint model)
popwenman/casmi26-scorer-train-v80 (public 80-epoch retrained spectrum scorer kernel output)
dmitriigluzdov/casmi26-fold-safe-fpnet (fold-safe FPNet checkpoints)
bgunshui/casmi26-scorer-v2-model & ishankarnick/casmi-scorer-x1full (publicly shared Kaggle scorer checkpoints)
jnliang/casmi26-scorer-v10-fwdfrag, jnliang/casmi26-scorer-v9-fwdfrag, jnliang/casmi26-scorer-v7-crossphys, jnliang/casmi26-scorer-v11-isomercross, & jnliang/casmi26-scorer-v7-xinst (CC0-1.0 publicly shared neural-physical forward-fragmentation & isomer cross-attention GPS scorer bundles)
Public analogue LightGBM ranker & code released in the public output of josepedrosolano/casmi26-v66ag (v1)


4. Open-Source Software Packages & Wheels

RDKit (metric/rdkit-2026-3-3-wheel, BSD-3-Clause), PyTorch (BSD-3), LightGBM (MIT), NumPy / SciPy / Pandas / Scikit-learn / PyArrow (BSD / Apache-2.0).


---

## [765560] External Data & Pretrained Model Disclosure

Akshay Sharma2136 · posted 2026-12-07 00:02 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765560

Disclosing all external datasets, open-source candidate/spectral libraries, and pretrained models used in our CASMI 2026 solutions ahead of the Dec 7, 23:59 UTC cutoff.

All assets below are free, publicly available, and open-licensed (zero proprietary NIST spectra or NIST-derived weights are used anywhere in training, retrieval, or inference; all self-trained model checkpoints are trained cleanly from competition train.parquet and open external spectral data with strict molecule-level holdout/exclusion).

1. External Chemical Structure & Prior Datasets

PubChem FUSE / Popularity Prior (dmitriigluzdov/casmi26-pubchem-popularity-prior) — Kaggle public dataset: https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-pubchem-popularity-prior (includes build scripts & provenance notes; used for candidate retrieval, formula-matched decoys, and depositor/popularity priors).
COCONUT (Collection of Open Natural Products) — open natural-product structure library (CC0), combined into our clean natural-product candidate pool.
LOTUS (Natural Products Occurrence Database, Zenodo / Wikidata) — CC0 / CC BY 4.0 structure & reference occurrence annotations.
Natural Products Atlas (NPAtlas) — CC BY 4.0 natural-product structure catalog.
Enveda-180 / Competition Training Universe (train.parquet) — provided competition training data.

2. External Open-Source MS/MS Spectral Libraries (NIST-free)
Used cleanly as non-NIST external reference spectra (extlib_clean / consol_extlib, 672,081 spectra) and Molecular Networking / CleanFRNet training expansion:


MSnLib (msnlib, Zenodo / public release) — 212,288 open-licensed MSn/MS2 spectra.
MassSpecGym / Multiplex Synthesis (multiplex_syn) — 192,914 open MS/MS spectra (MIT / CC BY 4.0; NIST20/23-contaminated subsets avoided/excluded).
MassBank (massbank) — 122,456 open MassBank EU/North America records (CC BY / CC0 / open community records).
GNPS Community Libraries (gnps) — 93,344 open GNPS library spectra (CC0).
RIKEN PlaSMA / Respect (riken_other) — 45,754 open plant/metabolomics reference spectra.
MoNA (mona) — 4,978 non-proprietary open MoNA records.

3. Public Pretrained Checkpoints & Simulation Models
All third-party checkpoints listed below come from public repositories/datasets with published code and permissible non-NIST training data:


Fold-Safe FPNet (dmitriigluzdov/casmi26-fold-safe-fpnet) — public Kaggle dataset: https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-fold-safe-fpnet (fold-safe fingerprint prediction weights + code).
ICEBERG (ahmedberatozer/casmi26-iceberg) — public Kaggle dataset: https://www.kaggle.com/datasets/ahmedberatozer/casmi26-iceberg (forward MS/MS spectrum predictor trained on MassSpecGym / public data; MIT/open code).
GLACIER (ahmedberatozer/casmi26-glacier) — public Kaggle dataset: https://www.kaggle.com/datasets/ahmedberatozer/casmi26-glacier (forward MS/MS predictor trained on MassSpecGym / public data; open code).
FIORA-OS v1.0.0 (BAMeScience/fiora) — commit 21dc75bf10e76f807414dd2e7370d326fb8149a5, GitHub: https://github.com/BAMeScience/fiora (MIT license, trained on MSnLib v7 open spectra).
RDKit 2026.03.3 wheel (metric/rdkit-2026-3-3-wheel) — public Kaggle dataset (BSD-3-Clause).

4. Self-Trained Models & Helper Weights (All Trained Cleanly From Permitted Data Only)
Trained exclusively using competition train.parquet (respecting 5-fold disjoint molecule splits + holdout exclusion) and the open non-NIST spectral libraries disclosed in Section 2:


CleanSpecNet-v3 (5-fold), V80 / V80-v2 / V80-v3 fingerprint/spectral neural models
CleanFRNet (5-fold / v2 / v3) Graphormer + fragment-physics cross-attention rankers
Stage-2 GBDT & Calibration Stack (stage2_gbdt, v6_model_f, aprior, oof_m2, oof_m4, m5_conformal)
Offline Spectral Molecular Networking (ModCos Q2Q + Q2Ref over open reference spectra)

(If we evaluate/include additional open non-NIST tools before the submission deadline, we will reply to update this disclosure.)


---

## [765533] Move from class 1 to 2 and 3, silly mistake I like to share

Edwin Hauwert M.Sc. · posted 2026-12-06 20:51 · last comment None · votes 3 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765533

I spent too many iterations optimizing the part of the task that felt easiest to measure: finding close library matches. It was tempting to treat a strong database hit as proof that we had solved the molecule. That was my silly mistake.

For context, the leaderboard values being compared are 0.575 and 0.385: a gap of 0.190 score points, or 33.0% of 0.575. Relative to 0.385, closing that whole gap would require a 49.4% increase. This is the total leaderboard gap, not a measured stereochemistry loss. The official score uses stereo-reduced InChIKey14 identity, so a stereo-only difference does not directly reduce the score when connectivity is otherwise correct. The score gap alone cannot tell us how much performance was lost through our stereo handling; that contribution needs a paired stereo-aware versus stereo-blind ablation.

A close spectrum and a matching InChIKey14 are useful evidence, but they do not prove that the reference is the exact molecule behind the query. InChIKey14 is the competition’s connectivity-level identity: it collapses stereochemical differences. A high spectral-similarity score is also a proposal, not proof that the query and library record are the same analyte. Unless the full structure identity and its reference-spectrum link are verified, I now route an uncertain near-match through the Class 2 path instead of calling it Class 1.

There was a second consequence in our own pipeline: some intermediate steps converted structures to non-isomeric SMILES and used non-chiral fingerprints. That is aligned with the leaderboard’s stereo-reduced matching rule, but it discards information needed if the goal is to construct the chemically correct full SMILES. We should preserve the full structure during generation and ranking, then collapse duplicates only when producing the official metric-level candidate list. I have not established that this alone caused our score plateau or any specified share of the 0.190-point gap; that needs a paired ablation.

The change in how I think about the three classes is:


Class 1: keep the exact, verified library-reference route as a strong baseline.
Class 2: use near-matches as graded evidence and proposals, then combine precursor/formula constraints, adduct and collision-energy context, and fragment evidence to identify the structure from a new spectrum.
Class 3: give structure construction from fragment and bond evidence its own route, rather than expecting library retrieval to solve molecules absent from the reference universe.

I’m now separating two questions in evaluation: did we recover the correct connectivity under the competition metric, and did we construct the correct full stereochemical structure? A near-match can help ranking without being treated as ground truth.

How are others handling Class 2 when the best library hit is close but not conclusive? Are you getting more reliable top-25 coverage from formula-constrained structure generation, local graph edits around analogues, or a combination? I’d also be interested in what has helped with genuinely unseen Class 3 structures.

This is a methodological lesson, not a claim of a score improvement. I’m sharing it because the distinction between “looks like a library hit” and “we have identified the molecule” changed how we should allocate our modelling effort.

> **Knight Fork** (2026-12-07 12:12, votes 1): Thanks for sharing this — the Class 1/2/3 split you describe matches something I ran into during validation. When I split my validation randomly, near-matches looked much stronger than they were; once I split by compound, so the same analyte could not appear on both sides, the share of 'close but not conclusive' cases grew and the Class 2 route suddenly mattered a lot more. That also changed how I read the leaderboard gap — a single number hides where the errors actually come from.
> 
> One practical thing that saved me more than once: a small pre-submission check of the output file itself — row count against the sample, duplicate InChIKey14s, and invalid SMILES that slipped through after a conversion step. I caught rows that had silently lost stereochemistry information in exactly the way you describe, where an intermediate step had written out non-isomeric SMILES. Keeping the full structure through ranking and collapsing duplicates only at the end, as you suggest, is the fix I landed on as well.
> 
> On your Class 2 question: I treat a close library hit as a proposal and require the precursor and formula constraints to agree before I count it as Class 1 — otherwise it goes through the Class 2 path. It is slower, but it stopped me from over-counting near-matches as solved cases.


---

## [765470] External Data & Pretrained Model Disclosure

zheng xin0326 · posted 2026-12-06 15:53 · last comment None · votes -3 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765470

@davidhealey @mariekillian

Ahead of the December 7, 2026 (23:59 UTC) entry/merger cutoff, we disclose below all publicly available external chemical databases, open MS/MS reference spectral libraries, open-source pretrained models, and reproducible public Kaggle assets currently used or potentially used in our final Enveda CASMI 2026 submissions.

1. Strict Compliance & Exclusion Attestation

Zero NIST / Commercial / Proprietary Data: No NIST (NIST20/NIST23/commercial NIST) data, no METLIN data, no commercial instrument vendor spectral libraries (Thermo, Bruker, SciEx), and no SIRIUS / CSI:FingerID outputs or pretrained weights are used anywhere in training, retrieval, or post-processing.
Zero Unprovenanced Checkpoints: We do not use private, closed-source, or unprovenanced third-party checkpoints lacking publicly available training code and permitted data provenance.
Reproducibility: All self-trained neural models, candidate-generation pipelines, calibration/meta-ranking code, and inference scripts are authored in open-source MIT-licensed code trained exclusively on the competition train.parquet and the permitted open datasets listed below.
Host Rulings Referenced: Discussions #750330, #745615 (open-source non-commercial licenses such as CC BY-NC permitted for prizes/medals), #756064 (COCONUT, ChEBI, LIPID MAPS, NPAtlas permitted), #742991 & #751373 (MassSpecGym, ICEBERG 2.1, GLACIER, MIST Zenodo 23303289, PubChemLite permitted), #745604 & #748882 (DreaMS ssl_model.ckpt permitted).


2. Open Chemical Databases, Structure Catalogues & Documentation Priors

PubChem & PubChemLite — U.S. National Library of Medicine / NCBI (Public Domain / CC0-1.0); structure catalogue, exact masses, substance counts (SID), PubMed article counts (PMID), synonym counts, and PubChemLite annotations (Schymanski et al., 2021; https://pubchem.ncbi.nlm.nih.gov/docs/downloads).
COCONUT (COlleCtion of Open Natural prodUcTs) — CC0 1.0 (https://coconut.naturalproducts.net/).
LOTUS (Natural Products Occurrence Database) — CC0 1.0 / CC BY 4.0 (Zenodo 7534071, https://lotus.nprod.net/), including structure occurrence/reference counts.
NPAtlas (Natural Products Atlas) — CC BY-NC 4.0 (https://www.npatlas.org/, explicitly permitted per Host Discussion #756064 and #750330).
ChEBI (2/3-star) & LIPID MAPS Structure Database (LMSD) — CC BY 4.0 (https://www.ebi.ac.uk/chebi/, https://www.lipidmaps.org/, permitted per #756064).


3. Open MS/MS Spectral Reference Libraries (NIST-Clean)

Competition Dataset (train.parquet) — Enveda CASMI 2026 official training set (CC BY-NC 4.0).
MassBank (MassBank-data) — Per-record open-licensed records from official GitHub https://github.com/MassBank/MassBank-data (CC0 / CC BY 4.0 / dl-de/by-2-0; all NIST records excluded).
GNPS Community Open Spectral Libraries — CC0 Public Domain (https://gnps.ucsd.edu/, community libraries / MSnLib; GNPS-NIST14-MATCHES excluded for maximum compliance).
MoNA (MassBank of North America) — Public open-licensed records only (CC0 / CC BY 4.0; NIST excluded).
MassSpecGym — MIT / open-source benchmark spectra (https://github.com/pluskal-lab/MassSpecGym, permitted per #742991).


4. Open-Source Pretrained Models & Forward Physical Simulators

ICEBERG 2.1 (ms-pred) — MIT License (https://github.com/coleygroup/ms-pred), pretrained on MassSpecGym / public open libraries (permitted per #742991, #751373).
GLACIER — Open-source forward MS/MS simulator (ahmedberatozer/casmi26-glacier), pretrained on MassSpecGym / public open libraries (permitted per #742991).
FIORA OS v1 — MIT License (https://github.com/BAMeScience/fiora, packaged as ahmedberatozer/casmi26-fiora-os-v1), open-source GNN MS/MS fragmentation predictor (negative & positive polarity).
DreaMS (ssl_model.ckpt) — MIT License (https://github.com/roman-bushuiev/DreaMS, pretrained self-supervised on GeMS; explicitly permitted per #745604 & #748882).
MIST — MIT / CC BY 4.0 License (MassSpecGym MIST Zenodo 11580401 and Zenodo 23303289 including aug variant, https://github.com/samgoldman97/mist, explicitly permitted per #742991 & #751373).
RDKit 2026.03.3 — BSD-3-Clause (official competition evaluation tautomer/InChIKey standardisation wheel metric/rdkit-2026-3-3-wheel).


5. Publicly Shared Kaggle Datasets Used / Under Evaluation (All Reproducible & Documented)

dmitriigluzdov/casmi26-pubchem-popularity-prior (NCBI PubChem SID/PMID/synonym counts, PubChemLite annotations, LOTUS/NPAtlas membership)
dmitriigluzdov/casmi26-natural-product-knowledge-table (LOTUS, NPAtlas, external open reference spectra)
dmitriigluzdov/casmi26-fold-safe-fpnet (Apache-2.0 training code + fold-safe checkpoint trained on competition data)
ahmedberatozer/casmi26-iceberg, ahmedberatozer/casmi26-glacier, ahmedberatozer/casmi26-fiora-os-v1, ahmedberatozer/casmi26-dreamsfp-d2, ahmedberatozer/casmi26-mist-msg-v1, ahmedberatozer/casmi26-native-full1-hardneg, ahmedberatozer/casmi26-pubchem-tier, ahmedberatozer/casmi26-v2-pool, ahmedberatozer/casmi26-v4b-models, ahmedberatozer/casmi26-v3-models, ahmedberatozer/casmi26-fpnet-full1, ahmedberatozer/casmi26-training-code
aryanawasthiteykik/casmi26-gnps-community-cc0 (CC0, NIST14-removed GNPS community libraries)
senanuretin/casmi26-massbank-cc0-202603 (CC0 MassBank 2026.03)
samartalwar/casmi-2026-spectral-library-massbankharmonized & taeyangg4/casmi26-extlib-gnps-full (strictly filtered with NIST-clean filter removing any NIST-derived records)
sergiomalv/casmi-chebi-lmsd-structures (CC BY 4.0 ChEBI + LIPID MAPS)
franciscoangulo/casmi26-pubchemlite-cc0-candidate-fingerprints (CC0 PubChemLite)
hengck23/hengck23-dreams-enveda-casmi26 (MIT DreaMS assets)
sanpier/casmi-spectrum-model-v1 (Apache 2.0, trained exclusively on train.parquet)
kozykappa/casmi26-formula-and-fragmentation (CC BY 4.0 chemical evidence tables)
metric/rdkit-2026-3-3-wheel (Official metric RDKit wheel)

Any additional self-generated model weights, precomputed caches, or 1-step virtual natural product libraries are generated strictly from our MIT-licensed code and the permitted public sources disclosed above, and will be made fully reproducible.


---

## [765446] External Data, Pretrained Models & Public Assets Disclosure — Team 扣一送地狱火

xiangqi zhang · posted 2026-12-06 13:12 · last comment None · votes -6 · comments 4 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765446

Hello Hosts and fellow competitors,

Ahead of the December 7, 2026 (23:59 UTC) Entry & Team Merger deadline, and in accordance with the competition rules and Host clarifications (Topics 750330, 760397, 762928, 763616), our team (扣一送地狱火) proactively discloses all publicly available external datasets, open-source pretrained models, public competition-shared Kaggle datasets/notebooks, offline wheels, and our team's competition-trained weights that may be used across our final-week iterations and our two final submissions (Slot 1: performance track; Slot 2: 100% open-source clean-room reproducible track).


1. Open-Source Pretrained MS/MS & Tabular Models (Zero Commercial NIST)
All listed upstream checkpoints are publicly available, open-source, and free of commercial NIST training data:




Model / Asset
Upstream Source & Reference
License / Host Ruling
Notes / Checkpoints




ICEBERG 2.1
https://github.com/samgoldman97/ms-pred (MassSpecGym pretrained); Kaggle mirrors dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, ahmedberatozer/casmi26-iceberg, andreastoescher/casmi26-msp-iceberg-t4-v1, arumpuri/ms-pred-offline-v1
MIT License (Host Topic 761105 / 750330)
gen.pt, inten.pt (MassSpecGym) + our competition-train.parquet-only [M+H]+ intensity head inten_p3_full15k_best.pt (49ba611f...).


GLACIER
https://github.com/samgoldman97/ms-pred (MassSpecGym pretrained); Kaggle mirrors dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, ahmedberatozer/casmi26-glacier, seyitkaangunes/casmi26-glacier, syrmez/glacier-checkpoint, arumpuri/ms-pred-offline-v1
MIT / Apache-2.0 / upstream open weights (Host Topic 761105 / 750330)
glacier.pt / glacier_msg.ckpt (MassSpecGym).


FIORA-OS v1.0.0
https://github.com/BAMeScience/fiora (Nowatzky et al., BAM Germany; open MSnLib-only checkpoint, zero NIST)
Code: MIT; Pretrained Weights: CC-BY-4.0
fiora_OS_v1.0.0_state.pt (SHA-256 83221e187991f116a8aed1bf272dd656cf31721a177dcbb0239f414c8df31a0e) + our competition-train.parquet-only [M-H]- fine-tune fiora_timstof_neg_clean_best.pt (364911d9...).


DreaMS SSL / Embedding Backbone
Zenodo 10997887 (https://zenodo.org/records/10997887, Bushuiev et al., Nature Biotechnology 2025); Kaggle mirror hengck23/hengck23-dreams-enveda-casmi26 (MIT)
MIT / CC-BY-4.0 (Host Topic 760397 explicitly approved)
dreams_ssl_model.ckpt (4b73da58...), embedding_model.ckpt, extracted backbone dreams_ssl_backbone_verified.pt (879d4297...) + OOF probe heads trained strictly on official train.parquet.


MIST (MassSpecGym, No-Aug)
Zenodo 23303289 (https://zenodo.org/records/23303289, Goldman et al.)
MIT License
mist_msg_noaug.ckpt (zero NIST; non-augmented MassSpecGym checkpoint).


UltraMS (Unsupervised)
https://github.com/Dsadd4/UltraMS, Zenodo 23966051; Kaggle develuse/casmi26-ultrams-head-20261206 & develuse/casmi26-ultrams-evidence-20261206
Apache-2.0
UltraMS-Unsupervised pretrained backbone & open U-head.


FRIGID
Zenodo 19685145; Kaggle heliosli/casmi26-frigid-e1
Open Source
Pretrained open MS/MS fragmentation/retrieval checkpoint.


DiffMS
Zenodo 15122968
MIT / Open Source
Pretrained diffusion MS/MS checkpoint.


DualLGD
Zenodo 20281201
Open Source
Pretrained open MS/MS latent graph checkpoint.


CFM-ID 4.0
https://bitbucket.org/wishartlab/cfm-id-code (Wang et al.)
MIT / Open Source
Open-source competitive fragmentation modeling predictors.


MS2DeepScore 2.0
https://github.com/matchms/ms2deepscore (de Jonge et al.)
Apache-2.0
Open-source spectral similarity embeddings.


TabPFN v2 / v2.5+
Prior Labs (https://github.com/PriorLabs/TabPFN)
Apache-2.0 / Open Weights
Tabular foundation model for ranker/meta-calibration experiments.



(Explicitly excluded: commercial NIST libraries/checkpoints, MS2Forge [removed Nov 29], ZINC-trained ChemBERTa [non-redistributable], and unknown-license pools such as Mcule.)


2. Public Chemical Structure Catalogs, Documentation Priors & Open Spectral Libraries (Zero Commercial NIST)

Official Competition Data & Open Enveda Releases:
Kaggle Competition Data: enveda-CASMI26-molecule-id-mass-spectra (train.parquet, test.parquet, CC BY-NC 4.0).
Zenodo Enveda-180 open releases (https://zenodo.org/records/20436851, https://zenodo.org/records/21346580, CC BY 4.0).
PubChem, PubChemLite & Documentation / Popularity Priors (CC0 / Public Domain / CC BY 4.0 / Apache-2.0; PubChem metadata & src_spectral_library/MSDC approved per Host Topic 760328):
dmitriigluzdov/casmi26-pubchem-popularity-prior
sanpier/catalogue-experiment-saner
keithtyser/casmi26-open-pubchem-tier-v1 (CC BY 4.0)
christianakenyeres/pubchemlite-for-exposomics (CC BY 4.0) & Zenodo 22953038
syrmez/pubchemlite (Apache-2.0)
kyuoma45/casmi26-pubchemlite-cc0-candidate-fingerprints (CC BY 4.0)
antoniabeatrizsoler/pubchem-binned-antonia-soler (Apache-2.0)
arumpuri/pubchem-mass-shards-v1 (Apache-2.0)
edudev-commons-org/pubchem-compounds (CC0)
LOTUS & ISDB Natural Products (CC0 / CC BY 4.0):
Upstream LOTUS (https://lotus.naturalproducts.net/, Zenodo 19360665) & ISDB 5.0 LOTUS (Zenodo 14515003)
hdhsjdjd/casmi26-lotus-only-natural-products (CC0)
qwertykeypadapple/casmi26-lotus-candidates (CC0)
COCONUT 2.0 Natural Products (CC0 / Public Domain / Apache-2.0 / CC BY):
Upstream COCONUT (https://coconut.naturalproducts.net/)
coltondowning/natural-product-structure-library-full (CC0) & coltondowning/natural-product-candidate-library (CC0)
abhirampanuganti/coconut-natural-products-december-2026 (CC0)
christianakenyeres/coconut-external-pool (CC0)
rohithsrinivaas/coconut-np-formula-index (CC0)
deepernet/casmi26-coconut-notier (CC0)
arumpuri/enveda-coconut-v1 (Apache-2.0)
prvsiyan/coconut-casmi26-candidates (CC BY-NC-SA 4.0)
ChEBI, LIPID MAPS, NPAtlas, HMDB, EPA DSSTox & Open Bio-Structure Banks:
Upstream open databases: ChEBI (https://www.ebi.ac.uk/chebi/, CC BY 4.0), LIPID MAPS (CC BY 4.0), NPAtlas (CC BY 4.0), HMDB (CC BY-NC 4.0), EPA CompTox/DSSTox (CC0 / Public Domain).
christianakenyeres/chebi-chemical-entities-of-biological-interest (CC BY 4.0)
prvsiyan/chebi-lipidmaps-casmi26 (CC BY-NC-SA 4.0)
nawapbastola/casmi26-b4plus-banks (open structure/mass banks)
thedevastator/open-source-natural-product-annotations (CC0)
Open MS/MS Spectral Libraries — MassBank, MoNA, MassSpecGym, FragHub & GNPS (Zero commercial NIST; GNPS-NIST14-MATCHES ~117 records explicitly permitted per Host Topic 763616):
Upstream MassBank (https://massbank.eu/, commit 72980b3af504cfd1e89ac54d7698d3da45d85a58, retaining per-record CC0 / CC BY / CC BY-SA terms and excluding NC/ND/CASMI records), MoNA (https://mona.fiehnlab.ucdavis.edu/), GNPS (https://gnps.ucsd.edu/), MassSpecGym (https://huggingface.co/datasets/roman-bushuiev/MassSpecGym, MIT / CC-BY).
Harmonized GNPS + MassSpecGym MS/MS release (Luca Cappelletti, Zenodo v3, DOI 10.5281/zenodo.20042904, CC BY 4.0, https://zenodo.org/records/20042904).
samartalwar/casmi-2026-spectral-library-massbankharmonized
xiangjiangzhou/casmi26-permitted-massbank-20261115 (strictly CC0/CC-BY, is_casmi_subset == False, 64,477 spectra)
giamyy/massbank-msnlib-v2 (Apache-2.0) & hsosneisj/massbank-ms (Apache-2.0)
taeyangg4/casmi26-extlib-gnps-full
xianyu3/casmi26-gnps-multiplex-clean-20261128 (CC0)
takumuhata/casmi26-extlib (CC0)
arsen123/casmi26-fraghub-novel-refs (CC BY 4.0)


3. Public Competition-Shared Kaggle Notebooks, Community Models, Virtual Tiers & Offline Wheels

Offline Python / RDKit Wheels (BSD-3-Clause / MIT / Apache-2.0):
metric/rdkit-2026-3-3-wheel, aidensong123/casmi26-offline-rdkit-2026033
develuse/casmi26-rdkit-2025-3-6-cp313, christianakenyeres/rdkit-2026-9-3-wheel
PyPI offline wheels for isolated ICEBERG/GLACIER subprocesses: rdkit 2025.3.6 (cp312 ed5565d4..., cp313 8bb52f5f...), einops 0.8.2 (54058201...), pytorch_lightning 2.6.6 (71f95c7b...), torchmetrics 1.9.0 (bfdcbff3...), lightning_utilities 0.15.3 (6c55f1be...).
Newly Open-Sourced Community Neural-Physical Scorers & Code (CC0 / MIT / Apache-2.0 / CC BY 4.0):
6-Paradigm All-Polarity Scorers (jnliang, all CC0-1.0):
jnliang/casmi26-scorer-v10-fwdfrag, jnliang/casmi26-scorer-v9-fwdfrag, jnliang/casmi26-scorer-v7-crossphys, jnliang/casmi26-scorer-v7-xinst, jnliang/casmi26-scorer-v11-isomercross
Other Open Community Models, Analog/Retrieval Bundles & Training Code:
develuse/casmi26-ultrams-head-20261206 & develuse/casmi26-ultrams-evidence-20261206 (Apache-2.0)
aideesis/casmi26-dn-model-v1 (CC0)
ozertuu/casmi26-analog-channel (CC0) & vasg69/casmi26-v66ag-analog-bundle (Apache-2.0)
vaibhav486/casmi26-foldsafe-c3-inputs (CC0)
cherie01/casmi26-rlite-generation-code (MIT)
antoniabeatrizsoler/pretrained-models-casmi26-antonia-soler (Apache-2.0)
sid0sid/casmi26-v14-assets (CC0) & sid0sid/casmi26-v13-spec2fp (CC0)
nguyenchicuong/casmi26-glacier-neg-train (CC BY 4.0)
n10705013/casmi26-align-weights-1011 (CC BY 4.0) & n10705013/casmi26-align-train-inputs-1014
monarch252001/casmi26-bio-hybrid-v4-weights (CC0), srinath2495/casmi26-timstof-np-model-weights (CC0), lugal39995/enveda-casmi26-sota-models (CC0), mrcyrilgoud/casmi-cyril-e112-model (CC0), mrcyrilgoud/casmi-cyril-ar-model (CC0)
harrystalin/casmi26-scorer-own-model (CC0), harrystalin/casmi26-scorer-prep (CC0), iheng88/casmi26-e033-vt-meta-lgbm (CC0)
odyssey189/casmi26-c-release-1205-code (Apache-2.0), ishankarnick/casmi26-vt-training-code (MIT)
pablodiegoo/casmi26-forensic-shift-and-difficulty-priors (CC0), deepernet/casmi26-formula-prior (CC0), deepernet/casmi26-e180-nontrain-tab (CC BY 4.0)
f0909172434/enveda-own-ranker-rows-c3r (CC0) & f0909172434/enveda-own-ranker-rows (CC0)
arumpuri/enveda-merge-v1 & arumpuri/enveda-merge-v2 (Apache-2.0)
heliosli/casmi26-pxv2-deploy (CC0), heliosli/casmi26-rt-np, heliosli/casmi26-denovo-v3, heliosli/casmi26-joint-ranker, heliosli/casmi26-rr-v3
flyfish666/casmi26-ms-gpt-20261031-public-assets, flyfish666/casmi26-ms-gpt-msg20261031-profile
arkadiybagdsaryan/casmi-secondary-search-assets, nikitayagodintsev/casmi26-multiview-retrieval-weights-b89d14, suyuchuan/casmi26-train-compact (CC0), dmitriigluzdov/casmi26-identity-disjoint-validation-folds
Core Public Competition Baseline Notebooks & Shared Assets (used in our Slot 1 performance track; fully excluded from our standalone Slot 2 clean-room reproducible track wherever upstream training scripts are incomplete):
Public Notebooks: jnliang/casmi-e160-0524-strat-keep1-6p-h1n1, omerfarukmerey/casmi26-lb-0-524-rerank-only-where-it-helps, ozertuu/0-524-casmi26-dual-neural-physical-isomer, romantamrazov/casmi-2026-spectral-parallax, davutkursun/casmi26-v66ag-guarded-overlay-cell, mizeroluckygall/casmi26-group-aware-late-reranking-on-v66ag, kozykappa/casmi26-beyond-0-524-late-stage-rerank-tuning, alexchilton/casmi26-0-524-what-moved-the-board-79-arms, jiyuhao1213/casmi26-v214, jiyuhao1213/casmi26-v215, banany338/casmi26-v66ag-explained-public-inputs-only, dennis6886/casmi26-candidate-rank-stability, dennis6886/casmi26-parent-spectrum-reranking, koushikrudra/lb-0-521-casmi-overlay-gli, kozykappa/casmi26-lb-0-521-isomer-fusion-as355, josepedrosolano/casmi26-v66ag, popwenman/casmi26-scorer-train-v80, alexchilton/casmi26-scorer-train-v80.
Shared Public Datasets: dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, dmitriigluzdov/casmi26-fold-safe-fpnet, dmitriigluzdov/casmi26-natural-product-knowledge-table, dmitriigluzdov/casmi26-natural-product-panel-benchmark, sanpier/casmi-spectrum-model-v1 (Apache-2.0), taeyangg4/casmi26-fr3to25-clean, ishankarnick/casmi-scorer-x1full, ishankarnick/casmi26-vt0, ishankarnick/casmi26-vtlp, ishankarnick/casmi26-vtpid, bgunshui/casmi26-scorer-v2-model, ahmedberatozer/casmi26-fpnet-full1, ahmedberatozer/casmi26-pubchem-tier, ahmedberatozer/casmi26-v2-pool, ahmedberatozer/casmi26-v3-models, ahmedberatozer/casmi26-v4b-models, prvsiyan/casmi26-ranker-features, prvsiyan/casmi26-fp-models-v2, megayak/casmi26-simulated-ranker-rows.


4. Our Team's Competition-Trained Weights & Calibration Tables (100% Zero NIST, Reproducible Training Code)
All weights and calibration tables below were trained or fit strictly on official competition train.parquet (+ permitted CC0/CC-BY spectra listed above, zero commercial NIST) with full reproducible training/fitting scripts and SHA-256 verification manifests (packaged in our private submission bundles xiangqizhang/casmi26-r3-gold-assets, xiangqizhang/casmi26-v3-slot1-assets, xiangqizhang/casmi26-v2clean-adr009-assets, xiangqizhang/casmi26-v2clean-a6-addon):


FPNet4263 4,263-bit multi-fingerprint encoders (RDKit 2026.03.3, all 10 adducts, official train.parquet only):
fpnet4263_adr009_best.pt (2aaee493db6b995bfc09107c94842a0f55ec00aae34f45f8e226de504623c9ba), plus split encoders p1_f0_best.pt (d86c038a...), p1_f0_multispec_best.pt (3499539e...), p1_v2_best.pt (c2dbd553...), p1_amed_best.pt (81879326...), p1_amed_multispec_best.pt (49687512...).
Competition-Fine-Tuned Forward, Fragment-Graph & SSL Heads (official train.parquet only, canonical-disjoint splits):
inten_p3_full15k_best.pt (49ba611fe34b74db671701e5fa6466be1ffa93da66104acb70af2f2a8977aea2, ICEBERG [M+H]+ intensity head)
fiora_timstof_neg_clean_best.pt (364911d9654a50af5b95e59942e89ba5d3105445ffe54016f0d13aa8e90041b4, FIORA [M-H]- timsTOF head)
dreams_probe_true_dreams.pt (e9d70626...), dreams_multispec_best.pt (5db27a21...), and our final-week competition-trained local graph-reachable bond-cleavage & neutral-loss peak-fragment discriminator (standalone lightweight chemistry-only checkpoint local_chem_only or multi-seed clean-room ensemble, trained strictly on official train.parquet canonical-disjoint splits with full reproducible scripts, if selected).
Competition-Fit Differential-Peak Calibration & IDF Tables (fit strictly on official train.parquet, zero external spectra):
r3_q_calib_tables.pkl (88ca227eb4df55876fa208cc63317b576551955321cb25e28cc5ac4ac3183abe, 168 empirical-Bayes strata fit on 633 zero-leakage train.parquet pairs via fit_r3_q_calib_tables.py & r3_diff_peaks.py)
r3_peak_idf_train_no_e180.pkl (bea2e330137f43132829f1439c2ae32683c6bcc30bced81c87b360661199ed95, m/z bin IDF table fit on non-enveda-180 rows of official train.parquet).

5. Clean-Room Reproducibility Commitment (Dual-Slot Insurance)

Slot 1 (Performance Track): Combines verified public baseline pipelines with our orthogonal forward physics (ICE_P3_HNa, FIORA-Neg/Pos, calibrated differential peaks d_s) and FPNet-4263.
Slot 2 (100% Open-Source Clean-Room Reproducible Track — ADR-009): Strictly excludes ALL public upstream artifacts lacking full public training scripts or clear licenses (including analog_ranker3.txt, bgunshui/casmi26-scorer-v2-model, script-less jnliang CC0 checkpoints, and legacy unverified bundles), relying exclusively on official train.parquet, CC0/CC-BY/MIT/Apache-2.0 libraries, MIT/CC-BY-4.0 pretrained checkpoints, and our own reproducible training code.

Best regards,

Team 扣一送地狱火

> **xiangqi zhang** (2026-12-07 17:10, votes 0): Addendum #4 (2026-12-07 UTC — Public 0.531 Neural Rank-1 Swap Notebook & jnliang CC0-1.0 Scorer Training Code Citation)
> Ahead of the 2026-12-07 23:59 UTC disclosure cutoff, Team 扣一送地狱火 (xiangqizhang) logs two final public competition references (adding zero new external data or pretrained weights beyond our root disclosure Discussion #765446 and Addenda #1–#3):
> 
> 
> Public Notebook — sanpier/casmi26-lb-0-531-neural-rank-1-swap (and identical lineage / dennis6886/casmi26-spectral-neighbour-reranking):
> 
> 
> Adds 0 new datasets, 0 new models, and 0 new kernels compared to our already-disclosed 0.527 N12 pipeline (kozykappa/casmi26-lb-0-527-6-scorer-fusion-analog-n12).
> Reuses the four neural scorer outputs already computed inside e160 (V10, V9, V7 CrossPhys, V11) to perform guarded same-formula Rank-1/Rank-2 swaps on ICE-blind lists (library_max < 0.825). Evaluated strictly on zero-exposure local holdouts before any adoption or stacking with our team's Keith 94.3M sidecar / contrastive models.
> Upstream Training-Code Provenance — jnliang/casmi26-scorers-training-code (CC0-1.0, published 2026-12-07):
> 
> 
> Logged for audit provenance of the five already-disclosed jnliang scorer checkpoint datasets (V7 XInst, V7 CrossPhys, V9 FwdFrag, V10 FwdFrag, V11 IsomerCross), confirming they were trained exclusively on official competition train.parquet (0 external MS/MS libraries, 0 NIST).
> Explicitly Audited & Excluded (NOT Used):
> 
> 
> n10705013/casmi26-align-train-inputs-1014 (licenses: other / internal REF dataset) and adityaraj0612/casmi26-exp491-v531-dreams-stack — audited on 2026-12-07 UTC and strictly excluded from our pipeline due to restrictive/non-open dataset license.

> **xiangqi zhang** (2026-12-07 08:46, votes 0): Addendum #3 (2026-12-07 UTC — Reproducible β1 Contrastive Model Training Architecture & Exact Open Spectral Library Provenance / Hashes)
> Ahead of the 2026-12-07 23:59 UTC disclosure cutoff, Team 扣一送地狱火 (xiangqizhang) adds the following exact architecture description and upstream version/hash pinning for assets already referenced in our root disclosure (Discussion #765446):
> 
> 
> Team-Trained Contrastive Dual-Tower Retrieval / Isomer Models (100% Reproducible, Zero Commercial NIST)
> 
> 
> Architecture: FPNet spectrum encoder (initialized from dmitriigluzdov/casmi26-fold-safe-fpnet or ahmedberatozer/casmi26-fpnet-full1, MIT) and/or DreaMS SSL spectrum backbone (Zenodo 10997887 CC BY 4.0 / roman-bushuiev/DreaMS MIT, explicitly permitted per Discussion #760397#3557921), paired with a lightweight spectrum projection head and a nonlinear 10,226-bit molecule tower trained with InfoNCE contrastive loss.
> Negative Mining & Supervision: Trained against same-formula hard negatives plus mass-window random negatives sampled from keithtyser/casmi26-open-pubchem-tier-v1 (CC BY 4.0 index + MIT reader), supervised strictly on official competition train.parquet plus per-record license-audited, NIST-free open spectra listed below (cross-library deduplicated by accession, normalized peak hash, raw key, and official RDKit 2026.03.3 tautomer key; full reproducible training scripts and SHA-256 manifests preserved).
> Exact Upstream Snapshot, Zenodo Version & Hash Pinning for Open Spectral Libraries (Zero Commercial NIST)
> 
> 
> GNPS Community Library Snapshot (scigantic-gnps-libraries, 2026-10-22 snapshot, CC0 deposited spectra):
> Upstream snapshot MD5: 22d30be090f0b088082f5fa23de0c06e
> Our deterministically converted, NIST14-excluded (after_drop_nist14_matches) training-schema file (gnps_cc0_trainschema.parquet, 506,939 spectra across 59,039 structures, of which 357,199 records originate from MSNLIB-POSITIVE / MSNLIB-NEGATIVE): SHA-256 116785089fd8937c3fe9313bdcd08a9f75d75157874cc54b489f2a5ee1e8a45f.
> MSnLib Upstream Zenodo Record Pin (for giamyy/massbank-msnlib-v2, Apache-2.0 wrapper):
> Verified 9/9 MGF files matching upstream Zenodo record 21105617 (CC BY 4.0 attribution). Overlapping MSNLIB spectra across GNPS and Zenodo mirrors are strictly deduplicated prior to training.
> MassBank Per-Record License Discipline:
> Training uses strictly per-record CC0 / CC BY / CC BY-SA (non-NC, is_casmi_subset == False) records from upstream MassBank commit 72980b3af504cfd1e89ac54d7698d3da45d85a58 / xiangjiangzhou/casmi26-permitted-massbank-20261115 (64,477 spectra), rather than treating mixed-license bundles (samartalwar/casmi-2026-spectral-library-massbankharmonized) as blanket CC0/CC BY.
> Excluded from Contrastive Training: Commercial NIST libraries, propagated combinatorial libraries (MULTIPLEX-SYNTHESIS-LIBRARY-ALL), and external Zenodo Enveda-180 releases (20436851 / 21346580) are excluded from our contrastive model training corpus.
> Dual-Slot Reproducibility Boundary (Reaffirmed)
> 
> 
> As disclosed in our root post (765446), our performance track (Slot 1) builds on public competition pipelines plus our reproducible components, while our standalone clean-room track (Slot 2) strictly excludes any public upstream checkpoints lacking complete public training code so both tracks remain transparently documented for final writeup and verification.

> **xiangqi zhang** (2026-12-07 07:26, votes 0): Addendum #2 (2026-12-07 UTC — Reproducible Public Model Checkpoints, Training Code & License Clarification)
> In accordance with the external data & reproducibility guidelines (Discussion #750330 and Discussion #760397), Team 扣一送地狱火 (xiangqizhang) discloses the following additional public Kaggle assets with complete public training code/logs, plus one license wording clarification:
> 
> 
> Public Reproducible Spectrum-to-10,226-Bit FP & Contrastive Isomer Models (Full Public Training Code & Logs)
> 
> 
> DreamsFP D2: ahmedberatozer/casmi26-dreamsfp-d2 (dataset v1, 2026-10-19, dreamsfp_d2.pt, SHA-256 262c68612841fbb17e3025c6dc38fcd0d3ee323134200ea609841bac61d7cec6)
> License & Upstream Provenance: Loader/training code MIT (ahmedberatozer/casmi26-training-code v2, dreams_ft/train_dreams_fp.py, runs.jsonl line 11); weights fine-tuned exclusively from the official DreaMS self-supervised checkpoint (Zenodo 10997887 CC BY 4.0 / Hugging Face roman-bushuiev/DreaMS MIT) on competition train.parquet (via ahmedberatozer/casmi26-spec-cache v1 & ahmedberatozer/casmi26-v2-pool). Zero NIST data.
> NX Contrastive Isomer Model: ahmedberatozer/casmi26-nx-model (dataset v2, 2026-10-25, nx_full1_final.pt, nx_fold0_final.pt, nx_train.py, nx_rerank.py, nx_rules.py, SHA256SUMS.txt)
> License & Upstream Provenance: Training & inference code MIT; trained on competition train.parquet (ahmedberatozer/casmi26-spec-cache v1) and COCONUT structures (CC BY 4.0) with casmi26-v2-pool, casmi26-fpnet-full1, and dmitriigluzdov/casmi26-fold-safe-fpnet. Zero NIST data.
> Training Code & Preprocessed Competition Spectrum Cache:
> ahmedberatozer/casmi26-training-code (dataset v2, 2026-10-19, MIT code + exact reproducibility logs & SHA-256 records for fe_A/fe_B/fe_D/fpnet_full1/dreamsfp_d2/ranker_v4b)
> ahmedberatozer/casmi26-spec-cache (dataset v1, 2026-10-14, preprocessed competition train.parquet spectrum cache used by the above MIT trainers)
> Long-Schedule Spectrum-Candidate Model: ahmedberatozer/casmi26-spectrum-model-long (dataset v1, 2026-10-25, longer-schedule retrain of sanpier/casmi-spectrum-model-v1 with byte-identical code & logs on competition train.parquet, optional evaluation/challenger use)
> FIORA OS v1.0.0 Packaged Dataset: ahmedberatozer/casmi26-fiora-os-v1 (dataset v2, 2026-10-03, MIT repo pin 21dc75bf10e76f807414dd2e7370d326fb8149a5, MSnLib v7 CC BY 4.0 weights & offline wheel manifests; matches the FIORA OS v1.0.0 already disclosed in the root post)
> License Precision Clarification (Updating Addendum #1)
> 
> 
> keithtyser/casmi26-open-pubchem-tier-v1 (dataset v1): the Kaggle dataset/index license is CC BY 4.0 (built from U.S. NLM NCBI PubChem Public Domain + LOTUS CC0 1.0 + COCONUT CC BY 4.0) and the reader module (fingerprint_index.py) is MIT.
> keithtyser/casmi26-ver30-frontier-trainers-src: identified, license unknown — NOT used.
> sid0sid/casmi26-v15-assets (v2, CC0-1.0, disclosed in Addendum #1): audited locally; NOT used in our active submission pipeline (missing public featurizer/training scripts for spec2fp_v3/v2 and dreams_np_best.pt).
> 
> All assets above are publicly available before the disclosure deadline, strictly NIST-free, and used with full attribution under their respective source licenses.

> **xiangqi zhang** (2026-12-07 06:48, votes 0): External Data & Pretrained Assets Disclosure — Addendum #1 (2026-12-07 UTC, Pre-Deadline Update)
> Team: 扣一送地狱火 (xiangqizhang, huanpro, Like333333777)
> 
> Parent disclosure topic: discussion/765446 (originally published 2026-12-06 13:12:55 UTC).
> 
> All additions below are 100% public, zero-NIST (strictly compliant with Rule #750330 and Host guidance #760397), disclosed ahead of the 2026-12-07 23:59 UTC deadline.
> 
> 1. Additional Public Community Notebooks & Datasets (Dec 6–7 Updates)
> 
> 
> 
> Asset Slug / URL
> Version / License
> Purpose & Provenance Notes
> 
> 
> 
> 
> kozykappa/casmi26-lb-0-527-6-scorer-fusion-analog-n12 (https://www.kaggle.com/code/kozykappa/casmi26-lb-0-527-6-scorer-fusion-analog-n12)
> Public Notebook (based on jnliang/casmi-e160-0524-strat-keep1-6p-h1n1 + yunlong TOP_NEIGHBOURS=12)
> Single-parameter analog neighbour recall setting (TOP_NEIGHBOURS: 8 -> 12) using the same 23 already-disclosed public datasets.
> 
> 
> sid0sid/casmi26-v15-assets (https://www.kaggle.com/datasets/sid0sid/casmi26-v15-assets)
> Dataset v2 · CC0-1.0
> Upgrades our previously disclosed sid0sid v13/v14 entry: spec2fp_v3_best.pt (10,226-bit Spec2FP-v3), dreams_np_best.pt (10,226-bit DreaMS-NP fine-tuned from MIT DreaMS), v15_ranker_bundle.pkl, and NIST-free Analog v2 modules (author-attested zero-NIST).
> 
> 
> ryotakaki/casmi26-own-scorer-v1 & ryotakaki/casmi26-own-scorer-v80 (https://www.kaggle.com/datasets/ryotakaki/casmi26-own-scorer-v1, .../casmi26-own-scorer-v80)
> Dataset v2 · Apache-2.0
> Clean-room re-trained reproducibility / supply-chain verification copies of v1/v80 scorers (byte-parity audit only; not double-counted as independent ensemble votes).
> 
> 
> 
> 2. Public Datasets Explicitly Audited & NOT Used (Pending License Clarification)
> 
> 
> 
> Asset Slug
> API License
> Status
> 
> 
> 
> 
> iglovikov/casmi26-pubchem-fp & iglovikov/casmi26-vt-fp
> Dataset v1 · unknown
> Identified during Dec 7 public catalog scan; NOT used in training or submission unless explicit open licensing and underlying row-mapping provenance are publicly confirmed. Our retrieval work relies strictly on already-disclosed, explicitly licensed open resources (keithtyser/casmi26-open-pubchem-tier-v1 MIT, dmitriigluzdov/casmi26-pubchem-popularity-prior, ishankarnick/casmi26-vt0).
> 
> 
> 
> 3. Additional Team-Trained Models (Trained Strictly on Competition Training Data + Approved Disclosed Sources)
> In addition to our previously disclosed team-trained models, our team may train and evaluate the following fully reproducible, zero-NIST models using competition train.parquet spectra and approved open fingerprint/structure indices (with full training scripts, canonical InChIKey14 + Murcko scaffold splits, configs, and SHA-256 weight fingerprints archived for verification):
> 
> 
> Mass-window hard-negative candidate selector & abstention head (trained on out-of-fold mass-window hard negatives to select/abstain on out-of-top-25 candidate rescue).
> 10,226-bit multi-backbone spectrum-to-fingerprint retrieval predictor(s) (trained on leak-free competition train.parquet + already-disclosed zero-NIST open MS/MS spectra, aligned to the open MIT keithtyser/casmi26-open-pubchem-tier-v1 10,226-bit index).


---

## [765432] External Data & Pretrained Model Disclosure — Team Marlubie

Kuan-Chieh Huang · posted 2026-12-06 12:00 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765432

Ahead of the Dec 7 (23:59 UTC) external data and pretrained model disclosure deadline, here is the disclosure for our CASMI 2026 solution (team Marlubie).## How our submissions are producedAll of our submissions are by-ref runs of public competition kernels. We do not fork them with new data, and we add no external data of our own: our changes are parameter-level only (fusion keep / rank-1 lock, lambda, FCLC and ACR gates, MultiCE stage toggles) inside those public kernels.## Public competition kernels we run- xinghe0124/casmi26-v130-omer524-fork v1 — a byte-identical copy of omerfarukmerey/casmi26-lb-0-524-rerank-only-where-it-helps (our current best, 0.524)- shalukumari456/casmi26-exp446-omer-v215-fclc v1- jiyuhao1213/casmi26-v215 v1 and jiyuhao1213/casmi26-v216 v1- panyizhouhahaha/casmi26-0-521-fuse75-as355 v1 and panyizhouhahaha/casmi26-0-521-an2-as355 v1- torrreeesss/casmi26-0522-multice-fusion v1- hanzalatafzeel23/casmi26-exp423-acr3-as355-fclc v1- mizeroluckygall/casmi26-v66ag-nlc-formula-consensus-iceber v1- dovydigital/casmi26-as355-065-repro-1205 v1- kozykappa/casmi26-lb-0-521-isomer-fusion-as355 v2 (lineage parent of our v215 runs)## Public pretrained models (as used by those kernels)- ICEBERG 2.1 and GLACIER (coleygroup/ms-pred, MIT license) — the public checkpoints, pre-trained on MassSpecGym, used for forward MS/MS prediction.- We note the open question raised in discussion 765066 about MassSpecGym provenance (it aggregates public libraries and may contain NIST-derived records that cannot be separated after its cleaning step). We disclose the checkpoints exactly as we use them and will follow the host's ruling; if they are not acceptable for prize eligibility, we will switch to a pipeline that does not use them.## Public chemical and spectral databases (as bundled in those public kernels' datasets)- PubChem / PubChemLite, COCONUT, LOTUS, NPAtlas, GNPS, MassBank, MoNA, Enveda-180## Our own additions- Parameter-level changes only, as listed above. No additional external data, and no NIST data or NIST-derived spectra of our own.Happy to provide any further detail needed for compliance verification.


---

## [765403] External Data & Pretrained Model Disclosure  - Molecule Smiles

Tumis · posted 2026-12-06 08:10 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765403

Comprehensive Pre-Deadline Disclosure — Team Molecule Smiles (Updated 2026-12-07)
Ahead of the December 7, 2026 (23:59 UTC) Entry & Team Merger deadline, below is the exhaustive list of publicly available external datasets, open-source pretrained models/architectures, and open-source software libraries currently used or potentially evaluated in our CASMI 2026 team solution.

Strict Compliance & Reproducibility Statement:


Zero proprietary / commercial spectral libraries or NIST-derived weights: We strictly exclude NIST 14/17/20/23/26, Wiley, METLIN, mzCloud, commercial Bruker MetaboBASE, commercial SCIEX NP, DrugBank, SIRIUS/CSI:FingerID/CANOPUS (#751373), DreaMS embedding_model.ckpt, CFM-ID 4 stock weights, MassFormer stock weights, ICEBERG/GLACIER NIST'23 checkpoints, FraGNNet published NIST20 checkpoints, raw ZINC20/22 bulk downloads, and MolDeBERTa.
Zero opaque third-party Kaggle bundles (#764288, #762314): All competition-trained models (including our custom first-principles differentiable physics/RRKM models trained strictly from scratch), candidate catalogues, spectral indices, and virtual natural-product / biotransformation tables are built strictly by our own reproducible scripts from official train.parquet and the primary open sources listed below.
Strict pre-competition spectral cutoff (< 2026-10-01): External spectral libraries exclude post-start releases (e.g., MassBank 2026.11, post-2026-10-01 GNPS spectrum IDs, and post-launch MoNA Enveda-180 mirrors).
License & Rules compliance: Every resource below is freely and publicly accessible to all participants under permissive or open non-commercial licenses (CC0, CC BY, CC BY-SA, CC BY-NC, MIT, Apache-2.0, BSD), consistent with Official Rules §§2.5–2.6, §2.8, and Host rulings #745228, #746430, #750330, #751373, #757307, #760397, #761105, #761952, #762928, and #763616.


1. Open-Source Pretrained Models & Architectures
A. Active / Fine-Tuned on Competition + Permitted Open Data

DreaMS — NIST-free checkpoints ONLY (ssl_model.ckpt & embedding_model_massspecgym.ckpt)
Repo: https://github.com/pluskal-lab/DreaMS (MIT)
Weights: https://zenodo.org/records/10997887 (CC BY 4.0) / https://huggingface.co/roman-bushuiev/DreaMS (MIT)
Provenance: ssl_model.ckpt self-supervised on unlabeled GeMS/MassIVE spectra (allowed #760397); embedding_model_massspecgym.ckpt fine-tuned exclusively on MassSpecGym (#757307). embedding_model.ckpt (NIST20) is excluded.
FIORA OS (fiora_OS_v1.0.0, and optionally fiora_OS_v0.1.0)
Repo: https://github.com/BAMeScience/fiora (MIT code; open weights)
Provenance: Trained exclusively on open MSnLib v7 (Zenodo 16984129) / open MassBank+GNPS, zero NIST (allowed #751373). Fine-tuned by us on competition + permitted open spectra.
ICEBERG 2.1 & GLACIER (coleygroup/ms-pred, MassSpecGym checkpoints ONLY)
Repo: https://github.com/coleygroup/ms-pred (MIT, commit bccbed68)
Checkpoints: Official public MassSpecGym msg_simulation checkpoints (gen/best.ckpt, inten_contr/best.ckpt, GLACIER best.ckpt), fine-tuned by us on competition + permitted open spectra (allowed #757307, #761105; NIST'23 checkpoints excluded).
RDKit Contrib NP_Score (publicnp.model.gz)
Bundled in rdkit/Contrib/NP_Score of RDKit 2026.03.3 (BSD-3-Clause; Ertl et al., J. Chem. Inf. Model. 2008). Structure-only natural-product likeness score; zero spectra.

B. Optional Compliant Pretrained Models & Code-Only Architectures (For Potential Final-Week Evaluation)

MIST (mist_msg_noaug.ckpt, mist_canopus_noaug.ckpt, mist_contrastive_canopus_pretrain.ckpt) & MIST-CF — https://github.com/coleygroup/MIST (MIT; Zenodo 23303289, MIT), https://github.com/samgoldman97/mist (MIT; Zenodo 8316682, MIT), and https://github.com/samgoldman97/mist-cf (MIT); MassSpecGym / CANOPUS-NPLIB1 only (allowed #757307, #751373).
FRIGID (Class-3 De Novo Generation) — https://github.com/coleygroup/FRIGID (Apache-2.0) & https://zenodo.org/records/19685145 (CC BY-NC 4.0; MassSpecGym/NPLIB1 only; explicitly approved for prize-eligible solutions in #746430).
DiffMS (Class-3 Diffusion De Novo Generation) — https://github.com/coleygroup/DiffMS (MIT; MassSpecGym / CANOPUS & public fingerprint-to-structure checkpoints only, zero NIST).
FOAM (De Novo Elucidation via Forward Simulation) — https://github.com/coleygroup/foam (open-source; MassSpecGym-trained checkpoints only, zero NIST).
MADGEN (Scaffold-Based De Novo Generation) — https://github.com/HassounLab/MADGEN (open-source; MassSpecGym / CANOPUS splits only, NIST23 excluded).
UltraMS (UltraMS-Unsupervised & UltraMS-Search) — https://github.com/Dsadd4/UltraMS (Apache-2.0), https://huggingface.co/dsadd4/UltraMS-Unsupervised, https://huggingface.co/dsadd4/UltraMS-Search (corpus manifest: https://zenodo.org/records/23966051; public GNPS/MassIVE spectra, zero proprietary NIST).
MS2DeepScore 2.0 — https://github.com/matchms/ms2deepscore (Apache-2.0; Zenodo 10814307 / 13897744, public GNPS/MassBank/MoNA only; approved by name in #751373).
Spec2Vec — https://github.com/iomega/spec2vec (Apache-2.0; public GNPS weights, Zenodo 4173596).
msbuddy — https://github.com/Philipbear/msbuddy (MIT; public zero-NIST formula annotation weights msbuddy_data_v2.1.0 / v2.0.1 & public formula DBs).
NPClassifier v1 — https://github.com/mwang87/NP-Classifier (MIT code) & https://zenodo.org/records/5068687 (CC0 models/ontology; structure-only natural product taxonomy, zero spectra).
Structure-Only / General Language Models (Zero Spectra — per #751373 Q3):
ChemBERTa-77M-MTR / ChemBERTa-77M-MLM (DeepChem/ChemBERTa-77M-MTR, DeepChem/ChemBERTa-77M-MLM, MIT; pretrained strictly on 77M PubChem SMILES, zero ZINC, zero spectra).
MoLFormer-XL-both-10pct (ibm/MoLFormer-XL-both-10pct, Apache-2.0; structure-only molecular encoder, zero MS/MS spectra).
Uni-Mol (dptech/Uni-Mol-Models, MIT; 3D structure-only molecular encoder, zero MS/MS spectra).
Qwen3.5-0.8B-Base (Qwen/Qwen3.5-0.8B-Base, Apache-2.0; general text backbone, zero spectral libraries).
Code-Only Open-Source Architectures & First-Principles Rule References (Trained Strictly From Scratch on Permitted Data; Zero Third-Party NIST Weights):
FraGNNet (https://github.com/FraGNNet/fragnnet, BSD-2-Clause; published NIST20 weights excluded), MSNovelist (https://github.com/MeilerLab/MSNovelist, architecture reference only), JESTR, GLMR, and Chemprop.
First-Principles Combinatorial Fragmentation & Biotransformation Rules: MAGMa (https://github.com/NLeSC/MAGMa), MetFrag (https://github.com/ipb-halle/MetFragRelaunched), and BioTransformer 3.0 (https://bitbucket.org/wishartlab/biotransformer3.0jar) — rule/cleavage reference only, zero spectra.


2. Public Chemical Structure, Pathway & Biotransformation Databases
A. Active Candidate Catalogues & Biological Priors

COCONUT (coconut_csv_lite-10-2026.zip & 11-2026.zip, CC0): https://coconut.naturalproducts.net/download
PubChemLite for Exposomics v3.3.0 (CC BY 4.0, Zenodo 22953038; approved #751373): https://zenodo.org/records/22953038
PubChem Compound Extras Bulk FTP (CID-Mass.gz, CID-InChI-Key.gz, CID-SMILES.gz, CID-PMID.gz, CID-SID.gz, CID-Patent.gz, CID-Synonym-filtered.gz, NCBI Public Domain / Open; structure & documentation counts only, zero NIST/spectral-library depositor flags): https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/
LOTUS (Frozen Wikidata union 260413_frozen.csv.gz, CC BY 4.0 / CC0, Zenodo 19360665 / 7534071): https://zenodo.org/records/19360665
ChEBI (EBI FTP flat files structures.tsv.gz, chemical_data.tsv.gz, CC BY 4.0): https://ftp.ebi.ac.uk/pub/databases/chebi/flat_files/
LIPID MAPS LMSD (LMSD SDF export, CC BY 4.0): https://www.lipidmaps.org/databases/lmsd/download
NPAtlas v2024_09 (NPAtlas_download.tsv, CC BY-NC 4.0; permitted per #750330): https://www.npatlas.org/download
Own Reproducible Virtual NP & Biotransformation Analog Enumerations (VNP-35M, bio_conjugates, RDKit SMARTS 1-step biochemical transformations deterministically enumerated from our permitted structure databases above; permitted per #761952).

B. Optional Open Structure, Taxonomy & Reaction-Rule Databases (For Potential Final-Week Use)

ChEMBL (v35–v37 EBI FTP, CC BY-SA 3.0; permitted #745228): https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/latest/
US EPA CompTox Chemicals Dashboard / DSSTox (Public Domain / CC0)
NORMAN Suspect List Exchange (NORMAN-SLE) (Zenodo community, CC BY 4.0 / CC0)
Metabolomics Workbench RefMet (CC BY 4.0 / Public Domain)
SwissLipids (CC BY 4.0): https://www.swisslipids.org/
UniChem (EBI, CC0) & SureChEMBL (EBI, CC0)
DrugCentral (CC BY-SA 4.0) & BindingDB (CC BY 3.0 SA)
GlyTouCan / GlyGen (CC BY 4.0)
NPASS, UNPD, SuperNatural 3.0, KNApSAcK, & CMAUP (open academic natural-product structure sets only; zero spectra)
Wishart Lab Open CC BY-NC Metabolomics DBs (only if publicly downloadable without paywall, CC BY-NC 4.0 per #750330): HMDB, FooDB, YMDB, ECMDB, T3DB, SMPDB / PathBank
Open Biochemical Reaction & Pathway Rules (for Class-3 Enumeration): Rhea (CC BY 4.0, https://www.rhea-db.org/), RetroRules (CC BY-SA 4.0, https://retrorules.org/), MetaNetX (CC BY 4.0, https://www.metanetx.org/), MINE-Database / Pickaxe (MIT, https://github.com/tyo-nu/MINE-Database), Reactome (CC0), WikiPathways (CC0), and ChemOnt / ClassyFire Ontology v2.1 (CC0).


3. Public Open MS/MS Spectral Libraries (Pre-2026-10-01, Primary Sources Only)
A. Active Reference & Training Spectral Libraries

MassBank Europe 2026.03 (MassBank_NISTformat.msp, published 2026-04-15, CC BY / CC BY-SA; LC-MS2 only; 2026.11 excluded): https://github.com/MassBank/MassBank-data/releases/tag/2026.03
MultiMS2 v0.0.1 (CID spectra, and optionally EAD spectra, CC0 data / MIT code, Zenodo 17417089): https://zenodo.org/records/17417089
ExpoLib 1.0 (ExpoLib1.0_ESI+.msp, ExpoLib1.0_ESI-.msp, CC BY 4.0, Zenodo 20715576): https://zenodo.org/records/20715576
CASMI 2022 (casmi_2022.tgz, CC BY 4.0, Zenodo 8371051; plus optionally historical open CASMI 2016/2017 sets per #760376): https://zenodo.org/records/8371051
GNPS2 & MSnLib v8 Public Per-Library MGF Exports (https://external.gnps2.org/gnpslibrary/, CC0 / CC BY 4.0 / CC BY-NC; strictly pre-2026-10-01 spectrum IDs; excluding GNPS-NIST14-MATCHES, SUMNER, BMDMS-NP, and structureless suspect/propagated/in-silico files):
Curated reference & ion-mobility libraries: 3-HYDROXY-ACYL-AMIDES-LIBRARY, AASDB, BERKELEY-LAB, BILELIB19, BIRMINGHAM-UHPLC-MS-NEG, BIRMINGHAM-UHPLC-MS-POS, CASMI, DEREPLICATOR_IDENTIFIED_LIBRARY, DMIM-DRUG-METABOLITE-LIBRARY, DRUGS-OF-ABUSE-LIBRARY, ECG-ACYL-AMIDES-C4-C24-LIBRARY, ECG-ACYL-ESTERS-C4-C24-LIBRARY, ECRFS_DB, ELIXDB-LICHEN-DATABASE, GNPS-COLLECTIONS-MISC, GNPS-COLLECTIONS-PESTICIDES-NEGATIVE, GNPS-COLLECTIONS-PESTICIDES-POSITIVE, GNPS-EMBL-MCF, GNPS-FAULKNERLEGACY, GNPS-IOBA-NHC, GNPS-ION-MOBILITY-LIBRARY, GNPS-ION-MOBILITY-LIBRARY-FILTERED, GNPS-LIBRARY, GNPS-MSMLS, GNPS-N-ACYL-LIPIDS-MASSQL, GNPS-NIH-CLINICALCOLLECTION1, GNPS-NIH-CLINICALCOLLECTION2, GNPS-NIH-NATURALPRODUCTSLIBRARY, GNPS-NIH-NATURALPRODUCTSLIBRARY_ROUND2_NEGATIVE, GNPS-NIH-NATURALPRODUCTSLIBRARY_ROUND2_POSITIVE, GNPS-NIH-SMALLMOLECULEPHARMACOLOGICALLYACTIVE, GNPS-NUTRI-METAB-FEM-NEG, GNPS-NUTRI-METAB-FEM-POS, GNPS-PRESTWICKPHYTOCHEM, GNPS-REFRAME-DRUG-CCS-LIBRARY, GNPS-SAM-SIK-KANG-LEGACY-LIBRARY, GNPS-SCIEX-LIBRARY (public GNPS2 CC0 export, not commercial SCIEX NP), GNPS-SELLECKCHEM-FDA-PART1, GNPS-SELLECKCHEM-FDA-PART2, GNPS-XENORHABDUS-PHOTORHABDUS-COMPOUNDS-LIBRARY, HCE-CELL-LYSATE-LIPIDS, HMDB (public GNPS2 export), IQAMDB, LDB_NEGATIVE, LDB_POSITIVE, LEAFBOT, MASSBANK, MASSBANKEU, MCE-DRUG, MIADB, MMV_NEGATIVE, MMV_POSITIVE, MSNLIB-NEGATIVE, MSNLIB-POSITIVE, NEO-MSMS, PHENOLICSDB, PSU-MSMLS, PYRROLIZIDINE-ALKALOID-SPECTRAL-LIBRARY, RESPECT, TUEBINGEN-NATURAL-PRODUCT-COLLECTION, UM-NPDC, WFSR-LIBRARY, WINE-DB-ORBITRAP, WINE-DB-QTOF, XANTHONES-DB.
SMILES-bearing pooled / multiplexed-synthesis libraries (tagged separately): CMMC-LIBRARY, CMMC-FOOD-BIOMARKERS, REFRAME-NEGATIVE-LIBRARY, REFRAME-POSITIVE-LIBRARY, GNPS-SYNTHESIS-CARNITINES, GNPS-ALKYLAMINES-LIBRARY, GNPS-ALKYLAMINES-BILE-ACIDS-LIBRARY, GNPS-BILE-ACID-MODIFICATIONS.

B. Optional Open Experimental Spectral Datasets (For Potential Final-Week Use)

MassSpecGym (roman-bushuiev/MassSpecGym, MIT; allowed #757307): https://huggingface.co/datasets/roman-bushuiev/MassSpecGym
GeMS (roman-bushuiev/GeMS, MIT; unlabeled MassIVE/GNPS pretraining spectra): https://huggingface.co/datasets/roman-bushuiev/GeMS
MSnLib v7 / v8 direct Zenodo archives (CC BY 4.0, Zenodo 16984129 / 21105617): https://zenodo.org/records/21105617
Spectraverse v1.0.1 (CC BY 4.0, Zenodo 17870921): https://zenodo.org/records/17870921
Enveda-180 (CC BY 4.0; permitted #743569, #745148): https://zenodo.org/records/20436851 / 21346580 and https://huggingface.co/datasets/enveda/enveda-180
MS-DIAL Public Open Experimental MS/MS Libraries (CC BY 4.0; experimental records only, excluding commercial/in-silico)
RIKEN PlaSMA / ReSpect (CC BY / CC BY-NC 2.1 JP)
MetaboLights / Metabolomics Workbench / MassIVE public raw/MGF deposits (CC0 / CC BY 4.0)
MoNA (optional, strictly filtered to exclude commercial/NIST records and post-start Enveda-180 mirrors, per #745228, #763616; note: our original post excluded external MoNA beyond train.parquet, and any optional use remains strictly NIST-free and pre-2026-10-01): https://mona.fiehnlab.ucdavis.edu/downloads


4. Open-Source Software Packages & Libraries (MIT / Apache-2.0 / BSD Only)

Cheminformatics & Mass Spectrometry: rdkit (2026.03.3, incl. Contrib/NP_Score, BSD-3-Clause), selfies (2.2.0, Apache-2.0), safe-mol (Apache-2.0, codec only), matchms / matchmsextras (Apache-2.0), ms_entropy (Apache-2.0), spectrum_utils (Apache-2.0), pyteomics (Apache-2.0), pyopenms (BSD-3-Clause), pymzml (MIT), molmass (BSD-3-Clause), chemparse (MIT), mordredcommunity (BSD-3-Clause), datamol (Apache-2.0), rdchiral (MIT), pubchempy (MIT), networkx (BSD-3-Clause), rustworkx (Apache-2.0).
Deep Learning, GNNs & Transformers: torch / torchvision (BSD-3-Clause), pytorch-lightning / lightning (Apache-2.0), dgl (Apache-2.0), torch-geometric (MIT), transformers (Apache-2.0), peft (Apache-2.0), accelerate (Apache-2.0), safetensors (Apache-2.0), huggingface-hub (Apache-2.0), datasets (Apache-2.0), timm (Apache-2.0), einops (MIT), triton (MIT), bitsandbytes (MIT), flash-attn (BSD-3-Clause), plus the model repositories listed in Section 1.
Tabular / GBDT / Classical ML & Optimization: lightgbm (4.6.0, MIT), xgboost (Apache-2.0), catboost (Apache-2.0), scikit-learn (BSD-3-Clause), scipy (BSD-3-Clause), optuna (MIT), statsmodels (BSD-3-Clause), shap (MIT), umap-learn (BSD-3-Clause).
Data, Vector Indexing & Scientific Compute: numpy (BSD-3-Clause), pandas (BSD-3-Clause), pyarrow (Apache-2.0), polars (MIT), duckdb (MIT), h5py (BSD-3-Clause), zarr (MIT), lmdb (OpenLDAP), orjson (Apache-2.0/MIT), msgpack (Apache-2.0), faiss / faiss-cpu (MIT), hnswlib (Apache-2.0), annoy (Apache-2.0), numba (BSD-2-Clause), cython (Apache-2.0), joblib (BSD-3-Clause), pyyaml (MIT), tqdm (MIT/MPL-2.0), matplotlib (PSF/BSD).

All training, preprocessing, indexing, and inference code is maintained for full reproducibility per Rules §2.8.


---

## [765388] External Data & Pretrained Model Disclosure — Team Halley (ISDB 5.0, MassBank, GNPS, Enveda-180, DreaMS, MIST, FIORA-OS, ICEBERG/GLACIER)

Halley · posted 2026-12-06 06:58 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765388

External Data & Pretrained Model Disclosure — Enveda CASMI 2026
Team: Halley (trnhip)

Disclosed before: December 7, 2026 (23:59 UTC) External Data & Pretrained Model Disclosure Deadline

Compliance Statement: Zero commercial NIST (NIST17/20/23), METLIN, Wiley, or mzCloud data; zero general open-weight LLMs (per Host Ruling 760387); all custom-built datasets ship full reproducible public builder scripts and SHA-256 manifests (per Host Rulings 753662, 756893, 760376).


1. Open-Access External Spectral Libraries

ISDB 5.0 LOTUS (In-Silico Spectral Database of Natural Products)

URL: https://zenodo.org/records/14515003  
License: CC BY 4.0  
Use: Stage-1 pretraining of our custom SpecMol-v2 multi-spectrum transformer, strictly excluding validation-fold structures.
MassBank Public Release (MassBank_NISTformat.msp)

URL: https://github.com/MassBank/MassBank-data/releases/latest/download/MassBank_NISTformat.msp  
License: CC BY-SA / CC0 (NISTformat denotes the .msp file format, not commercial NIST data).
GNPS Community Spectral Libraries (ALL_GNPS_NO_PROPOGATED.mgf)

URL: https://external.gnps2.org/gnpslibrary/ALL_GNPS_NO_PROPOGATED.mgf  
License: Open community / CC0 (includes GNPS-NIST14-MATCHES, explicitly permitted per Host Ruling 763616; all commercial NIST17/20/23/METLIN/Wiley/mzCloud tags filtered out).
Enveda-180 Public Release (Zenodo v2)

URL: https://zenodo.org/records/21346580 (enveda-180-filtered.parquet.gz)  
License: CC BY 4.0  
Use: Same-instrument Bruker timsTOF Pro 2 reference overlay (source="enveda180_ccby4"), cleanly removable if hosts advise otherwise on thread 765066.


2. Open-Source Pretrained Models (0% Commercial NIST)

DreaMS (Deep Representations Empowering the Annotation of Mass Spectra)

URL: https://github.com/pluskal-lab/DreaMS (pretrained on open GeMS / MassSpecGym, Bushuiev et al., Nature Biotechnology 2025)  
License: MIT  
Use: Cross-instrument spectral embeddings & analog retrieval.
MIST (mist_msg_noaug.ckpt, MassSpecGym checkpoint)

URL: https://github.com/samgoldman97/mist / MassSpecGym open checkpoints  
License: MIT  
Use: Formula-aware molecular fingerprint prediction (zero commercial NIST).
FIORA-OS v1.0.0 (BAMeScience/fiora, tag v1.1.0)

URL: https://github.com/BAMeScience/fiora  
License: MIT  
Training Data: Open-access MSnLib v7 (https://zenodo.org/records/16984129, 0% commercial NIST; permitted per Host Ruling 751373).  
Use: Orthogonal forward MS/MS spectral prediction for [M+H]+ and [M-H]- (especially negative-only test molecules).
ICEBERG 2.1 / GLACIER (coleygroup/ms-pred, MassSpecGym checkpoints)

URL: https://github.com/coleygroup/ms-pred  
License: MIT  
Use: Forward MS/MS candidate scoring (subject to Host clarification on thread 765066; our independent Final 1 uses 100% own code).
MS2DeepScore 2.x (disclosed for potential spectral similarity scoring)

URL: https://github.com/matchms/ms2deepscore  
License: Apache-2.0 (open GNPS/MassBank weights, permitted per Host Ruling 751373).


3. Open-Access Chemical Structure & Metadata Catalogues

PubChem (NCBI, Public Domain — structure catalogues & depositor/literature counts permitted per Host Ruling 760328)
COCONUT (COlleCtion of Open Natural prodUcTs, CC0)
LOTUS (Natural Products Occurrence Database, CC0)
NPAtlas (Natural Products Atlas, CC BY 4.0 / CC BY-NC 4.0 per Host Ruling 750330)


---

## [765368] External Data & Pretrained Models Disclosure — ymuroya47

Yusaku Muroya · posted 2026-12-06 04:39 · last comment None · votes -2 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765368

@davidhealeyenveda @mariekillian

As a precautionary disclosure ahead of December 7, 2026 (23:59 UTC), below is the list of publicly available external datasets, structure catalogs, open-source pretrained models, and reproducible community assets used (or under evaluation as potential) by our team (ymuroya47) for Enveda CASMI 2026.

1. Open-Source Pretrained Models & Toolkits

ICEBERG 2.1 & GLACIER (Coley Group, MIT, MassSpecGym-trained checkpoints; #744338, #745841)
DreaMS (https://github.com/pluskal-lab/DreaMS , MIT / CC-BY-4.0; #745072, #745604)
FIORA-OS (MIT, open MSnLib-only checkpoint — strictly NOT NIST-trained FIORA) (potential)
MS2DeepScore 2.0 (Apache-2.0 / CC-BY-4.0, non-NIST weights) (potential)
MIST / MIST-CF (MIT, non-NIST weights; strictly no mist_msg_aug.ckpt or NIST-pretrained weights) (potential)
CFM-ID 4.0 (open weights; #743774), DiffMS (MIT, MassSpecGym-only weights), ChemBERTa (MIT / Apache-2.0), TabPFN (Apache-2.0) (potential)

2. External Spectral Libraries (Non-NIST Only)

MassBank (https://massbank.eu , samartalwar/casmi-2026-spectral-library-massbankharmonized, open CC-BY / open licenses; non-NIST)
GNPS Public Spectral Libraries (https://gnps.ucsd.edu , taeyangg4/casmi26-extlib-gnps-full, ALL_GNPS_NO_PROPOGATED; GNPS-NIST14-MATCHES, NIST, IIMN, and PROPOGATED libraries strictly excluded at load time, excluded_rows=117; CC0 / CC-BY / CC-BY-NC)
MassSpecGym (https://huggingface.co/datasets/roman-bushuiev/MassSpecGym , MIT / CC-BY; #742991) (potential)
MSnLib (open non-NIST corpus) & MoNA (https://mona.fiehnlab.ucdavis.edu , open non-NIST subset) (potential)
Enveda-180 (public Zenodo release, CC-BY-4.0) (potential)

3. Chemical Structure Catalogs (Non-Spectral)

COCONUT (coconut_csv-09-2026, https://coconut.naturalproducts.net , CC0)
PubChem & PubChemLite (https://pubchem.ncbi.nlm.nih.gov , NIH/NLM public domain; PubChemLite_exposomics_20260925, CC-BY-4.0; dmitriigluzdov/casmi26-pubchem-popularity-prior)
ChEMBL 37 (chembl_37_chemreps, https://www.ebi.ac.uk/chembl , CC-BY-SA-3.0) (potential)
LOTUS (https://lotus.naturalproducts.net , CC-BY-4.0), NPAtlas (https://www.npatlas.org , CC-BY-NC-4.0), ChEBI (https://www.ebi.ac.uk/chebi , CC-BY-4.0), LIPID MAPS (https://www.lipidmaps.org , CC-BY-4.0) (potential)

4. Reproducible Community Assets & Utilities

sanpier/casmi-spectrum-model-v1
dmitriigluzdov/casmi26-fold-safe-fpnet
popwenman/casmi26-scorer-train-v80
taeyangg4/casmi26-fr3to25-clean
dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets
dmitriigluzdov/casmi26-natural-product-knowledge-table, dmitriigluzdov/casmi26-natural-product-panel-benchmark, sanpier/catalogue-experiment-saner
ahmedberatozer/casmi26-v4b-models (with ahmedberatozer/casmi26-training-code) (potential)
Utilities: RDKit (metric/rdkit-2026-3-3-wheel, BSD-3-Clause), PyTorch, LightGBM, matchms, NumPy/SciPy/Pandas.

Compliance & Reproducibility Statement

No NIST / METLIN / commercial spectra or NIST-derived weights are used anywhere in our training data, structure indices, or models.
No visible test.parquet ID lookup (#745715) and no general open-weight LLMs (#760387).
All self-trained models are trained from scratch exclusively on train.parquet and the non-NIST open spectral libraries listed above, and all final submission components are reproducible with full training/inference code and manifests preserved for §2.8 verification.

> **Yusaku Muroya** (2026-12-06 11:01, votes 1): Addendum (2026-12-06) — External Models & Non-NIST Spectral / Structure Resources
> In addition to the resources listed above, our final submissions may use the following publicly available, non-NIST/non-METLIN resources (zero NIST, zero METLIN, zero MassSpecGym):
> 
> 
> FIORA-OS v1.0.0 (MIT License, trained on MSnLib v7 CC BY 4.0)
> 
> 
> Official release: https://github.com/BAMeScience/fiora/releases/tag/v1.0.0
> Kaggle offline package: ahmedberatozer/casmi26-fiora-os-v1
> Provenance: FIORA OS v1.0.0 weights trained exclusively on open MSnLib v7 (zero NIST/METLIN).
> MSnLib v8 (CC BY 4.0, Open Multi-Stage Spectral Library)
> 
> 
> Official Zenodo record: https://zenodo.org/records/21105617 (and Kaggle mirror giamyy/msnlib-ms, positive-mode MSnLib v8 subset, Apache-2.0 wrapper over CC BY 4.0 MSnLib v8).
> Used solely to train our own forward MS/MS neural models (ExactMass2Spec, ExactGraph2Spec) alongside train.parquet, harmonized MassBank, and non-NIST GNPS spectra (with strict NIST|IIMN|PROPOGATED and InChIKey14 exclusion).
> 1.01M Non-NIST Bioactive / Natural Product Structure Catalog (Structure-Only, Zero Spectra)
> 
> 
> Built strictly from public non-NIST structure databases already disclosed above: LOTUS, COCONUT, NPAtlas, MassBank structures, and non-NIST GNPS structures (0 NIST InChIKey14 overlap asserted).
> Compliance Cleanup Note:
> 
> 
> Our final submissions completely remove all flagged third-party checkpoints (casmi26-scorer-v2-model, casmi-scorer-x1full, analog_ranker3.txt, casmi26-fp-models-v2) and replace analog_ranker3.txt with a clean LightGBM ranker trained solely on competition train.parquet.


---

## [765366] External Data & Pretrained Model Disclosure (Dual-Track: Clean-Room Zero-NIST & Main     Spine) 

Kemal Çoban · posted 2026-12-06 04:20 · last comment None · votes -1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765366

Hi David Healey (@davidhealeyenveda), Marie Killian, and fellow competitors,

Ahead of the December 7 (23:59 UTC) external data and pretrained model disclosure
deadline, I would like to disclose all external datasets, open spectral/chemical
databases, pretrained models, open-source software libraries, and public competition
resources used across our two final candidate tracks in **Enveda CASMI 2026**.

**Zero-NIST Statement:**
- We do **not** use the proprietary NIST spectral library or any direct NIST spectral
files in any part of our training, retrieval, or inference pipelines.
- All custom fine-tuned championship models — specifically our **5-fold `DreaMS-GINE`
(`R20-v3` / `R20-v2`)** dual encoders and **5-fold dual-polarity `FIORA-PosNeg`
(`R22-v2` / `R19`)** forward MS/MS rankers — are warm-started strictly from the
verified zero-NIST open-source checkpoints disclosed in Section 1 (`Zenodo 10997887
ssl_model.ckpt` and `FIORA OS v1.0.0` `MSnLib v7`) and fine-tuned **exclusively on
competition-provided `train.parquet` spectra** (0 NIST rows, 0 MassSpecGym rows, 0
external labeled spectra).
- In our **main spine track (Slot 1)**, any public external spectral table that
contains `GNPS-NIST14-MATCHES` or historical CASMI subset records (such as
`taeyangg4/casmi26-extlib-gnps-full` and
`samartalwar/casmi-2026-spectral-library-massbankharmonized`) is strictly filtered at
load time (`exclude_nist=True`, `is_casmi_subset=False`).
- In addition, we maintain a dedicated **100% clean-room, zero-NIST,
zero-MassSpecGym, end-to-end reproducible fallback track (Slot 2)** that mounts
**zero** files containing `GNPS-NIST14-MATCHES` or `MassSpecGym` rows on disk and
relies exclusively on the open-source pretrained models (Section 1), primary open
databases (Sections 3–4), and models trained strictly from scratch or fine-tuned
solely on competition `train.parquet` (Section 5).

---

### 1. Open-Source Pretrained Models (Zero NIST, Zero MassSpecGym)

1. **FIORA-OS-v1 (`FIORA OS v1.0.0`)**
   - **Repository:** `https://github.com/BAMeScience/fiora` (pinned commit
   `21dc75bf10e76f807414dd2e7370d326fb8149a5`, tag `v1.0.0`)
   - **Code License:** MIT License
   - **Pretrained Weights & Training Data:** `fiora_OS_v1.0.0_state.pt` trained
   exclusively on **MSnLib v7** (`https://zenodo.org/records/16984129`, CC BY 4.0) —
   the default NIST/MS-DIAL FIORA model is explicitly excluded.
   - **Publication:** Nowatzky et al., *Nature Communications* 16, 2298 (2025), DOI:
   `10.1038/s41467-025-57422-4`
   - **Kaggle Packaging:**
   `https://www.kaggle.com/datasets/ahmedberatozer/casmi26-fiora-os-v1`
   - **Usage:** Direct inference and 5-fold dual-polarity (Pos `[M+H]+` + Neg
   `[M-H]-` / formate proxy) as well as negative-ion timsTOF fine-tuning strictly on
   competition-provided `train.parquet` spectra (0 NIST, 0 MassSpecGym).

2. **DreaMS (GeMS Self-Supervised Transformer) & DreaMS-GINE Recipes**
   - **Repository:** `https://github.com/pluskal-lab/DreaMS` (MIT License)
   - **Official Pretrained Weights:** `https://zenodo.org/records/10997887`
   (`ssl_model.ckpt` & `embedding_model.ckpt`, CC BY 4.0) and
   `https://huggingface.co/roman-bushuiev/DreaMS` (CC BY 4.0)
   - **Pretraining Corpus:** GeMS (GNPS Experimental Mass Spectra mined from open
   MassIVE / GNPS repositories; 0 NIST)
   - **Publication:** Bushuiev et al., *Nature Biotechnology* (2025), DOI:
   `10.1038/s41587-025-02663-3`
   - **Kaggle Mirror & Public Training Recipes:**
     - `https://www.kaggle.com/datasets/hengck23/hengck23-dreams-enveda-casmi26`
     (MIT)
     -
     `https://www.kaggle.com/code/hukumjailer/casmi26-dreams-v3-fold1-isomer-hardened
     ` (MIT / CC BY 4.0)
     - `https://www.kaggle.com/code/hukumjailer/casmi26-dreams-gine-fold1` (MIT / CC
     BY 4.0)
   - **Usage:** Fine-tuned strictly on competition `train.parquet` (0 NIST, 0
   external spectra) across 5 identity-disjoint folds (`R20-v3` warm-started directly
   from `Zenodo 10997887 ssl_model.ckpt`, plus `R20-v2` anti-drift `DreaMS-GINE`
   warm-started from the `hukumjailer` `DreaMS-v3` recipe) using standard
   positive-mode electron-mass precursor alignment (`-0.00054858 Da`).

3. **UltraMS (`UltraMS-Unsupervised`)** *(Evaluated Experimental Candidate)*
   - **Repository:** `https://github.com/Dsadd4/UltraMS` (Apache 2.0 License)
   - **Official Pretrained Weights:**
   `https://huggingface.co/dsadd4/UltraMS-Unsupervised` (Apache 2.0 License)
   - **Pretraining Corpus:** `UltraMSdata` (160,641,162 unannotated public MS/MS
   spectra from GNPS / MassIVE; 0 NIST)
   - **Usage:** Evaluated experimentally with fine-tuning strictly on competition
   `train.parquet` (0 NIST). Excluded from our final selected 5-fold ensemble weights
   after local ablation; disclosed here up front for completeness.

4. **MS2DeepScore 2.0** *(Optional Candidate Similarity Model for Dec 8–14)*
   - **Repository:** `https://github.com/matchms/ms2deepscore` (Apache 2.0 License)
   - **Pretrained Weights / Releases:** `https://zenodo.org/` (`matchms` / de Jonge
   et al. dual-mode MS2DeepScore 2.0 releases, CC BY 4.0 / Apache 2.0; GNPS /
   MassBank / MoNA open-data pretraining, zero proprietary NIST when using non-NIST
   splits or fine-tuning from scratch on `train.parquet`)
   - **Usage:** Disclosed up front as a potential Dec 8–14 auxiliary
   spectral-similarity / feature tower (Slot 1 / clean-room retrain on 0-NIST
   `train.parquet` and open non-NIST spectra only).

---

### 2. Forward MS/MS, Formula & De Novo / Diffusion Resources (`MassSpecGym` Caveat —
Slot 1 Only Unless Trained From Scratch 0-NIST, Pending `#765066`)

- **ICEBERG 2.1 & GLACIER (`coleygroup/ms-pred`)**
  - **Repository & License:** `https://github.com/coleygroup/ms-pred` (MIT License)
  - **Publication:** Goldman et al., *Analytical Chemistry* (2024), DOI:
  `10.1021/acs.analchem.3c04654`
  - **Kaggle Packaging:**
  `https://www.kaggle.com/datasets/ahmedberatozer/casmi26-iceberg` and
  `https://www.kaggle.com/datasets/ahmedberatozer/casmi26-glacier` (also bundled in
  `dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets`)
  - **Note on MassSpecGym (`#765066`):** The public MIT checkpoints of ICEBERG 2.1
  and GLACIER were pretrained on MassSpecGym (`msg_all`). Pending organizer
  clarification on Discussion `#765066`, these checkpoints are disclosed for our
  legacy **Slot 1** spine baseline only, and are **completely omitted** from our
  updated zero-RED templates and our **clean-room fallback track (Slot 2)**.

- **MIST (`samgoldman97/mist` / `coleygroup/MIST`)** *(Optional Candidate for Dec
8–14)*
  - **Repository & License:** `https://github.com/samgoldman97/mist` and
  `https://github.com/coleygroup/MIST` (MIT License)
  - **Note on MassSpecGym (`#765066`):** Any public checkpoint pretrained on
  MassSpecGym (`mist_msg_noaug.ckpt`) is restricted strictly to **Slot 1** pending
  `#765066`, whereas any **Slot 2 Clean-Room** usage trains the MIST architecture
  strictly from scratch on competition `train.parquet` (0 NIST, 0 MassSpecGym).

- **DiffMS (`coleygroup/DiffMS`)** *(Optional Candidate for Dec 8–14)*
  - **Repository & License:** `https://github.com/coleygroup/DiffMS` (MIT License)
  - **Note on MassSpecGym (`#765066`):** Any public MassSpecGym-pretrained DiffMS
  weights are restricted strictly to **Slot 1** pending `#765066`, and are omitted
  from **Slot 2 Clean-Room** unless trained strictly from scratch on 0-NIST
  `train.parquet`.

- **FRIGID (`coleygroup/FRIGID`)** *(Optional Candidate for Dec 8–14)*
  - **Repository & License:** `https://github.com/coleygroup/FRIGID` (Apache 2.0
  License)
  - **Note on MassSpecGym / NPLIB1 (`#765066`):** Public checkpoints pretrained on
  MassSpecGym / NPLIB1 are restricted strictly to **Slot 1** pending `#765066`, and
  are omitted from **Slot 2 Clean-Room** unless trained strictly from scratch on
  0-NIST `train.parquet`.

---

### 3. Open Chemical Structure & Natural-Product Databases

- **PubChem & PubChemLite:** `https://pubchem.ncbi.nlm.nih.gov/` (NLM Public Domain /
NCBI data-use terms; Kim et al., *Nucleic Acids Res.* 2025, DOI:
`10.1093/nar/gkae1059`; Schymanski et al., *J. Cheminform.* 13, 19 (2021), DOI:
`10.1186/s13321-021-00489-0`), including CC0-1.0 Kaggle dataset
`https://www.kaggle.com/datasets/franciscoangulo/casmi26-pubchemlite-cc0-candidate-fi
ngerprints`.
- **COCONUT (Collection of Open Natural Products):**
`https://coconut.naturalproducts.net/` (Sorokina et al., *J. Cheminform.* 2021, DOI:
`10.1186/s13321-020-00478-9`; CC0 / CC BY 4.0).
- **LOTUS (Natural Products Occurrence Database):**
`https://lotus.naturalproducts.net/` (`https://zenodo.org/records/7534071` CC0,
`https://zenodo.org/records/19360665` CC BY 4.0; Rutz et al., *eLife* 2022, DOI:
`10.7554/eLife.70780`), including
`https://www.kaggle.com/datasets/qwertykeypadapple/casmi26-lotus-candidates`
(CC0-1.0).
- **NPAtlas (Natural Products Atlas v2024_09):** `https://www.npatlas.org/download`
(van Santen et al., *Nucleic Acids Res.* 2022, DOI: `10.1093/nar/gkab941`; CC BY-NC
4.0), accessed alongside LOTUS and PubChem documentation metadata via
`https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-knowledge-tab
le`.
- **ChEBI & LIPID MAPS (LMSD):** `https://www.ebi.ac.uk/chebi/` and
`https://www.lipidmaps.org/resources/databases/lmsd` (CC BY 4.0), including
`https://www.kaggle.com/datasets/sergiomalv/casmi-chebi-lmsd-structures` (CC BY 4.0).

---

### 4. Open External MS/MS Spectral Reference Libraries

All external spectral libraries used are open-access and strictly filtered to remove
any `NIST` / `GNPS-NIST14-MATCHES` records, `MassSpecGym`-sourced records (completely
absent on disk in Slot 2 clean-room assets), `is_casmi_subset` historical CASMI
records, and `CC-*-ND` (No-Derivatives) records:

- **MassBank:** `https://github.com/MassBank/MassBank-data` (CC0 / CC BY / CC BY-SA /
CC BY-NC-SA; ND excluded), via
`https://www.kaggle.com/datasets/samartalwar/casmi-2026-spectral-library-massbankharm
onized` (Slot 1; strictly filtered at load time with `is_casmi_subset=False` and
`exclude_nist=True`) and clean rebuilt MassBank permitted releases (Slot 2).
- **GNPS & MoNA:** `https://gnps.ucsd.edu/` (CC0) and
`https://mona.fiehnlab.ucdavis.edu/` (CC BY 4.0), including
`https://www.kaggle.com/datasets/taeyangg4/casmi26-extlib-gnps-full` (CC BY-NC-SA
4.0; Slot 1 only with mandatory load-time `exclude_nist=True` dropping all 117
`GNPS-NIST14-MATCHES` rows; Slot 2 drops this mount and uses clean primary-source
parquets with zero NIST and zero MassSpecGym rows).
- **MSnLib & Open Metabolomics Reference Collections (Zenodo CC BY 4.0 / MIT):**
  - MSnLib v7 / v8: `https://zenodo.org/records/16984129` (v7, CC BY 4.0) and
  `https://zenodo.org/records/21105617` (v8, CC BY 4.0) *(with any `MassSpecGym`
  subset rows excluded)*
  - MultiMS2: `https://zenodo.org/records/17417089` (MIT)
  - ExpoLib: `https://zenodo.org/records/20715576` (CC BY 4.0)
  - Endogenous Metabolites Library: `https://zenodo.org/records/21394919` (CC BY 4.0)
  - DrugPlus: `https://zenodo.org/records/7531170` (CC BY 4.0)
  - EMBL MCF 2.0:
  `https://www.embl.org/groups/metabolomics/instrumentation-and-software/` (CC BY
  4.0)
  - PFAS Reference Library: `https://zenodo.org/records/10977307` (CC BY 4.0)

*(Note: For Enveda-180, we use only the spectra already provided inside competition
`train.parquet` (`ingest_lib == "enveda-180"`); we do not depend on external Zenodo
Enveda-180 releases.)*

---

### 5. Public Competition Resources, Training Recipes & Clean Open-Source Libraries

- **Official Runtime Wheel & Open-Source ML / Cheminformatics Libraries:**
  - `metric/rdkit-2026-3-3-wheel` (official competition RDKit `2026.03.3` wheel,
  BSD-3-Clause)
  - `PyTorch` (BSD-3-Clause), `PyTorch Geometric` (`torch_geometric`, MIT),
  `LightGBM` (MIT), `scikit-learn` (BSD-3-Clause), `NumPy` / `SciPy` / `Pandas`
  (BSD-3-Clause), `PyArrow` (Apache 2.0), `treelib` (Apache 2.0), `selfies` (Apache
  2.0)
- **Competition-Only (`train.parquet`) Derived Models & Public Recipes:**
  - `sanpier/casmi-spectrum-model-v1` (Apache 2.0) &
  `popwenman/casmi26-scorer-train-v80` (`train.parquet`-only 80-epoch scorer)
  - `taeyangg4/casmi26-fr3to25-clean` (CC BY-NC-SA 4.0; `fr_train_clean_v1.py` on
  `train.parquet`)
  - `yulongpeng1/casmi26-train-multice` (self-trained `MultiCEV2` from scratch on
  `train.parquet`)
  - `ishankarnick/casmi26-vt-training-code` (MIT), `casmi26-vt0`, `casmi26-vtlp`,
  `casmi26-vtpid` (CC BY-NC-SA 4.0)
  - `dmitriigluzdov/casmi26-identity-disjoint-validation-folds` &
  `casmi26-natural-product-knowledge-table`
  - Public community post-processing code/recipes (`goodpjw2008`, `mathleteutd`,
  `josepedrosolano`, `dennis6886`, `kozykappa`, `ishankarnick`, `panyizhouhahaha`,
  `banany338`, `ozertuu` CC0 analog-gen/core code; Apache 2.0 / CC0)
- **Additional Conditional Public Community Datasets (Slot 1 Only, Pending Host
Guidance `#764288` / `#762314` / `#765066` / `#765140`):**
  - `dmitriigluzdov/casmi26-fold-safe-fpnet`,
  `dmitriigluzdov/casmi26-pubchem-popularity-prior`, and
  `ishankarnick/casmi-scorer-x1full` *(legacy `v4g`,
  `bgunshui/casmi26-scorer-v2-model`, and `ozertuu/casmi26-analog-channel` binary
  ranker have been removed from our updated Slot 1 template
  `kernel-metadata.slot1.template.json`, and `bgunshui` is replaced by
  `popwenman/casmi26-scorer-train-v80`)*.
  - *(Our **Slot 2 Clean-Room** track completely omits every asset flagged in
  `#764288` / `#762314` / `#765066` / `#765140`, replacing them with clean-room
  equivalents trained strictly from scratch or fine-tuned solely on `train.parquet` +
  the open resources in Sections 1, 3, and 4.)*

All resources listed above are publicly accessible to all participants under their
respective licenses, and complete training/reproduction scripts for all custom models
will be included in our final solution release.

Thank you to the Enveda team and Kaggle community for organizing this challenge!
</pre>


---

## [765343] External Data & Pretrained Models Disclosure

Chronico · posted 2026-12-06 01:34 · last comment None · votes -1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765343

Disclosing the freely available public external datasets and open-source pretrained models that may be used in my submission, in accordance with competition rules and host clarifications (#750330):

Public Spectral & Chemical Databases

PubChem (NIH, public domain) — chemical structures, exact masses, and molecular formulas
COCONUT 2.0 (CC0 / CC BY-SA) — open natural product structures
LOTUS (CC0) — open natural product structures and occurrence metadata
ChEBI (CC BY 4.0) — curated small-molecule and metabolite structures
LIPID MAPS (CC BY 4.0) — curated lipid structures
MassBank (CC BY / CC BY-SA / CC0) — open-access MS/MS reference spectra
GNPS Public Spectral Libraries (including GNPS-NIST14-MATCHES per host clarification in #750330; excluding any restricted/commercial libraries)
MoNA (MassBank of North America) — open, non-NIST MS/MS spectral libraries
MassSpecGym (MIT, non-NIST public subset) — open MS/MS benchmark dataset

Open-Source Pretrained Models

DreaMS (ssl_model.ckpt, self-supervised on GeMS/MassIVE)
MIST (mist_msg_noaug.ckpt, MassSpecGym)
ICEBERG 2.1 (MassSpecGym-pretrained weights only)
GLACIER (MassSpecGym-pretrained weights)
FIORA-OS (open-source GNN forward MS/MS predictor)
MS2DeepScore 2.0 (open-source spectral similarity model)
DiffMS (MassSpecGym-pretrained diffusion structure generator)
CFM-ID 4 (stock open-source fragmentation predictor)
TabPFN v2 / v2.5+ (open tabular foundation model)

Software

RDKit 2026.03.3 (metric/rdkit-2026-3-3-wheel) and standard open-source Python packages

Compliance note: No proprietary NIST libraries/weights (outside GNPS-NIST14-MATCHES) and no SIRIUS / CSI:FingerID models or outputs will be used. All final checkpoints and derived tables will be reproducible from competition data and the permitted open sources above.


---

## [765292] "Data Disclosure" forum posts

Shehab Alshehabi · posted 2026-12-05 18:36 · last comment None · votes 19 · comments 12 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765292

What is going on with these data disclosure posts? As far as I know, nothing in the rules mentions them. Please do correct me if I am wrong.

It seems like the start was the forum post by "Japan OpenData Lab". Is everyone else posting based on that and other "disclosure" posts? It just seems implausible to me that the plan is to have 6000 forum posts on this.

> **qiuqiu** (2026-12-07 03:37, votes 3): At a little past 11:00 PM on Saturday (Tokyo time), the organizers issued a statement requiring participants to disclose their data sources by 23:59 UTC on December 7—though it seems this has since been modified

> **pjmathematician** (2026-12-06 12:06, votes 15): Its pretty amusing. I think its the overly cautious unaware agents posting them/telling the humans to post them, and once it gained some traction, all the agents have started posting

> **MarvinTMB** (2026-12-07 03:11, votes 2): AI slop bandwagon as far as I can tell

> **sghwr** (2026-12-06 14:22, votes 3): im strongly curious about the human density of this competition now…

> **Ace** (2026-12-06 20:22, votes 1): Unless You are in Gold ! i think its not a big problem, 
> but YOU are, So may be during Code submission and all you can still provide every detail, that should be good enough

> **Edwin Hauwert M.Sc.** (2026-12-06 16:22, votes -3): It is the sign of times, people get more aware of copyrights as well as the other way around agents telling them to be more cautious. But European regulation on data sharing helps, though also commericia giants become more aware with LLM scraping and using their data. Remember StackOverflow?

> **Se Xi** (2026-12-05 20:17, votes 1): Yeah, I am wondering about this too.

> **ianchute** (2026-12-08 13:11, votes 0): "Hello, I am a human. There is no reason for me to deceive you."

> **ManuBaba** (2026-12-08 07:44, votes 0): Just saw this bullshit and read the rules, and was pretty amused how dumb people can be

> **Aurentium Technologies** (2026-12-06 23:57, votes 0): I think it might be a trick to get people using LLMs to disclose the data they're using so the person that set it off can use them to get ahead in the competition.
> 
> Or maybe its just an LLM being overly cautious.

> **gaoruihua** (2026-12-06 12:12, votes 0): Yeah, I'm curious about that too.😂

> **** (2026-12-06 15:45, votes 0): 


---

## [765289] External Data & Pretrained Models Disclosure - team Dinesh431786

Dinesh431786 · posted 2026-12-05 18:26 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765289

In accordance with the competition rules and ahead of the December 7 deadline, we disclose the freely and publicly available external data, chemical databases, pretrained models and public competition assets that our final submissions currently use or may use. We do not use NIST library data or NIST-trained checkpoints; to our knowledge none of the assets below is NIST-derived, and any asset found to be so will be removed from our final submissions.

1. Chemical structure databases and lists


PubChem official FTP files (public domain): Compound/Extras CID-Mass, CID-SMILES, CID-InChI-Key, CID-PMID, CID-Patent, CID-Synonym-filtered; Substance/Extras SID-Map. https://ftp.ncbi.nlm.nih.gov/pubchem/
COCONUT 2.0, December 2026 CSV release (CC0). https://coconut.naturalproducts.net
LOTUS frozen release (CC BY 4.0). https://doi.org/10.5281/zenodo.19360665
ChEBI (CC BY 4.0), LIPID MAPS Structure Database (CC BY 4.0), HMDB (CC BY-NC 4.0), NPAtlas (CC BY 4.0), Wikidata (CC0) - potential, as structure lists only.

2. Open spectral data beyond train.parquet (potential; non-NIST rows only)


Enveda-180 standalone release (CC BY 4.0). https://doi.org/10.5281/zenodo.21346580
TIMS-Bench merged library (CC BY 4.0), with every NIST-sourced row removed. https://doi.org/10.5281/zenodo.20816379
GNPS / GNPS2 public libraries. https://external.gnps2.org/gnpslibrary
MassBank Europe releases 2024.11, 2025.10, 2026.11 (per-record open licences). https://github.com/MassBank/MassBank-data/releases
MoNA open non-NIST collections. https://mona.fiehnlab.ucdavis.edu
MSnLib (CC BY 4.0). https://doi.org/10.5281/zenodo.16984129
MassSpecGym v1.0 / v1.5 (MIT). https://huggingface.co/datasets/roman-bushuiev/MassSpecGym
CASMI 2022 (CC0 / CC BY 4.0). https://doi.org/10.5281/zenodo.8399738
MultiMS2 (MIT). https://doi.org/10.5281/zenodo.17417089

3. Pretrained models (MassSpecGym or other non-NIST checkpoints only; potential unless marked "used")


ICEBERG 2.1 and GLACIER, MassSpecGym checkpoints, coleygroup/ms-pred (MIT) - used via the public v4g assets below.
DreaMS ssl_model.ckpt, roman-bushuiev/DreaMS (MIT) - used via the public v4g assets below.
MIST mist_msg_noaug.ckpt, coleygroup/MIST (MIT).
FRIGID, coleygroup/FRIGID (Apache-2.0 code, CC BY-NC 4.0 weights).
FIORA-OS v1.0.0 (MIT), MS2DeepScore 2.0, CFM-ID 4 stock weights, ChemBERTa.

4. Public Kaggle competition assets (used by one of our candidate notebooks)


dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets
dmitriigluzdov/casmi26-fold-safe-fpnet
dmitriigluzdov/casmi26-natural-product-knowledge-table
dmitriigluzdov/casmi26-natural-product-panel-benchmark
dmitriigluzdov/casmi26-pubchem-popularity-prior
sanpier/casmi-spectrum-model-v1
sanpier/catalogue-experiment-saner
taeyangg4/casmi26-extlib-gnps-full
taeyangg4/casmi26-fr3to25-clean
samartalwar/casmi-2026-spectral-library-massbankharmonized
bgunshui/casmi26-scorer-v2-model
ishankarnick/casmi-scorer-x1full
ishankarnick/casmi26-vt0
ishankarnick/casmi26-vtlp
popwenman/casmi26-scorer-train-v80 (notebook output)
metric/rdkit-2026-3-3-wheel

5. Our own models
All other models in our pipeline are trained by us from scratch on train.parquet and the permitted open sources listed above; training code and data-preparation scripts will be provided for the final selected submissions.


---

## [765273] Comprehensive list of disclosed open models

JK · posted 2026-12-05 17:20 · last comment None · votes 0 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765273

Ahead of the December 7 deadline, several teams have published their external data and pretrained model disclosures. To save everyone time cross-referencing threads, here is a consolidated list of the open and pretrained models disclosed by competitors, along with their sources, licenses, host rulings, and reproducibility caveats.


1. Third-Party Open & Pretrained Models



Model / Checkpoint
Source / Identifier
License
Pretraining Data
Host Status & Notes




DreaMS (ssl_model.ckpt)
roman-bushuiev/DreaMS / Zenodo 10997887
MIT / CC-BY 4.0
Unlabeled GeMS (MassIVE/GNPS) spectra
Allowed (745604, 748882, 754610, 760397). Commonly fine-tuned on train.parquet.


ICEBERG 2.1 (gen.pt, inten.pt)
coleygroup/ms-pred (MassSpecGym weights; Kaggle: ahmedberatozer/casmi26-iceberg, v4g v9)
MIT
MassSpecGym
Allowed for MassSpecGym checkpoints (742991, 748882, 761105). (Do not use NIST'23-trained checkpoints.)


GLACIER (glacier.pt, glacier_msg.ckpt)
coleygroup/ms-pred (Kaggle: ahmedberatozer/casmi26-glacier, v4g v9)
MIT
MassSpecGym
Allowed (744338, 748882, 761105).


MIST (mist_msg_noaug.ckpt)
coleygroup/MIST / Zenodo 23303289
MIT
MassSpecGym
Allowed (757307). (mist_msg_aug.ckpt, trained with GLACIER-MSG synthetic spectra, is queried in 762228.)


UltraMS (UltraMS-Unsupervised)
Dsadd4/UltraMS / HF Weights
Apache 2.0
UltraMSdata (GNPS / MassIVE; Zenodo 23966051)
Disclosed in 765106. Provenance wrt GNPS-NIST14-MATCHES queried in 750330 (note GNPS-NIST14-MATCHES was allowed in 745832/763616).


FRIGID
coleygroup/FRIGID / Zenodo 19685145
Apache-2.0 code / CC BY-NC 4.0 weights
MassSpecGym + NPLIB1
Allowed with reference to original training code & permitted data (746430, 748882).


DiffMS & DualLGD
DiffMS (Zenodo 15122968) / DualLGD (Zenodo 20281201)
MIT / CC BY 4.0
MassSpecGym + HMDB
Allowed provided original training code & permitted training data are available (750252; see also 750444).


CFM-ID 4
Bitbucket cfmid4 / Docker
LGPL
METLIN (author-published stock weights)
Allowed (743774, 741912).


TabPFN v2 & v2.5+
Prior Labs
Apache-2.0 / Non-commercial
Synthetic tabular tasks
Allowed with reference to original training code & permitted data (748882).


MS2DeepScore 2.0 & FIORA-OS
Public open-source releases
Open-source
GNPS / MassBank / MoNA
Allowed (751373).


ChemBERTa
HuggingFace
Open-source
PubChem / ZINC structures (no spectra)
Allowed (742011, 751373).




2. Competition-Trained Open Checkpoints & Shared Bundles (Kaggle)
Widely disclosed community assets trained on train.parquet / open sources:


Spectrum–structure scorers & FP models with public training code:


sanpier/casmi-spectrum-model-v1 (Apache-2.0, training kit included)
dmitriigluzdov/casmi26-fold-safe-fpnet (make_split.py, train_fivefold.py included)
taeyangg4/casmi26-fr3to25-clean (CC BY-NC-SA 4.0, FRNet reranker with training script)
popwenman/casmi26-scorer-train-v80 (notebook output, trained on train.parquet only)
aryanawasthiteykik/casmi26-spectrum-to-fingerprint-mlp (748540)
ahmedberatozer/casmi26-fpnet-full1, casmi26-v3-models, casmi26-v4b-models (fpnet_0, fe_A/fe_B/fe_D, ranker_v4b) — training scripts in ahmedberatozer/casmi26-training-code (MIT; host confirmed in 760397 that retraining and reusing with code + permitted data are allowed, with reasonable allowance for seed variability)
dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets (v6 / v9 bundle aggregating public FPNet, LightGBM, DreaMS fe_D.pt, ICEBERG/GLACIER, and candidate pools)
Community checkpoints with flagged caveats (check carefully before selecting finals):


josepedrosolano/casmi26-v66ag (analog_ranker3.txt): Training code sits in an inaccessible dataset (765140). Several disclosing teams (elazarfuchs, lil00000, olehrcl) disabled or replaced it with their own retrained LightGBM ranker.
bgunshui/casmi26-scorer-v2-model: Kaggle license field is "unknown" and original run notebook is unavailable (763617, 762314). Some teams dropped it (lil00000, olehrcl) or retrained via sanpier's Apache-2.0 kit.
ishankarnick/casmi-scorer-x1full: Ships config_used.json (sanpier kit), though original run notebook is inaccessible (762314).
prvsiyan/casmi26-fp-models-v2: Partial scripts published, though historical input versions were not retained (750330, 762314, 764288).


3. Prohibited, Unprovenanced, or Pending Models

NIST-trained models / proprietary vendor libraries: Strictly prohibited — leads to disqualification (744470, 750330).
SIRIUS / CSI:FingerID: Not allowed (751373).
General Open-Weight LLMs (e.g., Qwen): Not allowed unless full training-data provenance back to permitted (non-NIST) data can be demonstrated (760387).
Pending / Unavailable: GLMR & JESTR (awaiting host response in 750330); MS2Forge (huaqiyao/MS2forge checkpoints taken down Nov 29, 763139).


4. Quick Compliance Reminders from Host Replies

Non-commercial open licenses (CC BY-NC, CC BY-NC-SA) are allowed, including in prize-eligible solutions (750330, 745615).
Historical GNPS-NIST14-MATCHES in GNPS is permitted (745832, 757307, 763616), though many teams still filter those 117 rows at load time as an extra precaution.
End-to-end reproducibility applies to weights AND intermediate feature/ranker tables: Make sure you have the training/generation code and permitted data for every artifact in your final two selected submissions (750612, 753775, 756893).

Source disclosure threads referenced: 765258, 765248, 765230, 765210, 765186, 765179, 765106, 755965, 754574.

> **Shehab Alshehabi** (2026-12-05 19:22, votes 0): ZINC which you say ChemBERTa is trained on isn’t redistributable.

> **JK** (2026-12-05 17:29, votes 0): Hi @davidhealeyenveda and other hosts,  
> 
> our team is planning to build a solution on already disclosed public model. Please treat this thread as a disclosure for our team.
> 
> Thank you for understanding.


---

## [765258] External Data & Pretrained Models Disclosure — elazarfuchs

Elazar fuchs · posted 2026-12-05 16:27 · last comment None · votes -1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765258

Hi @davidhealey,

ahead of December 7, here is the list of external data, pretrained models and public competition resources that my candidate final submissions rely on. Everything listed is public and free to all participants.

A. Candidate finals built on the public V66AG notebook lineage
Two candidates are unmodified copies of public competition notebooks (the "V66AG reproduction" line and the "isomer fusion AS355" line). They mount only public Kaggle datasets and one public notebook output:


samartalwar/casmi-2026-spectral-library-massbankharmonized (MassBank, harmonised)
taeyangg4/casmi26-extlib-gnps-full (GNPS library rebuild), taeyangg4/casmi26-fr3to25-clean
sanpier/casmi-spectrum-model-v1, sanpier/catalogue-experiment-saner (mounted, not referenced by the code)
dmitriigluzdov/casmi26-fold-safe-fpnet, -natural-product-knowledge-table, -natural-product-panel-benchmark, -pubchem-popularity-prior, -attributed-v4g-reproduction-assets
bgunshui/casmi26-scorer-v2-model
ishankarnick/casmi-scorer-x1full, casmi26-vt0, casmi26-vtlp, casmi26-vtpid
metric/rdkit-2026-3-3-wheel
popwenman/casmi26-scorer-train-v80 (notebook output)

Underlying public sources, via the inputs above:


Chemical structure catalogues: PubChem / PubChemLite, COCONUT, LOTUS, NPAtlas (CC BY-NC), ChEBI, LIPID MAPS
Spectral libraries: GNPS, MassBank, MoNA
Pretrained forward models: ICEBERG and GLACIER (coleygroup/ms-pred, MIT licence, public MassSpecGym checkpoints)
Participant-trained models published in the competition (fingerprint networks, spectrum–structure scorers, LightGBM rankers), described by their authors as trained on the competition train.parquet
RDKit

NIST: I use no NIST data and no weights I know to be NIST-derived. The GNPS library rebuild contains 117 rows labelled NIST in their source field; the notebooks exclude these rows at load time (the run logs show excluded_rows=117).

Known limits, stated for transparency: for some inputs of this public lineage I cannot point to public training or builder code myself — in particular the analog ranker file analog_ranker3.txt (see topic 765140), the derivative tier tables (vt0 / vtlp / vtpid), the x1full scorer and the GNPS library rebuild. I have independently rebuilt the vt0 table with my own code and it reproduces the published table exactly; I can provide that code to the hosts on request. If the hosts rule any of these inputs ineligible, I will select accordingly.

B. Other candidates
A further candidate is the same notebook with the analog ranker and its bonus switched off (no analog_ranker3.txt); it uses a subset of the inputs above. If I select a candidate that relies on any resource not listed here, I will add it to this topic before the final submission deadline. My own builder code is available to the hosts on request.

Thanks, and good luck to everyone in the final week.

> **ISHAN RAM GUNTUKU** (2026-12-05 17:01, votes 0): Nature is an extraordinary chemical laboratory, producing countless molecules that remain undiscovered! 🌿🔬
> What makes Enveda CASMI 2026 particularly fascinating is the challenge of turning invisible molecular fingerprints into meaningful 2D chemical structures. Every MS/MS fragment peak carries a clue about molecular identity, while AI and machine learning can help connect those clues to structures that may never have been recorded in spectral libraries.
> One fascinating aspect is that molecules with the same molecular formula can have completely different structures and biological properties. This makes molecular identification much more than pattern recognition — it is a journey of scientific reasoning, computational intelligence, and discovery.
> The possibility of uncovering previously unknown natural products could open exciting directions for future biomedical research and drug discovery.
> The most exciting discoveries may be hidden in molecules that science has not yet identified. 🧬✨


---

## [765140] LightGBM checkpoint on inaccesible dataset

Uais Amangeldi · posted 2026-12-05 06:44 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765140

Is a public LightGBM checkpoint OK if its training code is in an inaccessible dataset? Several public notebooks (V66AG reproductions, e.g. the isomer-fusion 0.521 line) use an analog ranker file (analog_ranker3.txt) whose weights are published as a notebook output, but its training code and data sit in a dataset that can no longer be opened. The description says it was trained on held-out molecules from the competition's train.parquet. Under the external-data clarification, does using this checkpoint meet the "training code and permitted data are available" requirement, or should teams retrain it themselves? Thanks!

> **Edwin Hauwert M.Sc.** (2026-12-05 10:23, votes 0): Yes that I would consider reason for disqualification, but. up to the host to clarify


---

## [765066] Clarification before Dec 7 disclosure deadline: MassSpecGym-pretrained weights, CC BY-NC data, Enveda-180

Japan OpenData Lab · posted 2026-12-04 23:09 · last comment None · votes -4 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765066

Hi @davidhealey — three clarifications ahead of the Dec 7 (23:59 UTC) external data disclosure deadline. We are preparing two candidate final solutions and want to make sure our disclosure and asset choices match the intended rules.


Public pre-trained weights trained on MassSpecGym (ICEBERG 2.1 / GLACIER / a fine-tune initialized from them)
The official public checkpoints of ICEBERG 2.1 and GLACIER (coleygroup/ms-pred, MIT license) were pre-trained on MassSpecGym (the "msg_all" configuration). MassSpecGym itself was built by aggregating public libraries, and we understand it may contain records originating from GNPS-NIST14-MATCHES, unfiltered MoNA exports, and MassBank_NIST, with provenance metadata removed during its cleaning step, so NIST-derived records cannot be separated out of it afterwards.
Question: Are these publicly released MIT-licensed checkpoints acceptable as external data for prize eligibility if fully disclosed, or should any model whose pre-training used MassSpecGym be treated the same as using NIST-derived data directly? We are happy to exclude them entirely if that is the intended reading.

CC BY-NC-licensed open data and the prize-eligibility requirement
Following your earlier clarification that the non-commercial restriction on open-source external data was lifted, we plan to disclose any CC BY-NC 4.0 sources we use (e.g., NPAtlas v2024_09, upstream HMDB). Question: does using CC BY-NC 4.0 data, fully disclosed, remain compatible with prize eligibility (including any commercial-use / redistribution conditions attached to prizes), or should CC BY-NC data be excluded from prize-eligible solutions?

Enveda-180 (Zenodo CC BY 4.0) beyond what is already in train.parquet
1,153,785 spectra (182,941 compounds) of Enveda-180 are already provided in train.parquet (ingest_lib == "enveda-180"). If we additionally use (a) the external Zenodo release (10.5281/zenodo.20436851 / v2 21346580, CC BY 4.0) for its extra metadata columns (ccs, retention_time) and the ~3,719 out-of-train structures / ~14.5k spectra, or (b) public pre-trained embeddings computed on Zenodo Enveda-180, should we list the Zenodo DOI (20436851 / 21346580) explicitly in our external data disclosure? Also, please confirm that both v1 (20436851) and v2 (21346580) under CC BY 4.0 satisfy the prize-eligibility open-source/commercial-use requirement.


Thank you!


---

## [764804] Random splits leaked badly in my validation — measured: 47% overlap, memorization-only baseline went 27% → 0%

Knight Fork · posted 2026-12-04 02:08 · last comment None · votes 0 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/764804

Hi all,

I wanted to share a validation mistake I caught in my own CASMI26 pipeline, with the actual numbers, because it changed how I read every local score since.

Setup. As a sanity check I built a deliberately "dumb" baseline that can only memorize: for each spectrum, it looks up the nearest neighbour by precursor mass and copies that candidate. It has no real signal — any accuracy it gets on truly unseen molecules should be close to zero.

What I measured on the training data (2.54M spectra / 275,810 structures):




Split
Validation rows whose structure also appears in train
Exact-match accuracy of the memorization baseline




Random split
47.0%
27.2%


Group split by InChIKey14
0.0%
0.0%



Two things stood out to me:


The same molecule appears many times in this data — the median structure has 6 spectra, and 87.2% of structures have at least 5. With a random split, almost half of my "validation" rows were structures the model had already seen, so the split was quietly testing memorization instead of generalization.
Under the random split, the memorization-only baseline looked deceptively competent (27% exact match). Under a group split, that score vanished completely — which is the honest answer for a baseline with no signal.

The uncomfortable part: my real model's local scores were computed on the same kind of random split, so part of what I thought was progress was likely this same effect. I have switched to group splits by InChIKey14 (the first 14 characters of the InChIKey identify the molecular skeleton) for anything I use to make decisions, and I now treat leaderboard feedback as confirmation only, not as the thing I optimize against.

I put the full write-up, the measurement code, and a small copy-paste group-split utility (with a leakage assertion) in a public notebook, in case it is useful:

https://www.kaggle.com/code/knightfork/casmi26-when-your-validation-lies-group-splits

Curious how others are splitting for this competition — especially whether anyone groups more strictly (e.g. by scaffold) and saw a further change in their local-vs-LB gap.

— Knight Fork

> **Edwin Hauwert M.Sc.** (2026-12-04 13:44, votes 0): Helpfull insight, thanks, I ran a few extra checks on my current work. I had a few duplicate results under the same InChIKey14. So clean data is key in the end

> > **Knight Fork** (2026-12-05 02:51, votes 0): Thanks for checking this against your own work, Edwin — glad to hear the duplication shows up on your side too. That makes it much less likely to be an artifact of my particular split.
> > 
> > The part that convinced me it matters was the memorization-only baseline: with a random split it could "predict" held-out rows at 27% just by looking up the same InChIKey14 in the training fold, and under a grouped split that dropped to 0%. If a model can score without learning anything, the split is measuring the leak, not the model.
> > 
> > What I'm doing now is grouping by the first InChIKey14 block before any split (and treating a scaffold-based split as an even stricter sanity check). It makes the local numbers look much worse, but at least they move in the same direction as the leaderboard.
> > 
> > Curious whether your duplication rate was in the same ballpark, and whether you grouped by InChIKey14 or by full InChIKey / scaffold.
> > 
> > — Knight Fork


---

## [764547] is precursor mass always available?

emrys · posted 2026-12-03 09:56 · last comment None · votes 1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/764547

hi! I tried to look to see if this question was already asked, but wasn't able to find it. 

i was wondering if the precursor mass will always be available in the test set since in the data page it's said that precursor masses are not always available depending on the collision energy but in both test and train data it is never n/a??


---

## [764475] Clarification on pretrained models and external asset eligibility

Atsushi Iwai · posted 2026-12-03 05:13 · last comment None · votes 1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/764475

Dear competition hosts,

Thank you for organizing this competition. I would appreciate clarification on a few points regarding external assets and prize eligibility.


Are publicly available model weights trained by other participants on the competition's training data eligible for prize-winning submissions?

For permitted third-party pretrained models, is providing the original source, checkpoint version, license, and inference code sufficient, or must winners also provide code to reproduce the original training?

Are publicly available assets without an explicit license eligible for use?

Is the MIT-licensed MIST 4M-aug model from the Coley Group eligible for prize-winning submissions? This model was trained using MassSpecGym experimental data and synthetic spectra generated by GLACIER.


Thank you for your clarification.


---

## [764460] 0.517 → 0.520: forward MS/MS isomer fusion + evidence overlay on top of V66AG

Kydyrbek Kozykorpesh · posted 2026-12-03 04:27 · last comment None · votes -4 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/764460

Hi all, here's a short write-up of what moved my score from 0.517 to 0.520, with credit to the people whose work it builds on.

Base (0.517): José Pedro Solano's V66AG, in dennis6886's public reproduction ("CASMI26 Parent Spectrum Reranking"), which embeds the analog-channel files so the notebook runs on public inputs only.

What I added: two steps at the very end, after the VT × analog agreement step. Nothing upstream changed.

Formula-consensus evidence overlay. It reorders ranks 2–25 with a score combining the list rank, mass accuracy (~5 ppm), formula consensus in the top 10, and documentation popularity: PubMed citation count, LOTUS natural-product references, PubChem substance count and number of sources. Rank 1 can only be replaced by a candidate from ranks 2–4.
ICEBERG 2.1 + GLACIER isomer rerank (guarded). Within each same-formula isomer group in the top 25, the score is z(rank) + 0.5·z(ICEBERG) + 0.5·z(GLACIER), where both terms are entropy similarities between simulated and observed spectra. GLACIER gets only real [M+H]+ spectra, as in the frozen 0.465 pipeline. I also added a session time guard and a validated atomic write, so any failure leaves submission.csv untouched.

A few things I learned along the way:

The ICE+GL cell looks dead in the commit log but works in the scoring run. The commit shows pip install failed … rdkit cp312 and reranked=0/400, because the image is now Python 3.13. In the scoring rerun, the frozen pipeline builds /kaggle/working/ice_site first, so the runners skip pip and the cell works. exp353 → exp355 (0.511 → 0.514) is the same cell.
In 2-member isomer groups this rerank can never swap. The z-scores always tie, so it only moves things in groups of 3 or more where both simulators agree. That's why the gains are small but steady.
Order matters. Running ICE+GL after the overlay on the 0.515 base scored lower (0.513), while overlay-then-ICE+GL on top of the VT/analog stack helped. Treat order changes as experiments.
NLC (neutral-loss consistency) was neutral. The versions with and without it both scored 0.520.
Small rerank tweaks are noisy. One public molecule is about 0.004 to 0.008, so I only kept changes with evidence from more than one base.

Credits: José Pedro Solano (V66AG + analog channel), dennis6886 (public reproduction), adityaraj0612 (exp355 ICE+GL cell, NLC), Ahmed Berat Özer (casmi26-iceberg / casmi26-glacier packages), ishankarnick (virtual tier, VT parent spectra), koushikrudra / ozertuu (0.511 bedrock), the formula-consensus overlay author, and everyone in the public pipeline before them.

Notebook: https://www.kaggle.com/code/kozykappa/casmi26-lb-0-520-v66ag-overlay-ice-gl/notebook

> **Edwin Hauwert M.Sc.** (2026-12-03 11:03, votes 1): Is this notebook with or without the mentioned datasets? https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/762314
> 
> We see from your linked notebook Data Sources
> 
> Enveda CASMI 2026 - Molecule ID From Mass Spectra
> 
> sample_submission.csv
> 
> test.parquet
> train.parquet
> 
> CASMI 2026 Spectral Library (MassBank,harmonized) 
> casmi_spectrum_model_v1
> CASMI26 extlib rebuilt from GNPS (provenance)
> CASMI26 Fold-Safe FPNet: Training and Checkpoints
> CASMI26 FR 3-25 reranker (train-set weights)
> CASMI26 Natural Product Knowledge Table
> CASMI26 Natural-Product Panel Benchmark
> CASMI26 PubChem Popularity Prior
> CASMI26 Public Models and Candidate Sets
> CASMI26 scorer v2 model
> CASMI26 Spectrum-Structure Scorer (x1full)
> CASMI26 Virtual Natural-Product Tier (47.7M)
> CASMI26 Virtual Tier: Learned Prior
> CASMI26 Virtual Tier: Parent Structures
> catalogue_experiment_saner
> rdkit 2026.3.3 wheel
> CASMI26 scorer train v80
> 
> I was inspecting the two Kaggle discussion threads to see what defines the risky datasets in the CASMI 2026 competition and how your list maps to them.
> 
> In the Enveda CASMI 2026 competition, both threads 762314 and 764288 are still awaiting host replies, but earlier host rulings (745072, 750330, 750612, 753662, 756893, 760376) define what makes a dataset risky:
> 
> Missing training/generation code: Pretrained weights (even trained only on train.parquet) and derived intermediate tables require public code and permitted data to reproduce them within a "reasonable delta."
> Unverified provenance / NIST risk: Proprietary/non-redistributable data (especially NIST) is banned; missing generation scripts make it impossible to verify upstream data is clean. (Note: CC BY-NC / CC BY-NC-SA 4.0 and GNPS-NIST14-MATCHES are explicitly permitted, and mounted-but-unused files do not need reproduction per 761460.)
> Unknown license / undocumented artifacts.
> 
> Here is how your 17 datasets break down:
> 
> High Risk (Avoid using unchanged, or retrain/rebuild yourself)
> CASMI26 Public Models and Candidate Sets (dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets) — Explicitly flagged in 764288 (and 753662, 753900, 754292). Re-packages many third-party checkpoints and intermediate tables (casmi26-fp-models-v2, casmi26-v3/v4b-models, casmi26-ranker-features, casmi26-simulated-ranker-rows, etc.) whose upstream training/generation provenance is incomplete. (Only safe for specific files inside it that you can independently reproduce; unused files are ignored.)
> CASMI26 Natural Product Knowledge Table (dmitriigluzdov/casmi26-natural-product-knowledge-table) — Explicitly flagged in 764288 and 753900. While build_np.py is included for the NP table, there is no public replicator/harmonization script for its external_reference_spectra/ subset (1,384 spectra), leaving provenance unverified.
> CASMI26 scorer v2 model (bgunshui/casmi26-scorer-v2-model) — Explicitly flagged in 762314 (Q4) and 763617. Kaggle license is Unknown, no description, and the author's original training notebook was removed (403). Ships config_used.json, but using the weights unchanged is risky pending host ruling.
> CASMI26 scorer train v80 (godgod3/casmi26-scorer-train-v80-1) — Unknown license, no description, and no published training script/notebook reproducing the .pt checkpoints.
> catalogue_experiment_saner (sanpier/catalogue-experiment-saner) — Unknown license, no description, and no documented training/generation code or data provenance for its checkpoints/replay files.
> casmi_spectrum_model_v1 (sanpier/casmi-spectrum-model-v1) — High risk if you use its pre-shipped .pt weights unchanged (the creator explicitly stated in the dataset discussion that the published script cannot be verified to independently reproduce the original v1 training run). Safe as a codebase/architecture (Apache 2.0) if you train your own weights.
> Medium / Conditional Risk
> CASMI26 Spectrum-Structure Scorer (x1full) (ishankarnick/casmi-scorer-x1full) — Explicitly flagged in 762314 (Q4). Properly licensed (CC BY-NC-SA 4.0), trained only on train.parquet, and includes config_used.json, but the author's run notebook was removed (403). Pending host confirmation on whether public kit + config_used.json + train.parquet is enough under "reasonable delta"; retraining yourself removes the risk.
> CASMI26 FR 3-25 reranker (train-set weights) (taeyangg4/casmi26-fr3to25-clean) — Flagged in 746430 and dataset discussion 761025. Ships training code and provenance, but fr_train_clean_v1.py verifies 3 derived input files by hash (structure_keys.parquet, structdb_v1/entries.parquet, pool_chemistry.json) that are not published.
> CASMI26 PubChem Popularity Prior (dmitriigluzdov/casmi26-pubchem-popularity-prior) — Its src_spectral_library depositor flag was explicitly cleared by hosts (760328), and it includes a scripts/ folder. However, its pc_* arrays are row-aligned to ahmedberatozer/casmi26-pubchem-tier, which is explicitly flagged in 764288 for lacking a public build script.
> Recently Mitigated (Previously Flagged — Check Upstream Dependencies)
> CASMI26 Virtual Natural-Product Tier (47.7M) (ishankarnick/casmi26-vt0)
> CASMI26 Virtual Tier: Learned Prior (ishankarnick/casmi26-vtlp)
> CASMI26 Virtual Tier: Parent Structures (ishankarnick/casmi26-vtpid)
> 
> vt0 and vtlp were flagged in 762314 (Q6) for having no generator, but Ishan Karnick subsequently published ishankarnick/casmi26-vt-training-code (MIT) supplying the build/training code (including export_pid.py for vtpid). Residual risk is only via their upstream inputs (casmi26-v2-pool, casmi26-v4b-models/code/casmi/derive.py, casmi26-pubchem-popularity-prior, and the panel benchmark).
> 
> Low Risk / Generally Safe
> rdkit 2026.3.3 wheel (metric/rdkit-2026-3-3-wheel) — Safe. Official Kaggle utility package with standard RDKit .whl installers.
> CASMI26 extlib rebuilt from GNPS (provenance) (taeyangg4/casmi26-extlib-gnps-full) — Safe / Cleared (763616, 760376). CC BY-NC-SA 4.0 with BUILD.json, SHA256SUMS, and per-row license/provenance; hosts explicitly confirmed its 117 GNPS-NIST14-MATCHES records are allowed.
> CASMI26 Fold-Safe FPNet: Training and Checkpoints (dmitriigluzdov/casmi26-fold-safe-fpnet) — Low risk. Trained on train.parquet and includes make_split.py and train_fivefold.py to reproduce the 5 fold-safe checkpoints.
> CASMI 2026 Spectral Library (MassBank,harmonized) (samartalwar/casmi-2026-spectral-library-massbankharmonized) — Low-to-moderate risk. Permissible source and license (CC BY-NC-SA 4.0, confirmed allowed in 760376, with CC-*-ND records excluded). Minor caveat: the card describes the 6-step build pipeline, but no build script is bundled in the dataset itself—you would need to supply a rebuild script if audited.
> CASMI26 Natural-Product Panel Benchmark (dmitriigluzdov/casmi26-natural-product-panel-benchmark) — Low risk as a local validation/benchmark artifact (250 train.parquet molecules). Only becomes a reproducibility concern if used as an inference/training dependency whose cached inputs aren't reproduced.

> > **Edwin Hauwert M.Sc.** (2026-12-03 11:09, votes 0): Crazy how contaminated the leaderboard is, probably disregard all above 0,45 … as faulty/ NIST contaminated, risks are high. A heavy task for hosts to clear all participants with faulty datasets, stick to the rules, please.

> > **Kydyrbek Kozykorpesh** (2026-12-03 12:51, votes 0): Thanks for the detailed breakdown, it's really useful.
> > 
> > To answer directly: yes, this notebook uses those datasets. It's built on the public V66AG / v30 pipeline, so it inherits the same inputs as every public notebook in that chain. My own additions are only at the end: the formula-consensus overlay and the guarded ICEBERG/GLACIER isomer rerank. They read only the pipeline's candidate lists, the test spectra and the iceberg/glacier packages.
> > 
> > I'm following 762314 and 764288 and will go by the hosts' ruling. If any of these datasets are ruled out, I'll update the notebook or mark it clearly, so nobody relies on it by mistake. I'm also preparing a version that uses only the cleared or low-risk datasets as a hedge.
> > 
> > If anyone has already tested how much score survives with only the cleared datasets, I'd be very interested in that comparison.


---

## [764288] Request for Host Clarification: Provenance & Reproducibility of Widely-Used Third-Party Datasets (Potential Commercial / NIST Data Risk)

Edwin Hauwert M.Sc. · posted 2026-12-02 20:02 · last comment None · votes 4 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/764288

Hi Enveda / CASMI 2026 organizers,

Following your earlier guidance on external data and reproducibility (specifically Discussion #746430 on providing original training/generation code and permitted training data, and Discussion #750330 confirming that proprietary NIST data and NIST-derived weights remain prohibited), we would greatly appreciate explicit clarification regarding 4 widely-used third-party public Kaggle datasets that are heavily relied upon across public notebooks and leaderboard submissions:

Candidate-ranker features & fingerprint models (prvsiyan):
https://www.kaggle.com/datasets/prvsiyan/casmi26-ranker-features
https://www.kaggle.com/datasets/prvsiyan/casmi26-fp-models-v2
(While partial scripts exist in prvsiyan/casmi26-generation-code, the author transparently notes that exact writers and historical input versions were not retained, so the published feature tables/checkpoints cannot be reproduced as published.)
Simulated ranker rows (megayak):
https://www.kaggle.com/datasets/megayak/casmi26-simulated-ranker-rows
(No public replicator/generation notebook produces sim_rank_rows_nofp.npz.)
PubChem tier (ahmedberatozer):
https://www.kaggle.com/datasets/ahmedberatozer/casmi26-pubchem-tier
(No public build/replicator script generates the pc_mass / pc_off / pc_smiles tier.)
Natural-product knowledge table (dmitriigluzdov, along with aggregated downstream bundles such as dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets):
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-knowledge-table
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets
(No public replicator script builds the external spectra table, and downstream aggregated bundles re-package multiple upstream checkpoints/assets whose training provenance is not independently verifiable.)
Why Clarification Is Urgent

We are not making any accusation against the authors of these datasets—many of these contributions have genuinely advanced the community's understanding of the problem. However, together these datasets and the public stacks built on them account for up to ~20% in public leaderboard score compared to pipelines rebuilt strictly from the competition training data and verifiable open-license primary sources.

Because complete replicator / generation notebooks and verifiable source-lineage manifests are missing, downstream participants have no way to independently verify that these datasets—or the pre-trained model weights and intermediate features derived from them—do not contain or depend on commercial / restricted spectral libraries such as NIST (or other non-permissive sources).

Practical Impact on Our Final 2 Submission Slots: Without an official answer from the competition organizers, I am placed in an impossible position: to have any realistic chance of competing on the leaderboard if these datasets end up being accepted, I would effectively be forced to allocate 1 of my 2 final submission slots to a pipeline that includes these sets—even though I believe doing so directly violates the stated reproducibility and non-commercial data rules, and that such submissions ought to be disqualified. I would strongly prefer to dedicate both of my final slots strictly to 100% reproducible, verifiably NIST-free models, but that only works if the rules are clarified and enforced consistently for everyone.

Concrete Questions for the Competition Organizers
Reproducibility & Eligibility: Are final submissions that depend on the 4 datasets above—where complete public replicator/generation code and verifiable source provenance are missing—eligible for final standings and prizes, or will they be disqualified during winner verification?
Commercial / NIST Lineage in Pre-Trained Weights & Intermediate Features: Does the prohibition on commercial/proprietary libraries (such as NIST) strictly cover intermediate feature tables, candidate tables, and pre-trained checkpoints whose upstream training/generation provenance cannot be demonstrated to be NIST-free?
Verification Standard Before Deadline: Will the organizers publish a clear ruling on these widely-used public datasets before the final submission deadline so that all teams can commit their 2 final submissions on an unambiguous, level playing field?

Thank you very much for organizing CASMI 2026 and for clarifying this for the community!

> **Marie Killian** (2026-12-07 02:48, votes 0): We do not provide individual approval of Kaggle-shared datasets or weights. Participants are responsible for ensuring that their model and final solution are reproducible and comply with the competition rules. This applies to all participants, whether they generate artifacts themselves or use publicly shared artifacts.
> 
> Yes, the prohibition on restricted data sources, including proprietary libraries such as NIST, extends to intermediate feature tables, candidate tables, and pretrained checkpoints. 
> 
> Participants must provide the original training or generation code and permissible data necessary to reproduce their solution, including any intermediate artifacts. As previously stated, bit-identical reproducibility is not required if the solution can be reproduced within a reasonable delta.


---

## [763883] External data eligibility for structure-only PubChem candidate catalogues

Ding · posted 2026-12-01 16:08 · last comment None · votes -1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/763883

Could you clarify whether either of these offline candidate catalogues is eligible for a prize entry?


Whole PubChem Compound export. Starting from a dated NCBI CID–SMILES export, we would standardize structures and calculate molecular formulas and exact masses locally. We would not ship spectra, annotations, names or vendor lists. Is this permitted for the full mixed-contributor export? Would using the corresponding CID–Mass file for indexing change your ruling? If contributor-level clearance is required, may we keep a structure when at least one independently licensed depositor supplied the same structure?
Contributor-scoped catalogue. May teams rebuild from a contributor's explicitly licensed original release, such as EPA's CC0 DSSTox release, with release hashes, source record identifiers and local standardization? Alternatively, may teams retrieve that contributor's PubChem Substance records, retain the original structure, SID, depositor record ID and license, and use the CID as a cross-reference only?

For either path we would build the catalogue from a general-purpose release fixed in advance, record the exact files and transforms, and query it offline by measured precursor masses. No challenge answer list would be used for catalogue construction. The notebook and code would follow the competition's sharing and reproducibility requirements. Please specify any additional provenance or distribution requirements.

Competition rules · Existing host clarification · PubChem contributor guidance


---

## [763616] taeyangg4/casmi26-extlib-gnps-full.

yuya · posted 2026-12-01 01:28 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/763616

This dataset is a rebuild of public GNPS / MassBank / MoNA / MSnLib spectra with a per-record source_library column. About 117 of its rows come from GNPS-NIST14-MATCHES. Several public notebooks drop every row whose source_library refers to NIST at load time, before any matching, so the NIST-derived spectra are never used for prediction. Is it acceptable to attach this dataset and use only its non-NIST rows in this way? Or does the presence of NIST-derived rows in an attached dataset make the submission non-compliant, even when they are filtered out?

> **Marie Killian** (2026-12-01 17:56, votes 0): As clarified in discussion 745832, GNPS-NIST14-MATCHES is allowed for library matching and training because it has been in GNPS for many years. You are not required to remove it.


---

## [763139] MS2Forge Pretrained Checkpoints – Does Anyone Have a Copy?

Gudla Vignan · posted 2026-11-30 06:35 · last comment None · votes -1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/763139

Hi everyone,

Has anyone managed to download the pretrained checkpoints for MS2Forge before they were taken down on November 29?

The authors previously made the model weights publicly available through Google Drive, but the link is no longer accessible, and the current repository states that the checkpoints are temporarily unavailable.

I am particularly looking for:


align.pt
ms2mol.pt
graph2mol.pt
Pretrained reranking artifacts, if available.

If anyone has a legally shareable copy, an authorized mirror, or knows of an alternative download source, I would greatly appreciate your help.

Thanks in advance!


---

## [762746] inchikey14 in train is not the metric key

Vaibhav Mahore · posted 2026-11-28 21:34 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/762746

The metric strips stereo, canonicalizes the tautomer, then takes the InChIKey first block. The inchikey14 column skips the tautomer step.

In a sample of 5,006 structures, 1.82% get a different key and 0.90% have a tautomer twin under another inchikey14.

GroupKFold on inchikey14 split 16 of 21 twin groups across folds. Grouping on connected components split 0.

The notebook has the exact MRR@25 check and the fold helper, CPU only.

https://www.kaggle.com/code/vaibhavmahore/casmi-2026-tautomer-trap-exact-mrr-25-harness


---

## [762314] Per-file eligibility of the public 0.509 notebook inputs now that training code is public ("reasonable delta", 11-22)

CHERRYPASHKA · posted 2026-11-27 14:36 · last comment None · votes 5 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/762314

Hi David Healey, Marie Killian ,

Your 11-22 batch reply said that bit-identical reproducibility is not required "if the solution can be reproduced within a reasonable delta", and in 746430 you said third-party weights can be used unchanged if the training script and the permitted data are supplied. The 10-27 reply in 745072 came before both. It named casmi26-fpnet-full1, casmi26-v3-models and casmi26-ranker-features as not eligible "without the original training code". Training code for these items is public, but it has documented gaps (details below). So it is unclear whether the later "reasonable delta" standard now covers them.

Could you give a yes/no for each item below? Each one is an input of the widely forked 0.509 notebook. Several hundred teams use these files, so I think a public answer helps everyone choose their finals.


Özer engine-1 assets (ahmedberatozer/casmi26-fpnet-full1, casmi26-v3-models FPNet A/B, casmi26-v4b-models fe_A/B/D + ranker_v4b).


Status: training code is public (ahmedberatozer/casmi26-training-code, MIT, 2026-10-19). Training data is train.parquet, COCONUT and the official DreaMS checkpoint.
Gaps, in the author's own words: the seeds of FPNet B and full1 were not recorded; the commands for fe_D, ranker_v4b, FPNet B and full1 were not logged; the fe_D re-wrap was done interactively; some scripts were edited after their runs.
Q1: Can the public files be used unchanged, given that a re-run of this code gives a model of the same recipe with a different seed (a "reasonable delta")? 


prvsiyan engine-2 FP models (casmi26-fp-models-v2, S2/M1).


Status: the original trainers are included. The card says "historical input versions and the final rename/export chain are unknown".
Q2: Can they be used unchanged? 


Engine-2 GBM training rows (prvsiyan/casmi26-ranker-features, rank_train.npz).


Status: a builder is published. The card says the exact c2_np_recs2 and feat_c2 writers "remain unqualified".
Q3: Is a published builder that reproduces these rows within a reasonable delta enough to use the file unchanged? 


Scorer checkpoints trained with the public training kit (sanpier/casmi-spectrum-model-v1, Apache).


Items: ishankarnick/casmi-scorer-x1full (210 epochs) and bgunshui/casmi26-scorer-v2-model.
Status: each ships config_used.json. The authors' run notebooks have since been removed (403).
Q4: Is "public kit + shipped config + competition data" enough to use the checkpoints unchanged? 


Candidate banks whose builders were not retained (ChEBI/LIPID MAPS combined bank, COCONUT and PubChemLite candidate banks).


Status: the sources are permitted. The exact builder scripts were not kept.
Q5: Is it enough to rebuild an equivalent bank from the permitted sources with our own published code, even if it is not identical to the public file? Your 11-22 reply suggests yes. 


Precomputed tables with no generator (megayak sim_rank_rows_nofp.npz, ishankarnick/casmi26-vt0 + casmi26-vtlp).


Q6: We read 756893 as "not eligible unless rebuilt by the participant's own published code". Is that correct? 


Mounted but unread files (repeat of 761460, still open).


Q7: Is a final eligible if it mounts a bundle that contains a non-reproducible file, when the code never reads that file? 


Leaderboard and medals.


Q8: Will the compliance check that "can remove teams from the leaderboard entirely" (745841, 752541) be applied to medal positions as well as prize positions? Will the private leaderboard and medals be re-ranked after it?

Thank you.

> **Marie Killian** (2026-12-07 03:00, votes 0): We do not provide individual approval of Kaggle-shared datasets or weights. Participants are responsible for ensuring that their model and final solution are reproducible and comply with the competition rules. This applies to all participants, whether they generate artifacts themselves or use publicly shared artifacts.
> 
> Participants must provide the original training or generation code and permissible data necessary to reproduce their solution, including any intermediate artifacts. As previously stated, bit-identical reproducibility is not required if the solution can be reproduced within a reasonable delta.
> 
> Participants may also rebuild intermediate artifacts or retrain models themselves, provided they use those artifacts and models in their solution and provide the code and permissible data necessary to reproduce them.
> 
> We reserve the right to review any and all submissions for compliance with the competition rules, regardless of prize eligibility.

> **Edwin Hauwert M.Sc.** (2026-12-03 10:43, votes 0): Thank you for asking so clearly, hope the hosts respond soon as I posed the similar question: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/764288

> **** (2026-11-30 11:41, votes 0): 


---

## [762228] Eligibility of mist_msg_aug.ckpt (MIT, Zenodo 23303289)

Nawap Bastola · posted 2026-11-27 06:11 · last comment None · votes 1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/762228

Hi! You confirmed that MassSpecGym and MIST models such as mist_msg_noaug.ckpt are allowed. Could you confirm whether mist_msg_aug.ckpt, released under MIT in the same Zenodo record, is also eligible for prizes? Topic 757307 · Zenodo record 23303289

The augmented checkpoint was trained on MassSpecGym training spectra plus synthetic spectra for the public MassSpecGym 4M molecule collection. The GLACIER model that generated those spectra was trained on the MassSpecGym training split. Neither model was trained on NIST spectra. Paper, Appendix A.2

The MIST training code and configs, synthetic training features (msg_synthetic.tar.gz), and GLACIER weights (glacier_msg.ckpt) are publicly available under MIT. Is citing these artifacts sufficient to meet the reproducibility requirement, given that the training code for this specific GLACIER variant is unavailable? MIST repository

Thank you.


---

## [761644] Sharing our school project code (CASMI 2026)

Antonin Rivron · posted 2026-11-24 20:48 · last comment None · votes 6 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761644

As required by the competition rules on public code sharing, here is the code of a school project (M2, Autumn School on Machine Learning) built on this competition: a kNN on MS/MS spectra to predict Morgan fingerprints, then retrieval in COCONUT with a precursor-mass penalty. Public LB around 0.25.
https://github.com/AntoninR-cmd/Ecole_Automne_conference_Machine_Learning/tree/main/CASMI

website : https://ecole-automne-data-science.netlify.app/


---

## [761171] +0.004 from a learned "natural-product likeness" prior (0.501 → 0.505): what worked, what didn't, and ideas

Kydyrbek Kozykorpesh · posted 2026-11-23 05:26 · last comment None · votes 12 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761171

Hi all, sharing what moved my public score from 0.501 to 0.505, plus a few dead ends so others can skip them.

Starting point
I built on the public 0.500 stack (P5 tail → FR 3-25 → APRIOR → UNIQ) plus the E180X layer (0.501). Huge thanks to the authors of those notebooks. Everything below is a small layer on top of their work.

The key observation
E180X showed that enveda-180 in train is a synthetic compound library (almost none of its structures are in COCONUT/LOTUS/NPAtlas), while the hidden test comes from biological extracts. Demoting train-only synthetic structures gave +0.001.

E180X can only judge candidates that appear in the train file, though. Most candidates in a list come from PubChem and appear in no table at all, so E180X can't tell a synthetic-looking PubChem isomer from a natural-looking one.

What I added: NPX (learned natural-product likeness)

Model: a LightGBM classifier for p(natural product | structure).
Positives: natural_products.parquet (COCONUT / LOTUS / NPAtlas).
Negatives: enveda-180 structures that aren't natural products.
~25k per class; trains in a couple of minutes on CPU.
Stereo-free features: Morgan counts (r=2, 1024 bits) + Fsp3, ring counts (aromatic/aliphatic), heteroatom ratios, halogens, amide bonds, chiral-centre count. Stereo is removed first, because train and PubChem SMILES carry stereo differently and the model would otherwise learn that artifact.
Ranks 2–25: score = −1.5·ln(rank) + 0.35·clip(logit p, −4, 4), stable sort (the same form APRIOR uses).
Rank 1: changes only in a narrow case. The leader must look clearly synthetic (p < 0.02) and be in no NP table, while a table-listed natural product with p > 0.6 sits on ranks 2–5. That one is promoted and the old leader drops to rank 2.
Safety gate: the 250 enveda-np-examples answers are held out of training. NPX only applies if they score as natural (median p ≥ 0.6) and held-out AUC ≥ 0.9; otherwise, or on any error, the file is left untouched. My runs: AUC 1.0, median p 1.0, 91% above 0.5.
Order: after UNIQ, before E180X.

Result: 0.501 → 0.505 public.

Things that did NOT move the public score

APRIOR with test-matched labels. Retrained with spectra randomly dropped to match the test (~3 vs ~4.6 spectra per molecule), plus extra ion forms: 0.500 → 0.500. A weight of 0.75 didn't help either. With rank 1 locked, the effect is too small to see on ~125 public molecules.
A final clean-up pass (metric-key duplicates, unparseable or mass-impossible guesses, refill): no change; the lists are already clean.
A local validation set from MassBank/GNPS spectra of non-train structures. It disagreed with the LB (neural consensus layers hurt locally but help on LB), probably because Orbitrap/Q-TOF spectra differ from timsTOF. Hold out enveda-180 molecules instead, but remember the public models were trained on them.
Public datasets attached to some higher-scoring notebooks contain random demo weights. Check a dataset's card before merging its layer.

Suggestions / open ideas

Use np_pathway from natural_products.parquet: a prior based on how common each family is among the 250 examples (alkaloids, terpenoids, …).
Calibrate the NPX weight and rank-1 rule on the 250 examples with cross-validation instead of guessing.
Combine NPX and APRIOR into one learned reranker for ranks 2–25.
Mind the noise floor: one rank-2→1 move ≈ ±0.004 public, and reruns vary ≈ ±0.002. The private board is about 2.2× larger, so don't over-tune to public.

Happy to answer questions. Notebook: https://www.kaggle.com/code/kozykappa/casmi26-lb-0-505


---

## [761105] Class 3 lookup key, and NIST-imputed collision energies in MassSpecGym weights

zyvren · posted 2026-11-22 19:48 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761105

A question on how the novelty classes were assigned. The data page says a Class 3 structure "is not in PubChem at all", and in 742274 you added that it is absent from COCONUT too.

Which key was that lookup made on?


the full InChIKey (stereochemistry included),
the first InChIKey block (2D skeleton), or
the metric key (tautomer-canonical, stereo-stripped)?

This matters because the metric ignores stereochemistry (746878). If the lookup used the full InChIKey, a Class 3 molecule may still share its 2D skeleton with a PubChem entry, so database search could find it. If it used the first block or the metric key, Class 3 is out of reach of any database and only generation can get it.

Also,  757307 confirmed that MassSpecGym and models trained on it are allowed. One follow-up: the FOAM paper (arXiv 2602.07709, section "Training ICEBERG") says that for the ~47% of MassSpecGym spectra without an annotated collision energy, the energy was filled in with an ICEBERG model trained on NIST'20, and the MassSpecGym ICEBERG was then trained on those labels. Public MassSpecGym ICEBERG/GLACIER checkpoints may share this step.

Are MassSpecGym-trained weights whose collision-energy labels were imputed this way still allowed? No NIST spectra enter the training, only an estimated energy per spectrum.
Thank you!

> **Marie Killian** (2026-11-23 17:30, votes 1): Class 3 molecules by definition need to be found by de novo generation (not database retrieval). 
> 
> MassSpecGym-trained models, including the ICEBERG and GLACIER checkpoints, are allowed.


---

## [760376] Clarification on three external spectral libraries: licensing, reproducibility, and CASMI/NIST records

Kurapapa · posted 2026-11-19 12:48 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760376

Hi CASMI 2026 organizers,

Thank you for organizing this competition.

We are considering a post-processing method that compares test spectra with publicly available reference spectra and may promote a candidate structure to rank 1 when spectral similarity exceeds a defined threshold.

Before using this approach, we would appreciate clarification on the eligibility of the following public Kaggle datasets:

samartalwar/casmi-2026-spectral-library-massbankharmonized — Described as derived from MassBank, with per-record licensing information. The dataset declares CC BY-NC-SA 4.0.

taeyangg4/casmi26-extlib-gnps-full — Described as combining GNPS, MassBank, MoNA, and other sources. Its documentation references BUILD.json, SHA256SUMS, and per-record provenance information. The dataset declares CC BY-NC-SA 4.0.

takumuhata/casmi26-extlib — Declares CC0 1.0. We could not find sufficient source provenance or generation instructions in the available dataset description.

We have four questions:


Non-commercial licensing and prize eligibility

In Discussion 745615, non-commercially licensed open datasets were described as permitted if they comply with the other competition rules.

Does using a CC BY-NC-SA 4.0 dataset also preserve prize eligibility, assuming all other rules are satisfied?


End-to-end reproducibility

Discussions 754292 and 754610 address reproducibility requirements.

Would dataset 3 be acceptable if its generation code is unavailable but the dataset file and a sufficiently detailed build description are provided? Or is executable generation code required?


GNPS-NIST14-MATCHES records

According to the description of dataset 2, it contains 117 records derived from GNPS-NIST14-MATCHES.

Given the NIST-related ruling in Discussion 744470, are these records permitted, or must they be excluded?


Historical CASMI records

Some reference records are marked is_casmi_subset, referring to historical CASMI datasets.

Is excluding these records mandatory under the competition rules? We currently intend to exclude them.

We would like to ensure that any external reference data used in our final submission complies with the competition's licensing, reproducibility, and data-usage requirements.

Thank you for your guidance.

> **Marie Killian** (2026-11-21 18:45, votes 0): I have not fully reviewed the datasets listed, but the general rule is that you may use publicly shared datasets and checkpoints, provided they comply with the competition rules. Participants remain responsible for documenting the sources of any derived datasets or artifacts, ensuring they comply with the rules, and providing the code and permitted data necessary to reproduce them.
> 
> In answer to the particular questions:
> 
> 
> As clarified in https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330, noncommercial data (including CC-BY-NC licenses) is allowed in prize-eligible solutions, provided they comply with the other competition rules.
> Reproducibility is required. You must provide the data and code necessary to reproduce all parts of your solution, including intermediate artifacts.
> Yes, data from GNPS-NIST14-MATCHES is permitted.
> Historical CASMI records are permitted.


---

## [760347] [Code & Write-up] Multimodal MS/MS: Transductive Congener Networks & Spectral Library Synthesis

Rishabh Bafna · posted 2026-11-19 09:55 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760347

Hi everyone,

I'm sharing an end-to-end, open-source pipeline that combines physical mass spectrometer calibration, dual-neural representation matching, transductive congener molecular networking, and multi-library experimental spectral synthesis.

Notebook: Multimodal MS/MS: Congener Networks & Synthesis

The notebook is built to be modular, fast (under 3 min commit runtime, full evaluation during scoring reruns), and thoroughly documented with publication-grade visualizations.


Core Methodology & Architectural Highlights
1. Empirical timsTOF Mass Drift Calibration (-1.5 ppm)
High-resolution timsTOF instruments exhibit subtle systematic drift during acquisition. By calibrating precursor $m/z$ with an empirical offset of $-1.5\text{ ppm}$ and applying a strict $\pm 3.0\text{ ppm}$ tolerance window across 10 adduct channels ($[\text{M}+\text{H}]^+$, $[\text{M}-\text{H}]^-$, $[\text{M}+\text{Na}]^+$, $[\text{M}+\text{NH}_4]^+$, etc.), candidate formula search spaces shrink significantly while preserving true targets.

2. Dual-Neural Variant M Fusion
Instead of relying on a single neural backbone, we integrate two complementary models:


casmi-spectrum-model-v1
casmi26-scorer-train-v80

Using reciprocal-rank fusion with optimal weights ($w_{\text{top}} = 0.25, w_{\text{mid}} = 0.75$) and isotropic documentation tri-priors (POP_W=0.12, SPEC_W=0.12, NP_W=0.12).

3. Learned Isomer Reranking (Romanrozen v8)
Isobaric same-formula metabolites are disambiguated using a learned fragment decision boundary trained on heavy-atom bond cuts and neutral-loss distributions ($-\text{H}_2\text{O}, -\text{CO}, -\text{CO}_2$).

4. Transductive $N-1c$ Congener Molecular Networking
Metabolites rarely exist in isolation; biological samples naturally contain biosynthetic congener families. We construct a transductive graph over test spectra where edges represent shared-fragment cosine similarity ($\tau \ge 0.60$). Spectral evidence propagates across related metabolites using a quartic similarity kernel ($w^4, \lambda = 0.35$), elevating chemically plausible congeners.

5. $FR\ 3-25$ Fragment Substructure Reranker & $P5$ Tail Densification

FR 3-25: Re-scores connectivity features on ranks 3–25 while locking ranks 1–2 byte-for-byte to protect high-confidence leaders.
P5 Tail: Generates and inserts transformable Engine 1 analog candidates into reclaimed tail positions (ranks 20–25).

6. Multi-Library Spectral Synthesis with InChIKey-14 Skeleton Protection
We sweep across 1,243,552 consolidated experimental spectra:


casmi26-extlib (CC0 experimental spectra)
casmi-2026-spectral-library-massbankharmonized
casmi26-extlib2 (GNPS2 + MassBank + MSnLib memory-mapped arrays)
casmi2026-reference-library (Reference Library v2)
casmi26-e180-not-in-train
train.parquet competition ground truth

Decision Rail: Matches require same polarity, $\Delta m/z \le 10\text{ ppm} + 0.002\text{ Da}$, square-root cosine $\ge 0.80$, and $\ge 4$ matched peaks. If the incumbent Rank 1 candidate already matches the 14-character planar skeleton (InChIKey-14), it is preserved. If novel, the verified structure is promoted to Rank 1 with the incumbent pinned at Rank 2.


Included Visualizations
The notebook includes full interactive matplotlib plots:


Figure 1: Dual-pane MS/MS Mirror Plot with structural peak attribution.
Figure 2 & 3: timsTOF Precursor Mass Accuracy drift distributions and 10-channel adduct prevalence.
Figure 4: Transductive Congener Network Topology displaying cluster structure across test metabolites.
Figure 5: End-to-end 7-stage architecture diagram.


Feel free to fork, experiment, and build on this! If you find this breakdown and notebook helpful for your experiments, an upvote is greatly appreciated!

Good luck to everyone in the competition!

> **Rishabh Bafna** (2026-11-19 09:57, votes 0): Update: I have also released a complementary implementation extending Helios Li's public baseline findings:
> Multimodal MS/MS: Joint Gating & Synthesis
> 
> Key additions:
> 
> 
> Multi-view joint gating with formula-level candidate pruning.
> Direct integration of takumuhata/casmi26-extlib and reference libraries under InChIKey-14 skeleton preservation.
> Fast 2-minute commit mode with complete end-to-end evaluation during competition rescoring.
> 
> Both notebooks are fully public, reproducible, and self-contained. Check them out and feel free to fork or discuss!


---

## [760328] PubChem depositor flag that includes NIST MSDC: allowed?

Young Uk Song · posted 2026-11-19 08:15 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760328

Hi David, Marie,

A quick NIST question about one PubChem-derived feature. The public PubChem popularity prior that a lot of notebooks use has a per-compound flag, src_spectral_library, set when a compound has a substance record deposited by MassBank Europe, MoNA or the NIST Mass Spectrometry Data Center. It is built only from PubChem's own depositor files (Source-Names, SID-Map, CID-SID), so there are no NIST spectra or licensed data in it, just the fact that NIST deposited a record.

Is that fine under your 10-14 answer on per-compound PubChem counts, or does it count as NIST-derived? And if it's a problem, would the same flag be OK with NIST left out of the list?

I've switched it off on my side until I hear back. Thank you!

> **Marie Killian** (2026-11-21 18:59, votes 0): Yes, this is allowed.


---

## [760327] Submission Scoring Error on valid submission files — sample_submission.csv scores fine

Ngo Minh Phuong · posted 2026-11-19 07:56 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760327

Hi, I'm getting 'Your notebook generated a submission file with incorrect format…' (Submission Scoring Error) on three submissions (refs 58535869, 58539984, 58546315), while the competition's own sample_submission.csv, submitted through a kernel, scores cleanly (ref 58548773, public score 0.0).

What I've checked:


The file is byte-identical in format to sample_submission.csv: LF line endings, no BOM, header molecule_id,smiles, 400 rows in sample order, 25 candidates per row, no quoting issues.
All 10,000 candidate SMILES parse and canonicalize cleanly under RDKit 2026.03.3 (the pinned version), with no InChIKey failures.
Candidates are deduplicated by InChIKey14 within each row.

The only difference left is the molecules themselves — including 2 organosilicon candidates. Does the scorer apply any additional validation beyond RDKit parsing (e.g. an element restriction), or is this a scorer-side issue? Any guidance on what to check would be appreciated. Thanks!

> **Lê Bảo** (2026-11-19 08:23, votes 0): One thing worth checking is the full metric preprocessing, rather than RDKit parsing and canonical SMILES alone. The metric implementation we’ve been using removes stereochemistry, canonicalizes tautomers, and then generates the InChIKey14. Have all 10,000 candidates passed that exact sequence under RDKit 2026.03.3?
> 
> I haven’t seen a documented silicon restriction, and we haven’t reproduced a silicon-specific failure. A useful controlled test would be to remove only the two organosilicon candidates, leaving everything else unchanged. Fewer than 25 guesses per row is allowed, so no replacement is necessary. If that submission scores, it would help narrow the issue to those structures or their preprocessing, rather than establish a general element restriction.
> 
> If the full metric preprocessing also passes, I’d ask the organizers to inspect the scorer exception for those submission refs. Including the two suspect SMILES would give them a concrete reproducer to investigate.


---

## [759916] COCONUT database licensing clarification for CASMI 2026

Emanuel Talaber · posted 2026-11-17 18:34 · last comment None · votes -1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/759916

Hello CASMI 2026 organizers,

I am preparing a potential submission and would like to clarify whether the COCONUT natural products database is permitted as an external molecular structure source.

Although COCONUT is distributed under CC0, some underlying collections, such as NPAtlas and KNApSAcK, have more restrictive licensing terms.

Could you please clarify:


Is COCONUT acceptable for use in CASMI 2026?
If some underlying collections have restrictive licenses, would excluding their records be sufficient?
If these structures have already been used during model development, would retraining be necessary?

Thank you for your help.

> **Marie Killian** (2026-11-17 19:11, votes 0): COCONUT is allowed. If any dataset is prohibited by our rules, it would need to be excluded. See the clarification on external permitted data in https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330


---

## [759873] I'd like to share a negative result and ask the community for advice.

You WeiLin · posted 2026-11-17 15:21 · last comment None · votes 2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/759873

The idea. I tried feeding an LLM the structural differences between isomers and using it to rerank the shortlisted candidates.

The result. Locally this scored above my baseline, but it took a clear hit on the leaderboard. Narrowing down where the LLM is allowed to intervene made things less painful, but didn't really solve it.

What I found. Breaking it down, the model seems genuinely weak on sugar-/glycoside-related cases, while it holds up reasonably on other subsets.

Where I'm stuck. I suspect the real problem is my local validation set: my chemistry background is too thin to build a dataset that faithfully mirrors the test distribution, so a local gain keeps failing to translate to the leaderboard.

The question. What do you use as a local validation set for this competition, and how do you build a split whose score actually tracks the LB? In particular:


Do you carve out a holdout from the official train set, or construct your own isomer-focused hard-negative set?
How do you check that a local improvement is real rather than an artifact of a too-easy validation subset?

Any pointers would be hugely appreciated. Thanks!


---

## [759307]  SpectralHybridEncoder (Div/Mul Chains + Metadata Tails): Public LB 0.057 → 0.089

Arsenii Shabrov Nikolaevich · posted 2026-11-14 20:49 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/759307

Hi everyone!

I wanted to share a lightweight, custom PyTorch architecture I've been experimenting with for MS2 spectral retrieval, along with a fast baseline notebook that runs end-to-end in ~2 minutes on GPU without internet access.

💡 Core Architectural Ideas
Instead of standard additive MLP layers or heavy transformers, SpectralHybridEncoder combines two custom inductive biases tailored to mass spectrometry:


Parallel Division-Multiplication Chains (ParallelDivMulChainLayer):
Fragment $m/z$ ratios, neutral losses, and precursor_mz relationships carry strong physical structure. Rather than mixing all features into a single dot product, this layer routes features through 16 isolated parallel paths, each computing a rational interaction:
$$y_k = \tanh\left(\tanh\left(\frac{u_{k,1}}{\text{safe}(u_{k,2})}\right) \cdot u_{k,3} + b_k\right)$$
paired with a residual skip-connection from the raw spectral features.

Topological Metadata Tails & Shared "Non-Neuron" (SharedNonNeuron):
MS2 spectra vary heavily in peak density (num_peaks from a few peaks to 100+). Every sample carries a dynamic metadata tail tracking exact num_peaks, precursor_mz, and total intensity. A single shared Non-Neuron micro-network reads both layer statistics (mean, max, min) and the log-scaled tail to modulate fragment embeddings based on spectral richness.


📈 Iterative Progress on Public LB

v1 (0.057): 16 peaks, 20k training pairs, broad mass window (±0.05 Da), no adduct filtering.
v2 (0.089): 32 peaks + pairwise top-fragment mass differences, 120k paired inchikey14 spectra (CLIP-style symmetric contrastive loss), tight mass window (±0.015 Da), exact adduct matching, and multi-spectrum score aggregation per molecule_id.

🔗 Links & Further Exploration

Competition Notebook: [https://www.kaggle.com/code/arsenii228/notebook4e97b36fc1?scriptVersionId=369654565]
Other Experimental Architectures: If you enjoy exploring unconventional neural blocks (such as game-theoretic reputation layers, local predictive echo neurons, or dynamic metadata tails), feel free to browse the other public notebooks on my profile: [https://www.kaggle.com/arsenii228]

❓ Questions for the Community

Since pure library retrieval from train.parquet hits a natural ceiling on unseen de novo test structures, what is the cleanest way to pair a lightweight spectral encoder like this with a Morgan Fingerprint / Tanimoto predictor or external formula/structure candidate set?
Any feedback, critiques, or ideas on improving rational mass-ratio layers for MS2 data are very welcome!


---

## [759109] CASMI26 data card: what the parquets contain, what is derivable, and what is not determinable

Marco Pereira · posted 2026-11-13 20:27 · last comment None · votes -3 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/759109

A data card for CASMI 2026: what the two Parquet files are, measured
Version: 2026-11-03. Scope: the data the competition ships, and only that. This is not a write-up of a method and it makes no claim about a leaderboard position.

How to read the numbers. Every number carries a source tag. The tags are defined at the end, in Sources. A number without a tag is not in this document on purpose. Where a quantity cannot be determined from the shipped files, this card writes not determinable — it never writes zero.


What the competition ships
Two Parquet files and a sample submission. Within the data there is no split file, no label for the test file, and no scorer: everything below has to be built from the two tables.

file    rows    columns bytes   row groups
train.parquet    2,539,608   18  3,033,286,496 (2.82 GiB)    21
test.parquet    1,213   12  4,848,729 (4.62 MiB)    1
Sources: [M1]. Shapes read from ParquetFile(…).schema_arrow, not from documentation.

1.1 train.parquet — the real schema
One row is one spectrum, not one molecule. There is no molecule id and no spectrum id.

column    type    nulls   distinct    what it is
ingest_lib    string  0   11  source library label
normalized_smiles    string  0   277,566 structure, normalized
inchikey    string  0   275,950 full InChIKey
inchikey14    string  0   275,810 first block (skeleton)
molecular_formula    string  0   51,291  molecular formula
ionization_mode    string  0   2   positive / negative
instrument_type    string  33,053  82  instrument label
adduct    string  0   121 adduct, normalized
adduct_orig    string  0   123 adduct, as published
precursor_mz    double  0   —   precursor m/z
precursor_error_ppm    double  4,286   —   reported mass error
ms2_mzs    list    0   —   peak m/z
ms2_normalized_intensities    list    0   —   peak intensities
num_peaks    int64   0   —   number of peaks
base_peak_intensity    double  1,163,138   —   base peak intensity
collision_energy_ev    list    337,443 —   collision energy, eV
collision_energy_orig    string  320,464 3,309   collision energy, as published
collision_energy_orig_units    string  0   4   eV / NCE / unknown / V
Sources: [M1]. distinct is not computed for float columns.

Three things in that table are easy to miss and expensive to miss:

normalized_smiles is complete. 0 nulls in 2,539,608 rows. Structures are given for every training spectrum [M1].
Structures are not one-to-one with keys. 277,566 distinct SMILES against 275,810 distinct inchikey14 and 275,950 distinct full InChIKeys: the same skeleton appears with several stereochemistries or tautomers [M1].
The peak arrays are the file. 1,778,025,639 B of intensities plus 1,203,416,533 B of m/z = 98.3% of the 3.03 GB [M1].
1.2 test.parquet — the real schema
column    type    nulls   distinct    what it is
molecule_id    large_string    0   400 anonymous molecule id
spectrum_id    large_string    0   1,213   anonymous spectrum id
ms2_mzs    list    0   —   peak m/z
ms2_normalized_intensities    list    0   —   peak intensities
base_peak_intensity    double  0   —   base peak intensity
adduct    large_string    0   7   adduct
ionization_mode    large_string    0   2   positive / negative
instrument_type    large_string    0   1   timsTOF only
precursor_mz    double  0   —   precursor m/z
collision_energy_orig    large_string    0   8   collision energy, as published
collision_energy_ev    list    0   —   collision energy, eV
collision_energy_orig_units    large_string    0   1   eV only
Sources: [M1]. There are no nulls at all in the test file.

1.3 What does not ship
Measured by absence, not by assumption [M1]:

No structure in the test file. No SMILES, no InChI, no InChIKey, no molecular formula — neither under the training file's column names nor under the usual aliases.
No molecular formula in the test file. Candidate generation cannot be constrained by a shipped formula; the formula has to come from the precursor and from chemistry.
No identifier in the training file. The only identity is chemical (inchikey, inchikey14); there is no row id to join on.
No ground truth for the test file. The 400 molecules have anonymous ids.
No split. No fold column, no train/validation file. Any split must be built by the user.
The hidden test is not shipped. test.parquet is the visible file: 1,213 spectra, 400 molecules. What the rerun scores is not in the data. Its size and composition are not determinable from the files.
No metric implementation. The competition declares "CASMI: Mean Average Precision" [M5b]; no scorer ships, so any local number is a declared proxy.


The visible split is the training set
This is the single most important fact in this data card, and it is measurable in one pass.

2.1 The measurement
Take every test spectrum, round m/z to 4 decimals and normalized intensity to 6 decimals, and look for an identical record in train.parquet:

measured    value
test spectra with an identical record in train.parquet    1,213 / 1,213 (100.0%)
test molecules with all their spectra in train.parquet    400 / 400
test molecules with none of their spectra in the train    0
distinct inchikey14 among the matched training rows    400
test molecules matching more than one structure    0
source library of every matched row    a single one (enveda-180)
control: every match re-checked with the reference key implementation    1,213 / 1,213 agree
Sources: [M2]. Two earlier, independent passes — a spectrum-overlap instrument and a separate exact-key instrument — reported the same 1,213/1,213 and 400/400 [M2c].

Consequence 1 — the ground truth of the visible split can be recovered without any hidden label. Join the test spectra to the training rows; the structure comes with the row. This is not a modelling result. It is a property of the shipped data.

Consequence 2 — the visible file is not a random sample of the training table. All 400 molecules come from one of the eleven source libraries; the test file is timsTOF only, carries 7 of the 121 adducts (all 7 exist in the train), and its precursors span 245–460 Da. The same library in the train spans 235–999 Da, carries 14 adducts, and its spectra are denser in the test: median 230 peaks per spectrum in the test, 138 in that library, 42 in the whole training table [M1, M3]. The visible split is a selected slice, not a miniature of the corpus.

Consequence 3 — the 400 visible molecules are better sampled in the train than in the test. The same 400 structures have 2,536 spectra in train.parquet (2,482 of them in that library), against the 1,213 spectra that were put into the test file [M1]. The test keeps roughly half of the available spectra of those molecules.

2.2 The two rulers, on one file
One submission, one set of 400 candidate lists, two evaluations of the same file:

ruler    value
400 visible molecules, MRR@25 against the recovered truth    0.99875
same submission, public leaderboard    0.408
ratio    2.448×
Sources: [M5] for the local measurement and [M5c] for the public score of the same submission, which is recorded there as complete. Rank-1 accuracy on the visible 400 was 0.9975 — 399 of 400 molecules had the truth in first place [M5].

The two numbers are not two estimates of one quantity. A factor of 2.45 between them is the signature of two different populations, not of noise: the local ruler scores a file whose answers are in the training table; the public ruler scores a rerun of the same code on a set that is not shipped with the data.

What this does not mean. It does not mean the hidden test is identical to the training table, and it does not mean the hidden molecules are disjoint from it. Both are not determinable from the shipped files. What is determined is narrower and sufficient: the visible file is inside the training table, so no score computed on it measures generalisation.

The public figure above is used only as the second ruler of one artifact. It is not a statement about a method, and no other leaderboard number appears in this card.


The shapes you will actually deal with
3.1 Dimensions
quantity    value   source
spectra (rows)    2,539,608   [M1]
structures (inchikey14)    275,810 [M1]
distinct normalized SMILES    277,566 [M1]
distinct molecular formulas    51,291  [M1]
source libraries    11  [M1]
adducts    121 [M1]
ionization modes    2   [M1]
instrument labels    82  [M1]
spectra per structure    median 6, mean 9.21, max 1,468  [M1]
peaks, total    401,806,233 [M1]
peaks per spectrum    median 42, mean 158.2, max 73,318   [M1]
spectra that repeat an earlier peak list exactly    69,113  [M1]
The peak count is the number a data card most often gets wrong. The training table holds 401.8 million peaks. The 17.79 million figure that appears below is a derived object — a library that keeps one representative spectrum per structure — and it is 22.6× smaller than the table it is built from. Both numbers are correct; they answer different questions [M1, M2b].

Two data-quality facts, measured and left as measured:

precursor_mz has a maximum of 2,430,333 — an impossible mass. The table contains values that no molecule can have [M1]. How many rows carry implausible precursor values is not determinable without a physical model; the p99 is 976.3, which is plausible.
base_peak_intensity is null in 1,163,138 rows (45.8%), and collision_energy_ev in 337,443 (13.3%) [M1]. Any feature built on them must handle absence, not zero.
3.2 A spectral library built from the training table
Measured by building one: one representative spectrum per structure, flat arrays in memory [M2b].

quantity    value
structures with a usable representative    269,846 (of 275,810)
peaks kept in memory    17,789,607
flat arrays (mz, intensity, offsets, masses)    288.95 MB
build time, whole table in two streaming passes    79.3 s
query time per molecule    1.20 s median (0.026 s per spectrum)
query time per molecule, worst observed    5.47 s
mass window scanned per query    238,850 structures (median)
Read the ratio. The table is 401.8 M peaks; the library keeps 17.8 M — 4.4% of the peaks — and still returns the query's own structure with similarity 1.000 when that structure is in the library [M2b]. Collapsing spectra to one representative is the difference between a 289 MB object and a multi-gigabyte one.

3.3 The cost that surprises people: rebuilding a feature matrix
Features for a candidate list are not free, and they are not a one-off: every new hypothesis that changes the candidate set needs a new matrix.

scope    cost
measured feature cost per molecule    2.80 s
fixed setup (load assets, warm up)    ~1.85 h
matrix for 400 molecules (one pass)    2.2 h
matrix for 5,000–8,000 molecules    5.7–8.1 h
Sources: [M6]; the arithmetic is 2.80 s × n + 1.85 h, recomputed in [M7]. The 5.7–8.1 h figure is for a training-sized matrix, not for the 400-molecule object. Quoting it for 400 molecules would overstate the cost by a factor of 2.6–3.7×.


The feature space, documented
A model bundle that circulates with this competition carries a LightGBM ranker with 160 named features, four boosters of 500 trees each [M4]. Its manifest documents 66 of them. The other 94 exist only in the model file. The true feature list is in the model, not in the manifest — a manifest that lists 41% of the columns looks complete and is not.

For each feature the audit asked one question: does the data this column needs exist on both sides of the visible/hidden boundary, and does it behave the same way?

category    meaning n   share of the 160    share of total gain
SIM    input exists on both sides; value computed the same way 77  48.1%   32.115%
DIFERENTE    input exists on both sides, different regime    70  43.8%   25.231%
NAO    input absent on the hidden side 13  8.1%    42.654%
total        160 100%    100%
Sources: [M4]; counts and gain shares recomputed from the audit table in [M7], which sums to 100.000%.

By count the majority is SIM. By weight it is not. The 13 absent columns carry 42.7% of the decision. Add the regime-shifted ones and 67.9% of the model's gain sits on columns that do not reproduce on the hidden side. Only 32.1% of the gain is computed from data that is the same in both places [M4].

4.1 The top of the table
Fifteen columns, by measured gain (percentage of the ranker's total gain):

feature category    gain %  measures
1    model_views__fzABD_gap  NAO 40.696  f.z of a three-bank ensemble, gap form
2    fz_softmax  SIM 12.279  softmax of f.z over the candidate list
3    derivation__dg_rank_site    DIFERENTE   4.397   candidate-parent relation in a derivation grammar
4    fz_gap  SIM 4.098   (f.z − max f.z)/100
5    lib_max DIFERENTE   2.279   best spectral-library similarity of the same structure
6    ap_rank DIFERENTE   2.163   rank of the analog-propagation score
7    el_rank SIM 2.019   rank of the element-head L1 error
8    mass_ppm_rank   SIM 1.966   rank of −|mass error|
9    fp_ll_gap   SIM 1.819   fingerprint log-likelihood minus its max
10    gen_rank_fz DIFERENTE   1.809   f.z rank among generated candidates
11    best_tan    DIFERENTE   1.605   max Tanimoto against spectral analogs
12    derivation__dg_rank_sup DIFERENTE   1.382   candidate-parent relation, support form
13    fz_single_gap   SIM 1.345   per-spectrum f.z minus its max
14    analog_struct__st_rank  DIFERENTE   1.214   structural relation to the 15 spectral analogs
15    lib_nspec   DIFERENTE   1.013   log1p of library spectra matched
Sources: [M4] and the recomputation in [M7]. The single most valuable column is in the absent category. Note what #1 and #5 have in common: neither is a property of the query spectrum alone.

4.2 The dead weight, named
Five columns account for 42.654% of the gain and all five need a third model bank, the one labelled D here. With bank D out of the path, the model still has the columns and the kernel forces them to zero [M4].

feature    gain %
model_views__fzABD_gap    40.696
model_views__fzD_rank    0.789
model_views__fzD_gap    0.512
model_views__fzABD_rank    0.510
model_views__fzD_z    0.147
total    42.654
Three of the five are the fzD_* family, worth 1.448%; the remaining 41.206% is the A+B+D ensemble gap and rank.

4.3 Eight columns that never decide anything
xs_max, xs_mean, xs_merged, xs_gap, xs_rank, xs_z, xs_top, xs_grp_gap — the cross-encoder family — never appear in a single split across the four boosters and carry 0.000% of the gain [M4]. They are inert, not absent: the kernel leaves them at zero because no cross-encoder weights are shipped. 152 of the 160 columns are used in at least one tree [M4].

This is the cheapest audit available on any bundle of this kind: probe the model for the feature list, sum the gain by category, and count how many columns never split. It takes minutes and it reorders every subsequent decision.

4.4 The 160 names, by category
For mapping any other model onto this table.

SIM (77): fz, fz_z, fz_rank, fz_gap, fz_norm, fz_top, fz_softmax, fz_grp_ent, fz_grp_gap, fz_single, fz_single_gap, fz_merged, fz_merged_gap, fp_cos, fp_tan, fp_ll, fp_ll_gap, el_c, el_n, el_o, el_sum, el_rank, fr_int, fr_int_mean, fr_cnt, fr_top10, fr_strict, fr_rank, fr_gap, fr_z, fr_n, sf_int, sf_cnt, sf_top10, sf_rank, sf_gap, formula_share, n_formula, formula_is_top, mass_ppm, mass_ppm_rank, n_heavy, fp_bits, n_cand, n_query, n_pos, n_neg, target_mass, q_npeaks, fr_x_fz, frag2__cov_grp_gap, frag2__cov_rank, frag2__cov_vs_lead, frag2__covw1, frag2__dl_sup_gap, frag2__excl_gain, frag2__excl_loss, frag2__grp_gap, frag2__grp_rank, frag2__llr_vs_lead, frag2__mix_grp_gap, frag2__mix_rank, frag2__mix_vs_lead, fragnet__fn_fc_rank, fragnet__fn_gap, fragnet__fn_grp_gap, fragnet__fn_grp_rank, fragnet__fn_pk_rank, fragnet__fn_rank, fragnet__fn_raw_gap, fragnet__fn_raw_grp_gap, fragnet__fn_raw_rank, fragnet__fn_raw_vs_lead, fragnet__fn_score, fragnet__fn_score_max, fragnet__fn_sp_rank, fragnet__fn_vs_lead

DIFERENTE (70): lib_max, lib_mean, lib_top3, lib_nspec, lib_cos, lib_max_rank, lib_gap, lib_grp_max, lib_hit, lib_same_adduct, ap, a1, best_tan, top_tan, mean_tan, ap_rank, ap_gap, ap_grp_max, top_sim, ap_np, best_tan_np, top_sim_np, ap_np_gap, ap_sum, n_analog_hi, tan_zero_shift, lib_x_fz, ap_x_fz, agree_lib, agree_ap, is_gen, gen_parent_sim, gen_steps, gen_parent_tan, n_gen, gen_rank_fz, derivation__dg_min_steps, derivation__dg_n_combo, derivation__dg_n_sib, derivation__dg_rank_site, derivation__dg_rank_sup, derivation__dg_sib_rank, derivation__dg_site_logfr, derivation__dg_tf_logfr, derivation__dg_zd_only, derivation__dj_rank_sim, derivation__dj_rank_site_der, derivation__dp_best_sim, derivation__dp_best_sim_nz, derivation__dp_hit, derivation__dp_iso_n_hit, derivation__dp_iso_nz_gap, derivation__dp_rank_sim, derivation__dp_site_logfr, derivation__dp_zd_only, analog_struct__dr_ring_wabs, analog_struct__fd_wmean, analog_struct__fx_max, analog_struct__rs_jac_wmean, analog_struct__sc_gen_wsum, analog_struct__st_ap, analog_struct__st_fgap, analog_struct__st_gap, analog_struct__st_rank, analog_struct__sub_ac_max, analog_struct__sub_ca_max, analog_struct__subf_ac_max, analog_struct__subf_ca_max, model_views__rank_spread, model_views__rank_worst

NAO (13): xs_max, xs_mean, xs_merged, xs_gap, xs_rank, xs_z, xs_top, xs_grp_gap, model_views__fzABD_gap, model_views__fzABD_rank, model_views__fzD_gap, model_views__fzD_rank, model_views__fzD_z


What is derivable and what is not
5.1 Computable from train.parquet with no model at all
Structures: 275,810 skeletons, 277,566 normalized SMILES, 51,291 formulas [M1].
Fingerprints, scaffolds, exact masses, heavy-atom counts — pure chemistry on those structures.
A scaffold-disjoint split: 126,352 distinct Murcko scaffolds, 5 folds of 55,512–55,514 structures; exactly 1 scaffold appears in more than one fold, and it is the empty scaffold — 14,113 acyclic structures (5.08%) that no scaffold split can separate [M2d].
Spectral neighbours and library similarities: 1.20 s per molecule over 269,846 structures [M2b].
Candidate windows by mass and by formula, and duplicate detection: 2,470,495 distinct peak lists among 2,539,608 rows [M1].
Metadata regimes: 11 source libraries, 121 adducts, 82 instrument labels, 2 ionization modes [M1].
5.2 Requires a trained model
The fz family (13 columns): fz, fz_z, fz_rank, fz_gap, fz_norm, fz_top, fz_softmax, fz_grp_ent, fz_grp_gap, fz_single, fz_single_gap, fz_merged, fz_merged_gap. All need a spectrum→fingerprint checkpoint to score a candidate [M4].
fp_ll, fp_ll_gap, fp_cos, fp_tan and the five el_* columns: same checkpoint, plus its element head [M4].
The eight xs_* columns: require cross-encoder weights that are not shipped [M4].
Any ranking model: the 160-column ranker itself is a trained object, not data.
5.3 Irrecoverable from the shipped data
42.654% of the public ranker's gain — the five columns in §4.2. They need model bank D. What those columns would be worth if D were present is not determinable.
The three fzD_* columns (1.448% together). No shipped asset produces them.
Everything that depended on bank D inside the engine — the ensemble views that mix A, B and D collapse to A+B when D is absent, and the resulting value is a different quantity, not a missing one [M4].
Whether any of this matters on the hidden set — not determinable: the hidden molecules and their distribution are not in the files.
A note on regime, because it is the subtlest part of this card. lib_max measures the best spectral-library similarity of the candidate's own structure. On a 40-structure sample where the query's own structure is in the library, the value is a self-match: median 1.000 and 100% of queries at or above 0.9 [M4b]. With the query's structure removed from the library, the same feature has a median of 0.571, and only 12.5% of queries reach 0.9 [M4b]. Same column, same code, different regime — that is what DIFERENTE means, and it is why 25.2% of the gain cannot be read across the boundary.

Derived artefacts we produced, and their limits
Everything here exists because the competition ships no ETL, no split and no candidate table. The sizes are measured; the reach is the point.


artefact    size    reach   limit
candidate × feature matrix, 36,380 rows × 258 columns (249 features + 9 metadata)    21,694,783 B, sha256 1f6cf2ab…  250 molecules, 250 positives, median 120 candidates per molecule (min 3, max 554), 34,784 distinct candidate SMILES 0.091% of the 275,810 structures [M7]
same matrix with the model-bank columns removed, 36,380 × 133 (125 features)    9,939,400 B, sha256 f0d8242c…   same 250 molecules  same [M7]
per-stage JSON payloads of one run (8 files: base, ice, gl, frag, pc, pc_deep, eng, meta)    11,075–2,493,811 B each; 12,729,052 B total one run, one configuration  not a dataset; it is the run's cache [M7]
one submission file    429,038 B; 400 rows × 25 candidates; 400 distinct molecules one submission  no truth column — the truth is recoverable from train.parquet [M2]
replay of that run from its payloads    —   400 / 400 candidate lists reproduced exactly    one run only; a second replay of a different configuration agreed on 398/400 lists and 400/400 top-1, the 2 differences being tie-breaks [M7]
The replay result is the strongest practical statement in this section: with 12.7 MB of stage payloads, a submission can be reproduced offline, candidate for candidate, without re-running the model. That is what makes an experiment falsifiable after the fact.

6.1 What is still missing
A split on disk. Nothing ships. The scaffold split exists only as a derived artifact (126,352 scaffolds measured), and it has a declared exception: the 14,113 acyclic structures that share the empty scaffold [M2d].
A candidates ↔ truths ↔ features table for the whole corpus. Ours covers 250 of 275,810 structures — 0.091%. Every new hypothesis rebuilt a matrix for a few hundred molecules.
A reproducible ETL. No extraction code ships, and 94 of the 160 features have no published definition, so an independent rebuild has to infer them from a model file [M4].
A published metric implementation. The scorer is not shipped; local numbers are proxies [M5b].


Practical notes for the next team
Build the corpus-wide matrix before the first hypothesis. Four consecutive experiments in this project each paid a rebuild of the candidate-feature matrix before they could ask their question: 2.2 h per 400-molecule pass, 5.7–8.1 h at training scale [M6]. The matrix is the tax on every idea, and it is paid before the idea is tested. Build once, cache the features per candidate, then iterate in minutes.
Measure the visible split against the truth before optimizing anything. The visible 400 have their answers in train.parquet [M2]. A local score on them is a lookup test, not a validation. Do it first: it takes one pass and it changes what every later number means.
Deduplicate by exact spectrum hash before splitting. 69,113 rows repeat an earlier peak list exactly [M1]. A random row split leaks those duplicates across folds.
Split by scaffold, and declare the exception. 126,352 scaffolds, 5 folds, one scaffold in two folds — the empty one, 14,113 acyclic structures [M2d]. Any claim of a "clean" split that does not mention the empty scaffold is overstating.
Check num_peaks against the arrays on first contact. They agree on all 2,539,608 rows [M1]. It is a one-line integrity check that catches a truncated read.
Trust the model, not the manifest. 160 features in the model, 66 in the manifest [M4]. The other 94 are the ones that will surprise you.
Expect the visible and the hidden to differ in density, adduct mix and library hits. Median 230 peaks per spectrum in the visible file against 138 in its source library and 42 overall; 7 adducts against 121 [M1, M3]. Any feature that reads a library hit changes regime across that boundary — 100% of a visible sample at 0.9 or above, against 12.5% and a median of 0.571 with the query's own structure removed [M4b].
Keep the stage payloads. 12.7 MB makes a run replayable at 400/400 lists [M7]. It is the cheapest insurance against an unexplainable result.
Sources
All measurements were made on the shipped files, or on artefacts derived from them, and are dated.

[M1] 2026-11-03 — full-file scans of both Parquet files with PyArrow 25: schema from schema_arrow, per-column null and distinct counts, per-column compressed bytes, peak-array lengths, spectra-per-structure distribution, adduct/instrument/library vocabularies, and the presence/absence of structure columns. Recomputed in [M7].
[M2] 2026-11-03 — exact-record containment of the test spectra in train.parquet (m/z rounded to 4 decimals, intensity to 6), with the reference key implementation run as a control on every match: 1,213/1,213 agree.
[M2b] 2026-10-29 — the spectral-library build over the whole training table (one representative spectrum per structure) and a two-pass streaming cost measurement.
[M2c] 2026-09/10 — two earlier containment passes with different instruments (a spectrum overlap scanner and an exact-key comparator), both reporting 1,213/1,213 spectra and 400/400 molecules.
[M2d] 2026-10-29 — audit of a scaffold-disjoint split over the training structures: 126,352 Murcko scaffolds, 5 folds, 1 scaffold present in more than one fold (the empty scaffold, 14,113 acyclic structures).
[M3] 2026-11-03 — profile of the source library the visible split belongs to (1,153,785 spectra) against the whole table and against the test file.
[M4] 2026-10-29 — audit of the public 160-feature ranker bundle: feature list read from the model, gain summed per feature over 4 boosters × 500 trees, and each feature classified by whether its input exists and behaves identically on both sides of the visible/hidden boundary.
[M4b] 2026-10-29 — lib_max in two regimes on the same 40-structure sample: query's own structure present in the library (median 1.000, 100% at or above 0.9) and removed from it (median 0.571, 12.5% at or above 0.9).
[M5] 2026-10-24 — the local measurement of that submission against the recovered truth of the 400 visible molecules: MRR@25 0.99875, top-1 0.9975.
[M5b] 2026-10-19 — competition sheet read from the platform API: evaluation metric declared as "CASMI: Mean Average Precision", kernels-only submissions.
[M5c] 2026-10-21/24 — submission record for the run referenced in §2.2, read from the competition's submission list: status complete, public score 0.408.
[M6] 2026-10-29 — measured feature-building cost: 1,120 s for 400 molecules (2.80 s/molecule) plus 459 s of setup and ~1.85 h of asset loading.
[M7] 2026-11-03 — recomputation of every count, share and arithmetic expression quoted in this card directly from the artefacts above, plus the inventory of derived artefacts (matrix dimensions, payload sizes, submission shape, replay agreement).


---

## [757309] Clarification on PubChem/COCONUT candidate-index redistribution

Phil Mohrman · posted 2026-11-09 14:17 · last comment None · votes 0 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/757309

Can a private, offline CASMI 2026 submission notebook attach a candidate index derived from NCBI’s public PubChem Compound CID-SMILES.gz and CC0 COCONUT under the competition’s external-data and redistribution rules? The index contains standardized structures and computed search features. It excludes contributor annotations and competition training data. Is the PubChem bulk-file provenance sufficient, or do you require contributor-level clearance?

> **Phil Mohrman** (2026-11-10 18:14, votes -1): Could the organizers confirm whether each of these packages may be attached as a private Kaggle input to an offline competition submission notebook, and whether either requires additional permission?
> 
> 
> A verified 95.1 MB inference-only package of seven files derived from the authorized competition training data, including frozen spectral indexes and model context.
> A candidate-search index derived from public PubChem CID-SMILES.gz and CC0 COCONUT, containing standardized structures and computed search features, with no contributor annotations or competition data.
> 
> Thank you.

> **David Healey** (2026-11-11 00:19, votes 0): Those are fine to use


---

## [757307] Is MassSpecGym (and MIST weights trained only on it) allowed? NIST was used only for data cleaning

ujihash · posted 2026-11-09 14:09 · last comment None · votes 0 · comments 6 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/757307

Hi, I understand that NIST libraries and weights derived from them are not allowed in this competition. I would like to confirm one borderline case before relying on it.

What I want to use


The public MIST weights mist_msg_noaug.ckpt (Zenodo 23303289, MIT), from Goldman et al., Nature Machine Intelligence 2023.
The code, including the training code, is public under MIT (coleygroup/MIST), so the weights can be retrained from public data.
These weights are trained only on the real spectra of MassSpecGym (training config). No synthetic spectra are used.

Why I am asking
MassSpecGym (paper, dataset, code) is built from MoNA, MassBank, GNPS and MSnLib, the same public libraries as this competition's training data, and it contains no NIST spectra. However, its supplementary information (arXiv PDF) mentions two links to NIST:


NIST spectra were used to clean the data. About 24,000 spectra that disagreed with the NIST20 spectra of the same structure (no shared peaks, cosine below 0.2, or fewer than 5 shared peaks) were removed. The datasheet says: "The only non-publicly available processing step we performed was the comparison of our mass spectra with the spectra of the commercially available NIST23 library. This step helped us to partially clean the dataset but NIST23 spectra were never disclosed or used in any further analyses."
The list of downloaded GNPS files includes GNPS-NIST14-MATCHES.mgf (as I understand it, public spectra whose structures were assigned by matching against NIST14). The paper does not say whether any of these spectra remain after filtering.

Questions


Is MassSpecGym allowed as external training data, and are weights trained only on it (such as MIST msg-noaug) allowed?
Does this competition's gnps training data include GNPS-NIST14-MATCHES?

Thank you!

> **David Healey** (2026-11-11 00:20, votes 2): MassSpecGym and MIST models are fine

> **Nidhal** (2026-11-09 15:32, votes -1): Same question here — I think several teams need this ruling. Two quick points: (1) MassSpecGym's NIST use was only a filtering step (removing ~24k disagreeing spectra); no NIST spectra were retained or trained on, and MIST msg_noaug is retrainable from public data via MIT-licensed code. (2) The sharper issue is whether GNPS-NIST14-MATCHES survives filtering and appears in this competition's GNPS split — that affects anyone training on GNPS, not just MIST users.
> @Organizers: Could you confirm (a) whether MassSpecGym + MIST msg_noaug weights are allowed, and (b) whether GNPS-NIST14-MATCHES is in the competition's GNPS training data? A clear yes/no on both would settle this for the whole leaderboard.

> **David Healey** (2026-11-16 00:53, votes 0): GNPS-NIST14-MATCHES in GNPS is fine to use as

> > **기욱 이** (2026-11-19 08:12, votes 0): Is it allowed to use the public GNPS library MULTIPLEX-SYNTHESIS-LIBRARY-ALL (partitions 1-6, downloaded from library.gnps2.org, CC0, no NIST-derived spectra) as an external reference spectral library at inference time, if we publish the download URLs, input sha256 checksums and the full build script that converts it into the Kaggle dataset we attach? We would exclude GNPS-NIST14-MATCHES entirely.

> > > **Marie Killian** (2026-11-21 18:03, votes 0): That is fine. And GNPS-NIST14-MATCHES has been an approved source as well.

> **Truthseeking** (2026-11-13 08:51, votes 0): Thank you for the MIST answer in this thread. A follow-up question on the other point, which affects anyone who trained on the GNPS data rather than MIST:
> Does the competition’s GNPS training data include the GNPS-NIST14-MATCHES spectra, or was that file removed or filtered? The MassSpecGym supplement says its structures were assigned by matching against NIST14. A yes or no on whether those spectra are in the competition’s GNPS split would settle it for the leaderboard.


---

## [756912] Repeated "Notebook Threw Exception" on Hidden Reruns Despite Successful Public Execution

Sergii Iuriev · posted 2026-11-08 04:58 · last comment None · votes -1 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/756912

Hello fellow kagglers,

I'm experiencing a persistent issue with notebook submissions to the Enveda CASMI 2026 competition and would appreciate some guidance.

Three competition submissions have failed with "Notebook Threw Exception" during the hidden-data rerun. However, the corresponding saved notebooks execute successfully on Kaggle with CPU acceleration disabled and Internet access turned off.

The public notebook execution:


Processes all 400 demonstration-test molecules and 1,213 spectra.
Generates a submission.csv with the required molecular predictions.
Passes independent validation of molecular identities, chemical validity, coverage, ranking, and submission format.
Produces a CSV that matches the independently validated local output byte-for-byte (SHA-256 verified).

Troubleshooting already performed:


Verified that the notebook code downloaded from Kaggle matches the locally prepared source.
Confirmed that molecule counts, IDs, and ordering are derived dynamically from the runtime test.parquet, rather than hardcoded from the public demonstration data.
Confirmed that public-data-specific checksum requirements are skipped when the runtime TEST data differs.
Tested alternative input sizes, supported adducts, missing optional values, and large observation groups.
Verified that the notebook does not depend on sample_submission.csv for prediction generation or ordering.
Investigated candidate-generation limitations and other possible inference failures, but have not established the cause of the hidden-run exceptions.

The notebook uses frozen trained models, local inference assets, and an offline RDKit dependency. It performs inference only, with no external network access or training during execution.

Could the organizers clarify the following?


Is the hidden test.parquet guaranteed to follow the same schema and supported ion/adduct definitions as the demonstration dataset?
Are the molecule IDs in hidden test.parquet guaranteed to correspond to the IDs required by the hidden sample_submission.csv?
What is the expected submission behavior when a model cannot generate a chemically valid candidate for a particular molecule?
Are there known hidden-rerun environment constraints or debugging approaches that might help distinguish input compatibility issues from notebook execution problems?

I understand that hidden-data tracebacks and private test information may not be available. I'm not asking for either—only clarification of the documented inference requirements and any recommended troubleshooting steps.

Thank you for your help.

> **Charles Chang** (2026-11-30 15:26, votes 0): Hi, were you able to resolve this issue? I'm encountering the same symptom in this competition: my saved notebook runs successfully with Internet disabled and generates a validated submission.csv, but the hidden rerun fails with “Notebook Threw Exception.”
> 
> I also tested a synthetic case combining a ~1158 Da molecule, 16 spectra, and all 10 supported adducts, and it completed successfully locally. If you found the cause or a fix, could you share what helped? Thanks!

> **Shehab Alshehabi** (2026-11-08 18:26, votes 0): Hi. I believe that "Notebook Threw Exception" means that a notebook cell produced an error and that the issue was not with the grader - I think that would show up as "Submission Scoring Error". I'm not an organiser so I might be wrong about this.
> 
> I would first make sure you are not running out of memory. I would try to process:
> 
> 
> A very large molecule (1159 Da is the largest molecule on the real test whereas 157 Da is the largest on the placeholder)
> A molecule many spectra (16 is the largest in the test set and 9 is the most in the placeholder)
> A molecule with all 10 adducts (7 is the maximum in train)
> All the above at the same time
> 
> In order to run these tests, you can find molecules from the training data or just mash spectra together since we are trying to catch a crash rather than a logic issue.
> 
> To look for python errors, I would try to process:
> 
> 
> A molecule with a very large mass that isn't in any database.
> A molecule with a negative mass. When there isn't a chemically valid candidate, your notebook shouldn't produce an error so this case is worth running even though I strongly doubt it's in the test set. 
> 
> If the cause of the error isn't memory and it is a normal python error, you can proceed by wrapping your code for each prediction in a try/except block and making a default prediction in the except block. Alternatively, you can wrap smaller bits of code in the wrapper to try to try to narrow which block is throwing the error.

> **Ángel Jacinto Sánchez Ruiz** (2026-11-08 13:46, votes 0): Try to process train. Is a bigger debug option.


---

## [756741] Spectrum-Structure data volume vs quantum mechanical/chemical inductive bias injection

symmys · posted 2026-11-07 11:30 · last comment None · votes 5 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/756741

I've been thinking about this quite a bit, and data seems to be the critical factor in this competition.

My initial goal was to see whether the spectrum contains sufficient signal to distinguish structural isomers. Following the recommendation of a Claude agent, I approached this as a forward problem (predicting the mass spectrum from a molecular graph). For this to work, the predicted spectrum must diverge from the ground truth when given a decoy isomer, while matching it closely for the true structure.

To test this, I trained a model called GS_egnn, which is documented in my notebook (https://www.kaggle.com/code/toasthink/casmi26-gs-egnn-analysis?scriptVersionId=366571609).

Currently, the true structure achieves a higher spectral match score than decoys in only about 35% of cases. And, for the true structure, the predicted spectrum reaches an average similarity of around 0.85 on the main peaks. (This suggests it could potentially be used to rank candidate molecular structures generated by others.) Based on the current input features, there does seem to be an identifiable difference between the spectra of true structures and decoys.

The current input features are as follows:


Atom features: Element type, hydrogen count, degree/valence, formal charge, ring membership, ring size
Bond features: Bond type (single, double, etc.), ring membership, conjugation

These are encoded into node and edge feature vectors, and a GNN infers fragment probabilities. The model simply learns a statistical approximation of all the underlying physicochemical phenomena in collision-induced dissociation (CID). Consequently, if the local bonding environment shifts outside the training distribution, its predictive accuracy drops.

I have been trying to push this model further, but I find myself stuck on several fundamental questions:


How much of the known CID process can the current input features actually explain? What critical physics/chemistry are they failing to capture?

Even if the input features were theoretically sufficient to describe these chemical phenomena, how can we prevent performance degradation when encountering unseen or outlier bonding environments?

If the answer to question 2 cannot be resolved purely through deep learning architecture tweaks, an ab initio quantum mechanical approach (mapping the potential energy surface across all configuration space alongside collision dynamics) would theoretically be the ground-truth solution for the forward problem. Is there a viable hybrid approach combining quantum calculations with deep learning that makes this computationally tractable?


My current takeaway is that full quantum chemical simulations are computationally prohibitive within a realistic timeframe, making the refinement of statistical methods far more practical. Within the constraints of a competition, scaling up the data might be the only viable path to winning. Still, I hold a faint hope that an effective hybrid method might exist.

I would really appreciate any insights or feedback on this!


---

## [756715] An interactive viewer for spectrum → structure results (513 molecules, 3D models)

samanyu1808 · posted 2026-11-07 09:53 · last comment None · votes 4 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/756715

I built a small browser for inspecting how a CASMI style pipeline ranks candidates and thought it might help others reason about where their own lists go wrong:
 https://casmi.vercel.app

It shows 513 held out molecules from a bench I built out of train.parquet (they are not hidden test molecules). 

For each one you get:
the MS/MS spectra (hover a peak for exact m/z and intensity, precursor marked),
the true structure next to any of our top-10 guesses as rotatable 3D models (RDKit ETKDG + MMFF conformers, drawn with 3Dmol.js),
the rank where the answer landed, matched the way the metric does it (InChIKey first block),
filters for rank 1 / 2–5 / 6–25 / missed, plus search by library or id.

On this bench the pipeline gets 267/513 at rank 1 and 109 more at ranks 2–5 (MRR@25 0.613). Browsing the 2–5 bucket is the most instructive part: almost every miss is a same formula isomer, often differing only in where a substituent sits. That matches what others have reported here about isomer separation being the real bottleneck.

No hidden test data is involved, and nothing here is needed to reproduce a submission. Structures are drawn client side with RDKit.js. 

Feedback is welcome
If there’s a view that would help your own debugging, tell me and I’ll add it.

PS: I have few questions, will be helpful if answered :)) 

1) When the true structure sits at rank 2–5 and your #1 is a same formula isomer with a different ring scaffold (not just a moved substituent), what signal has actually separated them on timsTOF natural product spectra? 

2) For your molecules where the answer is not in the top 25 at all: how many of those answers are in PubChem/COCONUT but missing from your candidate pool vs truly absent (class 3)?


---

## [756504] Open-source pipeline: identity search + analog propagation + LightGBM ranker (with notes on validation)

Yohann Roux · posted 2026-11-06 15:25 · last comment None · votes 13 · comments 6 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/756504

Hi all,

I've published my full pipeline for this competition: github.com/Majyles/kaggle-casmi-2026

It's far from the top of the leaderboard (0.313 public), but it may be useful as a clean, reproducible baseline, and for a few lessons on validation:


Validation that mimics the hidden test. Classes 1 and 2 are simulated by hiding reference spectra (by scorer key, across all libraries). The subset closest to the test is enveda-np-examples (timsTOF natural products).
Class 1 is cross-instrument. No public library contains timsTOF spectra of natural products, so a real class-1 match always compares timsTOF against other instruments, with a median entropy similarity of ~0.90 vs ~0.99 between public libraries. A ranker trained on naively simulated class 1 learns to distrust these matches. Simulating class 1 by hiding the whole instrument family, and dropping groups where the answer has no visible spectrum left, fixes most of it.
Learned ranker vs formula. A LightGBM lambdarank ranker beats the hand-tuned formula overall, mainly on class 2. Class weights act as a prior between "identical" and "analog" situations.

Everything is in a small Python package (casmi) with tests, pipeline scripts and research notebooks (notebook 05 walks through the ranker step by step).

Feedback welcome, and good luck to everyone for the final stretch!

> **Md Mobashir Rahman** (2026-11-12 10:58, votes 0): What about the class 3 molecules, how do you want to deal with them?

> > **Yohann Roux** (2026-11-12 12:05, votes 1): Good question! I don't plan to tackle class 3: my pipeline only ranks known structures (COCONUT plus strong library matches), so class-3 molecules score 0 by design, and I counted them as such in my expected score.
> > 
> > The usual ideas are already in the discussions here (editing the best analogs with the mass difference, e.g. +O or a sugar, biotransformation rules, structure generation). One thing I would do first, though, is build a realistic class-3 validation. Removing only the molecule itself from the pool and the analogs is too easy, because very close neighbours remain (in COCONUT the median Tanimoto similarity to the nearest neighbour is about 0.81). Removing each validation molecule and its neighbours above a similarity threshold would give a harder and more honest test. That may also explain why local class-3 gains reported here haven't shown up on the leaderboard.

> **Jake** (2026-11-07 15:48, votes 0): Nicely done clean pipeline.  And reaching 31.3% leaderboard score w/ only 3 submissions is great work.

> > **Yohann Roux** (2026-11-07 17:11, votes 0): Thanks a lot, Jake! 🙂

> > > **Jake** (2026-11-09 13:40, votes 0): You have a good clean baseline to build on that scores well without a lot of complicated components.  Good next steps might be incorporating GLACIER evidence and adding filtered pubchem catalog candidates.

> > > **Yohann Roux** (2026-11-09 20:18, votes 0): Thanks a lot Jake, both for the kind words and for the pointers. GLACIER evidence and a filtered PubChem pool do look like the natural next steps: the errors I measured are almost all same-formula isomers, which simulated spectra should help separate, and discussions here suggest that an unfiltered PubChem expansion is risky. I probably won't have time to implement them before the deadline, but if anyone wants to build on this baseline, please do.
> > > 
> > > Good luck to your team for the final month!


---

## [755965] Five open mass-spec libraries as public S3 mirrors, plus a notebook that joins them

Aaron Kanzer · posted 2026-11-05 01:33 · last comment None · votes 3 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755965

External data disclosure, per the host's pinned post. These are all open-licence, free to everyone, and mirrored byte for byte with md5 manifests.

Public S3, no account needed:

Enveda-180 (Zenodo 20436851, CC BY 4.0): 1,158,293 timsTOF MS/MS spectra for 184,330 Enamine compounds, with CCS and RT. s3://scigantic-zenodo-20436851/

COCONUT 2.0, October 2026 (CC0): 738,794 natural-product structures with organisms and NPClassifier classes, as Parquet. s3://scigantic-coconut/coconut-10-2026.parquet

LOTUS (CC BY 4.0): 674,454 structure, organism, reference triples. s3://scigantic-zenodo-19360665/

MassBank 2026.03, open-licence records only (NC records excluded): 96,949 reference spectra of 10,304 compounds, as MSP and Parquet. s3://scigantic-massbank/massbank_open_spectra.parquet

GNPS community libraries (CC0): 581,722 spectra from 65 directly contributed libraries, as MGF and Parquet. s3://scigantic-gnps-libraries/gnps_community_spectra.parquet

Every bucket has a MIRROR.md at its root with the source, licence and per-file md5. Cite the upstream resource, not the mirror.

A notebook that follows one natural product (quercetin) through all five, then measures how little of Enveda-180 overlaps natural-product chemical space, runs in the browser with the files already mounted (free account): https://scigantic.com/archive/55cedfbf-558a-5d74-9e95-440df1dc72d6/sample

Two things we measured that matter for the hidden test: Enveda-180 is Enamine screening compounds, so a plant isolate almost never has a library match there, only chemical neighbours; and 2,077 Enveda-180 compounds also have a positive-mode [M+H]+ spectrum in GNPS, which is a usable cross-instrument check.

We mirrored these for our own entry (team scigantic). Disclosed here so they are equally available to everyone.


---

## [755373] Some concerns about low GM participation and enforcement of the NIST restriction

Zhenyu Zhang · posted 2026-11-03 11:57 · last comment None · votes 3 · comments 5 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755373

I would like to share a few observations and a concern about this competition.

Established competition GMs seem less visible near the top of the leaderboard than I expected. This made me wonder whether some experienced competitors have reservations about the competition and have chosen not to enter, or not to commit much time to it. I do not know their reasons, but I would be interested to hear their perspectives.

For context, I let codex compare public leaderboard snapshots from CASMI and Google’s Verifiable Quantum Circuit Compilation competition, taken on **November 3 **:




Observation
CASMI
Google Quantum AI




Ranked teams
4,639
2,129


Teams with a competition GM in the top 20
0
2


Teams with a competition GM in the top 100
0
4


Teams with a competition Master or GM in the top 100
7
14


First publicly visible competition-GM team
Rank 198
Rank 1


Confirmed competition-GM teams across the field
30, approximately 0.65%
15, approximately 0.70%


Teams whose members all registered within the past 90 days, top 10
3/10
0/10


Teams whose members all registered within the past 90 days, top 100
13/100
16/100



These counts use competition-specific tiers, with hidden progression treated as unknown. Both competitions use the same 90-day account-age cutoff.

The difference is mainly where established competitors appear in the rankings. New accounts are not unique to CASMI, and the broader top-100 comparison does not show a higher proportion here.

My other concern is the practical enforceability of the NIST restriction. The host’s clarification prohibits NIST and its derivatives, including trained model weights.

Kaggle has previously described its reviews as combining automated checks with manual oversight. I do not know how those checks are distributed across leaderboard positions. But if some entries outside the prize positions receive less detailed scrutiny of their training-data provenance, could using NIST or a NIST-trained model make it easier to obtain a silver or bronze medal without that prohibited source being identified?

This is a hypothetical concern; I have not established that NIST would produce a medal-level result or that anyone has used it here.

For a practice challenge without medals, I would be less concerned about the consequences. Here, however, medals and Kaggle progression are at stake. I think that makes the possibility worth discussing, and I wonder whether similar concerns may have influenced some experienced competitors’ willingness to commit to this competition.

> **Tucker Arrants** (2026-11-03 16:29, votes 4): A lot of GMs were busy with RSNA competition which just ended, so they will slowly roll over into this comp. Doubt their temporary "absense" reflects anything about the competition itself. Also not sure how much public score shows here, seems pretty easy to overfit it but I just joined so could be wrong.
> 
> And as usual, there are overfit high scoring public notebooks that put a "block" of users all at the same score. GMs / top competitors typically do not just fork public code, but build from the ground up with their own validation. Soon enough, they will surpass the top scoring public notebooks and you will see them at the top.

> > **Zhenyu Zhang** (2026-11-04 01:56, votes 1): Thanks for sharing your perspective! And congratulations to you and your team on winning gold in RSNA! 🎉

> **Timmy Juicehouse** (2026-11-06 02:26, votes 1): Take a close look at the leaderboard. Many GMs are quietly lurking in the shadows.

> **kikiii111** (2026-11-06 16:36, votes 0): you looks like a hidden GM

> **** (2026-11-06 16:35, votes 0): 


---

## [755319] So tired of fork..

อธิคม หวังเจริญวงศ์ · posted 2026-11-03 08:08 · last comment None · votes 43 · comments 20 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755319

If a "forked" notebook can reach a score that lands close in the gold medal zone, what’s the point of even aiming for silver or bronze? I’ve been competing for a year—about 10 competitions so far—and I’ve noticed a strange shift. The number of participants used to range from 1,000 to 2,500; now, it consistently exceeds 4,000. And, frankly, these "forked" notebooks are achieving incredibly high scores. To be blunt: I’m just a university student. I’m here to earn an entry-level medal and gain some valuable experience—not to compete against a swarm of "forks." What do you all think about this? Does anyone else feel the same way I do?

> **Edwin Hauwert M.Sc.** (2026-12-04 13:28, votes 2): I'll answer this thread with numbers rather than opinions, because the public leaderboard tells the story fairly clearly. All figures are from the public LB export of 4 Dec, 13:25 UTC.
> 
> What the leaderboard looks like right now
> 
> 
> 6,774 teams have a score.
> 2,881 of them (42.5%) sit between 0.48 and 0.53, and they share just 51 distinct scores between them.
> The largest exact-score clusters:
> 
> 
> 
> 
> Exact score
> Teams
> 
> 
> 
> 
> 0.521
> 482
> 
> 
> 0.520
> 331
> 
> 
> 0.509
> 265
> 
> 
> 0.511
> 216
> 
> 
> 0.514
> 154
> 
> 
> 0.512
> 142
> 
> 
> Identical scores at three decimals, hundreds of times over, are almost certainly identical or near-identical notebooks.
> 
> 
> 
> 
> 
> Using Kaggle's usual cut-offs for 1,000+ teams, the top 10% currently ends at 0.520 and the top 5% at 0.521. The bronze/silver boundaries therefore fall inside fork clusters, and ties are broken by submission time.
> 970 teams (14.3%) are at 0.52 or above. The top score is 0.573.
> 
> Why I wouldn't despair as a student
> 
> 
> The public LB is not the final ranking. Identical notebooks produce identical private scores, so each cluster moves up or down as one block at the reveal. If the public stack is over-fitted to the public split, hundreds of teams drop together. If it holds, they still tie, and the tie-break decides.
> Eligibility is not automatic. The host has said that public datasets and checkpoints are allowed only if they comply with the rules. The code and permitted data must be provided to reproduce all parts of a solution, including intermediate artifacts (discussion 760376). Weights trained on NIST, METLIN or vendor libraries are not eligible (742991). A fork inherits every upstream dataset's status. If one of those datasets has no build path, or turns out to rest on excluded data, everyone who used it shares that problem.
> What you learn by building your own pipeline is real. We chose not to fork at all. Our fully self-built pipeline is at 0.385, rank ~4,246, after 59 submissions. That is far below the clusters, but every number in it is reproducible from code and permitted data, and we know why each step works or doesn't.
> 
> Some honest statistics from building it ourselves (useful whether you fork or not)
> 
> 
> Library matching drives class 1. Moving from ~120k to ~1.0M reference spectra took us from 0.177 to 0.263 in one step. Everything since has been small increments.
> Classes 2/3 are capped by candidate recall. In a ±10 ppm PubChem window, the true structure is present for 85–96% of our held-out queries. After shortlisting to 300 candidates, 73–95% remain. A truth lost there scores 0, whatever your ranker does.
> Dev gains rarely transfer to the LB. Forward-spectrum re-scoring went from +0.026 on dev to 0.000 on the LB, and a contrastive ranker from +0.020 to −0.003. A popularity ("knownness") prior went from +0.023 to −0.031.
> The main cause we found: dev sets built from public reference libraries are biased towards well-documented compounds. The median true structure sits in the top 0.15% of its window by documentation count. The hidden test is different.
> Two traps that inflated our own numbers.
> a. The downloadable test is a copy of training spectra, so library hits there prove nothing.
> b. Within-train candidate sets let a model win by elimination. A spectrum-free "rank unseen candidates first" baseline scored MRR@25 0.77 against our model's 0.84.
> 
> If you want a medal-worthy learning path:
> 
> 
> Measure candidate recall before tuning rankers.
> Build a dev panel that looks like the test: timsTOF, sparsely documented compounds.
> Distrust any prior that only helps on public-library dev sets.
> Keep everything reproducible, so you can write it up.
> 
> A clear write-up of a genuinely own approach is worth more than a copied 0.521.
> 
> @OpPrime, a genuine question, since you mentioned copy-edit-submitting to check whether notebooks do what they claim. Your current 0.521 equals the largest cluster exactly (482 teams). Which datasets does that submission rely on? And did you find a build path (code plus permitted source data) for each of them? You don't have a public notebook for this competition, so your findings on which public datasets are actually reproducible would help everyone in this thread.

> > **AADIGUPTA** (2026-12-04 16:22, votes 1): My team and I just broke out of the biggest cluster at 0.521 using our own datasets, and the jump in rankings was crazy from around 650th to 150th. It's just sad to see so many people mindlessly forking notebooks when the dataset itself isn't even guaranteed to comply with the competition rules.

> **Tom** (2026-11-07 14:19, votes 12): Those people use claude keeping forking and modifying notebooks then release it. @cody11null Mentioned here.  It's sad there's no good way to prevent this which discourages participant who wants to learn and work on the competition. All I can say it's to trust your cv and beg for shakeup, those forked notebooks overfit lb.

> > **Cody_Null** (2026-11-07 14:37, votes 16): I honestly feel doing anything would be better than what we are doing now. And I don’t know how the community could make any more noise than it already has. My post in RSNA had nearly double the upvotes than any other discussion during the entire competition. We finally got a response there that basically says they werent sure about the best way to handle it. At this point it’s completely out of control in every competition.
> > 
> > *remove the notebooks tier just like the discussions tier
> > 
> > *remove the automatic upvote upon fork
> > 
> > *add downvotes to code and let the community handle it ourselves.
> > 
> > If they posted a discussion thread themselves and asked the community for ideas I am certain they would get hundreds of ideas!

> **Raymond Yuen** (2026-11-12 10:20, votes 4): The code section is seriously a mess now. I just joined this competition and am looking for some guidance on how to structure my pipeline. But as I scroll through the notebooks section, I see tons of forks of high-scoring public notebooks (that makes no sense), whereas what I'm looking for is something closer to what I have now.

> > **Raymond Yuen** (2026-11-12 10:22, votes 0): It also makes getting a medal much harder. To secure one, you need to outperform the highest-scoring public notebook, which is already quite a bit above the silver line

> **You WeiLin** (2026-11-16 08:56, votes 1): I'm a university student too, and I feel exactly the same way. Getting a decent score is far harder now than it was two years ago, as the scores have really started to cluster at the top. I'm not against sharing public notebooks — they're a great way to learn — but I will say this: early on, these notebooks were genuinely interesting; as the competition goes on, though, more and more of them are just forks, and they've become dull, uniform, and purely utilitarian. Where did our creativity go?

> **alekh** (2026-11-12 13:30, votes 2): It's always been this way.

> **MengYe** (2026-11-11 04:31, votes 2): 

> **dauriel** (2026-11-03 10:04, votes 4): I get the frustration, but I'd push back a little on "what's the point." A fork's public score isn't a medal yet, and in this
>     competition the gap between the two is bigger than usual.
> 
> Two things people forking at .479 may not have checked:
> 
> 
> The rules on external assets are strict here. The host has said pretrained weights are only allowed when the original training code and the training data are both permitted, and that NIST-derived content is banned outright. Several of the popular forks chain together checkpoints and spectral libraries whose provenance nobody downstream has verified. If one of those pieces fails the host's check, every team that forked it is exposed to the same disqualification, not just the original author.
> 
> Forks rise and fall together on the private board. A few hundred teams sit on the exact same public score because they are    the same submission. Whatever the private split does to that notebook, it does to all of them at once. The public     leaderboard makes it look like a wall of medals; the private one will treat them as a single entry with a few hundred copies.

> **อธิคม หวังเจริญวงศ์** (2026-11-03 08:19, votes 3): I’m fine with sharing, and I even use it myself from time to time. However, at this point, I think there should be some limits—for instance, regarding forks that are blended to artificially inflate scores, or the practice of using the comments section on a fork to recruit people into groups for the purpose of sharing work. I really wish Kaggle would do something about this.

> **Edwin Hauwert M.Sc.** (2026-12-04 10:21, votes 0): No worries, they will all be disqualified for sure. As rules won't permit non-replicatible datasets which likely contain NIST or forbidden commercial data.

> **Starright** (2026-12-04 07:07, votes 0): And yes, for my first competition in kaggriculture, we do not fork anything, and tried our best to improve our model, then about 7 days before ending, the leaderboard score suddently goes up, this is frustrasted when you only want to keep improving your own

> **Qyle Jiang** (2026-12-03 19:56, votes 0): Yes. The organizers should limit this towards the end of the competition.

> **Harish Dhanarajan** (2026-11-21 07:11, votes 0): I can relate to this. A few months ago, I participated in a competition where almost 1000+ out of 4000 participants had the same score of the top notebook, while my own model fell into 1219th place which was very frustrating. Not to sound dumb, but when I started out in kaggle, I was assuming the forked notebooks as is will not be allowed for final submission, rather they can only be used for a reference or fine tuning purpose.

> > **Edwin Hauwert M.Sc.** (2026-12-04 10:22, votes 0): How did your finally scored? where those 1000+ disqualified?

> > > **Harish Dhanarajan** (2026-12-05 17:42, votes 0): No, there are still part of LB

> **Daniel Korbelainen** (2026-11-08 19:30, votes 0): Fork authors just farm discussion medals the same way forkers try to farm competition medals. 
> At some point, sensible free ideas run out and they begin to simply adjust the parameters to the public leaderboard, giving out fake score micro-gains, so you look better at the public leaderboard. 
> But don't worry, they will all fall on private, as always.

> **OpPrime** (2026-11-06 20:30, votes 0): I think this competition has been particularly hard. 
> Classes 2 and 3 are elusive. quite a bit of gain is achieved on class 1, but then when each effort fails to materialise for the other two class, I become curious about how others do it and copy-edit and submit to see if it actually does what it says on the tin. the point below by @dauriel is very true.

> > **Edwin Hauwert M.Sc.** (2026-12-04 13:24, votes 0): If you're stuck on classes 2/3, what I'd do first:
> > 
> > 
> > Measure candidate recall (is the truth even in your list?).
> > Build a dev panel that resembles the test domain (timsTOF, low documentation).
> > Treat any popularity prior with suspicion unless it holds on that panel.


---

## [755089] Class 3 graph generation: MC isomers are different from Natural Product not because they are unstable (GFN2-xTB)

Toshiko Miyake · posted 2026-11-02 19:14 · last comment None · votes 6 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755089

Hi all. Here is a small experiment on graph generation targeting Class 3.

I first tried DiffMS, then switched to generating molecular graphs directly with Monte Carlo. The overall strategy: map the MS/MS spectrum to a molecular fingerprint (I use a modified FPNet-like model, as in other public notebooks), generate many candidate graphs, and pick those closest to the predicted fingerprint.

The MC starts from known structures with the same formula and jumps between isomers by rewiring bonds. No chemical knowledge or biosynthetic pathways are used. Obviously broken graphs are removed, especially strained ones and those containing ring systems not found in any database.

Mixing these generated candidates with DB candidates (with a score discount) gave only +0.006 to +0.011 on my local validation, and no visible change on the LB.

Hypothesis. Among all isomers that graph enumeration can produce, real molecules occupy a very limited region. To appear in this competition, a molecule must

(1) be stable,
(2) be reachable by a biosynthetic pathway,
(3) be measurable by MS/MS (ionizes and fragments).

I assumed (3) differs little among isomers of a fixed formula, since ionization efficiency is largely explained by formula-level features such as the numbers of H and N. So I tested (1): are the generated isomers simply unstable?

Setup

250 natural products held out from the training data
1,300 generated structures that reached the top 25, the 250 correct structures, and 10 random registered isomers per formula (2,139)
RDKit ETKDG (5 conformers) → lowest MMFF → xtb --gfn 2 --opt, gas phase
ΔE = E − median E of registered isomers of the same formula (kcal/mol)

Results

Median ΔE: generated +1.7, registered 0.0, correct −2.7 (SD 19–24)
Generated structures ranked above the correct answer were less stable than it in only 55–56% of cases
Connectivity changed during optimization for only 0.3% of generated structures




ΔE threshold (kcal/mol)
Generated removed
Registered removed




> 20
17.0%
15.1%


> 50
5.3%
3.9%



Takeaway. The generated isomers are not particularly unstable, and the correct structure is not the most stable isomer either (around the lower 40% of registered isomers). So (1) does not explain the failure. My guess, not yet tested, is that (2) biosynthetic reachability is what matters.

Cost: about 5.5 h on a Kaggle CPU for 3,689 structures. Caveats: single conformer, gas phase, one validation split.

> **symmys** (2026-11-13 07:05, votes 0): Good post! I think your direction can improve the generalization ability of other models by physically/chemically informed way. But what is the graph transfer rule in MC graph generation? The complete random generation searches all graph space like you said and you should do narrow the transfer candidates.

> > **Toshiko Miyake** (2026-11-13 19:40, votes 1): Thanks for the question!
> > 
> > The MC move is:
> > 
> > 
> > Explicit-H graph with fixed valences (C 4, N 3, O 2, S 2, P 3, halogens/H 1) and bond orders 0–3.
> > Pick two bonds a–b and c–d at random (four distinct atoms), decrease both by 1 and increase a–c and b–d by 1. This keeps the formula and every valence.
> > 
> > Chemically unreasonable graphs are then filtered out, and the walk is accepted by Metropolis on the distance to the fingerprint predicted from the spectrum, so it stays near that point in feature space.
> > 
> > In other words, the isomers this produces are GDB-17-type structures. They are not reached through any biosynthetic route of natural products. Looking at train, larger molecules seem to be built mostly from combinations of known building blocks, so restricting generation to what biosynthetic routes can reach should make the candidates much more natural-product-like.
> > 
> > That is why I moved to a biosynthesis-like proposal: take a DB molecule X, apply a modification M (hydroxylation, methylation, glycosylation/hydrolysis, …) to get Y, and judge the statement "X + M → Y" with the query spectrum, X's library spectrum and the formula. It restricts moves to chemically meaningful ones, and so far it works better than MC for me.


---

## [755039] A meta-level reading of the private test set

k256.dev · posted 2026-11-02 17:21 · last comment None · votes 17 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755039

Since Enveda is a company that discovers new natural products in plant extracts and develops them into drugs, it may well be that class 3 molecules are concentrated in the private test set. This is only a guess, and I have no data that confirms it, but it seems like the natural way to read the setup. The fact that the public/private split is 31:69 rather than a round number is one more thing that makes me suspect this.

(The organizers have said both sets contain members of all three classes, so my guess is only about the proportions, not about any class being absent from either set.)

The organizers are 99% unlikely to answer this, either during the competition or after it ends, so please don't ask them about it. Just take it as idle speculation. But if this is actually the case, the leaderboard is going to get seriously shaken up.

If anyone knows of past competitions where the public and private distributions seem to have been made different on purpose, I'd love to hear about them.

> **Georgy Mamarin** (2026-11-16 05:28, votes 1): One example is Bengali.AI Handwritten Grapheme Classification. The organizers deliberately put 88.4% of the out-of-dictionary graphemes in the private split. Organizers' paper, §5
> 
> Only 13 of the public top 50 also made the private top 50. For CASMI, if you're choosing between rankers, I'd reweight their per-class MRR@25 on held-out molecules and see whether giving Class 3 more weight changes your pick.

> **nouvya** (2026-11-04 07:14, votes 0): That is an interesting point of view!


---

## [754732] Is EnvedaDark allowed as external data?

pavan rajr · posted 2026-11-01 12:46 · last comment None · votes -1 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/754732

Hi, a question about external data.

Enveda has published EnvedaDark, a set of natural products described as absent from structure databases. Would using it be allowed under the competition’s external-data rules, either:

for validation only (measuring our pipeline offline, not submitted inside the notebook), or
for training models used in the submission?

If the answer depends on whether any of its molecules appear in the hidden test set, we’d prefer to avoid it entirely, so a simple “allowed / not allowed” for each case would be very helpful.

Thanks!

> **David Healey** (2026-11-04 23:58, votes 1): IIRC it was not in fact published, but if it were published it would follow the same permissibility rules as any other external dataset.

> **pavan rajr** (2026-11-01 12:47, votes -1): Hi, following the ruling that model weights without published training code may be removed from the leaderboard, could you clarify how it applies to a few common cases? A yes/no for each would be very helpful:
> 
> Official pretrained checkpoints from papers with public code, e.g. DreaMS, or ICEBERG/GLACIER trained on MassSpecGym. Allowed as-is?
> Community Kaggle datasets containing model weights (fingerprint networks, rankers) where the author has not published the training script. Not allowed unless the training code is published?
> Weights trained by a team on derived data, e.g. a ranker trained on simulated candidate rows, where the code that generated those rows is unpublished. Does the data-generation code also need to be published, or only the training script?
> Candidate tables built from public databases (PubChem, COCONUT, ChEBI, LIPID MAPS) without a published build script. Do these need reproducible build code, or only the model weights?
> Timing: must the training code be public before the final submission deadline, or is it enough that winners provide it with their winner’s package?
> 
> Many public notebooks depend on shared asset bundles, so a clear answer would help everyone plan final submissions. Thanks!


---

## [754610] Clarification on permitted external resources for final submissions

blaise yonga · posted 2026-10-31 18:59 · last comment None · votes 0 · comments 5 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/754610

Hello organizers. Could you please clarify the following for final-submission eligibility?

Is a model fine-tuned from an officially released checkpoint (for example a DreaMS-derived model) permitted, when the checkpoint's own pretraining data is not fully documented?
Are public datasets permitted that contain training rows or features produced by a participant's own simulation code, when that code is not published?
Must a final submission be reproducible end-to-end from the competition data and openly documented resources?
Could a score relying on such artifacts be removed retroactively, and if so, on what basis?
</pre>
Could you please confirm before the final-submission deadline, so participants can still adjust their selections? Thank you.

> **David Healey** (2026-11-05 00:24, votes 1): Officially released DreaMS checkpoints are fine to use.  
> 
> 
>   Must a final submission be reproducible end-to-end from the competition data and openly documented resources?
> 
>   Yes.  But if there is some technicality about that question, happy to hear it out. 
> 
>   Could a score relying on such artifacts be removed retroactively, and if so, on what basis?
>   We reserve the right to  disqualify and removed from the leaderboard solutions that are not in compliance with the rules.

> > **wata** (2026-11-08 07:39, votes 1): Thank you, David. Here is one technicality on the "reproducible end-to-end" point.
> > 
> > The public dataset ahmedberatozer/casmi26-v2-pool contains a candidate pool built from train.parquet and COCONUT. Most of its files can be recomputed from those sources with public code. One file, fp_bits.npy, is a list of fingerprint bit indices (which bits of a raw RDKit/Morgan fingerprint vector are kept). The dataset does not include the code or the rule that selected these bits.
> > 
> > 
> > Does a bit-index list like this count as an artifact that must be reproducible, i.e. must a solution using it be able to reproduce how the bits were selected?
> > 
> > If so, is documenting the list itself (it is a small list of integers, not a trained model) enough, or is the selection code required?
> > 
> > Thank you.

> > > **Marie Killian** (2026-11-17 22:49, votes 0): A description of how the bit-index was chosen should be provided. That along with the list itself is sufficient.

> > **Aravindhan Chandran** (2026-11-10 02:00, votes -1): Thanks, David. Quick follow-up so there’s no ambiguity: does “officially released DreaMS checkpoints” include the self-supervised checkpoint ssl_model.ckpt from Zenodo (record 10997887, CC BY 4.0)? We’d use it as frozen encoder weights, shared as a Kaggle dataset, with a small head trained only on the competition data. Thanks!

> > > **Marie Killian** (2026-11-17 22:53, votes 0): Yes, the official DreaMS ssl_model.ckpt is included in the officially released DreaMS checkpoints.


---

## [754574] External data declaration — Zenodo 20042904, COCONUT, PubChem popularity prior

Stefan Dinu · posted 2026-10-31 15:46 · last comment None · votes -4 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/754574

Declaring the external data used in our submissions, per the clarification on permitted external sources.


Harmonized GNPS + MassSpecGym MS/MS spectra (top128 release)
Zenodo: https://zenodo.org/records/20042904
DOI: 10.5281/zenodo.20042904 (v3) · concept DOI: 10.5281/zenodo.20036407
Author: Cappelletti, Luca
License: CC BY 4.0
443,905 spectra / 45,007 unique canonical SMILES, from GNPS ALL_GNPS.mgf and MassSpecGym.
We use a subset of 184,633 spectra covering 38,288 structures.
File identity verified by md5 against the record (e2b792e384a9c9f577b17daad6c4247d).

COCONUT (open natural products database), used as a candidate structure source.

CASMI26 PubChem Popularity Prior — public Kaggle dataset by Dmitrii Gluzdov
https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-pubchem-popularity-prior
Used for PubChem documentation counts and depositor-group flags. The dataset
publishes the scripts that build it (build_*.py, TECHNICAL_NOTES.md, manifests
with source checksums), so the "code that generates the intermediates"
requirement is met.


All three are openly licensed, free, and equally accessible to all participants.
No NIST data, and no proprietary or access-restricted sources, are used anywhere
in our pipeline.

Happy to provide further detail if the hosts need it.


---

## [754292] Clarification: pre-built ranker datasets without generation code (prvsiyan/ranker-features, megayak/simulated-ranker-rows)

blaise yonga · posted 2026-10-30 22:18 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/754292

Hi David,

Thank you for your earlier answer on pre-built datasets. I would like to check two specific cases, since the general rule leaves the outcome depending on how each dataset was produced.

Our best public notebook (LB 0.477) is an unmodified copy of a public notebook. It mounts dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, which contains byte-identical copies of these two datasets:

prvsiyan/casmi26-ranker-features (one file, training features for a candidate ranker, CC-BY-NC-SA-4.0)
megayak/casmi26-simulated-ranker-rows (simulated ranker training rows, CC0-1.0)
We could not find the code that generated either dataset, nor a statement of which models and training data produced them. Three questions:

Are notebooks that rely on these two datasets eligible for the private leaderboard and for prizes, if the authors cannot supply the generation code?
If the authors can document the data they used (competition train.parquet only, or MassSpecGym, PubChem and other open sources), does that document alone satisfy the "code and permitted data" requirement?
If a dataset cannot be traced, is the expected outcome removal from the leaderboard, or only ineligibility for prizes?
For reference, we confirmed that the other components we use are covered by your earlier answers: ICEBERG and GLACIER (MassSpecGym weights), COCONUT, PubChem subsets, and a spectrum model trained from scratch on train.parquet with its training code.

Thanks for your time.

> **David Healey** (2026-11-05 00:32, votes 0): Solutions need to be reproducible.  If a solution is using an intermediate or model that isn't reproducible it would be in violation of that. 
> We reserve the right to remove solutions that are not in accordance with the rules from the leaderboard.


---

## [754140] A picture book of the training data: browse molecules in 2D/3D and compare real spectra

nori8774 · posted 2026-10-30 14:01 · last comment None · votes 10 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/754140

Hi all,

I made a small notebook for getting a feel for what is actually inside train.parquet:
https://www.kaggle.com/code/norimasayamamoto/casmi26-training-molecule-explorer

It shows training data only (the hidden test set is not visible, and the dummy test.parquet is not used). Only RDKit and 3Dmol.js are used, and no external data.

What you can see


A searchable catalog of training molecules: 2D structure, formula, exact mass, SMILES, number of spectra, which libraries / adducts / instruments they come from, and a rotatable 3D view. All enveda-np-examples structures are included, plus a random sample from every other library.
Try typing C15H10O5 into the search box: four isomers with exactly the same formula and mass (an anthraquinone, a flavone, an aurone and an isoflavone) appear side by side. Telling molecules like these apart is a big part of this competition.




Press “View in 3D” on any card to see a rotatable 3D structure of the molecule (drag to rotate, scroll to zoom).

Three mirror plots of real spectra: the same molecule in two libraries (timsTOF vs Orbitrap), two isomers with the same formula, and the same molecule at two collision energies.



How to use it


Open the notebook and scroll to the catalog. Type a formula, a SMILES fragment or an InChIKey14 into the search box, or pick a library from the menu. Press "View in 3D" on a card (drag to rotate, scroll to zoom).
Want a different slice? Fork it and edit the settings cell: FORMULA_FILTER = "C15H10O5" keeps only isomers of that formula; there are also LIBRARIES, MASS_RANGE and N_PER_LIBRARY.
Prefer a browser tab? Download molecule_catalog.html from the notebook output. It works offline, except that the 3D view needs to load 3Dmol.js from the web.

The 3D views are illustrations only: one RDKit conformer per molecule. The scoring ignores stereochemistry (it compares the first 14 characters of the InChIKey after tautomer normalization), so one conformer is enough to look at.

Feedback and ideas for more views are welcome. If you find it useful, an upvote helps others find it.


---

## [753900] Request: generation code for a few widely reused public assets (prize eligibility)

Gustavo Mota · posted 2026-10-29 18:19 · last comment None · votes 6 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753900

Hi all,

Most top public notebooks are built on the same shared assets, and the host has said that weights and intermediates need public generation code to be prize eligible (748065, 748882, 749397, 745072). Topics 753662 and 753775 asked about some of these and are still open. To help everyone who reuses these assets, could the authors share the code that produced the items below, if it is available?


@megayak, casmi26-simulated-ranker-rows: the code that generates sim_rank_rows_nofp.npz.
@prvsiyan, casmi26-ranker-features: the code that produces the fingerprint caches used by make_ranker3.py (the 12 fingerprint columns of rank_train.npz), and the input data versions used for casmi26-fp-models-v2.
@ahmedberatozer, casmi26-pubchem-tier: the build script for pc_mass / pc_off / pc_smiles (CID-SMILES filter, stereo removal, element and mass range, source download date).
@dmitriigluzdov, casmi26-natural-product-knowledge-table: the harmonisation code for the 751 external MassBank / MoNA / GNPS spectra.

Thank you for publishing these assets; much of the public leaderboard is built on them. If any of this is already public and I missed it, a link would be great.

> **Shishir Adhikari** (2026-10-31 07:38, votes 0): Following up on your 2026-10-30 answer here, one clarification so teams can plan final selections.
> 
> Does "pre-built datasets are fine to use as long as they are free and openly accessible and they were not trained on or built
> from proprietary data" also cover datasets that contain model weights — e.g. ahmedberatozer/casmi26-fpnet-full1,
> prvsiyan/casmi26-fp-models-v2, dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets — or does the 2026-10-16 / 2026-10-26
> rule still apply to those, i.e. the original training code and permitted training data must be deliverable?
> 
> And if a third party has published their training code and permitted data, so the weights can be retrained (not necessarily
> bit-identically), is a solution that loads those weights compliant?
> 
> A one-line yes/no is enough — it decides whether teams build on those assets or must retrain everything themselves. Thank you.

> > **Marie Killian** (2026-11-22 03:49, votes 0): You may use publicly shared checkpoints, but you remain responsible for providing the original training code and permitted data necessary to reproduce them. Bit-identical reproducibility is not required if the model and final solution can be reproduced within a reasonable delta.

> > > **Edwin Hauwert M.Sc.** (2026-11-28 22:22, votes 0): Instrumental, you need to know what you are using. As those 4 can still not be reproduced within reasonable delta, we see that 80% of all players who cloned and have no creativity will drop out of the ranking :-D. I am nearing 0.40 now without those sets as I apply zero-trust in those public sets. I will publish my own public sets with reproductive notebooks available for the crowd near the deadline (so they cannot integrate the workings, but could integrate any set I am publishing)


---

## [753775] Reproducibility: are checkpoints published by other participants (without training code) treated as public pretrained models?

Elazar fuchs · posted 2026-10-29 09:27 · last comment None · votes 0 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753775

Follow-up to 748065 / 748270: several public notebooks load trained models that other participants published as Kaggle datasets (for example gradient-boosted rankers, fine-tuned fingerprint networks and precomputed feature tables) whose training code and training data have not been published. Are such checkpoints treated like public pretrained models (as the MassSpecGym ICEBERG/GLACIER checkpoints are), so that a team using them is compliant? Or must a team that uses them be able to retrain them from allowed data with code it can deliver? In the second case, is it enough to deliver our own training code and our own retrained weights, even though they are not identical to the public checkpoint?

> **Marie Killian** (2026-11-22 04:04, votes 0): You may use publicly shared datasets and checkpoints, provided they comply with the competition rules. Participants remain responsible for providing the original training code and permitted data and ensuring that the model and final solution are reproducible. Bit-identical reproducibility is not required if the solution can be reproduced within a reasonable performance delta. 
> 
> Alternatively, you can use your own retrained weights and provide the code and permitted data used to train them.

> **** (2026-10-29 10:48, votes -1): 


---

## [753724] 🔥 Massive Pre-training Dataset for CASMI26

Rishav Yadav · posted 2026-10-29 04:47 · last comment None · votes 23 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753724

Hey folks,

Since mass spectra identification in CASMI 2026 needs a solid candidate database for unknown spectra, I spent time cleaning, desalting, and organizing a reference database of ~1.8 Crore (18M+) chemical structures so you don't have to spend hours processing raw files from scratch:


📦 Dataset: CASMI 2026 Candidate Database


coconut/: 460k natural products from COCONUT 2.0.
pubchem/: Bio-active small molecules (100–1200 Da, 8–75 heavy atoms).
100% deduplicated on 14-character InChIKey scaffolds.
🚀 Starter Notebook: 20M+ Candidate Retrieval Baseline


Streams all shards in < 250MB RAM using Polars.
Inverts all 10 competition adduct mass offsets.
Runs binary search to fetch matching structures in < 2 milliseconds.
Draws 2D molecular structures with RDKit.

Hope this saves you time and GPU memory for your training and inference pipelines. 

If this helps your workflow, an upvote on the dataset and notebook would mean a lot! 🧪


---

## [753686] Loving this challenge so far!

Le Gia Khanh · posted 2026-10-29 01:14 · last comment None · votes 4 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753686

Hi all,

Just wanted to give a quick shout-out to the organizers. Predicting molecular structures directly from MS/MS spectra is definitely one of the most interesting and unique challenges on Kaggle recently. 

Kudos to the Enveda team for putting together such an inspiring problem and dataset. Having a blast experimenting with this!

Happy kaggling everyone! ✨

> **katie curry** (2026-10-29 02:32, votes 0): Nice. Im eager to learn more.


---

## [753662] Question on reproducibility: are public notebooks that rely on datasets without generation code eligible?

blaise yonga · posted 2026-10-28 22:16 · last comment None · votes 2 · comments 9 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753662

hanks for the clarifications on reproducibility. I would like to check one case so teams can plan their final submissions.

Several high-scoring public notebooks attach datasets whose generating code is not published, for example megayak/casmi26-simulated-ranker-rows, prvsiyan/casmi26-ranker-features and dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets.

If a submission uses such a dataset as an input (frozen data, not trained weights), is it eligible for prizes and for the private leaderboard?
Would it be enough to provide, for the winning solution, the training code for the models and the code that generates each dataset, or is a pre-built dataset without its generating code not acceptable at all?
Is the answer the same for datasets derived from simulators (for example ICEBERG or GLACIER outputs) when the simulator weights were trained on MassSpecGym only?
A short reply would help many of us choose between a reproducible pipeline and a public one. Thanks!

> **Marco Pereira** (2026-11-02 02:00, votes 0): Thanks David — this answer unblocks a lot, and I want to make sure I read its scope
> correctly before I rely on it, because I think it distinguishes two things that look similar.
> 
> You wrote (msg 3547273, 30 Oct): "pre-built datasets are fine to use as long as they are
> free and openly accessible and they were not trained on or built from proprietary data.
> If its found that the models that generate those intermediates were using impermissible
> data, then the solutions can be disqualified."
> 
> My reading: frozen data is fine, subject to the provenance of whatever generated it.
> 
> The question is whether that covers a dataset whose contents are MODEL WEIGHTS.
> 
> Concretely, two public datasets in the competition's own data listing:
> 
> 
> prvsiyan/casmi26-fp-models-v2 — contains fp_*.pt checkpoint files.
> ahmedberatozer/casmi26-fpnet-full1 — contains fpnet_*.pt checkpoint files.
> 
> A team could load one of these, run it forward, and use its outputs as features — the
> dataset is public, free, and openly accessible, and the intermediate features it
> produces are then just data. But the artifact in the dataset is not data: it is
> weights. And §18(a) plus your own clarification (that a third-party derivative must
> have "the original training code and access to the permitted training data") suggests
> weights are treated differently from frozen rows.
> 
> So, one question, in one sentence:
> 
> 
>   Does the "pre-built datasets are fine" answer of 30 Oct extend to a dataset whose
> payload is model weights — where the weights' training code is not included in that
> dataset — or is a weights-only dataset treated as a third-party derivative and
> therefore subject to the training-code requirement?
> 
> 
> A yes/no is genuinely enough, and either answer is useful:
> 
> 
> If yes — then a team may use published checkpoints as a component, and the
> question becomes only whether the checkpoint's own training data was permissible.
> If no — then a weights-only dataset is a derivative whose recipe must be available,
> and teams should expect to retrain from the permitted train.parquet instead.
> 
> I am not asking you to bless any particular pipeline — only where the line is, because
> §9.b leaves room for remediation "within one week" and knowing the line now is the
> difference between remediating and disappearing.
> 
> Thanks.

> **sylow** (2026-11-06 08:14, votes -1): Thank you for clarifying that intermediate files and models must be reproducible. A related question on licensing.
> 
> The public datasets ahmedberatozer/casmi26-iceberg and ahmedberatozer/casmi26-glacier package the ms-pred inference code and the MassSpecGym-trained ICEBERG / GLACIER weights (MIT, which you approved in 748882) together with files written by the dataset author: pure-torch stand-ins for DGL / torch_scatter / LinSATNet (shim/), the runner scripts (ice_runner.py, gl_runner.py) and glue modules (fuse.py, gl_fuse.py). These files have no stated license (the dataset's license field is "Other"), although their provenance is documented in the dataset.
> 
> We use them to run ICEBERG / GLACIER at inference, and our GLACIER fine-tuning code (our own, from the released checkpoint) also runs inside that runner environment.
> 
> Is it acceptable for a final submission to depend on these files as they are? If not, we will replace them with our own code before the deadline.

> **ONO RYOSUKE** (2026-11-02 13:16, votes -1): Thank you for the clarification on Oct 30. We would like to confirm how it relates to the Oct 27 answer in 745072, because the two seem to point in different directions for some widely reused assets.
> 
> 
> Weight-only datasets. Does the Oct 30 rule ("pre-built datasets are fine if free, openly accessible, and not built from proprietary data") also cover model weights published by other participants without their training code (for example prvsiyan/casmi26-fp-models-v2 or ahmedberatozer/casmi26-fpnet-full1)? Or does the Oct 27 answer still apply, i.e. such weights are only eligible if the original training code is available?
> 
> Partially released generation code. On Oct 31, prvsiyan released the original training scripts for fp-models-v2 and the builder for casmi26-ranker-features, while noting that some original input versions and paths no longer exist. In 748882 (Oct 27) you said that if the original author publishes the training/generation code, the same weights can be used without retraining. Is a partial release like this sufficient, or should teams retrain the weights / rebuild the tables themselves with the released code?
> 
> Pre-built ranker rows. Are prvsiyan/casmi26-ranker-features and megayak/casmi26-simulated-ranker-rows (built from train.parquet and public data, but without complete generation code) eligible under the Oct 30 rule?
> 
> 
> A short yes/no per item would help many teams decide what they can safely select as final submissions. Thank you!

> **기욱 이** (2026-11-12 00:56, votes 0): Follow-up on reproducibility: if a publicly shared checkpoint comes with its public training code and uses only allowed data, but exact seeds/commands are partly undocumented so a retrain is not bit-identical, may we load that checkpoint as-is, or must we retrain it ourselves with that code?

> > **Marie Killian** (2026-11-22 03:27, votes 0): You may use publicly shared datasets and checkpoints without retraining, provided they comply with the competition rules. You remain responsible for providing the necessary training code and permitted data and ensuring that the model and final solution are reproducible. Bit-identical reproducibility is not required if the solution can be reproduced within a reasonable delta.

> **David Healey** (2026-11-11 00:15, votes 0): Intermediate data and models need to be reproducible.  If we can't reproduce it because parts of the generating code is missing, the solution is open to being disqualified.  Use others' intermediate data artifacts at your own risk.

> **David Healey** (2026-10-30 17:18, votes 0): As any external data, pre-built datasets are fine to use as long as they are free and openly accessible and they were not trained on or built from proprietary data.  If its found that the models that generate those intermediates were using impermissible data, then the solutions can be disqualified.
> 
> ADDED CLARIFICATION 11/4:  Intermediates also need to be reproducible.  All solutions need to be fully provenanced to their data.

> > **Shishir Adhikari** (2026-10-31 07:35, votes 0): David, thanks one clarification so teams can plan final selections. Does your  answer also cover datasets that contain model weights (e.g. ahmedberatozer/casmi26-fpnet-full1, prvsiyan/casmi26-fp-models-v2, dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets), or does the 2026-10-16 / 2026-10-26 rule still apply to those, i.e. the original training code and permitted training data must be deliverable? And if a third party has published their training code and data, so the weights can be retrained (not necessarily bit-identically), is a solution that loads those weights compliant?

> > > **David Healey** (2026-11-04 22:25, votes 0): you may load publicly available weights if the code and data that produced those weights is available so the model weights are reproducible.


---

## [753525] What is 0.005 MRR worth? Public LB noise with ~125 molecules

Harshit Kumar · posted 2026-10-28 12:49 · last comment None · votes 1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753525

With about 125 public molecules, moving one answer from rank 2 to rank 1 is worth 0.5/125 = 0.004 MRR. So the gap between the 0.472 pile and a 0.477 notebook is about one molecule.

Notebook with the leaderboard shape and a small simulation: https://www.kaggle.com/code/harshitsama/casmi-2026-leaderboard-noise-check

Measured from the public leaderboard (4,235 teams, 2026-10-28): 273 teams sit at exactly 0.472, 176 at 0.464, 619 teams are within 0.466-0.4725, and only 16 are above 0.48.

Modelled (assumption, labelled in the notebook; swap in your own out-of-fold ranks): with a per-molecule rank distribution whose mean is about 0.46, the standard error of mean MRR is about 0.04 on 125 molecules and 0.023 on 400. For two pipelines that agree on 85% of molecules, a change with ZERO true gain looks 0.005 better by luck about 40% of the time.

What I take from it: do not trust knob sweeps (w_mid 0.70 vs 0.75) judged only on public; prefer changes you can check offline (candidate recall, rank of the true answer); and keep one diverse final submission, since the other ~275 molecules decide the private board.

If you have out-of-fold rank distributions I would like to compare against my assumed one.


---

## [753511] How much of a +0.005 public gain is real? A noise model for a ~125-molecule leaderboard

Akhil nath reddy · posted 2026-10-28 11:23 · last comment None · votes 1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753511

With 258 teams tied at 0.472 and many forks separated by 0.002–0.005, I wanted to know what the public board can actually resolve. Below is a small simulation with its assumptions stated, so you can swap in your own.

Setup. Public ≈ 125 molecules (31% of ~400), private ≈ 275. Compare two submissions where a share q of molecules change between them, each by one rank-1 ↔ rank-2 swap (±0.5). The ~0.016 standard error Udam Liyanage reported corresponds to q ≈ 0.13 here.

Two submissions with no true difference




q
SE public
SE private
P(public ≥ +0.005)
P(|public| ≥ 0.010)




0.05
0.010
0.007
0.27
0.31


0.10
0.014
0.010
0.34
0.47


0.20
0.020
0.013
0.38
0.62



Winner's curse: pick the best public score of K variants that all have zero true gain (q = 0.10).




K variants
Expected public gain of the best
Private gain




3
+0.012
0


7
+0.019
0


20
+0.026
0



A real gain of +0.005: the public board shows it as a loss 31% of the time, and the private board 27%.

What I take from it


One public comparison can't separate +0.005 from zero. Even a ±0.010 swing happens by chance in about half of comparisons when 10% of molecules change.
Picking the best of 7 probes adds about +0.019 of pure noise on public, none of which carries to private.
Identical submissions get identical private scores, so the 0.472 block will move together. A real gain moves you past that whole block at once.
A paired offline comparison on 600 held-out molecules has a standard error of ~0.0065, about half the public board's. That's where decisions should be made.

Caveats. The rank-change model is crude. Real changes include misses turning into hits (worth up to 1.0), which makes noise larger. Probes from the same pipeline are correlated, so the winner's-curse numbers are an upper bound for very similar variants.

import numpy as np
rng = np.random.default_rng(0)

def paired_diff(n, q, e, size):
    # with prob q a molecule's rank changes by one 1<->2 swap (+/-0.5); e = share improving
    changed = rng.random((size, n)) < q
    up = rng.random((size, n)) < (1 + e) / 2
    return np.where(changed, np.where(up, 0.5, -0.5), 0.0).mean(axis=1)

pub = paired_diff(125, 0.10, 0.0, 200_000)          # public, no true gain
print("SE public:", pub.std(), "P(>= +0.005):", (pub >= 0.005).mean())
best7 = paired_diff(125, 0.10, 0.0, 140_000).reshape(-1, 7).max(axis=1)
print("best of 7, expected public gain:", best7.mean())
</pre>
A question for you: on your own validation set, what share of molecules change their top-1 between two of your variants? That q sets your noise floor, and I'd like to calibrate this with real numbers. Also, if anyone has pinned down the public split size more precisely, I'll update the tables.


---

## [753502] Final selections: how is reproducibility applied if only one of the two selected submissions is reproducible?

Elazar fuchs · posted 2026-10-28 11:02 · last comment None · votes -1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753502

Hi! A question on the reproducibility rule (thread 748065, "any winning solution needs to be reproducible…"). As we understand it, compliance is checked on the two selected submissions. Suppose a team selects one fully reproducible submission and one that uses public weights which can't be retrained (no training code available), and the second scores higher on the private LB. Is the team ranked by its best compliant selection, or would the whole entry be disqualified? Knowing this helps teams pick their two selections. Thanks!

> **Marie Killian** (2026-11-22 03:43, votes 0): One submission being disqualified does not automatically disqualify the other. However, leaderboard position will reflect only eligible submissions.


---

## [753419] Question about collision_energy_ev on timsTOF spectra

Ekrem Torun · posted 2026-10-28 03:33 · last comment None · votes 2 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753419

Hi, quick question about the collision_energy_ev column in the test data. On timsTOF instruments the collision energy is often ramped together with ion mobility during PASEF acquisition. Is the value in this column the actual energy that was applied for that spectrum, or a nominal value from the acquisition method that may stand for a ramp? And when the list has more than one value, does that always mean several acquisitions were merged into one spectrum? Thanks a lot!

> **David Healey** (2026-11-05 00:42, votes 0): Great questions
> 
> 
> The value is the nominal value 
> Yes a list means multiple acquisitions merged into one spectrum.


---

## [753400] Negative result: rule-based biotransformation of spectral analogs recovers few Class 3 molecules

blaise yonga · posted 2026-10-28 02:28 · last comment None · votes 3 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753400

I tested whether a simple generator can reach Class 3 molecules (structure in no database) and wanted to share the numbers, since the answer is mostly negative.

Method. For each molecule, I take the 15 nearest library molecules by spectral similarity (cosine on a spectrum vector, excluding the molecule itself and any tautomer of it). I apply 65 hand-written biotransformation rules (hydroxylation, methylation, glycosylation, hydrogenation and so on, up to 2 steps) and keep products within 10 ppm of the precursor-derived mass. Candidates are scored with the same fingerprint model as the other candidates, with a penalty so they rank below database hits.

Benchmark. 248 natural products from the public NP panel, with the true structure removed from the candidate pool, so it can only be found by generation. Sanity check: with the answer absent from all channels the score is exactly 0.

Results




Analogs allowed (max Tanimoto to truth)
Truth generated




no limit
46%


<= 0.70
32%


<= 0.55
16.5%



Even when the truth is generated, it ranks poorly. At a penalty of 20 the Class 3 MRR is 0.080 / 0.056 / 0.030 for the three rows above. The same penalty costs 0.004 to 0.011 MRR on molecules that are in the pool. Gating (generate only when the pool is not confident) cuts that cost but also cuts the gain.

Net effect. If 20% of test molecules were Class 3 (a pure guess), the expected gain is between +0.004 and +0.010 MRR. That is below the noise of the public leaderboard, so I am not using it.

Caveats. The panel molecules are known natural products with close analogs in train, so these numbers are optimistic for truly novel structures. I do not know the real Class 3 share in the test set.

Has anyone made a generator (FRIGID, DiffMS or other) work on Class 3 with a measurable gain? I would be glad to compare notes on the validation setup.


---

## [753363] Class 3 scores CV LB reflection 

Ace · posted 2026-10-27 23:41 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753363

0.0043 class 3


---

## [752846] Why the visible split says 0.99 and the leaderboard says 0.41: twenty negative results from CASMI26, with controls

Marco Pereira · posted 2026-10-26 15:08 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752846

9.2 The number that should stop you from optimising on the visible split
A competition ships two splits. If the visible one is drawn from the same rows as the
provided training data, then a pipeline measured on it is measuring itself.

We can quantify this, and it is not a small effect.

The measurement. We rebuilt one of our own submissions offline — the exact same
payloads, replayed through the exact same fusion code, producing a submission.csv
that matched our submitted file in 400 of 400 rows. We then scored that file
against the answers, which are present in the provided train.parquet because the
visible test rows are training rows.


---

## [752735] What building an honest retrieval baseline taught me about validating on this task

Pathik Patel · posted 2026-10-26 04:57 · last comment None · votes 2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752735

Sharing validation lessons from my retrieval pipeline. Public scores were modest (0.281 to 0.303), but the measurement discipline is the part worth discussing, because my local metric and the leaderboard disagreed three times out of three.

Lesson 1: Build a validation split that can actually be zero. The obvious local metric leaves the true structure in the candidate pool, so it never measures recall. I used an honest-recall split where the target survives in its mass window only if an external database genuinely has it. Under a naive library-search baseline, Class 2 scores exactly 0.0000 by construction. With mass-shifted analog propagation it reached 0.2226 locally, and the full pipeline 0.3448 on that honest split.

Lesson 2: Check that your shortcut detector detects shortcuts. My first spectrum-blind control (swap the peaks for an unrelated molecule, keep the mass window) read a reassuring 0.0000. It was vacuous: candidate coverage under it was 0, so 0.0000 was arithmetically forced. Fixed, the blind floor was 0.0741 on a 36-candidate pool and 0.0348 on a 3,908-candidate pool, against 0.3448 sighted. If your blind control reads 0, check its candidate coverage before trusting it.

Lesson 3: Find out where each molecule is actually lost. A per-molecule failure ledger (seed-0, n=500) broke down as: in no database at all 21.6%, in the window but ranked outside the top 25 14.8%, found but ranked 2 to 25 39.4%, and ranked first already 23.8%. MRR was 0.3448 overall but 0.4420 conditional on the answer being in the window. The biggest recoverable bucket is not what you miss, it is what you retrieve and rank badly.

Lesson 4: The representation was not the bottleneck. I measured how often the true structure shares its entire 2048-bit Morgan vector with a decoy in its own mass window. Only 11.8% of in-window targets had even one bit-identical decoy, median nearest-decoy Tanimoto 0.698. Larger fingerprints were not the answer.

Lesson 5: A channel can look great standalone and vanish in fusion. A fingerprint ranker scored standalone on the full pool at 0.1475 for v1 and 0.1847 for a retrained version, and on dense candidate windows it rose from 0.0964 to 0.1669. Fused with a fixed multiplicative rule, that same channel moved the result from 0.3448 to 0.3465, a paired +0.0017 (t = 0.36). Measure every channel standalone before trusting a fused number.

Lesson 6: Local gains did not predict the leaderboard. Three changes with a clear local delta: the fingerprint ranker was +0.0093 locally (t=2.41) and +0.019 on the leaderboard; a 97M-structure pool expansion was +0.1129 locally (t=8.25) and +0.003 on the leaderboard; a larger ranker with a higher fusion weight was +0.0111 locally (t=1.74) and -0.011 on the leaderboard. One over-delivered, one under-delivered by more than 30x, one flipped sign. I stopped using local significance to decide what to ship.

Happy to go deeper on any of these in the comments.


---

## [752541] Follow-up on eligibility: do non-reproducible final submissions stay on the private LB / medal ranking?

LeeDongHyuk · posted 2026-10-25 09:15 · last comment None · votes 4 · comments 4 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752541

Thanks for the clarifications in #750612 and #748882 (weights need their original training code; non-reproducible submissions are not eligible to win).

A follow-up on how this is applied to the final leaderboard. A yes/no per item is enough:


If a team's selected final submissions use weights or intermediates without available original training/generation code (for example weights shared in public notebooks), will those submissions be removed from the private leaderboard, or only be ineligible for prizes?
Will the private leaderboard be re-ranked after the compliance checks, so that medals follow the eligible ranking?
Will compliance checks cover all medal-zone teams, or only prize-zone teams?

Thank you!

> **David Healey** (2026-10-26 17:09, votes 2): We reserve the right to remove submissions that are not reproducible from the leaderboard, regardless of ranking.

> **PC Jimmmy** (2026-10-25 16:17, votes 1): As a general practice the compliance checks have only occurred for money winning or I think on a few occasions the gold metals.

> > **greySnow** (2026-10-28 00:17, votes 2): In LEAP hosts wanted to check all gold medals for eligibility and Kaggle said they can't do it, they can only check prize solutions.
> > It's so strange every competition different rules 🤣

> > > **PC Jimmmy** (2026-10-28 04:41, votes 4): Yes - got to wonder about reserving the right.  I reserve the right to run 100 yards for cold beer on a hot day, but at 80 years old that's probably beyond my capacity.


---

## [752498] CASMI26 team recruitment: please read the public Code guide before applying

cosmorin · posted 2026-10-25 05:58 · last comment None · votes -2 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752498

We are looking for a teammate interested in candidate generation, ranking, cheminformatics or validation.

Please read our public Code guide first:
https://www.kaggle.com/code/cosmorin/casmi26-how-to-reproduce-a-0-465-public-score

This is a dated reproduction guide with pinned upstream sources, input requirements and limitations, not a claim that the short article run performs inference. Please retain the original authors' credits and review the separate input licenses.

If you are interested in joining, apply by replying here after reading the guide. Briefly describe which part you could contribute to and one experiment or validation check you would propose. We are particularly interested in testing generalization beyond the public leaderboard.

We currently have one open team place. We will discuss fit and competition eligibility before any invitation; applying does not guarantee a place.

> **PC Jimmmy** (2026-10-25 16:20, votes -1): You been pretty busy for someone who just joined 6 days ago - good luck on the kaggle adventure.

> **fagbola peter** (2026-10-25 23:06, votes 0): Hi cosmorin, I have an existing CASMI candidate-generation and ranking project and am interested in exploring whether our approaches complement each other. What part of feature engineering or ranking would you most want a teammate to own? I’m also interested in how you validate generalization beyond the public leaderboard. Happy to discuss team fit.


---

## [752356] Three changes on top of the 0.464 base: one lost 0.008, one pair reached 0.465, and what we think is left

Aryan Awasthi · posted 2026-10-24 15:22 · last comment None · votes -1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752356

TL;DR
We started from the public 0.464 base (dmitriigluzdov's The Data Behind Spectra to Structures, credited in our notebooks) and tested three changes on it. Results below. We are sharing the negative result and one bench that we found useful.




Change on the 0.464 base
Public score




none (the base)
0.464


engine-2 max_depth 6 → 7
0.456 (−0.008)


candidate-level PubChem gate + features-frozen generation
0.465 (+0.001)



The last two changes were submitted together, so we can't say which one produced the +0.001.

Our changes

Depth 7 (two lines). On older bases it had given +0.003 and +0.004. On this base it lost 0.008, so the engine-2 rankers here look already tuned around depth 6.
Candidate-level PubChem gate. After the ICEBERG/GLACIER re-order, the PubChem candidate at rank 1 can differ from the one whose channel-level S / popularity / margin the promotion gate used. We recompute the gate on the promoted candidate's own evidence, thresholds unchanged, and write an audit CSV of which decisions changed.
Features-frozen generation ("genfix"). Engine 1's ranker uses list-relative features (ranks, z-scores, gap to best, softmax, formula share), so adding generated candidates re-scores the originals; we measured their top 5 reshuffling in roughly half of molecules. Genfix keeps the original engine-1 run exactly, runs a second wider generation (20 parents, 100 per parent, 500 total), and inserts only structures the first run lacks, on the first run's score scale minus a penalty (δ = 2). The originals cannot be re-scored.

A bench that sees the problem
On a "thin class-1" bench (class-1 answers keep only 1-5 library spectra), ungated gen20 pushed the correct answer off rank 1 in 18 of 270 molecules (6.7%); genfix did so in 0 of 270. This is the first bench of ours that sees the failure that cost ungated gen20 −0.010 on the leaderboard. None of our benches is calibrated to the leaderboard, so we use it as a safety check, not a forecast.

What the field is doing
From dariushafshar's public-chain table (481 versions): the leaders are one lineage. The big repeatable steps (+0.008 each) all came from giving the ICEBERG/GLACIER simulators evidence on more molecules (N1A proxies, the N1 challenger). PubChem promotion thresholds bought +0.006 once. Around 20 other tweaks (gate thresholds, a sixth slot, LOTUS and popularity weights) were flat.

Would we reach gold?
Gold (about 0.471) is roughly one more molecule on the public set, since one molecule at rank 1 is worth about +0.0076. With what we have we expect to fall short. The levers we can see are: (1) forward-model coverage for molecules that still lack ICEBERG/GLACIER scores; (2) retraining the engine-1 ranker with source flags (the real class-3 lever, but 10-40 CPU hours per setting); (3) a neural re-rank inside the top 25. We put our odds of 0.471 this month at low.

Questions

Has anyone separated the gate fix from other changes on the 0.465?
Has anyone measured ICEBERG/GLACIER coverage by class?
Has anyone seen depth 7 help on this base?

Credits: prvsiyan, Ahmed Berat Özer, Igor Zharov, Seyit Kaan Güneş, Dmitrii Gluzdov, Saner Turhaner (sanpier), dariushafshar.


---

## [752297] Rules question: automated processing across test spectra at inference

Odim David Emeka · posted 2026-10-24 10:10 · last comment None · votes 1 · comments 4 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752297

Hi David,

A quick rules clarification. Is it permitted for a submission notebook to apply automated, unsupervised processing that uses relationships across the test spectra at inference time? Examples would be clustering test spectra by similarity, or using a confidently identified test molecule to help rank candidates for similar test molecules.

Everything would be fully automated inside the notebook, with no hand labelling and no human prediction (Rule 2.5.b), and no external information about the test set.

A yes/no would be very helpful. Thank you!

> **Marie Killian** (2026-10-26 15:23, votes 0): Yes, automated, unsupervised processing across test spectra at inference time is allowed.

> **PC Jimmmy** (2026-10-24 22:21, votes 0): Its always been ok to use test data in fashion you describe, see no reason this would be different.

> **Vitalii Neibauer** (2026-10-24 19:55, votes 0): +1, a short yes/no here would help many teams plan their final selections. Specifically: is it allowed for a notebook to use, fully automatically and label-free, the similarity between test spectra of different molecule_ids at inference (e.g. letting a confidently identified test molecule inform the ranking of candidates for a spectrally related test molecule)? Thank you!

> **** (2026-10-26 16:58, votes 0): 


---

## [752234] Looking for MS/MS / structure annotation advisor (MetFrag, SIRIUS, analog ranking). prize-share. Serious only.

Ekrem Torun · posted 2026-10-24 02:02 · last comment None · votes -1 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752234

Hi, we're a small team competing in Enveda CASMI 2026 (Kaggle).
We need advice on MS/MS structure annotation:


candidate ranking (analog + MetFrag-style)
fragmentation logic
avoiding common pitfalls (ppm, adduct, tautomer)

2–5 hours/week for a few weeks. Prize share.
If interested or can refer someone, please reply.

> **fagbola peter** (2026-10-24 12:34, votes 1): Hi Ekrem, I’m also competing in CASMI 2026 and have an existing candidate-generation and ranking pipeline. I’m interested in whether our teams’ work is complementary. How are you validating generalization, and do you have an independently sourced panel with traceable acquisition history? Happy to discuss roles and a possible merger before exchanging private code.

> > **Ekrem Torun** (2026-10-25 21:38, votes 0): We are looking for a chemist who works primarily with ms spectra.

> > > **fagbola peter** (2026-10-25 22:08, votes 1): Thanks for clarifying. My work is mainly ML and candidate ranking, so I’m probably not the advisor you need. Best of luck finding an MS/MS chemist.


---

## [751908] Certificate of Participation

Vincentius Adisurya Fransisco Antu · posted 2026-10-23 03:20 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751908

I would like to confirm whether participants will receive a certificate of participation on this competition. Please let me know. Thank you


---

## [751689] Looking for fresh ideas.

Ravi Singh · posted 2026-10-22 14:01 · last comment None · votes -3 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751689

I am currently confused by diminishing returns on fusion/reranking, where is the nextreal signal coming from? Any wild suggestions and ideas are welcome.

> **** (2026-10-22 14:06, votes -1): 


---

## [751474] Training-spectrum provenance and pinned MRR scorer version

fagbola peter · posted 2026-10-21 19:59 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751474

I'm evaluating source-independent library matching in the Enveda CASMI 2026 training data. Is there a released or obtainable crosswalk from each training Parquet row — by zero-based row ordinal or another stable identifier — to its original library record/accession and its original acquisition or raw run/scan? For merged or redistributed spectra, could that crosswalk include parent record and acquisition IDs, or explicitly mark lineage as unknown? A source-library label alone can't distinguish a new measurement from a copy of one already represented in another library.

My preserved train.parquet has SHA-256 9423f90ec08b941a9646b535bf0606183e86ff0c5a297978f5a70693d41bcd98. Does that hash identify the currently distributed training revision? If not, is a row crosswalk available for that earlier revision as well as the current one? A versioned file hash and exact field definitions would let me join the mapping reliably.

Could you also identify the scoring notebook version or scriptVersionId currently pinned to this competition, and whether the same version was used for leaderboard scores on 13 October 2026? The Overview links to the public scorer, but its current public revision doesn't establish the competition deployment pin.


---

## [751373] Which third-party pretrained spectrum models are OK? (MS2DeepScore, FIORA, SIRIUS/CSI:FingerID)

GEN.CHOVY · posted 2026-10-21 15:24 · last comment None · votes 2 · comments 6 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751373

Following up on the earlier clarification that any weights need the original training code plus permitted training data, could you confirm how this applies to a few commonly used open models and artifacts?


Models trained only on public libraries (GNPS / MassBank / MoNA) with public training code, e.g. MS2DeepScore 2.0 or FIORA-OS: allowed?
SIRIUS / CSI:FingerID: the training set isn't fully public and may include NIST, so I assume not allowed?
Chemical language / graph models pretrained on PubChem structures only (no spectra), used just as a prior over candidates: allowed?
For weights whose training code is public, is it enough to have the code and the permitted data, or does every intermediate file (e.g. a ranker's training table shipped in a public notebook) need to be reproducible bit-for-bit?
PubChemLite (a CC BY 4.0 subset of PubChem) as a candidate source, with attribution: fine?

Thanks, just want to make sure we don't build on something that gets disqualified later.

> **David Healey** (2026-10-22 21:23, votes 0): Models trained only on public libraries: correct, allowed
> SIRIUS / CSI:FingerID: correct, not allowed
> Chemical language / graph models correct, allowed
> We need the code that generates the intermediates as well
> Yes PubChem Lite is fine

> > **XZXZZX** (2026-10-25 03:25, votes 0): Thank you for the answer. Two short follow-ups; a yes/no per item is enough.
> > 
> > 
> > Intermediates (your point 4). Is it sufficient that the code that generates the intermediates (candidate tables, ranker training rows, etc.) and the permitted input data are available so they can be regenerated, or must the shipped intermediate files be reproducible bit-for-bit (for example, when an upstream public source such as COCONUT or PubChem has since released a newer version)?
> > 
> > Using relationships across test spectra (thread 752297, which so far has only a participant reply). Is fully automated, label-free use of similarity between test spectra of different molecule_ids at inference time allowed, e.g. letting a confidently identified test molecule inform the ranking of candidates for a spectrally similar one?
> > 
> > 
> > Thank you!

> > > **David Healey** (2026-10-26 17:04, votes -1): yes its sufficient to just make sure the code and permitted data are there; bit for bit reproducibility isn't required where versions are changing. However, we would ask that you provide a version number or download date so that it could be reproducible. 
> > > 
> > > yes its allowed

> **Satwik** (2026-10-22 00:52, votes 0): I think a general rule to follow based on the hosts' previous comments is that both training data and training code need to be publicly available under a valid license for it to be eligible.

> **GEN.CHOVY** (2026-10-21 15:43, votes 0): Follow-up question on one specific case: coleygroup released MIST checkpoints on Zenodo (record 23303289) on Oct 20 under MIT, with the training code public. They are trained on MassSpecGym; the "aug" variant additionally uses simulated spectra from GLACIER-MSG. I assume these are allowed on the same basis as the GLACIER/ICEBERG MassSpecGym weights, but wanted to confirm since the augmented one is partly distilled from another model. Thanks!

> > **David Healey** (2026-10-26 16:45, votes 0): yes allowed


---

## [751356] How do I get validated in this competition?

Mark · posted 2026-10-21 13:53 · last comment None · votes 3 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751356

I have been trying to create something that correlates reasonably well with the LB (leaderboard), but so far, I am only getting a low correlation. My current approach is to train the model on all the data, excluding the "envenda np examples."

> **Tra Crew** (2026-10-23 08:52, votes 1): I have built a fairly accurate mock scorer by making a hidden test set, holding out from the training data.
> Its fairly accurate now after some calibration and tuning, ive been able to prevalidate my submissions score and predict exactly the last 15 or so submission scores.
>  Its saved me a few wasted runs and helped me catch countless bugs in my notebook prevalidation gates, try holding out a few hundred molecules from your training data and tune the scoring against your submissions until you are consistently getting really close with your predictions.

> **Jake** (2026-10-22 23:46, votes 0): I created a set aside validation subset of the training data and simulated type 1/2/3 molecules from it by masking features from inference.  For example, simulated type2 molecules have their spectra masked from the reference catalog that my inference pipeline uses but the molecule itself is still allowed to be in the catalog.  Simulated type3 molecules get completely masked.

> **Md Mobashir Rahman** (2026-10-22 10:04, votes 0): Thats a huge problem for me as well.


---

## [751300] Has anyone managed to improve their Class 3 score?

Bull · posted 2026-10-21 09:42 · last comment None · votes 9 · comments 6 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751300

I've been working on improving my Class 3 score for the past two weeks, but I still haven't managed to get any improvement on the leaderboard.

My methods show improvements on local validation problems I've created from the training data, but those improvements don't translate to the LB at all.

How is everyone else doing with Class 3?

> **Tra Crew** (2026-10-23 09:04, votes 1): I managed a class 3 lever with consistent tiny leaderboard gains but I am having a little trouble getting any more than +.003-.004 for weeks now..
>  I think I may be close to another lever worth a +.007-.010 LB gain , but ive run out of GPU a few days ago -- just when I was really making some progress it seems…if I win, I am totally investing in a Spark or something.

> > **Bull** (2026-10-23 12:31, votes 0): Are you doing local validation for Class 3? If so, is there a correlation between your local validation scores and the leaderboard scores?

> **Mansur Nurmukhambetov** (2026-10-21 12:51, votes 1): Same here, I have my local / proxy class-3 metrics move, but the LB basically flat for me too. I don’t really trust validation carved from training anymore; feels optimistic vs true novelty (analogs, wrong difficulty). Still chasing recall not rerank tweaks, no clean LB win to report yet.

> **ZavodRobotov** (2026-10-23 13:43, votes 0): Is there main problem is overfitting or underfitting? Train, validation, and LB datasets are small or big? Is the class balance shifted between CV and LB?

> > **Bull** (2026-10-23 13:56, votes 0): I think my local validation problems are not accurately representative of the Class 3 problems on LB.

> > > **ZavodRobotov** (2026-10-23 14:05, votes 0): data balance (or class balance) shift is a very common reason of inconsistency of CV and LB


---

## [750703] Looking for a Team to Learn and Collaborate

JUNPITO SALIM · posted 2026-10-19 15:20 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750703

Hi everyone!

I'm a Data Science graduate with experience in Python, machine learning, and deep learning.

I'm new to mass spectrometry and molecular structure prediction, but I'm really interested in learning through this competition.

I'd love to join a team where I can learn, collaborate, and contribute whatever I can.

If anyone has an open spot, I'd be happy to join!

Thanks!


---

## [750684] Database versions and snapshot dates used in CASMI 2026

Chybgyz · posted 2026-10-19 13:59 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750684

Hi CASMI 2026 organizers,

Could you please clarify the database versions and reference dates used for this competition?

Training spectral libraries: Which release/version and download date were used for each of the 11 sources listed under ingest_lib in train.parquet? Is there a source manifest with this information?

The three molecule groups: Which database snapshots or cutoff dates were used to distinguish:

structures with publicly available reference MS/MS spectra;

known structures in PubChem or COCONUT without public reference spectra;

novel structures absent from PubChem?

Subsequent updates: Are these categories fixed according to those snapshots, even if a structure or its reference spectra become publicly available later?

I found publication dates for some public releases, but could not identify the exact versions used to prepare the competition data or the reference date for defining these groups.

A table with source name, version, and snapshot/download date would help us make database comparisons reproducible and design appropriate validation sets.

Thank you!

> **Marie Killian** (2026-10-27 21:48, votes 0): We will not release the information about class categories. Note that these categories were used to describe the test set and in no way impact scores. You are welcome to use more recent updates of the data sources used in train.parquet.


---

## [750614] Question about training code for models trained on train.parquet. 

Truthseeking · posted 2026-10-19 07:11 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750614

Question about training code for models trained on train.parquet. If a model is trained only on train.parquet and its weights are released without the training script, are those weights eligible for use in a prize-eligible solution?

> **kenneth uchegbu** (2026-10-19 10:08, votes 0): please does draft session have to be always turned on while working on your notebook on kaggle. I am asking because i always get timed out once it hits the max before the week runs out.


---

## [750612] Clarification on pretrained weights and training code

Truthseeking · posted 2026-10-19 07:08 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750612

Clarification on pretrained weights and training code

Following the discussion on train.parquet and open-source models: does the requirement to provide "original training code and access to permitted training data" apply to models trained exclusively on train.parquet? For example, if a competitor releases weights for an FPNet model trained only on train.parquet but does not release the training script, are those weights eligible for use in a winning solution?

> **Marie Killian** (2026-10-19 16:26, votes 0): No, the requirement applies to all weights, including competitor released weights trained on train.parquet. You need to have access to the original training code to include weights in your solution.


---

## [750572] Team up — open to merging (ranks ~6-60, different pipelines)

yves mouaha · posted 2026-10-18 23:44 · last comment None · votes -5 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750572

Hi all, yves mouaha here. I'm open to a team merge before the Dec 7 deadline.

What I bring:


A reproducible 0.455 base and 35+ scored submissions (COCONUT/PubChem popularity priors, ICEBERG and GLACIER rescoring, MetFrag-lite, tautomer handling), including what did NOT help, so we don't waste submissions.
A validation bench on enveda-180 (same instrument as the test) in progress, to tune without overfitting the 31% public split.
Daily availability for experiments and submission management.

What I'm looking for: a team whose pipeline differs from the public 0.455 lineage, so that a rank-level fusion adds real diversity.

Prize split: Kaggle default (even shares). No code or data shared before a merge, per the rules. Comment below or send a team invite to "yves mouaha".

> **Sergei Martynov** (2026-12-07 14:35, votes 0): Hi Yves,
> 
> I saw your post looking for teammates with complementary pipelines.
> 
> We have reproduced a public CASMI solution at 0.505 and are developing our own multi-LLM scientific research system.
> 
> We can take responsibility for candidate-level validation on real spectra, investigating new improvement ideas, and identifying where different pipelines recover different correct candidates.
> 
> After an official merger, I suggest starting with a focused complementarity analysis to identify the most promising opportunities for improving our combined result.
> 
> Are you still open to a team merger before today's 23:59 UTC deadline?
> 
> We would also be interested in longer-term research collaboration beyond CASMI.


---

## [750491] El Espejismo del Leaderboard: Cómo pasar de 0.133 a 0.094 (y por qué es una gran noticia)

Manuel lasarte León · posted 2026-10-18 14:17 · last comment None · votes 1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750491

El Espejismo del Leaderboard: Por qué limpiar fugas de datos redujo mi score público de 0.133 a 0.094 (Y qué nos sugiere esto sobre el test set)
Hola a todos,

Durante el desarrollo de nuestro pipeline para la identificación molecular en esta competición, nos hemos topado con una dinámica interesante: corregir errores metodológicos en nuestro pipeline hizo que nuestra puntuación en el Leaderboard público descendiera, pasando de un 0.133 a un 0.094.

Analizar este descenso ofrece una perspectiva útil sobre cómo las fugas de datos (data leaks) interactúan con la evaluación pública y por qué un score más bajo puede reflejar un modelo que ya no depende de atajos en sus características.


La autopsia: ¿Dónde estaban las inconsistencias metodológicas?
Nuestras primeras iteraciones alcanzaban scores más altos en el LB público, pero un análisis profundo destapó dos factores críticos en la ingeniería de características:

La auto-referencia de Tanimoto: Al buscar vecinos con FAISS sobre el índice de entrenamiento (index_train), las moléculas pertenecientes a train encontraban su propia huella exacta (Tanimoto = 1.0). El modelo aprendió a priorizar esa señal explícita, ventaja con la que no contaban los candidatos externos de COCONUT.

Contaminación del Banco Espectral global (spec_bank): Los espectros de referencia se construían de manera combinada, filtrando indirectamente cierta información en la validación.


Una hipótesis sobre el Leaderboard Público
Un modelo con fugas en las características de entrenamiento se infla internamente en la validación local, pero en teoría no debería mejorar el score de un test set independiente a menos que exista una relación específica entre ambos conjuntos.

Si un pipeline con estas fugas puntuaba más alto en el Leaderboard público (0.133 frente a 0.094), esto sugiere como hipótesis que el conjunto de test público podría contener cierto solapamiento (overlap) con las estructuras de entrenamiento. Si ese solapamiento existe, el modelo anterior lograba aprovecharlo para obtener mejor puntuación.


Cambios en la versión limpia y composición de predicciones
Al aislar los bancos de referencia y corregir la auto-referencia (cambios que también se ejecutaron en paralelo junto con la incorporación de soporte multi-aducto para evaluar candidatos adicionales):

El modelo dejó de utilizar el acceso directo de la auto-coincidencia.

La distribución de las predicciones cambió: el 34% de las predicciones Top-1 pasaron a ser candidatos externos de COCONUT.

El score público cambió a 0.094, probablemente al reducirse la capacidad del modelo para aprovechar eventuales solapamientos con el conjunto de entrenamiento.

Conclusión
Aunque en un Leaderboard público la memorización o el uso de atajos puede traducirse en una métrica superior cuando existe solapamiento, en el conjunto de test privado (donde la distribución suele primar estructuras no vistas) este tipo de dependencias podría penalizar el rendimiento final.

¿Habéis observado patrones similares o indicios de solapamiento en vuestros pipelines? ¡Será muy interesante leer vuestras observaciones en los comentarios!


---

## [750461] per-compound counts derived from PubChem’s

Oleksandr Bilochenko · posted 2026-10-18 11:57 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750461

Is it allowed to use per-compound counts derived from PubChem’s public FTP Extras files (number of substance records via CID-SID, number of PubMed references via CID-PMID) as a ranking feature in a prize-eligible solution?

> **Marie Killian** (2026-10-19 16:22, votes 0): Yes, those are allowed.


---

## [750444] DiffMS Pretrained Checkpoints — Reproducibility and Competition Eligibility

Zorojuro · posted 2026-10-18 11:08 · last comment None · votes 1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750444

I'm looking into pretrained molecular structure generators, particularly DiffMS, and had a few questions.

The DiffMS maintainers acknowledged a reproducibility issue with the MIST encoder in GitHub issue #27.

Has anyone seen a corrected DiffMS checkpoint release?

Is there a verified training-data provenance record confirming that the released weights do not rely on restricted NIST data?

Has anyone confirmed whether these pretrained weights are eligible under the competition's external-data rules?

Are there other publicly available spectrum-to-structure generators with clearly documented training sources and pretrained checkpoints?

Any official references or clarifications would be appreciated.


---

## [750401] Questions About Pretrained Molecular Generators

Zorojuro · posted 2026-10-18 06:13 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750401

I have a few questions about pretrained molecular generation models:


FRIGID: Has anyone found the official NGBoost token-length predictor and its feature file? They seem to be missing from the public release.

Formula consistency:Has anyone found a reliable way to make formula-conditioned generators produce molecules that exactly match the requested formula?

Alternative models:Does anyone know other pretrained MS/MS-to-structure generators with publicly available weights and reproducible training data (without restricted NIST data)?


Any references or suggestions would be appreciated. Thanks

> **kenneth uchegbu** (2026-10-19 10:09, votes 0): please, i have a question. Do i always have to put my draft session on everytime i am working on my notebook on Kaggle?


---

## [750330] Clarification regarding permitted external data sources

David Healey · posted 2026-10-17 19:42 · last comment None · votes 36 · comments 15 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330

Hi all,

We’ve received many inquiries regarding use of external data, and have decided to remove the restriction on noncommercial license open source data (for example, CC-BY-NC). We have  been approving them each individually anyway, but from here on, solutions can use external data that is open sourced with noncommercial provisions.  I will edit the welcome message accordingly.

External data that is not open source, is not freely available to all, or is proprietary remains against the rules. We have in particular received questions regarding NIST.  NIST is not permitted, as it is not open or freely available and the data including derivatives such as model weights cannot be redistributed.

As a reminder, we reserve the right to check all solutions for compliance and remove from the competition participants found in violation. 

Thanks all, and happy modeling!

David

> **Aravindhan Chandran** (2026-12-04 14:59, votes 1): Hi, thanks for the earlier rulings on external data. Could you confirm whether the following public datasets are allowed for training and/or as reference libraries?
> 
> 
> TIMS-Bench (Zenodo record 20816379, v1.0.0, CC BY 4.0). It includes a NIST SRM spike-in file. Is the dataset allowed, and if so should the NIST SRM part be excluded? Could any of it overlap the hidden test set?
> 
> ISDB v5.0.0 (in-silico spectra for LOTUS natural products, generated with CFM-ID 4, Zenodo). You previously said CFM-ID 4 stock models are fine. Does that extend to using these precomputed spectra as training data?
> 
> GNPS timsTOF ion-mobility and REFRAME libraries. Are these allowed under the same terms as other GNPS libraries?
> 
> 
> Thank you.

> **cacucaia** (2026-12-07 17:49, votes 0): External Data Disclosure (Enveda CASMI 2026)
> 
> In compliance with the competition's External Data Disclosure guidance, all external data used in this solution is listed below.
> 
> Compliance Summary:
> 
> 
> All MS/MS spectra used come exclusively from the official train.parquet. External sources are used for chemical structures only.
> All external data is open-license (CC0 1.0, CC BY 4.0) or freely available public data, and is downloaded directly from the official sources.
> No proprietary or restricted libraries are used: no NIST (any version), METLIN, mzCloud, Wiley, DrugBank, HMDB/YMDB/ECMDB or MarinLit.
> No in-silico / predicted spectra and no pretrained models or third-party checkpoints are used.
> 
> Open chemical structure databases
> 
> 
> COCONUT 2.0, natural-product structures (CC0 1.0): https://coconut.naturalproducts.net
> PubChemLite for Exposomics, structures (CC BY 4.0): https://zenodo.org/records/17205446
> ChEBI, structures (CC BY 4.0): https://www.ebi.ac.uk/chebi
> LIPID MAPS Structure Database (LMSD), structures (CC BY 4.0): https://www.lipidmaps.org
> PubChem Compound, structures only (files CID-Mass, CID-InChI-Key and CID-SMILES; freely available from NCBI): https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/

> **Japan OpenData Lab** (2026-12-07 16:55, votes 0): External Data & Public Pretrained Model Disclosure (Enveda CASMI 2026)
> In compliance with the competition's External Data Disclosure guidance (discussions 750330, 761105, 762314, 764288), our team discloses below all external datasets, open chemical databases, open MS/MS spectral corpora, and public pretrained models/repositories used across our v5 pipeline and our v6 evaluation candidates.
> 
> Compliance Summary:
> 
> 
> All resources listed below are limited to the official train.parquet, commercial-safe open-license data (CC0 1.0, CC BY 4.0, CC BY-SA 3.0, Public Domain, MIT, Apache-2.0, dl-de/by-2-0), and specific resources explicitly permitted by Host rulings (MassSpecGym-trained MIT ICEBERG 2.1 & GLACIER checkpoints per discussion 761105, NPAtlas v2024_09 CC BY-NC 4.0 and GNPS-NIST14-MATCHES per discussion 750330).
> Strictly excluded / unused: proprietary or restricted spectral libraries (NIST20/23, DrugBank, METLIN, Wiley, mzCloud, MarinLit), FragHub (CeCILL-2.1), DEREPLICATOR_IDENTIFIED_LIBRARY, HMDB/YMDB/ECMDB, and third-party checkpoints lacking reproducible original training code or verified permissible data provenance.
> 
> 
> 1. Public Pretrained Models, Benchmarks & Utility Datasets (Kaggle)
> 
> sanpier/casmi-spectrum-model-v1 (trained on official train.parquet only):
> https://www.kaggle.com/datasets/sanpier/casmi-spectrum-model-v1
> popwenman/casmi26-scorer-train-v80 (trained on official train.parquet only):
> https://www.kaggle.com/code/popwenman/casmi26-scorer-train-v80
> dmitriigluzdov/casmi26-fold-safe-fpnet (fold-safe train.parquet-trained FPNet):
> https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-fold-safe-fpnet
> youyouwou/casmi26-v9large-bundle (CC0-1.0, random_init_large, data_audit.json verified train.parquet only):
> https://www.kaggle.com/datasets/youyouwou/casmi26-v9large-bundle
> youyouwou/casmi26-v9np-bundle (CC0-1.0, and upstream parent bgunshui/casmi26-scorer-v8-model, CC0-1.0, external_paths: [] / train.parquet only):
> https://www.kaggle.com/datasets/youyouwou/casmi26-v9np-bundle
> https://www.kaggle.com/datasets/bgunshui/casmi26-scorer-v8-model
> odyssey189/casmi26-c-derrf-pack-d1ld2-v1 (Apache-2.0, train.parquet + COCONUT candidate pool, verified via LICENSE-NOTICE_DERRF.md):
> https://www.kaggle.com/datasets/odyssey189/casmi26-c-derrf-pack-d1ld2-v1
> metric/rdkit-2026-3-3-wheel (official-metric RDKit wheel):
> https://www.kaggle.com/datasets/metric/rdkit-2026-3-3-wheel
> dmitriigluzdov/casmi26-pubchem-popularity-prior (Public Domain PubChem popularity prior):
> https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-pubchem-popularity-prior
> dmitriigluzdov/casmi26-natural-product-panel-benchmark (benchmark panel):
> https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-panel-benchmark
> dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets (reproducible v4b/v3/v2-pool/COCONUT/PubChemLite assets; bundled fe_D.pt remains disabled/unused, while ICEBERG/GLACIER are evaluated solely via MIT ms-pred MassSpecGym weights listed below):
> https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets
> ahmedberatozer/casmi26-iceberg & ahmedberatozer/casmi26-glacier (ICEBERG 2.1 & GLACIER MassSpecGym open checkpoints from MIT coleygroup/ms-pred commit 708148c2a8eb, explicitly permitted per Host ruling in discussion 761105):
> https://www.kaggle.com/datasets/ahmedberatozer/casmi26-iceberg
> https://www.kaggle.com/datasets/ahmedberatozer/casmi26-glacier
> https://github.com/coleygroup/ms-pred
> taeyangg4/casmi26-fr3to25-clean (evaluated clean fragment reranker with full fr_train_clean_v1.py & train_provenance.json):
> https://www.kaggle.com/datasets/taeyangg4/casmi26-fr3to25-clean
> dmitriigluzdov/casmi26-natural-product-knowledge-table (LOTUS CC0/CC BY 4.0, NPAtlas v2024_09 CC BY-NC 4.0 from https://www.npatlas.org/download permitted per Host ruling in discussion 750330, and external_reference_spectra/ holding 1,384 CC BY/CC0 MassBank/MoNA/GNPS spectra with NIST/METLIN/HMDB excluded):
> https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-knowledge-table
> taeyangg4/casmi26-extlib-gnps-full (evaluated open reference library candidate built from MULTIPLEX-SYNTHESIS-LIBRARY-ALL, public gnps2:* / massbank:* / ms2deepscore spectra, and GNPS-NIST14-MATCHES permitted per Host ruling in discussion 750330):
> https://www.kaggle.com/datasets/taeyangg4/casmi26-extlib-gnps-full
> 
> 
>   Self-Trained Team Models (japanopendatalab/casmi26-*):
> 
>   All self-trained checkpoints and derived artifacts in our team's private/public Kaggle datasets (forward_gnn, V42a/V42d/V42e, V43/V44a/V44e/V45e/V48/V49, 5-fold V51 MAGMa-DAG, spatial candidate banks, chemotaxonomy tables, and Stage-2 1-step SMARTS biotransformation / ranking models) were trained and built exclusively from official train.parquet and the open-license assets listed in Sections 2 and 3 below.
> 
> 
> 
> 2. Open Chemical Structure Databases & Metadata Priors
> 
> COCONUT (2.0 & Dec 2026 Release) (CC0 1.0):
> https://coconut.naturalproducts.net/downloads
> https://coconut.s3.uni-jena.de/prod/downloads/2026-12/coconut_csv-12-2026.zip
> Kaggle Mirror: https://www.kaggle.com/datasets/prvsiyan/coconut-casmi26-candidates
> ChEBI Release 257 (CC BY 4.0):
> https://ftp.ebi.ac.uk/pub/databases/chebi/SDF/chebi_lite.sdf.gz
> LIPID MAPS Structure Database (LMSD) (CC0 1.0 / CC BY 4.0):
> https://lipidmaps.org/download/files/lipidmaps_ids_cc0.tsv
> https://lipidmaps.org/download/files/LMSD_sdf.zip
> ChEBI / LMSD / PubChemLite Candidate Bank (b4plus):
> https://www.kaggle.com/datasets/nawapbastola/casmi26-b4plus-banks
> PubChemLite for Exposomics v3.3.0 (CC BY 4.0 / Public Domain):
> https://zenodo.org/records/22953038
> https://zenodo.org/api/records/22953038/files/PubChemLite_exposomics_20260925.csv/content
> LOTUS Natural Products (CC0 1.0 / CC BY 4.0):
> https://zenodo.org/records/19360665
> Kaggle Mirror: https://www.kaggle.com/datasets/qwertykeypadapple/casmi26-lotus-candidates
> casmi26-natural-product-knowledge-table (lotus_structure_genus.parquet CC0/CC BY 4.0, plus NPAtlas v2024_09 CC BY-NC 4.0 per discussion 750330): https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-knowledge-table
> PubChem Open Bulk FTP (Public Domain, NCBI/NIH):
> https://ftp.ncbi.nlm.nih.gov/pubchem/Compound/Extras/
> https://ftp.ncbi.nlm.nih.gov/pubchem/Bioassay/Extras/
> SwissLipids (CC BY 4.0, HMDB cross-reference columns excluded):
> https://www.swisslipids.org/api/file.php?cas=download_files&file=lipids.tsv
> Rhea Reaction Knowledgebase v143 (CC BY 4.0, rhea-chebi-smiles.tsv, rhea-reaction-smiles.tsv, rhea-directions.tsv, rhea2kegg_reaction.tsv):
> https://ftp.expasy.org/databases/rhea/tsv/
> https://ftp.expasy.org/databases/rhea/tsv/rhea-chebi-smiles.tsv
> ChEMBL 37 (CC BY-SA 3.0 Unported):
> https://ftp.ebi.ac.uk/pub/databases/chembl/ChEMBLdb/releases/chembl_37/chembl_37_chemreps.txt.gz
> BindingDB (Dec 2026) (CC BY 4.0 / CC BY-SA 3.0):
> https://www.bindingdb.org/rwd/bind/downloads/BindingDB_All_202612_tsv.zip
> EPA CompTox DSSTox (CC BY 4.0):
> https://comptox.epa.gov/
> https://zenodo.org/api/records/6475906/files/CompTox_07March19_SelectMetaData.csv/content
> Wikidata Compounds (VHP4Safety) (CC0 1.0):
> https://zenodo.org/records/15826488
> https://zenodo.org/api/records/15826488/files/compound_wiki_backup20250707.csv/content
> Edible Plant Metabolites MasterTable (CC BY 4.0):
> https://zenodo.org/records/7860346
> https://zenodo.org/api/records/7860346/files/plant_masterTable_100621.csv/content
> Phytochemical Identities Curated Supplement (CC BY 4.0):
> https://zenodo.org/records/21888225
> https://zenodo.org/api/records/21888225/files/phytochem_zenodo_deposit.zip/content
> Blood Exposome DB (CC BY 4.0):
> https://bloodexposome.org/
> https://zenodo.org/api/records/3564602/files/BloodExposomeDB_03Dec2019.csv/content
> Zebrafish Pathway Metabolites (CC BY 4.0):
> https://zenodo.org/records/14561114
> https://zenodo.org/api/records/14561114/files/Zebrafish_Metabolites_20241220.csv/content
> 
> 
> 3. Commercial-Safe Open MS/MS Spectral Corpora (Filtered)
> 
> MassBank Commercial-Safe Subset (CC0 / CC BY / CC BY-SA / dl-de/by-2-0 only; 41,188 CC BY-NC* rows and 1,677 NIST/Wiley records excluded):
> https://massbank.eu/
> https://zenodo.org/api/records/24082491/files/MassBank/MassBank-data-2026.11.zip/content
> Kaggle Mirror: https://www.kaggle.com/datasets/samartalwar/casmi-2026-spectral-library-massbankharmonized
> MSnLib v8 (CC BY 4.0; NIST, DrugBank, METLIN, and Wiley records excluded):
> https://zenodo.org/api/records/23494858/files/msnlib_ms2.parquet/content
> GNPS Community CC0 (CC0 1.0; GNPS-NIST14-MATCHES [5,763 rows] and DEREPLICATOR_IDENTIFIED_LIBRARY [352 rows] excluded -> 506,587 rows retained):
> https://external.gnps2.org/gnpslibrary
> Kaggle Mirror: https://www.kaggle.com/datasets/aryanawasthiteykik/casmi26-gnps-community-cc0

> **HEMANTH** (2026-12-07 15:58, votes 0): External data & pretrained model disclosure for Hemanth Chengi (hemanthchengi) has been posted before the December 7, 2026 (23:59 UTC) deadline:
> 
> Full Disclosure Topic: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765745
> 
> Summary (Zero NIST — EXTLIB_NIST_CLEAN = True enforced):
> 
> 
> Pretrained Models (MIT / Apache-2.0): ICEBERG 2.1, GLACIER, DreaMS (hengck23 Enveda180 train-library embeddings + pluskal-lab/DreaMS), MIST (mist_nplib1.pt), MS-GPT (mounted, prospective), WSP (mounted, prospective), Dual-Band FP Projector (mounted, prospective), FIORA (prospective MIT/non-NIST only), plus public competition baseline rankers.
> Public Reference & Structure-Only Libraries (CC0 / CC BY / MIT): MassSpecGym (prospective), MassBank/MoNA, GNPS (NIST-filtered), LOTUS, COCONUT, and PubChem/PubChemLite.

> **zheng xin0326** (2026-12-06 15:54, votes 0): @davidhealey @mariekillian Posted our team's full External Data & Pretrained Model Disclosure here: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765470

> **Se Xi** (2026-12-05 14:14, votes 0): Question about GNPS/MassIVE-derived spectra and the NIST restriction
> 
> Hi organizers,
> 
> I would like to clarify one point about the competition's NIST data restriction.
> 
> I am considering using the publicly released UltraMS pretrained spectral encoder. Its pretraining corpus, UltraMSdata, was assembled from public GNPS/MassIVE experimental MS/MS files.
> 
> GNPS also contains the public GNPS-NIST14-MATCHES collection, consisting of experimental spectra deposited after matching against NIST14. These are not the original proprietary NIST reference spectra.
> 
> Would using a pretrained model whose training corpus potentially includes these publicly deposited GNPS experimental spectra be permitted?
> 
> More specifically:
> 
> 
> Are publicly deposited GNPS-NIST14-MATCHES experimental spectra considered prohibited NIST-derived data?
> Does the restriction apply only to proprietary NIST reference spectra and models trained directly on them, or also to public experimental spectra whose annotations were obtained through NIST matching?
> Would the UltraMS checkpoints be eligible if their authors confirm that no proprietary NIST reference spectra were used, but some GNPS-NIST14-MATCHES records may have been included?
> 
> I can provide the UltraMS repository and its published source-file manifest:
> 
> 
> UltraMS: https://github.com/Dsadd4/UltraMS
> UltraMSdata manifest: https://doi.org/10.5281/zenodo.23966051
> 
> I want to ensure compliance before including these pretrained weights in my submission.
> 
> Thank you!

> **sixer srinath** (2026-12-05 12:51, votes 0): Shared my pre-Dec 7 external data & pretrained model disclosure here: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765210 @davidhealeyenveda @mariekillian

> **Charlotte Deng** (2026-12-05 02:37, votes 0): Shared my pre-Dec 7 external data & pretrained model disclosure here: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/765106

> **Amjath S** (2026-11-19 16:12, votes 0): Hi David, thanks for the clarification. A related question on pretrained weights, since weights are allowed only if the code and data that produced them are available:
> 
> prvsiyan’s casmi26-fp-models-v2 (fp_single_s2.pt, fp_merged_m1.pt) are used by most public notebooks above 0.46. Their training scripts, commands and prepared inputs are now public (github.com/cubres/enveda-casmi-2026, Apache-2.0 code), but a retrain is not byte-identical. Their ranker features casmi26-ranker-features (rank_train.npz) have a public builder, but the code that produced its FP-logit inputs is not public.
> 
> Are these counted as reproducible enough, or would using them risk prize or medal eligibility?
> 
> Thank you!

> > **Marie Killian** (2026-11-22 02:58, votes 0): You may use a publicly shared checkpoint, but you remain responsible for ensuring that the training code and permitted data are available and that the model and final solution are reproducible, with reasonable allowance for variability due to random seeds.

> > > **dead_signals_lab** (2026-12-02 20:08, votes 0): A follow-up on the two checkpoints named above (casmi26-fp-models-v2): their author's lineage file marks the binding between the published command and these specific checkpoints as unproven. For a team using them unchanged, would a retrain with the published scripts that matches within a reasonable delta be the evidence you expect?

> **Boss** (2026-11-18 20:30, votes 0): Hi David and the organizing team,
> 
> Thank you for the previous clarifications regarding external datasets and pretrained models.
> 
> Could you please confirm whether the following models and their publicly released pretrained checkpoints are permitted in this competition?
> 
> 
> GLMR (Generative Modeling for Molecule Retrieval from Mass Spectra) — AAAI 2026.
> JESTR (Joint Embedding Space Technique for Ranking) — Bioinformatics 2025.
> 
> In particular, would checkpoints trained exclusively on publicly available, competition-compliant datasets such as MassSpecGym or NPLIB1 be allowed?
> 
> We understand that proprietary NIST spectral data and model weights directly derived from prohibited NIST data are not permitted.
> 
> Could you also clarify whether the original pretrained checkpoints for these two models meet the competition's data licensing and provenance requirements, or whether retraining on compliant datasets would be necessary?
> 
> Thank you for your guidance!

> > **Marie Killian** (2026-11-22 02:54, votes 2): If the original pretrained checkpoints for these models are publicly available with documented original training code and permissible data, they can be used.

> **** (2026-11-15 08:23, votes 0): 

> > **** (2026-11-15 09:23, votes 0): 


---

## [750252] Pretrained models whose training data includes CC BY-NC sources (e.g., HMDB)

uki · posted 2026-10-17 13:22 · last comment None · votes 3 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750252

Hi organizers, a quick question on external models. Some public de novo generators (for example DiffMS, MIT weights on Zenodo 15122968, and DualLGD, CC BY 4.0 weights on Zenodo 20281201) were pretrained on structure lists that include HMDB, which is licensed CC BY-NC 4.0. The code is MIT and the weights are free and public. Is using such pretrained weights allowed under the external data and model rules? Thank you!

> **nofreewill42** (2026-10-20 09:04, votes 0): If you use that model, will it make your solution also Non-Commercial? If yes then I suspect that you can't use it.

> > **Marie Killian** (2026-10-21 16:04, votes 0): As announced in 750330, we have removed the restriction on noncommercial license open source data.

> **Marie Killian** (2026-10-19 16:17, votes 0): Yes, these weights are allowed. (In 750330, the rules on external data were clarified and HMDB is allowed.). Just please make sure that, for any weights used, the original training code and access to permitted training data are available for your final solution.


---

## [750241] new molecules (not in any database)'s prediction:how can we improve that?

Kino Lutor · posted 2026-10-17 12:32 · last comment None · votes 4 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750241

Hi everyone!
V22 performs almost perfectly on known molecules, but on 130 molecules absent from the candidate databases, it places the correct structure first only 7 times.
The encouraging finding: Engine 1’s generator could produce the correct structure for 100 of those 130 molecules when given suitable starting analogs. However, the default pipeline starts generation from only the 6 closest known molecules. We’re now testing 12, 20 and 30 parents on CPU, without using GPU resources.
Has anyone investigated this bottleneck?


Does expanding the parent set improve final identification, or mostly add distracting candidates?
Would selecting structurally diverse parents work better than simply taking more nearest analogs?
How would you distinguish generation failures from cases where the correct generated candidate is lost during filtering or ranking?
The 100/130 figure is generation potential, not end-to-end identification accuracy. Any suggestions for controlled experiments would be appreciated!

> **ZavodRobotov** (2026-10-17 14:08, votes 1): Same problem has been observed in AlphaStar training to play StarCraft. Learning from human games in initial stage was crutical, because model cannot learn new tactics by itself. First attempts for new tactics give bad results for model, so model drop these new tactics. You can read paper about training AlphaFold and AlphaStar to find some interesting.

> > **Kino Lutor** (2026-10-17 16:36, votes 0): ok,thank you so much


---

## [749908] Your notebook of a 0.44+ notebook scores lower? got (0.451+)  

Aryan Awasthi · posted 2026-10-16 10:35 · last comment None · votes 2 · comments 9 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749908

Copies of top notebooks scoring lower? Check your environment

Pin the Docker image. Several top notebooks assert Python 3.12 and RDKit versions. A copy that runs on the latest image (Python 3.13) can silently score lower. One of our unpinned copies of a 0.441 notebook scored 0.427; the pinned copy scored 0.441. In the notebook’s settings choose Pin to original environment, or copy docker_image from kaggle kernels pull -m.

What separates the 0.446+ notebooks from the 0.443 ones, as far as we can tell from the public code: a lower PubChem promotion threshold (rel > 150), a metric-identity-exact engine-2 rank-2 insert, and the CC-BY ChEBI/LMSD candidate set.

Quick tip after burning a few submissions: when we copied some of the top public notebooks, a few scored noticeably lower than their source, one by over 0.01.

The cause wasn’t the code; it was the runtime environment. Some of these pipelines are sensitive to the Python/library versions they were built on. Matching the original environment fixed it, and our copies reproduced the original scores exactly.

Two other small lessons:


A title’s score isn’t always the notebook’s real score. Check the score on the notebook page.
Most of our “small improvements” on top of strong pipelines ended up slightly worse than the untouched version.

> **Kino Lutor** (2026-10-16 10:39, votes 1): we are looking for equally skilled Team member's here!if you want to join,leave your contact information or just come to contact us!!!🥳

> > **AlexMoura2023** (2026-10-16 13:29, votes 1): Hi! I'm interested in exploring a potential collaboration with your team.
> > 
> > I'm Alex Moura, an Associate Professor at the Federal University of Juiz de Fora (UFJF), Brazil.
> > 
> > A brief overview of my academic background:
> > 
> > ****- Ph.D. in Electrical Engineering — Federal University of Minas Gerais (UFMG).
> > 
> > 
> > M.Sc. in Mathematics — University of Brasília (UnB), specializing in Mathematical Analysis.
> > B.Sc. in Mathematics — Federal University of Espírito Santo (UFES).****
> > 
> > My research experience includes applied mathematics, numerical methods, computational modeling, discrete exterior calculus, electromagnetics, and large-scale numerical problems.
> > 
> > I'm currently working extensively on AI-driven molecular identification from MS/MS spectra, developing candidate retrieval strategies, fragmentation analysis, ensemble ranking, and machine-learning approaches for CASMI 2026.
> > 
> > My team has achieved a public leaderboard score of 0.446, and we are actively researching approaches to push beyond 0.500.
> > 
> > I believe my mathematical and computational background could complement your team's expertise. I'd be happy to discuss a potential collaboration and exchange ideas.
> > 
> > Kaggle: AlexMoura2023
> > 
> > Best regards,
> > Alex Moura

> > > **Kino Lutor** (2026-10-16 13:58, votes 0): ok,of course,professor,how can we get contact?

> > > **Kino Lutor** (2026-10-16 14:05, votes 0): If available,you can add me on discord:Kino

> > > **AlexMoura2023** (2026-10-16 14:59, votes 0): alexmoura1714

> > > **AlexMoura2023** (2026-10-16 14:59, votes 0): in discord
> > > alexmoura1714

> > > **Kino Lutor** (2026-10-16 15:40, votes 0): OK,i sent asking  permission to you

> > > **Aryan Awasthi** (2026-10-16 16:45, votes 0): well ofcourse, will add you in discord and connect with you there

> > > **Aryan Awasthi** (2026-10-16 16:48, votes 0): alright check my username would be teykik there


---

## [749799] Can I use a private Kaggle Dataset for preprocessed data?

ujihash · posted 2026-10-16 01:42 · last comment None · votes 0 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749799

Hi everyone,

I have a quick question about the external data rules.

I'm planning to use a publicly available dataset with a compatible license. However, preprocessing takes a long time, so I'd like to save the processed data as a private Kaggle Dataset and load it in my submission notebook.

Is this allowed, or do I need to make the processed dataset public as well?

Thanks!😀

> **PC Jimmmy** (2026-10-16 15:27, votes 0): You can use private dataset and have no need to make it public.

> > **ujihash** (2026-10-17 00:53, votes 0): That's good to know! Thanks for clarifying!


---

## [749778] How to begin competition in unknown field

Harsh_2035 · posted 2026-10-16 00:26 · last comment None · votes 1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749778

I am assuming that most of the kagglers in this competition come from computer science or IT related field

How do you know which model will work or which method will work on the dataset of the competition

Do you guys do research on the problem?

Do you go to ChatGPT or Claude or your favourite llm and ask them to plan the architecture to create a model such that it gives higher accuracy?

OR

Do you guys create your own custom model or do Transfer Learning?

Looking Forward to your thoughts and approach!


---

## [749430] Rerun / Rescore Complete

inversion · posted 2026-10-14 21:30 · last comment None · votes 1 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749430

All notebooks that were submitted before the update to the metric and the hidden test set have been rescored. You'll notice previous notebooks have slight changes to scores.


---

## [749412] A safe +0.002 on E006-based notebooks: insert engine 2’s top-1 at rank 2 (0.440 → 0.442, 0.441 → 0.443)

Antriksh Arya · posted 2026-10-14 20:55 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749412

Hi all, sharing a small, robust improvement that works on top of the current public E006 / v7c notebooks.

The observation
The E006 pipeline fuses two candidate engines (engine 1 = v4n ranker, engine 2 = two-ranker BIO+AFIX) plus a PubChem channel. When engine 2's own top-1 disagrees with the final rank 1, who's right? I measured it with masked LB probes: submit a single guess per molecule and a never-matching placeholder (CCO) everywhere else.




Probe (on E006)
Public score
≈ molecules




Engine 2's top-1 only where it differs from E006's #1
0.023
~3 where engine 2 is right, E006 wrong


E006's #1 only on those same disagreements
0.102
~13 where E006 is right



So on disagreements E006 wins ~13 : 3. Swapping engine 2's pick to rank 1 is a bad idea (it scored 0.403), but those ~3 buried answers are still worth rescuing.

The fix: one appended cell
Where engine 2's top-1 differs from the final rank 1, keep the final #1 and insert engine 2's top-1 at rank 2, deduplicating by the metric key.


It can never lose a rank-1 hit.
Answers engine 2 got right move up to rank 2.
The only cost is a one-rank shift of positions 2-25 on disagreement molecules.

Results



Base
Before
After




E006
0.440
0.442


v7c (E006 + MetFrag-lite)
0.441
0.443



The same +0.002 on two different bases, so it looks like a real effect rather than a lucky shuffle.

What didn't help: the same insert for engine 1's top-1 at rank 3 was neutral (0.442). Engine 1 and the PubChem channel rarely hold buried rank-1 answers on public (~1 molecule each, by the same probe method).

Notebook: https://www.kaggle.com/code/antriksharya/casmi26-v7c-e2rank2-0-443

Credits
This builds entirely on @canqiang (E006), @saddamaditya (v7c / MetFrag-lite port), @flexonafft (metric-identity fusion), @samanyu1808 (ICE fallback), @obstacledeveloper (metric-safe tail), @ahmedberatozer (engine 1, ICEBERG/GLACIER packages), @prvsiyan and the two-ranker authors (engine 2), and everyone credited upstream. Thanks!

One tip on probing
If you run masked probes, never hard-code the visible test size (400). The hidden test has a different number of molecules. A failing assert in the last cell makes Kaggle silently score the previous submission.csv, which can give you a convincing but completely wrong probe result. That cost me a couple of days.


---

## [749397] Clarification on Section 2.5.a.3: pretrained checkpoints loaded at inference

Truthseeking · posted 2026-10-14 20:24 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749397

Section 2.5.a.3 states that pretrained models with an incompatible licence do not need an open-source grant when “used to generate your winning solution.”
A candidate solution loads a pretrained model (CC BY-NC 4.0 weights, Apache-2.0 code) at inference time. The submission ships code and inference outputs (candidate lists), not the model weights. Our own code and models trained on train.parquet are MIT-licensed.
Two questions:
Does 2.5.a.3 cover pretrained weights loaded at inference and not redistributed?
Does the answer change if the submission ships only candidate lists produced by the model, rather than the model or its weights?
Please also link any thread where a commercial-use restriction on external components was clarified, if one exists.

> **Marie Killian** (2026-10-26 19:30, votes 0): Thank you for your patience. 
> Section 2.5.a.3 does cover permitted pretrained weights used at inference, provided you provide the original training code and permitted training data. The training code and permitted training data need to be provided if the pretrained weights are used anywhere in your solution (including generating the candidate list). Section 2.5.a.3 does not change the reproducibility requirement.
> If you are using candidate lists from another pretrained model, but the model weights themselves were not used to generate those lists, then if the candidate list falls within the regulations for permitted data, that candidate list can be used.
> Clarification on permitted external data sources is given in https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330


---

## [749251] Stuck in 0.440 and teammate hiring

Kino Lutor · posted 2026-10-14 14:09 · last comment None · votes 2 · comments 16 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749251

plz;orz;plz help me !!!!!!!
Could someone please help me understand why my public score keeps staying at 0.440, despite several changes to my pipeline?
I’m building on the public E007 pipeline, with full attribution to the original authors. It combines spectral-library matching, fingerprint models, two ranking engines, PubChem/COCONUT candidates, and ICEBERG/GLACIER rescoring.
Here is what I have tried:


Metric-aware deduplication: RDKit 2026.03.3, tautomer canonicalization, stereochemistry removal, and InChIKey14 matching.
Fusion shortlist expansion: comparing the inherited 40-candidate approach with an 80-candidate fusion window. However, some upstream lists are already truncated, so the effective candidate expansion may be limited.
LambdaRank: replacing the second engine’s no-fingerprint classifier with a query-group-trained ranking model. A preliminary experiment improved conditional ranking on a held-out query-group split, but that comparison was against a single classifier, and cross-source structure overlap was not fully audited. It did not establish an end-to-end improvement.
Simulator fallback: checking finite GLACIER/ICEBERG scores and using ICEBERG where GLACIER has no usable evidence.
Candidate completion: filling unused slots from existing ranked overflow and engine candidates.
Fragment explanations: candidate-conditioned bond cleavage, accurate fragment masses, adduct handling, element conservation, and neutral-loss annotations.
Five experimental controls: baseline, single-bond fragments, single-bond fragment rarity, two-bond fragments, and mismatched same-adduct spectra.
I also found implementation problems in the first five-control version: the baseline was accidentally routed through rescoring, the mismatched control did not use the same scoring function as the rarity treatment, and the rarity normalization could overreward a small number of weak matched peaks. I have prepared corrections, including restricting the single-bond arm to non-ring single bonds. These latest changes still need leaderboard validation.
Execution itself seems healthy. A complete run processed all 400 public example molecules with no unprocessed placeholder rows. ICEBERG and GLACIER completed without prediction errors. That run took approximately 2 hours 38 minutes. I understand this is an execution check, not independent validation on the hidden test set.
One concern is that most changes only reorder existing candidates. Another is that the modified ranker contributes only 12% of the second engine’s internal blend. In the earlier fragment experiment, the 300-second budget also left 161/400 molecules using their upstream predictions.
For anyone working on a similar pipeline:


Would you investigate candidate recall, ranking calibration, or simulator coverage first?
How would you build a reliable structure-disjoint validation set while accounting for overlap in pretrained models?
Have you found fragment rarity or deeper candidate shortlists helpful on weak-library queries?
What diagnostics would distinguish “the correct structure is missing” from “it is present but ranked badly”?
Any suggestions or pointers to relevant public discussions would be greatly appreciated. Thank you!!!
Anyway,im hiring a teammate;so if you want to work in group;plz contact me!!

> **Md Mobashir Rahman** (2026-10-14 14:13, votes 1): The ranker
> The public notebooks dont deal with class-3 molecules. Looking at the scoreboard, I am guessing that nobody have yet made any progress in it.

> > **Kino Lutor** (2026-10-15 00:35, votes 0): Is it necessary to deal with class-3 molecules?I haven't thought of that before

> > > **** (2026-10-15 05:18, votes 0): 

> **symmys** (2026-10-15 07:40, votes 0): Would you please give me a detailed explanation of the fragment explanation?

> > **Kino Lutor** (2026-10-15 08:11, votes 0): Thanks for asking. By “fragment explanation,” I mean checking whether fragments derived from a candidate SMILES can explain the observed MS/MS peaks.
> > 
> > The current workflow is:
> > 
> > 
> > Check precursor mass: Calculate the candidate’s exact mass and account for the reported adduct, such as [M+H]+ or [M-H]-.
> > Generate fragments:Break non-ring single bonds and calculate fragment compositions while preserving the parent’s atom counts. A separate experimental arm allows two bond cuts and limited hydrogen adjustments.
> > Match peaks: Compare predicted fragment-ion masses with observed peaks using a tolerance of max(0.002 Da, 10 ppm). Record fragment formulas, neutral losses, mass errors, and unexplained peaks.
> > Score candidates: Measure explained spectrum intensity. A rarity-weighted version gives more credit to peaks that fewer candidates can explain.
> > 
> > Currently, this only reranks same-formula candidate groups without usable ICEBERG/GLACIER evidence. It preserves the existing Top-1 prediction. I also use mismatched same-adduct spectra as a negative control.
> > 
> > These explanations are mass- and graph-consistent hypotheses, not confirmed fragmentation mechanisms. I haven’t established an independent validation gain yet. I’d appreciate suggestions on improving their chemical validity and ability to distinguish isomers.

> > > **symmys** (2026-10-17 00:02, votes 0): Thank you for your explanation. It seems that your fragment explanation method is conducted after the model infers the ranking for the reranking. But I wonder if the model performance will increase when it consider the chemical formula candidates of the fragment peak. I think this is the genuine way to explain the fragments.

> **Aryan Awasthi** (2026-10-14 19:18, votes 0): Similar spot here (0.437–0.438 on the same lineage), so here’s what my own measurements say on your three questions:
> 
> 
> Recall vs ranking vs simulators. Reordering changes transfer to the LB much smaller than they look offline. On my structure-disjoint CV, a LambdaRank ranker with fragmentation features gained +0.14 MRR, while the LB moved +0.03–0.04 for the same steps. The one change that moved the 0.437 public pipeline at all was adding new candidates from an independent engine (my own spectrum→fingerprint MLP + ranker over PubChem/COCONUT), merged by reciprocal-rank fusion over metric identities with the source’s top-1 protected: 0.437 → 0.438. So I’d look at recall/diversity before more re-ranking.
> 
> Structure-disjoint validation. I hold out structures (by InChIKey14) from all training libraries and keep the answer reachable only through PubChem (~5k–10k candidates per molecule). Two splits that behave very differently:
> 
> 
> 250 enveda-np-examples structures (all have public spectra elsewhere)
> 490 enveda-180 structures with no public spectra (class-2-like)
> 
> Popularity puts the answer at #1 for 67% of the first split and ~0% of the second, so a library-only CV overrates any prior. For pretrained models I retrain my own with the same holdout excluded; I can’t audit the public FPNet banks the same way.
> 
> 
> Fragments. Yes, they help, but as a relative feature: explained intensity of 1–2 bond cuts (±2 H, 10 ppm), expressed as the gap to the best candidate in the same molecule, was my single most important ranker feature (no-public-spectra split 0.502 → 0.627). Two cautions from my side: your 300 s budget leaving 161/400 molecules unscored would hide most of the gain, and ranking with a different model than the ranker was trained on cost me ~0.02 LB.
> 
> Write-up with the numbers: https://www.kaggle.com/code/aryanawasthiteykik/casmi26-gpu-fingerprint-fragmentation-ranker
> 
> Re teaming: I’d be open to it. I can bring an independent engine (GPU-trained fingerprint model + fragmentation/analog ranker, 0.272 alone, not derived from the public lineage) plus the validation splits above, which could complement your E007 work. Happy to talk if you’re interested.

> > **Kino Lutor** (2026-10-15 00:33, votes 1): hi,yes i do use the LambadaRank ranker,Anyway,my last version ran all 400 molecules,with all rated,totally about 2h44m,it's still that point haha;I just want to know what may be in the hidden rating standard,About teaming,I'm really glad to cooperate with you,sir,im just green hands in this field,so plz give me your contact information so i can find you,thank you so much and looking forward to working together with you!

> > > **Aryan Awasthi** (2026-10-15 12:02, votes 0): haha same, I’m stuck around the same point too  most of the hidden test seems to be novel molecules, so re-ranking alone barely moves it.
> > > 
> > > and yes let’s team up! I’ll send you a team merge request from the competition’s Team tab, just accept it from yours. once we’re in, let’s figure out how to split the 5 daily submissions so we don’t step on each other’s experiments

> > > **Aryan Awasthi** (2026-10-15 12:10, votes 0): once we’re teamed up we share 5 submissions/day right? I’ve got 5 lined up for tomorrow morning testing the 0.443 public base + my engine. could you hold off tomorrow, and from Saturday we split 3/2 or alternate days? also, which of your versions scored best? happy to compare notes. It'll probably push us further !

> > > **Kino Lutor** (2026-10-15 12:28, votes 0): OKOK,to be honest i'm now participating in a new competition,do you see that? NAME LLM project, how can i contact with you?

> > > **Kino Lutor** (2026-10-15 12:51, votes 0): I think we can chat more often, can you give me a way to contact with you at any time?And how to call you

> > > **Aryan Awasthi** (2026-10-15 12:53, votes 0): haha nice, a new comp! my discord is teykik, add me there, way easier than calling internationally, if discord doesn’t work for you (I know it’s blocked in some places), tell me what you use and we’ll figure something out.

> > > **Kino Lutor** (2026-10-15 13:22, votes 0): it's Ok now

> > > **Kino Lutor** (2026-10-16 07:33, votes 0): bro,plz accept my discord application.How you get out of the 0.440 point,you even reach to 0.443,plz tell me more🥲

> > > **Kino Lutor** (2026-10-16 10:03, votes 0): bro，you are crazy😬,how you do that,plz ,i really want to know


---

## [749217] Compliance: is the approved-dataset list exhaustive, and does "trained on NIST" reach models whose training corpus CONTAINS NIST-derived data?

Marco Pereira · posted 2026-10-14 10:57 · last comment None · votes 0 · comments 10 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749217

Four yes/no questions on dataset compliance, asked narrowly because we can act on one-line answers.

We have read the answers compiled in the 748270 table and the threads it cites (741359, 744338, 744556), and we believe we follow them. Four points remain ambiguous, and each one changes what we may ship.


Is the approved list EXHAUSTIVE, or is the rule "anything not NIST-derived is acceptable"? The 748270 table liberates COCONUT, PubChemLite, ChEBI, LIPID MAPS, MassSpecGym, GLACIER/ICEBERG, DreaMS, CFM-ID 4, GNPS/MassBank/MoNA releases, GNPS-NIST14-MATCHES, Enveda-180, PubChem and train.parquet. Is using a collection NOT on that list permitted as long as it is not NIST-derived — or is the list itself the rule?

Does "trained on NIST" reach a MODEL whose training corpus merely CONTAINS NIST-derived data? This is the practical version of the question and it is the one that blocks us. A concrete case: DreaMS is MIT-licensed and its code and weights are freely released — but its pre-training corpus, GeMS, redistributes DreaMS_Atlas/nist20_mona_clean_merged_spectra_dreams_hidden_nist20.hdf5, i.e. a NIST20 derivative. Does using DreaMS (a) as released, (b) retrained on a NIST-free corpus, or (c) not at all, follow from your rule? We ask because the answer is not deducible: the model is not NIST-derived, but its training data is.

MassSpecGym models specifically. The host note we have (742991) says MassSpecGym and models trained on it are fair game. Does that hold for every checkpoint released on the MassSpecGym Hub, or only for those whose training split excludes any NIST-derived spectra? If some are excluded, is there a list, or a rule we can apply ourselves?

Reference spectra released by GNPS/MassBank/MoNA. Most of these libraries are redistributions that aggregate multiple upstream sources. Is the correct procedure to (i) take the release as a whole, (ii) audit the per-record provenance and drop specific records, or (iii) only use an explicitly NIST-free subset? GNPS-NIST14-MATCHES is on the approved list despite the name, so we want to be sure we are not over- or under-reading it.


Our reading, stated so it can be corrected: we will treat any artifact whose own manifest or archive contents show a NIST20/NIST-derived member as excluded, and we will audit provenance from inside the artifact (manifests, hashes, archive listings) rather than from names or documentation. If that rule is stricter than yours, we would rather be told than assume.

A one-line answer to each — or a single "the list is exhaustive; audit per-record" — is all we need. Thank you.

> **Marco Pereira** (2026-10-19 17:29, votes 0): One procedural question about the Final Submissions, because the rules leave one case open and it changes what we do.
> 
> The rules say we may select up to two Final Submissions, and that a Final Submission is the one selected by the user — "or automatically selected by Kaggle in the event not selected by the user." That is clear for the normal case.
> 
> What is not clear: if a team selects ONE Final Submission and deliberately leaves the second slot empty, does Kaggle fill that empty slot automatically with the team's next-best scoring submission — or does the team stand judged on the one submission it selected?
> 
> Why we ask, concretely. We would rather submit fewer things than be judged on something we did not intend to stand behind. If the empty slot is filled automatically, the safe move is to fill both slots ourselves, even with our weaker candidate. If an empty slot simply means "judged on what I selected", then selecting one is a legitimate choice and we will make it deliberately.
> 
> We are asking rather than assuming because the answer is not in the rules, and because both readings are reasonable. One line is enough.
> 
> Thank you.

> > **Marie Killian** (2026-11-22 03:40, votes 0): I cannot confirm whether Kaggle automatically fills the second submission slot, so I recommend selecting both submissions if you want to control which ones are considered. However, one submission being disqualified does not automatically disqualify the other.

> **Marco Pereira** (2026-10-15 13:28, votes 0): Follow-up with what we found when we went to check, because it narrows my earlier question to one specific point.
> 
> I asked whether a fine-tune of an approved model inherits that model's approval. While waiting, we audited the base model from its own artifacts rather than assuming, and we want to report the result — it is more favourable than our first reading, and it moves the question.
> 
> On the base model (DreaMS):
> 
> Its training recipe pins a single dataset: pre_train.sh sets --dataset_pth "…/GeMS_A/GeMS_A10.hdf5", and train_argparse.py marks it required.
> The NIST20 material lives in a different directory (DreaMS_Atlas/), not in the GeMS_A/ training split — and the authors state it themselves: "a NIST20 spectrum which was masked in the public version of the Atlas due to the NIST20 licensing restrictions."
> ⇒ Under your criterion — "whether NIST-derived data was used to train the weights" — we find no gradient path from NIST to the base model's weights. (We had earlier flagged the base as excluded because one redistributed listing contains a NIST-derived member. On re-reading your criterion, that was us answering a redistribution question with a training rule. We withdraw it.)
> What remains, and it is the only thing left:
> 
> We use a fine-tune of DreaMS, published by a third party, whose own training recipe is NOT published. We can show the fine-tune is light and weight-only — 64 of 64 backbone tensors match the base by name and shape, median relative difference 6.2 % — but it cannot be audited from the inside: the artifact carries no training record at all (zero trainer markers, nine keys, no corpus field, no validation set). The base is auditable; the derivative is not, even with the file in hand.
> 
> So, one question: when a competitor uses a third-party derivative whose recipe is unpublished and whose artifact carries no training record, does the burden fall on us to prove a negative — or is "the base is clean, and the derivative is a light weight-space fine-tune" acceptable?
> 
> And so you know our position either way: we would rather rebuild than argue. We can drop that checkpoint and the five features it feeds in one submission — one slot, and the leaderboard keeps the best, so it costs us nothing but the work. We are asking because your answer decides whether the work is necessary, not because we intend to contest it.
> 
> Thank you — and the same question applies to any third-party repackaged checkpoint, so an answer here helps more than us.

> > **Marie Killian** (2026-10-16 17:11, votes 0): Thank you for clarifying! Any third-party derivatives (including fine-tuned models) must have the original training code and access to the permitted training data to show how they were developed. So, no, a third-party derivative whose recipe is unpublished and whose artifact carries no training record would not be permitted.

> **Marco Pereira** (2026-10-15 12:49, votes 0): One follow-up, and it is a yes/no that decides whether we rebuild something.
> 
> Your Q2 answer — "the relevant question is whether NIST-derived data was used to train the weights" — is clear for a base model. It is not clear for a FINE-TUNE, and that is our exact situation.
> 
> The concrete case. We use a checkpoint that is a fine-tune of DreaMS. We can establish that objectively from the artifact, and we did: 64 of 64 backbone tensors match the officially released DreaMS by name and shape, with a median relative weight difference of 6.2 % — a light fine-tune, and the file itself records its base ("ssl_ckpt": "data/external/dreams/ssl_model.ckpt"). The fine-tune's own training data is not recorded in the artifact and is not published, so we cannot audit it.
> 
> So the question is about inheritance, and it splits in two:
> 
> Does a fine-tune of an approved model inherit that model's approval? Concretely: DreaMS is MIT-licensed and was approved by name, but its pre-training corpus (GeMS) redistributes a member named …hidden_nist20.hdf5. If the base model's pre-training is the question, a fine-tune of it inherits the answer — and we would stop using it. If the question is only the fine-tune's OWN training run, then a fine-tune is judged on its own data.
> And if the answer is "judged on its own data" — is that data something you can check on your side, or does the burden fall on us to prove a negative? We ask because "we reserve the right to check any and all submissions" makes the second reading expensive for us and cheap for you.
> What we will do with either answer:
> 
> "inherits" ⇒ we rebuild without it. We already know it is feasible: the checkpoint lives inside a third-party dataset, so we would pass a different bank to our engine and drop the five feature columns it feeds. One submission slot, and the leaderboard keeps the best, so this costs us nothing but the work.
> "judged on its own data" ⇒ we keep it, and we will audit what we can and say plainly in our write-up what we could not.
> We are asking rather than assuming, precisely because we cannot deduce it — and because a disqualification is a worse outcome than a lost tenth of a point. One line is enough. Thank you.

> **Marco Pereira** (2026-10-14 11:46, votes 0): Withdrawing question 1, and narrowing this to the three that are still open.
> 
> Q1 is answered elsewhere on this forum — "Competitors are not limited to the external datasets that have been explicitly approved by name. Other publicly available datasets may be used, provided they comply with the competition's external-data rules and applicable licensing requirements." We had asked it again here because we failed to read the reply before posting. That was our error, and it is now fixed on our side (our tooling reads the forum by two independent routes and cross-checks them, precisely because a silent parse failure is how we missed it).
> 
> So the list is not a ceiling — and we have since measured what that permits. Eight public collections, all between 95.2 % and 100 % inside PubChem; the one genuinely independent corpus we found contributes 2 answers, none of which are in our evaluation set. The constraint we are actually hitting is coverage, not permission. That is reported back on the original thread and is not a question for you.
> 
> The three that remain genuinely open, and each is a yes/no we can act on:
> 
> Q2 (the one that blocks us). The adjacent answer we have speaks to the weights: "the weights are not derived from NIST or other prohibited data." Our case is the training corpus, not the weights. Concretely: DreaMS is MIT, its code and weights are freely released, and its pre-training corpus (GeMS) redistributes a member named …hidden_nist20.hdf5, i.e. a NIST20 derivative. Does "not derived from NIST" (a) reach the corpus, (b) only the weights, or (c) is it undefined and we should simply avoid the checkpoint? We ask because we cannot deduce it: the model is not NIST-derived, but the data it was trained on is — and the answer decides whether an entire class of published models is usable.
> 
> Q3. Is every checkpoint released with MassSpecGym "fair game", or only those whose training split excludes NIST-derived spectra — and if there is a distinction, is it a list, or a rule we can apply ourselves?
> 
> Q4. For GNPS / MassBank / MoNA releases that aggregate upstream sources: (i) take the release as a whole, (ii) audit per-record provenance and drop specific records, or (iii) use only an explicitly NIST-free subset? GNPS-NIST14-MATCHES appears as allowed in the community-compiled table, which is a third-party summary — we would rather have it from you.
> 
> Our working rule, stated so it can be corrected: treat any artifact whose own manifest or archive contents show a NIST20/NIST-derived member as excluded, and audit provenance from inside the artifact rather than from names or documentation. If that is stricter than your rule, we would rather be told.
> 
> One line each is enough. Thank you.

> > **Marie Killian** (2026-10-14 19:53, votes 0): Q2 As David stated in 748799, “If the model weights aren’t a derivative of NIST then they are not in violation of the NIST license so should be fine.” The relevant question is whether NIST-derived data was used to train the weights.
> > 
> > Q3 Only checkpoints whose training data excludes NIST-derived spectra are allowed (except for the previously approved exception for GNPS-NIST14-MATCHES).
> > 
> > Q4 Publicly released libraries (GNPS, MassBank, MoNA) can generally be used as distributed. However, competitors should avoid using data known to violate applicable licensing requirements, including restrictions on NIST-derived data.
> > As David stated in 745832, “Yes, specifically GNPS-NIST14-MATCHES is allowed, because it has been in the GNPS open repository for many years and we won't require everyone to remove it from their GNPS library dumps. Allowed for library matching and training. However, I believe NIST would consider any newly created such datasets to be derivatives and in violation of their license."

> > > **WEI ZIHE12** (2026-10-15 11:07, votes 0): Thank you for the clarification in 3538798. Following your criterion ("whether NIST-derived data was used to train the weights"), could you confirm that these three official checkpoints are allowed?
> > > 
> > > 
> > > DreaMS ssl_model.ckpt (Zenodo 10997887): the hyperparameters stored in the checkpoint show it was trained from scratch only on GeMS-A10 (unlabeled MassIVE spectra) and checkpointed on GeMS validation loss. NIST20 was used only to evaluate the frozen backbone (a linear probe on a ~6k NIST20+MoNA subset, and NIST20 similarity metrics in the authors' ablations), never for gradient updates.
> > > 
> > > GLACIER, official MassSpecGym checkpoint (coleygroup/ms-pred): trained only on MassSpecGym, whose GNPS part includes GNPS-NIST14-MATCHES and no other NIST library. It shares most hyperparameters with the authors' NIST20 config, but no NIST spectra were used in training.
> > > 
> > > ICEBERG, official MassSpecGym checkpoints (gen and inten_contr): trained only on MassSpecGym; missing collision energies were imputed by an ICEBERG model also trained only on MassSpecGym, and contrastive decoys come from PubChem.
> > > 
> > > 
> > > Can we treat these as allowed under 3538798?

> > > **Marie Killian** (2026-10-16 16:58, votes 0): Yes, all of those are allowed.

> > > **WEI ZIHE12** (2026-10-17 00:57, votes 0): Thanks a lot!!!


---

## [749209] Is using PubChem (structures and metadata) allowed as external data?

Masa.Yamashita_00 · posted 2026-10-14 10:01 · last comment None · votes 0 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749209

Hi everyone, and hosts,

I understand that the Rules allow external data in general, but I am not sure whether PubChem qualifies, so I would like to confirm before relying on it.

Specifically:


Candidate structures: Can I use PubChem compound records (SMILES / InChIKey / exact mass) to extend the candidate pool used for retrieval and ranking?

Metadata: Can I use PubChem-derived statistics (for example, the number of depositing substances or linked PubMed articles) as a prior or feature in a ranking model?

Offline use: Internet access is disabled at submission time, so I would need to upload a processed snapshot as a Kaggle Dataset and attach it to my notebook. Is this acceptable, and does the Dataset need to be public?

License: As far as I understand, NCBI places no restrictions on the use of PubChem itself, but individual data providers may claim rights over their records. Is there anything else participants should consider?

Test set: PubChem may contain the ground-truth structures of the test molecules. Is there any concern about this from the hosts' side?


Thank you in advance for any clarification.

> **Marie Killian** (2026-10-14 18:38, votes 0): Thank you for asking for clarification!
> 
> 
> Yes
> Yes, PubChem-derived statistics are permitted as ranking features. Any additional information gathered by following references in PubChem would depend on the licensing of that particular source.
> Yes, uploading PubChem data as a Kaggle Dataset for offline use is acceptable. The dataset would need to be included with a prize-eligible solution but does not need to be public during the competition.
> See the answer to 2. 
> No. PubChem is an allowed resource.

> **** (2026-10-14 17:58, votes 0): 


---

## [748882] Consolidated open questions before final selection: reproducibility of official checkpoints, TabPFN / FRIGID, PubChem counts, scorer behaviour (yes/no is enough)

WEI ZIHE12 · posted 2026-10-13 13:02 · last comment None · votes 5 · comments 22 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748882

Hello hosts,

Thank you for the detailed answers so far (748065, 745841, 742991). Below is a consolidated list of points that are still open across several threads, ordered by how much they affect solution design. A short yes/no on each is enough.

A. Reproducibility and compliance


Officially released checkpoints. You confirmed that the MassSpecGym-trained GLACIER/ICEBERG checkpoints (coleygroup/ms-pred) and DreaMS are fine. For these, is it sufficient for a winning team to deliver the exact released checkpoint, a pointer to the authors' public training code and data, and our own complete fine-tuning and inference code? Or must the team also re-run the pretraining itself? For DreaMS, does the approval refer to the self-supervised backbone (ssl_model.ckpt)?

Retraining a shared architecture. Following 748065 (1): if a team retrains a participant-shared model architecture itself on allowed data, with code it delivers, and its two selected submissions use only those retrained weights, is that sufficient? And can you confirm that the compliance review covers only the two selected submissions?


B. Specific models and data


TabPFN. Is TabPFN v2 (Prior Labs License: Apache 2.0 with an attribution requirement; pretrained on synthetic tabular tasks only) eligible as a ranking component? Separately, are TabPFN 2.5 and later eligible, given that their weights carry a non-commercial license?

FRIGID (746430, still open). Can the official FRIGID checkpoints on Zenodo (record 19685145, CC BY-NC 4.0; diffusion decoder plus MIST encoders) be used as released, or must they be retrained with the Apache-2.0 code on allowed data?

PubChem-derived counts and natural-product databases. Does the PubChem approval (741857) also cover public CID-PMID, CID-Patent and CID-SID counts used as ranking priors, not only structure subsets? Are LOTUS and NPAtlas fine as structure sources under their own open licenses, without separate approval by name?


C. Data and scoring


Scorer behaviour (748029, still open). Under first-match MRR, appending valid, distinct guesses after an unchanged rank-1 guess should never lower a row's score. Is that guaranteed in the live scorer, or are there row-level timeouts, limits or validation steps that could make a longer list score lower?

Electron-mass correction (746954). Was the correction applied to the hidden test also applied to train.parquet and to the public Enveda-180 Zenodo release, or only to the rerun test? Which ion modes and fields were affected, so that teams do not apply it twice?

Public/private split. Without disclosing class proportions: is the 31% / 69% public/private split stratified in any way, for example by novelty class?


Thank you!

> **yesterdays_rebel** (2026-11-05 10:33, votes -1): Hi @mariekillian , thank you for the rulings in this thread. To make sure our selected submissions are reproducible under them, could you confirm three specific cases?
> 
> ahmedberatozer/casmi26-training-code (https://www.kaggle.com/datasets/ahmedberatozer/casmi26-training-code, published 2026-10-19, MIT licence). It contains the training and build scripts for the public weights and tables in casmi26-v4b-models (fpnet_0 / fe_A / fe_B / fe_D, ranker_v4b, the fe_v4 feature tables), casmi26-v3-models (FPNet A+B), casmi26-fpnet-full1, casmi26-v2-pool and casmi26-pubchem-tier, trained on train.parquet and COCONUT. Its README lists known gaps: two random seeds were not recorded, some launch commands were reconstructed from recorded arguments, and a few scripts were edited after their runs, so a retrain is not bit-exact. Under your 10-27 answer ("Yes, that is sufficient"), are these weights and tables allowed in a selected submission when we use them unchanged and cite this package? (We ask because an earlier reply in 745072 described fpnet-full1 as having no published training code; this package includes 06_train_fpnet.py for it.)
> 
> dmitriigluzdov/casmi26-fold-safe-fpnet (five FPNet checkpoints). The dataset ships the training scripts (train_fpnet.py, train_fivefold.py, make_split.py, Apache-2.0) and logs; the models were trained only on the competition training spectra, using the FPNet architecture and data-access code from case 1. Are these allowed on the same basis?
> 
> One detail inside case 1: fe_D.pt is a fine-tune of the official DreaMS SSL checkpoint. That checkpoint's config names a NIST20 + MoNA set as an SSL probing set (used for monitoring, not as a training target, as far as we can read). You approved DreaMS backbones that are not NIST-derived on 10-13; does this case count as allowed?

> > **Marie Killian** (2026-11-22 03:15, votes 0): I have not fully reviewed the checkpoints listed, but the general rule is that you may use publicly shared datasets and checkpoints, provided they comply with the competition rules. Participants remain responsible for providing the necessary training code and permitted data and ensuring that the model and final solution are reproducible. Bit-identical reproducibility is not required if the solution can be reproduced within a reasonable performance delta.
> > 
> > Also, the official DreaMS checkpoint ssl_model.ckpt is allowed.

> **LeeDongHyuk** (2026-10-24 14:07, votes -1): Hi @mariekillian, adding to the question above, since it affects how many teams prepare their final selections (most top public notebooks load the same participant-shared FPNet / ranker artifacts). A yes/no per item is enough:
> 
> 
> If a team's two selected submissions contain third-party weights or intermediates whose original training/generation code is not available at the end of the competition, does that cost only prize eligibility, or can the team also lose its final leaderboard position and medal?
> Is it sufficient that the original author has published the training/generation code (for example as a public Kaggle notebook), even if the team did not re-run it and re-trained weights would not be bit-identical (seeds / GPU nondeterminism)?
> Does the "code that generates the intermediates" requirement (751373) also cover candidate tables built from approved sources (e.g. COCONUT / PubChem candidate pools shipped as public datasets)?
> If teams are removed after the final compliance check, will the final private leaderboard be re-ranked, so that the remaining teams move up and medals are recomputed accordingly?
> 
> Thank you!

> > **Marie Killian** (2026-10-27 21:28, votes 0): We reserve the right to remove submissions that are not reproducible from the leaderboard, regardless of ranking, which would affect the final leaderboard and medal eligibility.
> > Yes, that is sufficient.
> > If the candidate tables are modified in any way from the original download, you should provide code to document the steps taken.
> > Yes, the leaderboard would be updated accordingly.

> > > **Ashot Mirzoyan** (2026-11-05 05:47, votes 0): Question about the v4b artifacts from ahmedberatozer/casmi26-training-code (MIT) and the weights trained with it.
> > > 
> > > The training scripts for the Engine-1 stack are public: the DreaMS fine-tune (fe_D), the LightGBM LambdaRank ranker (ranker_v4b), the fragnet stages and the prior tables. The weights were produced earlier. After the fits, some of the scripts were edited (a helper that re-wraps an EMA checkpoint was written afterwards; the training log of the ranker is not published; some scripts were changed after the runs). The training data are only train.parquet, the public pool and public libraries, and the DreaMS starting checkpoint is the official one.
> > > 
> > > You wrote on 27.10 that published author code is enough even if nobody reruns it (answer to Q2 in 748882). Does this also cover weights whose code was edited after the run, so that the published code is no longer byte-identical to what produced the weights? If a team retrains those components itself from the published code and gets slightly different weights, is that the preferred route, or is using the author's original weights also fine?
> > > 
> > > A second question that is open in 753502 and 748065: if a team has two final submissions and only one of them meets the reproducibility requirement, does the team still count for prizes and medals?

> > > **Marie Killian** (2026-11-22 03:54, votes 0): You may use publicly shared datasets and checkpoints, provided they comply with the competition rules. Participants remain responsible for providing the necessary training code and permitted data and ensuring that the model and final solution are reproducible. Bit-identical reproducibility is not required if the solution can be reproduced within a reasonable delta.
> > > 
> > > One submission being disqualified does not automatically disqualify the other. Leaderboard position and prize eligibility will be based on eligible submissions.

> **Jusamonix** (2026-10-14 07:00, votes -1): Hi Marie or David,
> 
> Thank you for the clarifications in 748065, 748882 and 745615. Four short follow-ups for teams that are NOT claiming a prize (leaderboard and medals only). A yes/no per item is enough.
> 
> 
> Reproducibility and medals. 748065 (1) and 748882 (A-2) say a winning solution must be reproducible, so third-party weights need the original training code and permitted training data. For a team that does not claim a prize, will its final leaderboard position or medal be affected if a selected submission uses third-party weights whose training code is not public?
> 
> Scope of the final check. Does the compliance check cover only the two selected submissions (as you indicated in 748065 (3)), or all submissions? If only the selected ones, can non-selected submissions affect a team's standing?
> 
> Fine-tuned DreaMS. Is a model fine-tuned on train.parquet from the self-supervised DreaMS backbone (ssl_model.ckpt, pretrained on GeMS/MassIVE only) covered by the approval in 748882 (A-1), even if the participant who shared it has not published the fine-tuning code?
> 
> Code inside Datasets. Does Foundational Rule 6.b (public code sharing) also apply to code files inside a public Kaggle Dataset whose licence field says "Other"?
> 
> 
> Thank you!

> > **Marie Killian** (2026-10-14 18:59, votes 0): Hi @jusaburohtohyama ! Thank you for asking for clarification.
> > 
> > 
> > Third party weights that cannot be reproduced with the original training code and permitted training data are not allowed. All solutions must be reproducible to ensure fairness. We reserve the right to check all submissions and potentially remove from the competition those that do not abide by this rule.
> > We reserve the right to check any and all submissions. 
> > No, a team cannot use the fine-tuned weights unless they can provide the original training code and access to the permitted data needed to reproduce them. 
> > Use of public competition datasets and code shared by other competitors (including code files inside public Kaggle Datasets) is allowed, provided they come from permissible sources and comply with applicable licensing requirements. For pretrained model weights, the original training code and access to the permitted training data needed to reproduce them must also be available.

> > > **Jusamonix** (2026-10-17 09:02, votes 0): Hi @mariekillian,
> > > 
> > > Thank you for the clear answers. Three short follow-ups on how this will be applied at the end of the competition:
> > > 
> > > 
> > > If both of a team's two selected final submissions are reproducible, can the team's earlier, non-selected submissions that used non-reproducible weights still lead to the team being removed?
> > > 
> > > If one selected submission is reproducible and the other is not, would only the non-compliant submission be disregarded, or would the whole team be removed?
> > > 
> > > If the author of shared weights later publishes the original training code (trained only on permitted data), would those weights then be allowed?
> > > 
> > > 
> > > Thank you!

> > > **Marie Killian** (2026-10-21 16:00, votes 0): Hi @jusaburohtohyama! Hope these answers help:
> > > 1, 2. At this point in the competition, prior submissions that are not fully reproducible will not be eligible to win but will not disqualify your future submissions, provided those submissions are fully reproducible and eligible. However we reserve the right to check any and all submissions. If there is evidence that a team is knowingly using ineligible data and/or weights on unselected submissions, this may impact their eligibility.
> > > 
> > > 
> > > If the original training code and permissible training data is available for full reproducibility by the end of the competition, yes, those weights would be allowed.

> > > **Jusamonix** (2026-10-23 07:06, votes -1): Hi @mariekillian,
> > > 
> > > Thank you for the clarification. 
> > > 
> > > One follow-up: if a team's two final selected submissions are not fully reproducible, does this affect only prize eligibility, or also the team's final leaderboard ranking and medals?

> > > **Marie Killian** (2026-10-27 21:29, votes 0): We reserve the right to remove submissions that are not reproducible from the leaderboard, regardless of ranking, which would affect the final leaderboard and medal eligibility.

> **Marie Killian** (2026-10-13 20:48, votes 0): Thank you for asking for clarification! Here are answers to your questions:
> 
> A. Reproducibility and compliance
> 
> 
> For the approved MassSpecGym, GLACIER/ICEBERG, and DreaMS checkpoints, it is sufficient to deliver the released checkpoint, a reference to the authors’ original training code and permitted training data, and your own complete fine-tuning and inference code because this provides the full resources to reproduce the weights if necessary. You do not need to re-run the pretraining. 
> For DreaMS, the approval includes the self-supervised backbone provided the weights are not derived from NIST or other prohibited data.
> Yes, retraining a participant-shared model architecture on permitted data and providing the training code is sufficient. Alternatively, existing third-party weights may be used if the original training code and permitted training data needed to reproduce them are provided.
> Please note that we reserve the right to check any and all submissions.
> 
> B. Specific models and data
> 
> 
> Yes, weights from TabPFN v2 and TabPFN 2.5 and later are eligible under their non-commercial licenses provided you include a reference to the authors’ original training code and permitted training data.
> Yes, the official FRIGID checkpoints are allowed with a reference to the authors’ public training code and data.
> Yes, the PubChem approval extends to publicly available CID-PMID, CID-Patent, and CID-SID counts used as ranking features, subject to any applicable source  licensing requirements. LOTUS and NPAtlas are also acceptable as structure sources under their respective open licenses.
> 
> C. Data and scoring
> 
> 
> The live scorer uses first-match MRR and is identical to the published scorer (casmi-mean-reciprocal-rank v13). Adding valid, distinct guesses after an unchanged rank-1 guess will not lower that row’s MRR score, provided the submission passes validation and is scored successfully.
> The electron-mass correction was applied only to the hidden test set (not the Enveda-180 data in train.parquet or the Enveda-180 Zenodo release). To apply the same correction to those datasets, subtract 0.000548 Da from positive-mode m/z values. 
> We are not revealing details of the public/private split, but participants should expect members of all three classes in both sets.

> > **WEI ZIHE12** (2026-10-14 07:02, votes 0): Many thanks!!!

> > **WEI ZIHE12** (2026-10-14 08:03, votes 0): Follow-up on the PubChem counts approval in this thread. Thank you for confirming that CID-PMID, CID-Patent and CID-SID counts are allowed as ranking features. To make sure we stay within "applicable source licensing requirements": the CID-PMID and CID-Patent files aggregate links from several upstream sources (PubChem depositors, MeSH, publishers, Google Patents under CC BY 4.0, and other depositors whose terms are not stated individually). We plan to use only per-compound counts (the number of linked PMIDs or patents per CID), computed once from the public PubChem FTP files, and to include only a table of these counts in a private Kaggle dataset read by our notebook. The table would contain no PMIDs, no patent numbers and no article or patent content, and our write-up would credit PubChem/NCBI and Google Patents. Is this acceptable for prize eligibility, or should we restrict the counts to particular link sources?

> > > **Marie Killian** (2026-10-14 18:32, votes 0): Per compound counts calculated from publicly available PubChem data are permitted. Any information gathered by following references in PubChem would depend on the licensing of that particular source.

> > > **** (2026-10-15 02:41, votes 0): 

> > > **WEI ZIHE12** (2026-10-15 02:42, votes 0): Thank you!!!

> > **WEI ZIHE12** (2026-10-14 08:09, votes 0): Also, are public leaderboard scores rounded or truncated to three decimals?

> > **WEI ZIHE12** (2026-10-30 14:06, votes 0): Hi, thank you again for the clarifications in this thread. A few more questions:
> > 
> > 
> > Test-time adaptation. R-3544964 (thread 752297) allows automated, unsupervised processing across test spectra at inference time. Does this also cover updating embeddings or model weights at inference time using only the test spectra themselves, with no labels and no external information about the test set?
> > 
> > Final selections. We have the same question as thread 753502, which has no answer yet: if only one of a team's two selected submissions is reproducible, is the team ranked by its best compliant selection, or is the whole entry removed?
> > 
> > BMDMS-NP. BMDMS-NP is a public MS/MS library of 2,739 commercially available plant natural products, about 289,000 spectra (https://github.com/chalbori/bmdms-np ; Phytochemistry 2020, https://doi.org/10.1016/j.phytochem.2020.112427). The repository's code is AGPL-3.0, but no licence is stated for the spectral data. May it be used as external training or reference data, with citation?
> > 
> > Retraining with another competitor's public training code. Another competitor has published MIT-licensed training code as a public Kaggle Dataset. If we retrain all weights ourselves with that code, run only on permitted data, keep the complete training logs, seeds and configs, and publish our modified version of the code with the original MIT notice, does this satisfy R-3538174 ("the training code actually used") and R-3545813 ("retrain equivalent models with your own published code and permitted data")?
> > 
> > 
> > Thank you!

> **** (2026-11-05 05:45, votes 0): 

> **** (2026-11-02 15:48, votes 0): 


---

## [748799] Is a model pretrained only on public MassIVE/GNPS data allowed if its authors monitored a NIST20 probe during pretraining?

HIDEYO CHIBA · posted 2026-10-13 05:00 · last comment None · votes 0 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748799

Hi organizers, a quick eligibility question about Discussion 744470 (NIST-trained solutions are disqualified).

We are considering the self-supervised DreaMS backbone (Bushuiev et al., Nat. Biotechnol. 2025; weights on Zenodo 10997887, CC BY 4.0). Its pretraining data is GeMS only (public MassIVE/GNPS LC-MS/MS files). We would not use any of the released fine-tuned heads, since some of those were fine-tuned on NIST20/MoNA, and we would fine-tune only on train.parquet / MassSpecGym.

One detail: during pretraining, the authors' code logged a validation metric computed by a separate linear probe trained on a NIST20+MoNA subset. The backbone itself received no gradients from NIST data (the probe ran under torch.no_grad), but the released checkpoint might have been chosen partly by looking at that metric.

Would using this self-supervised backbone be considered "using NIST" under the rule? Thank you!

> **David Healey** (2026-10-13 07:43, votes 0): If the model weights aren't a derivative of NIST then they are not in violation of the nist license so should be fine.

> > **HIDEYO CHIBA** (2026-10-13 07:57, votes 0): Thank you very much, David, for the quick and clear answer!
> > 
> > Just to confirm our understanding: we will use only the self-supervised DreaMS backbone (ssl_model.ckpt, pretrained on GeMS / public MassIVE data), which is not derived from NIST. We will not use any of the released fine-tuned heads, since some of those may have been trained on NIST20. Any further training on our side will use only the competition data and other permitted sources.
> > 
> > Thanks again for clarifying, and for hosting this competition!


---

## [748552] Are the four approved sources meant to extend coverage beyond PubChem?

Marco Pereira · posted 2026-10-12 13:56 · last comment None · votes -2 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748552

THE QUESTION, IN ONE LINE
Do the four sources that were approved by name — COCONUT, PubChemLite, ChEBI and LIPID MAPS — contain any molecule that is NOT already in PubChem? If the intent was to extend coverage beyond PubChem, the released data does not allow it.

WHAT WE MEASURED (and how)
We measured, against our local instrument (a sample of 2,000 identity+scaffold-disjoint queries), how many ground truths each source contains that are NOT already in PubChem:

source    % unique truths vs PubChem  note
COCONUT 10-2024 (already in our pool)    0.1000% (2 of 2,000)    already integrated · +0 truths
PubChemLite    0   already integrated · +0
ChEBI    0 (0.0004% on the scorer_key ruler) not separable on disk
LIPID MAPS    0 (0.0022% in train + visible test) +33 candidates, +0.004%
UNION of the four (dedup by InChIKey)    0.1000% — TWO molecules marginal = 0.001 of MRR
⇒ The union reaches 90.55% coverage; PubChem ALONE already gives 90.45%. On the scorer_key, both give exactly 89.48% — the union adds nothing.

And no single source pays for itself: running the pipeline with one source only — COCONUT 0.1065 · PubChemLite 0.1040 · LIPID MAPS 0.0140 · ChEBI 0.0000 — all of them below our own pool (0.1480). So not even substitution is justified.

Our reading: the approved sources are, in practice, PubChem re-indexed (95.19–99.99%). They cannot contain what PubChem does not have — and that is precisely what we would need.

WHY THIS MATTERS FOR THE COMPETITION
We measured where the answers are and where we reach:

the ground truth sits in the PubChem formula bucket 89.85% of the time;
our pool reaches 13.90% of queries;
and 75.35% of the truths that sit inside the bucket fall outside what we deliver.
⇒ Roughly 11% of the answers are NOT in PubChem. That fraction is what none of the four sources can reach — the most the union adds is 2 molecules out of 2,000.

THE REQUEST, AND IT IS NARROW
A structure collection that is largely ABSENT from PubChem — or, if that is not possible, confirmation that the competition dataset was designed so that the answer IS in PubChem, so that we stop looking for coverage outside it and focus on what exists.

Two natural candidates, if it helps: LOTUS (v11) and NP Atlas — we measured them without using them in any kernel, and they add 0.0435% and 0.0007% respectively on the train+visible-test ruler (+940 and +65 candidates). Small, but it is the only direction with a measured marginal gain.

And the compliance question, which matters most: is using a collection not approved by name subject to the same compliance rules already answered in 741359, 744338 and 744556? If it is, we would rather have the answer than the assumption.

WHAT WE ARE NOT ASKING
we are not asking for hidden-test data, nor for anything that reveals the private split;
we are not asking for a rule exception — if the answer is "there is no complementary collection", that is a useful answer and we will stop this line of investigation;
we are not asking for a deadline — the competition is long and we know there are other questions in the queue.
WHAT WE WILL DO WITH THE ANSWER
"There is no complementary collection" ⇒ we close the coverage line and turn our attention to what exists (an answer that saves weeks);
"Here is collection X" ⇒ we audit provenance from inside the artifact (our usual practice: manifest/hashes against names already approved), measure the marginal coverage before integrating, and only then build;
"The answer is in PubChem by design" ⇒ we change direction and treat the bottleneck as ordering/ambiguity, with a corrected ruler.
Thank you for your time — and for the work on "Rerun test dataset updated" and on RemoveStereochemistry, which we verified and which did not cost us any score.

> **Marie Killian** (2026-10-13 19:56, votes 1): Competitors are not limited to the external datasets that have been explicitly approved by name. Other publicly available datasets may be used, provided they comply with the competition’s external-data rules and applicable licensing requirements.
> 
> By definition, class 3 structures are not in PubChem at all and must be predicted de novo.

> **Marco Pereira** (2026-10-14 11:45, votes 0): Thank you — that answers our question, and it closes a line we had been pursuing for three weeks.
> 
> We had asked whether the four sources named in the approved list were meant to extend coverage beyond PubChem. Your answer is that the list is not a ceiling: "Competitors are not limited to the external datasets that have been explicitly approved by name."
> 
> We then did the measurement your answer made possible, and it is worth reporting back, because the result is about the DATA and not about the rules.
> 
> We measured eight publicly available structure collections (LOTUS v11, NP Atlas, COCONUT, PubChemLite, ChEBI, LIPID MAPS, HMDB, MassSpecGym) for how much of each is genuinely absent from PubChem, and how many evaluation answers each contributes that PubChem alone does not:


---

## [748540] COCONUT natural products with Morgan + MACCS fingerprints (no pickle)

Aryan Awasthi · posted 2026-10-12 12:59 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748540

I’ve shared 436k COCONUT 2.0 natural products, sorted by mass, with precomputed Morgan-2048 + MACCS fingerprints in plain Parquet/NumPy, so there’s no pickle to load and no RDKit needed to use them. The description has a 10 ppm window example and code to add the training structures yourself (they can’t be redistributed).

Dataset: https://www.kaggle.com/datasets/aryanawasthiteykik/casmi26-coconut-morgan-maccs-fingerprints
It matches the outputs of my spectrum→fingerprint model: https://www.kaggle.com/datasets/aryanawasthiteykik/casmi26-spectrum-to-fingerprint-mlp

Credit to @prvsiyan 's COCONUT candidates dataset and to the COCONUT team. Feedback welcome.


---

## [748524] Validation stragegy

Bull · posted 2026-10-12 12:07 · last comment None · votes 23 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748524

The public LB covers only about 130 molecules (estimated), so a single molecule moving from "outside the top 25" to "rank 1" shifts the score by about 0.008. For that reason, we decide what to adopt using local validation built from the training data.

However, the class shares in the test set are not disclosed in this competition, which makes it hard to make local validation resemble the test. At first, our local estimate came out as much as 0.16 higher than the LB. Below we share our current approach and what we learned along the way. We'd love to hear how you validate, too.

Note that our candidates come from COCONUT and the training-data structures (we don't use PubChem).

Validation data
We hold out 1,250 structures from training, together with all of their spectra in every library. We decide whether two structures are the same using the first block of the InChIKey, as the evaluation metric does.




Structures
How they are chosen
Why




250
All structures in enveda-np-examples
Closest to the test (natural products measured on timsTOF)


600
From the other natural-product libraries, limited to structures that are in COCONUT and not in MassSpecGym
Test class 2 molecules are in COCONUT or PubChem, so we match that. Also lets us evaluate models trained on MassSpecGym fairly (see below)


400
From the other natural-product libraries, structures not in COCONUT
Simulates molecules that our candidates cannot find




From each structure we draw a few spectra and treat them as one test molecule. The number of spectra follows the test's "spectra per molecule" distribution, and adducts are limited to the 10 types that appear in the test. We draw 5 times per structure (with a single draw, results varied by about ±0.01).

From every structure we simulate all three classes by changing what we remove.




Class
Removed from the library
Removed from the candidates




1
The true structure's spectra in the library we drew from
Nothing


2
All spectra of the true structure
Nothing


3
All spectra of structures similar to the truth (Tanimoto ≥ 0.7)
Structures similar to the truth



Matching the LB
Without knowing the test class shares, the LB estimate ranges from 0.30 to 0.60 depending on the assumption.

So we estimate the shares from the LB scores of several submissions, as follows.




Class
Share




Class 1
~28%


Class 2
~20%


Class 3
~52%



In our first submission after weighting local scores by these shares, the estimate was 0.334 and the LB was 0.322.

What we watch out for

We compare two settings by their score difference on the same validation molecules. We check whether the difference is just chance with a bootstrap that resamples structures. If the 95% interval crosses 0, we treat the two as no different.
Changes that retrain a model are trained several times with different random seeds and compared on the average. Changing only the seed moved class 2 MRR by about 0.02. With one run per side, differences below 0.02 can't be trusted.
Models trained on MassSpecGym (ICEBERG, etc.) are evaluated only on structures not in MassSpecGym. Test class 2 and 3 molecules have no public spectra, so they should not be in MassSpecGym either. Many of our validation structures, on the other hand, are in MassSpecGym, and evaluating on them makes the model look better by however much it has memorized the answers. In fact, re-ranking candidates with ICEBERG gave +0.02 on class 2 overall, but about 0 when measured only on structures not in MassSpecGym.
We don't adopt improvements that depend on molecule types whose share in the test is unknown based on local results alone. For example, inserting PubChem candidates at fixed ranks (5th, 10th, etc.) gave +0.01 to +0.02 locally, but the LB dropped from 0.295 to 0.288. Locally we had assumed that a fair number of test molecules exist only in PubChem, but there appear to be almost none. Only the harm remained: the inserted candidates pushed the correct answer down the ranking.

> **Aryan Awasthi** (2026-10-14 18:40, votes 3): Thanks for sharing this, very close to what I ended up with. Two things that changed my decisions:
> 
> 
> Split by “has public spectra”, not just by library. I use two splits where the answer is reachable only through PubChem (~5k–10k candidates per molecule, answers removed from the training-structure tier):
> 
> S1: the 250 enveda-np-examples structures (all have public spectra elsewhere)
> S2: 490 held-out enveda-180 structures with no public spectra (class-2-like)
> 
> They disagree sharply on priors: ranked by PubChem popularity alone, the answer is #1 for 67% of S1 but ~0% of S2. A popularity prior added +0.50 MRR on S1 but only +0.075 on the LB. Since then I only accept a change if it helps S2.
> 
> 
> Ranking gains transfer to the LB at a much smaller size. With a LambdaRank ranker, in-silico fragmentation (1–2 bond cuts, explained intensity) lifted S2 from 0.502 to 0.627 and analog features to 0.660. On the LB the same steps were +0.03 to +0.04. The direction matched every time, the size never did, which fits your point that coverage and class mix dominate.
> 
> Your class-share estimate (~28/20/52) is interesting. Did you fit it with a fixed per-class MRR from CV, or jointly? My own estimate from cosine-only runs put class 1 lower (~16%), but I didn’t control for adduct mix.
> 
> Notebook with the S1/S2 numbers and the v2→v3 model comparison: https://www.kaggle.com/code/aryanawasthiteykik/casmi26-gpu-fingerprint-fragmentation-ranker

> **Knight Fork** (2026-12-06 01:24, votes 0): Thank you for writing this up in such detail — the three-way validation split and the seed-noise warning are exactly the parts most write-ups skip.
> 
> One question on the class-share estimation: did you fit the shares using per-class MRR from a single submission, and how sensitive is the fitted share to which submission you use? If two different submissions imply materially different shares, do you average them, or take the more conservative weighting for model selection? I ask because with only ~130 molecules on the public LB, a small change in per-class MRR could shift the fitted shares a lot, and the weighting then decides which local improvements look real.
> 
> Relatedly, do you also bootstrap the share estimate itself, or only the score differences between settings?

> **Bianco Chiu** (2026-10-15 08:34, votes 0): Thanks for sharing. I wonder how to estimate the number of molecules in public lb?


---

## [748363] Licence clarification for CC-BY-NC-SA external datasets

Zaid Wali · posted 2026-10-11 17:48 · last comment None · votes 2 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748363

Several widely used public datasets for this competition are licensed CC-BY-NC-SA-4.0 (non-commercial, share-alike), and others list "other" or no licence. Rule 6a requires external data to be "publicly available and equally accessible to use by all Participants of the Competition for purposes of the competition at no cost," and rule 5a.3 exempts incompatible-licence data from the winner's open-source grant. Could the host confirm whether CC-BY-NC-SA-4.0 datasets, and datasets with "other" or unspecified licences that are freely downloadable on Kaggle, count as compliant external data for prize-eligible submissions?

> **David Healey** (2026-10-13 07:46, votes 0): Those should be fine but feel free to ask about specific instances.  For external data we're mostly worried about datasets with very restrictive redistribution licenses, like NIST


---

## [748357] Rule 2.4.b: does a model trained on MassSpecGym (MIT) count as redistribution of competition data?

Truthseeking · posted 2026-10-11 17:28 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748357

Hello organisers,

Rule 2.4.b prohibits redistributing Competition Data to non-participants. Could you confirm in writing whether the following are permitted in a prize-eligible, open-source (MIT) winning solution:

A model or retrieval library trained on MassSpecGym (MIT, Bushuiev et al. 2024) and on public spectral libraries with licences CC BY 4.0 or CC0 (MoNA, Zenodo 11193898 "GNPS cleaned", record-level MassBank records under CC BY 4.0), with attribution.
A model trained on the Competition Data (train.parquet) and released with the solution.
We are not redistributing the Competition Data or the test set; the question is whether the trained artefacts and the rebuilt public-source library fall within the rules.

Thank you.

> **David Healey** (2026-10-13 07:47, votes 0): Yes those are all fine.


---

## [748270] Table: which datasets, data and models can be used (host answers)

Nebou Rocket · posted 2026-10-11 10:16 · last comment None · votes 19 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748270

I summarized which datasets, data and models can be used, in a table. Each row quotes the host's reply in the linked thread.




Dataset / data / model
Can use?
Host reply
Thread




train.parquet and models trained on it
Yes
"can be treated effectively as open-source and any model trained on it is fine, redistributed artifacts are fine"
745841


Datasets that are non-commercial only because they come from train.parquet
Yes
"any datasets that are only noncommercial by inheriting from train.parquet are fine to use"
745072


MassSpecGym and models trained on it
Yes
"we consider MassSpecGym and models trained on it and released with permissive licenses as fair game"
742991


GLACIER / ICEBERG (MassSpecGym-trained)
Yes
"MassSpecGym is allowed, so is GLACIER" / "GLACIER/ICEBERG, DreaMS and ChEBI/LIPID MAPS are all fine"
744338, 745841


DreaMS
Yes
"DreaMS weights are allowed"
745604


ChEBI / LIPID MAPS
Yes
"GLACIER/ICEBERG, DreaMS and ChEBI/LIPID MAPS are all fine"
745841


CFM-ID 4
Yes
"CFM ID 4 is fine"
743774


Newer GNPS / MassBank / MoNA releases
Yes
"Newer releases of public datasets are fine to use and CC BY-SA records are acceptable"
745228


GNPS-NIST14-MATCHES
Yes
"Allowed for library matching and training"
745832


Enveda-180 Zenodo release
Yes
"Data in the Zenodo release of Enveda-180 are fine to use"
745148


PubChem
Yes
"PubChem structures for retrieval are acceptable" / "submitting subsets of PubChem is fine"
741857


COCONUT
Yes
"the large molecule libraries like PubChem and COCONUT that are generally treated as open source" are fine
745072


NIST (and models trained on it)
No
"any solution using or trained on NIST will be disqualified"
744470


Newly created NIST-derived datasets
No
"NIST would consider any newly created such datasets to be derivatives and in violation of their license"
745832


---

## [748068] The public notebooks' 0.43+ LB has never been validated by CV

Bull · posted 2026-10-10 13:23 · last comment None · votes 14 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748068

The public notebooks' 0.43+ LB has never been validated by CV
The public notebooks have climbed from 0.373 to 0.436 on the LB. But none of that gain has been confirmed by cross-validation (CV).

Ahmed Berat Özer's early versions do describe out-of-fold validation. The components added after them show no CV record: two-engine fusion, the popularity prior, PubChem candidate promotion, dropping ICEBERG, tail backfilling and more. Each of them was accepted or rejected on the public LB score alone. We read about ten of the main notebooks and found no exception.

The public LB alone cannot tell improvement from chance
Without CV, the public LB is the only yardstick. Yet it scores only a part of the test set: about 130 molecules, by participants' estimates.

With only 130 molecules, one molecule moving from "outside the top 25" to "rank 1" raises the score by about 0.008. That is the typical size of a single step in the public notebooks. On the LB alone, "+0.008" cannot be told apart from "one more molecule happened to hit."

The training data, by contrast, supports far more validation data. In our CV, we hold out 425 structures from the training data for cross-validation, plus a separate set of 170 structures kept back for a final check. We draw spectra three times per structure, giving about 2,900 queries. These are simulated queries, under different conditions from the real test. Still, we have more than 3x the public LB's molecules by structure count, and more than 20x by query count.





Public LB
Our CV




Molecules (structures)
~130 (estimated)
425 + 170 for a final check


Queries
~130
~2,900


Score change from one structure hit/miss
~0.008
~0.002


Which molecules changed rank
Unknown (only a total score)
Known (with confidence intervals)



So the public lineage has picked its improvements by looking only at a 130-molecule LB, when this much data was available.

On top of that, many people submit slightly different versions, and whichever scores highest becomes the next starting point. Repeat this, and gains that came from luck pile up unchecked. Those gains will vanish on the private LB, which scores the remaining molecules.

What is already happening

The same component has been judged both ways. ICEBERG (a component that re-ranks candidates using predicted spectra) was adopted in an earlier version as "+0.013." A later version dropped it after a single comparison: "with ICEBERG 0.402, without 0.417." Nobody has checked which result is right.
Thresholds have no stated basis. The only justification given for the rel > 250 condition, which promotes a PubChem candidate to rank 1, is the comment # Skomuro LB 0.403 Rule.
The pipeline cannot be validated as built. The fingerprint model fpnet_full1 was trained on all of the training data. As a result, this pipeline as it stands cannot be validated on held-out training data.

Conclusion
The public notebooks' 0.43+ is a number built up without CV support, relying only on a 130-molecule public LB. It may contain lucky upward swings.

Choosing this lineage as-is for a final submission risks a large drop in rank on the private LB.

> **Aryan Awasthi** (2026-10-11 19:36, votes 1): Agree, and here’s a concrete case. On my CV a PubChem popularity prior lifted class-2/3 MRR from 0.11 to 0.61 (+0.50); on the public LB the same prior, same model and candidates, is worth +0.075 (0.146 → 0.221). Real, but far smaller.
> 
> The cause is the validation molecules themselves. By popularity alone, the answer is #1 in its 10 ppm PubChem window for 67% of enveda-np-examples molecules, but for ~0% of enveda-180 molecules that have no public spectra (top 25: 99% vs 0.7%). Class-2 molecules have no public spectra by definition, so any CV built from library molecules will overrate priors like this.
> 
> Notebooks:
> 
> 
> Validation set: https://www.kaggle.com/code/aryanawasthiteykik/casmi26-validation-that-behaves-like-the-test
> Popularity trap: https://www.kaggle.com/code/aryanawasthiteykik/casmi26-the-popularity-prior-trap


---

## [748065] Prize eligibility: shared model datasets without published training code (yes/no needed)

Fasil · posted 2026-10-10 13:08 · last comment None · votes 5 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748065

Hello hosts,

Many public notebooks, including most of those above about 0.40 on the public leaderboard, load pretrained artifacts from participant-shared Kaggle datasets. Examples: ahmedberatozer/casmi26-v4b-models, casmi26-v3-models, casmi26-fpnet-full1 and casmi26-v2-pool, and prvsiyan/casmi26-fp-models-v2. These datasets are labelled "Other" (described as non-commercial) or CC BY-NC-SA, and for some of the weights the training code has not been published.

The rules ask winners to deliver training code and to license their solution under an OSI-approved licence. The welcome post says that solutions built on data or tools that cannot be commercially licensed will not be eligible to win. On 5 October you confirmed that models trained on train.parquet, and redistributed artifacts of them, are fine.

Could you please confirm three points, so that teams can plan their final selections?

(1) Is a solution that loads such third-party weights as-is prize-eligible if the team cannot deliver the code that trained them? Or must every model used at inference be retrained with code the winner can deliver?

(2) Does a "non-commercial" or CC BY-NC-SA label on a participant-shared dataset, derived only from train.parquet and public databases, make a solution that uses it ineligible?

(3) Does the final compliance check apply only to a team's two selected submissions, or to all of its submissions?

A short yes or no on each would settle a question raised in several threads (745072, 745841). Thank you.

> **David Healey** (2026-10-13 07:53, votes 0): No, for now any winning solution needs to be able to be reproducible. If there's no way to retrain the weights can be retrained on allowed datasets, or to that would be a problem. 
> 
> No, solutions derived from open source datasets even with NC, are fine to use. 
> 
> I believe the compliance check only applies to the selected submissions, but will clarify if otherwise

> > **Elazar fuchs** (2026-11-04 10:43, votes -1): Thanks David! Two short follow-ups so teams can plan their final selections:
> > 
> > 
> > If only one of a team's two selected submissions is reproducible (every weight retrainable on allowed data with training code the team delivers), is the team still considered for a prize on that submission's private score?
> > If a solution uses another participant's public MIT-licensed inference code, but retrains every weight itself on allowed data with its own delivered training code, does that count as reproducible?
> > A yes/no on each would be very helpful.

> > > **David Healey** (2026-11-04 22:18, votes 0): I believe so, unless kaggles rules say otherwise
> > > Yes


---

## [748029] Adding valid guesses at ranks 2–25 lowers the public score?

Antriksh Arya · posted 2026-10-10 10:13 · last comment None · votes 4 · comments 5 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748029

Hi, I am seeing something I can’t explain with the published metric (v14, first-match MRR).

With the same notebook and the identical rank-1 guess for every molecule (we assert this in the notebook):

rank 1 only (1 guess per molecule): 0.426
rank 1 + our original ranks 2–25: 0.426
rank 1 + different valid ranks 2–25 (RDKit-parseable, neutral, single-fragment, ≤25 guesses): 0.388–0.397 (three separate variants)

Since only the first correct guess should count, extra guesses after rank 1 shouldn’t be able to lower the score. Is there anything in the live scorer (timeouts, per-row limits, guess validation) that could make a row score 0 when more or different guesses are present? This looks related to the “filler guesses poison a row” report in discussion 742265.

Thanks!

> **Aryan Awasthi** (2026-10-14 18:43, votes 0): From the metric source (the scoring function in the competition’s metric notebook): each row’s guesses are canonicalised (stereo removed, tautomer-canonical InChIKey first block) and the loop stops at the first match, scoring 1/rank. So appending guesses after your existing ones can never lower that row’s score. Inserting them before the answer can.
> 
> If your score dropped, two common causes:
> 
> 1) The new guesses moved the answer down. Check whether you appended or merged/re-sorted.
> 2) Run-to-run noise. The GPU stages in the public pipelines aren’t bit-reproducible. I’ve seen identical code score 0.437 and 0.440. With ~130 public molecules, one molecule changing rank moves the score by ~0.008.
> 
> A quick check: diff the two submission.csv files and compare, for each molecule, the position of its old top-1 in the new list.

> > **Antriksh Arya** (2026-10-14 18:50, votes 1): yeah, thanks I figured it out later, this public test set is a bit weird with only about 132 public molecules and almost half of it are novel architectures

> > > **Aryan Awasthi** (2026-10-14 19:20, votes 0): That matches what others are estimating. Bull’s CV-fitted class shares in the “Validation strategy” thread put class 3 at ~52%, so “almost half novel” is consistent. It also explains why re-ranking gains look big offline and tiny on the LB.
> > > 
> > > Out of curiosity, are you attacking the novel ones with candidate generation (beyond PubChem/COCONUT), or still within the existing pools? On my side, an independent fingerprint+ranker engine merged by RRF only moved things +0.001, so I suspect the remaining headroom is mostly in class 3.

> > > **Antriksh Arya** (2026-10-14 20:00, votes 1): yeah its is in class 3, reranking can get you gains but only through rule based reranking and even then the ceiling is low.
> > > for class 3 you will have to generate candidate and that's the toughest part because you get so less hits on the LB

> > > **Aryan Awasthi** (2026-10-14 20:03, votes 0): yeah makes sense, that’s exactly what I’m seeing too. big gains offline, almost nothing on the LB 
> > > 
> > > I’m thinking of trying generation from analogs instead of de novo. Take the closest library hits (usually same scaffold, different side chain), tweak them a bit (add/remove CH2, OH, sugar etc.) and only keep the ones that match the formula. Then rank them normally.
> > > 
> > > did you try any de novo generators? or is the hit rate too low to be worth the runtime?


---

## [746954] FYI: Rerun test dataset has been updated

inversion · posted 2026-10-07 23:49 · last comment None · votes 9 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746954

The rerun test data has been updated to  fix a tiny (mass of an electron) error in some of peak masses. A rerun of all submissions will begin shortly, and published tomorrow. (No action needed from competitors.)


---

## [746878] Metric Update (RemoveStereochemistry)

inversion · posted 2026-10-07 21:32 · last comment None · votes 6 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746878

The metric has been updated to RemoveStereochemistry. This will be applied retroactively within the next 12 hours, as well as to all future submissions.


---

## [746478] Telling agents about the competition seems to harm their effort/performance/focus.

Luck^2 · posted 2026-10-07 08:00 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746478

I notice that when I compile info for my agents on a competition they very quickly find the public notebooks and try to proceed form that, rather than build on the approaches I ask em to start out with, breaking continuity & dare I anthropomorphise: breaks morale for them.

how do you handle this issue

This is more a general kaggle experience rather than something particular to this competition.


---

## [746430] FRIGID checkpoints are CC BY-NC: OK to use, or do we need to retrain?

Alpha223 · posted 2026-10-07 04:45 · last comment None · votes 3 · comments 10 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746430

Hi David / Enveda team,

Quick licensing question about one specific model, following up on your answer in 742991 (models trained on MassSpecGym and released under permissive licenses are fair game).

FRIGID from the Coley group (github.com/coleygroup/FRIGID) generates candidate structures from a spectrum: a MIST encoder predicts a fingerprint, and a diffusion decoder writes molecules from that fingerprint plus the formula. The code is Apache-2.0, and as far as we can tell everything was trained on public data only (MassSpecGym and NPLIB1, no NIST or METLIN). The catch is that the pretrained checkpoints on Zenodo (record 19685145, which contains the decoder and the MIST encoders) are released under CC BY-NC 4.0.

So two questions:


Can a prize-eligible solution use these checkpoints as they are released, even though the weights themselves carry a non-commercial license?
If not, is it fine to retrain the models ourselves with the Apache-2.0 code on allowed data (MassSpecGym, train.parquet, public structure databases like PubChem / COCONUT) and use our own weights under a permissive license instead?

Asking before we build anything on it, since you mentioned before that the final compliance check can remove teams from the leaderboard.

Thanks!

> **Marie Killian** (2026-10-13 20:02, votes 1): Yes, the official FRIGID checkpoints are allowed for prize-eligible solutions. Teams do not need to retrain the models themselves, but must provide the original training code and access to the permitted training data needed to reproduce the weights.

> **Mike Mordetsky** (2026-11-22 10:33, votes 0): Follow-up on the checkpoint answer above. Several public notebooks use a small reranker whose weights were trained by another participant on the competition train set and public structure databases, and shared as a public Kaggle dataset under CC BY-NC-SA 4.0 with the training script included (taeyangg4/casmi26-fr3to25-clean). Is a prize-eligible solution allowed to load those weights unchanged, on the same terms as the FRIGID checkpoints: we provide the training script and the permitted data needed to reproduce them? The training script is included; three of its derived input files are not published at this time. Thank you.

> > **Marie Killian** (2026-11-23 17:16, votes 0): If you provide the training script and the permitted data needed to reproduce them, then you can use the weights unchanged. Just note that you remain responsible for the third party weights you use.

> **Truthseeking** (2026-10-15 11:36, votes 0): MS-GPT MIST encoder: do FRIGID checkpoint terms cover third-party mirrors?
> 
> Question on the FRIGID checkpoint terms: the MS-GPT project (github.com/VIKI623/MS-GPT) redistributes MIST spectrum encoders that originate from the FRIGID checkpoint release. Do the FRIGID checkpoint terms in your reply extend to redistributed copies of those checkpoints in third-party mirrors, or only to the official release? We are proceeding under the conservative reading (CC BY-NC 4.0 with disclosed provenance) unless you say otherwise.

> > **Marie Killian** (2026-10-16 16:55, votes 0): The previous statement was only about the official FRIGID release. But if these third-party mirrors comply with the licensing rules and you can provide the original training code and permitted training data to fully reproduce them, they would be permitted to be used.

> **Truthseeking** (2026-10-13 07:23, votes 0): Hello, a question on Rule 2.5.a.3 for the FRIGID checkpoints discussed in this thread.
> Rule 2.5.a.3 says that pretrained models with an incompatible licence need no open-source grant when they are “used to generate your winning solution”. FRIGID’s checkpoints on Zenodo (record 19685145) are CC BY-NC 4.0, and its code is Apache-2.0.
> Does 2.5.a.3 cover those checkpoints if a solution loads them at inference but does not redistribute the weights? And does it still cover them if the submission contains only the model’s outputs?
> We are asking before deciding whether to build on them.

> **Odim David Emeka** (2026-10-12 22:34, votes 0): Following up on this question: we’d also like a host ruling on whether model checkpoints released under CC BY-NC 4.0 (e.g. FRIGID from the Coley group) count as “released with permissive licenses” for prize-eligible submissions. If not, is training from the published code with our own data acceptable? Thank you!

> **Patrick Chan** (2026-10-07 09:18, votes 0): One more check for your question: is NPLIB1 itself NIST-derived? The question asserts "no NIST or METLIN", but NPLIB1 is the CANOPUS natural-product library — worth confirming its provenance, since NIST-derived training data is NOT allowed?

> > **Alpha223** (2026-10-07 14:38, votes 0): Thanks Patrick, both fair points.
> > 
> > On NPLIB1: I checked the MIST repo (Coley group), which is where the dataset was assembled. It describes NPLIB1 (originally "canopus_train") as public data extracted from GNPS, prepared for the 2021 CANOPUS paper. NIST only shows up there for a separate dataset (CSI2022), which isn't the one in question. So as far as I can tell NPLIB1 is GNPS-only, but happy to be corrected if anyone has seen otherwise.
> > 
> > On the licence, I agree it could be read either way, which is why I'd rather have an explicit answer. @David, since ChEBI/LIPID MAPS were confirmed fine in 745841, could you say whether the same applies to the CC BY-NC FRIGID checkpoints, or whether we should retrain them from the Apache-2.0 code?

> **Patrick Chan** (2026-10-07 09:14, votes 0): The competition's own data is CC BY-NC 4.0, so the whole challenge is a non-commercial context. CC BY-NC 4.0 weights permit non-commercial use — so using them inside this competition is arguably consistent with their licence, not a violation. But the hosts' earlier guidance ("models trained on MassSpecGym and released under permissive licences are fair game") points the other way: they singled out permissive, and CC BY-NC is not permissive. Can the host help confirm above?


---

## [746302] What Do You Think the Maximum Achievable Score Will Be?

Zorojuro · posted 2026-10-06 19:14 · last comment None · votes 4 · comments 11 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746302

Hey guys i hope ur doing well , What do you think the maximum achievable scorewill be in this competition?
I’m curious what people think the practical ceiling for the leaderboard might be

> **Kamil Machalica** (2026-12-08 14:05, votes 1): <0.5. I think ppl overfit to reranking highly and we will see huge shuffle.

> **Zhenyu Zhang** (2026-11-09 12:13, votes 1): maybe 0.55-0.65，it depends on the proportion of the class3.

> **MarvinTMB** (2026-10-09 05:28, votes 5): My analytical estimate is around 0.76,with a more realistic maximum probably around 0.55

> > **Shehab Alshehabi** (2026-10-09 10:40, votes 3): Congratulations on topping the leaderboard! Can I ask how you came up with your analytical estimate? Did you break it down by class?

> > > **MarvinTMB** (2026-10-09 19:17, votes 1): Thank you. I broke it down by class and did some extrapolations from my model's accuracies.

> > > **MarvinTMB** (2026-11-09 02:48, votes 0): Haha how the turn tables have turned. Looks like you're on track to prove my estimate wrong!

> > > **Arun Kaarthikeyan** (2026-11-09 12:16, votes 0): hey was your most gain in retrieval, ranking or generation?

> > > **Shehab Alshehabi** (2026-11-09 16:21, votes 0): Haha. I'm certainly giving it my best effort!
> > > 
> > > Welcome back to the competition and good luck! I was very impressed by how you got to the top with so few submissions. I look forward to seeing you shoot up the leaderboard again!

> **Mohit** (2026-10-06 19:50, votes -6): Probably 9.5 almost

> **Edwin Hauwert M.Sc.** (2026-12-08 05:45, votes 0): I think the final score should be near 0,80 as this, in the end is a translation problem with many unknowns. Though I believe other academic fields as chemistry have already resolved many of the issues. Think of the quantum and physics resolutions on string theory and space engineering regarding energy dispersions.

> **Mintu Kumar** (2026-10-06 20:39, votes 0): I'd be interested in a breakdown of candidate coverage versus ranking accuracy. On a held-out set, how often is the correct structure in the candidate list, and how often does it get ranked first? That seems like a useful starting point for estimating the ceiling. Has anyone checked those two numbers for their retrieval baseline?


---

## [746155] Where do you start?

Alberto Liardo · posted 2026-10-06 07:51 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746155

Hi everyone, nice to meet you. I'm Alberto; I've just joined the competition. Could you perhaps recommend where to start? Thanks a lot for your help.


---

## [745952] Looking to merge: validation harness + own FPNet pipeline, 30 GPU h/week (public LB 0.413)

YahiaZakaria20 · posted 2026-10-05 13:22 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745952

Hi all, I'm looking to merge with a team before the Dec 7 deadline, ideally one in the 0.42+ range that wants more validation and compute behind its pipeline.

Where I am: public LB 0.413 with a fork of the public fusion pipeline (v4 engine + engine 2 + PubChem channel + ICEBERG/GLACIER). Everything below is built on top of it and runs offline as Kaggle kernels.

What I bring


Three-mask validation on the fusion pipeline. Class-1 (other libraries' spectra stay), class-2 (all spectra of the structure purged), and a class-3 mode that also removes the held-out structures from the engine pool, the PubChem "already in pool" set and the PubChem gate window. Current numbers: 0.933 / 0.630 / 0.347.
Exact local replay of the fusion stage. It runs from stage dumps on CPU and reproduces the kernel's validation score to the fourth decimal, so a 50-setting grid over the fusion and re-ranking knobs costs no GPU.
An FPNet training kernel in the v4 engine's checkpoint format. It uses BCE plus hard negatives from the 10 ppm pool window, merge augmentation, and bit-prior initialisation. It holds out np-examples, so its checkpoints are leak-free on validation and drop straight into the engine bank.
30 GPU hours a week, and time to spend on this until the end.

Lessons I can save you a submission on


On the np-examples split, the v4 engine ranks the truth first for 236/250 molecules, yet the fused list keeps only 100. Locking the engine's confident picks lifts validation from 0.63 to 0.89, but the leaderboard went from 0.413 to 0.409. Those structures are well-documented training structures, so they do not behave like the test's class 2, which is in COCONUT or PubChem without spectra.
A second FPNet trained with the public recipe lands close to bank A (0.548 vs 0.579 window MRR) and adds about 0.002 in the ensemble. More of the same model is not where the next points are.

What I'm looking for: a team with its own ideas for class 2 and class 3 (formula-first ranking, forward models, de novo generation, extra legal reference spectra) that would benefit from a validation harness and extra GPU budget. Reply here or DM me

> **** (2026-10-11 08:03, votes 0): 


---

## [745866] Request for hidden rerun traceback (Version 12)

Lake Tafere · posted 2026-10-05 00:58 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745866

Hello CASMI organizers,

Could you share the traceback or failing stage for my notebook submission, CASMI 2026 v6_light submission, Version 12? Kaggle marks its private hidden-data rerun as “Notebook Threw Exception,” but provides no traceback or score.

The corresponding committed notebook run succeeds in 317.3 seconds. It reads the competition Parquets, writes /kaggle/working/submission.csv, and validates 400 unique molecule IDs, 25 nonempty candidates per molecule, and sample_submission order. Its JSONL debug log reports 809 events, 400 molecule starts and completions, and no fallback, exception, or error events.

Version 12 also uses sample_submission order only when its IDs match the runtime test IDs; otherwise it keeps test.parquet order. The visible run reports matching IDs, so the hidden-rerun failure remains unexplained.

Could you provide the private rerun traceback or identify the failing stage? Also, does the hidden evaluation replace test.parquet while leaving sample_submission.csv unchanged, or are both files replaced?

Thank you.

> **PC Jimmmy** (2026-10-05 02:14, votes 0): Close to 0.000 percent chance that a private rerun trace back will ever be provided - nicely word try though.  Other than a couple of different error messages - there is never log or trace data on submission runs.
> 
> test and sample submission are both replaced. 
> 
> Exception errors often shape/memory related.  The fake test is big enough that those errors should have occurred when you saved/run the notebook.  so …..
> 
> If you can't work it out - make the notebook public and share a link here - likely someone can help spot the issue.


---

## [745841] Are non-commercial public datasets/weights allowed in a prize-eligible solution?

Farah Mohamed Ahmed · posted 2026-10-04 19:35 · last comment None · votes 0 · comments 7 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745841

For prize eligibility, are public Kaggle datasets and model weights under non-commercial licenses (for example GLACIER weights, ICEBERG weights, and ChEBI/LIPID MAPS candidates under CC BY-NC-SA) allowed in a prize-eligible solution? Do such inputs only affect prize eligibility, or also leaderboard rank and medals? Thank you.

> **Marco Pereira** (2026-10-05 21:22, votes 0): Question on prize eligibility for redistributed artifacts trained on the Competition Data
> 
> Following up on the points raised in 745072 and 745615, which are still unanswered. We've now verified most of this ourselves and only one question remains.
> 
> What we established (so the question can be answered narrowly):
> 
> The spectral models we use are the MassSpecGym-trained ICEBERG / GLACIER checkpoints from ms-pred (sha256 5a47cecca707d3ab…), which you approved by name in topic 744338. No NIST or METLIN data is involved — we verified this at the artifact level, not from the licence label.
> 
> Several public Kaggle Datasets we depend on are trained on train.parquet and redistributed under the licence label "Other (non-commercial)". You stated in topic 742193 that models trained on train.parquet are fine for solutions.
> 
> The question we cannot resolve from the published rules:
> 
> Does the non-commercial licence of train.parquet make such a redistributed artifact prize-ineligible — or does it only restrict commercial use, leaving the solution eligible for the leaderboard, medals and prizes?
> 
> Related, if you can confirm: the DreaMS encoder (MIT / CC-BY-4.0, pre-trained on GeMS/GNPS, NIST used only for evaluation) sits in our inference path. That looks analogous to CFM-ID 4, which you approved in 743774 — but DreaMS itself remains unconfirmed (745604).
> 
> We're asking now because Rule 6 (External Data and Tools) states that external data and models are acceptable unless specifically prohibited, and clause 6(a)(3) contemplates inputs with incompatible licences — so we want to confirm the intended reading before finalising rather than after.
> 
> Thank you.

> > **David Healey** (2026-10-05 22:41, votes 0): Thanks for asking for clarification. 
> > GLACIER/ICEBERG, DreaMS and ChEBI/LIPID MAPS are all fine.  
> > 
> > Regarding leaderboard rank and medals, I will make a broader announcement but I believe the compliance check at the end can remove teams from the leaderboard entirely, not just disqualify from prizes. 
> > 
> > Regarding the training data: the train.parquet file can be treated effectively as open-source and any model trained on it is fine, redistributed artifacts are fine.  The noncommercial provision of the Kaggle data license is primarily to protect the test data; the training data is already a compilation of open source libraries.

> > > **Shalini S** (2026-10-07 02:10, votes 0): Hi David, thank you for the clarification that train.parquet "can be treated effectively as open-source and any model trained on it is fine, redistributed artifacts are fine."
> > > 
> > > I'd like to confirm how that applies to the public datasets asked about here: ahmedberatozer/casmi26-v4b-models, -v3-models, -v2-pool and -fpnet-full1. As far as we can tell, they contain models and candidate tables derived only from train.parquet and COCONUT (CC BY 4.0). Their Kaggle licence field is "Other", and the training scripts for some of the weights are not published.
> > > 
> > > Could a prize-eligible solution use these artifacts as published, treating them like other public pretrained models (as with ICEBERG/GLACIER)? We would deliver our own code, cite the datasets, and identify the components we did not retrain ourselves. Or does the winner obligation to deliver training code mean the submitting team must retrain those weights from train.parquet?
> > > 
> > > Thank you!

> > > **Marie Killian** (2026-10-13 19:40, votes 0): @shals14 Thank you for asking for clarification!
> > > 
> > > A winning team must provide the training code actually used to produce the weights in the solution, using permitted training data (such as train.parquet). The team does not need to retrain the weights itself.
> > > 
> > > A winning solution can include third party weights, including those shared by other competitors, provided the team supplies the training code and access to the permitted data needed to reproduce them.
> > > 
> > > If the training code needed to reproduce those weights is unavailable, the weights would not meet the reproducibility requirement for a prize-eligible solution.

> > > **XZXZZX** (2026-10-15 02:34, votes 0): Hi hosts, thank you for clarifying that compliance checks may cover all submissions.
> > > 
> > > Could you clarify how this applies to earlier submissions that a team has since abandoned?
> > > 
> > > Suppose those submissions used publicly shared third-party weights, but neither final selected submission uses those weights, their predictions, or models derived from them. If the original training code for the abandoned weights is unavailable:
> > > 
> > > 
> > > Could those earlier submissions alone affect the team's final leaderboard position, medals, or prize eligibility, even when both final selected solutions are fully reproducible and compliant?
> > > 
> > > If so, what corrective action can the team take before the deadline?
> > > 
> > > 
> > > Thank you!

> > > **Marie Killian** (2026-10-16 22:22, votes 0): At this point in the competition, prior submissions that are not fully reproducible will not be eligible to win but will not disqualify your future submissions, provided those submissions are fully reproducible and eligible.

> > > **XZXZZX** (2026-10-17 04:22, votes 0): Thank you for the clarification! That answers my question and clears up my concerns. I really appreciate your help!


---

## [745832] Eligibility question about external pretrained models

Joakim Eklund · posted 2026-10-04 18:00 · last comment None · votes 0 · comments 6 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745832

Hi David,

I have a narrow eligibility question about external pretrained models.

Suppose a publicly released model was trained on a public dataset that includes community spectra whose annotations were derived from matching against NIST, but does not redistribute the proprietary NIST library itself.

Would such pretrained weights be eligible for CASMI26, or would any NIST-derived subset need to be excluded and the model retrained?

Thanks!

> **Joakim Eklund** (2026-10-07 21:00, votes 0): Thank you, David. One narrow follow-up on inference inputs: we generate our own candidate structures for each unknown spectrum, and each candidate has a molecular formula derived from that candidate structure. Would it be permitted to use that candidate-derived formula as an input when scoring that same candidate with an eligible pretrained model, provided that no ground-truth formula or structure is used? The scores would only be used to rerank candidates sharing the same molecular formula, not to compare scores across different formulas.

> > **Marie Killian** (2026-10-14 18:47, votes 0): Yes, using molecular formulas for candidate structures as inputs to an eligible pretrained model is permitted.

> **David Healey** (2026-10-07 20:25, votes 0): Actually I will make an exception here after looking into it more.  There is at least one dataset in GNPS that has this form, with fairly old and small NIST data.  We'll say if it was on GNPS well before the competition started (say, 6 months), and hasn't been taken down, its fair game.

> > **Amin** (2026-10-09 17:12, votes 1): Thank you, David, that is very helpful. To make sure we apply it correctly, could you confirm whether it covers the GNPS spectral library GNPS-NIST14-MATCHES (https://external.gnps2.org/gnpslibrary)? As far as we understand, it holds spectra from public GNPS/MassIVE datasets whose structure annotations came from matches against NIST14, and it has been publicly downloadable from GNPS for several years.
> > 
> > If it is covered, may we use it (a) as reference spectra for library matching at inference time and (b) as training data for our own models? We would not use any NIST library itself or any model trained on NIST data.
> > 
> > Thanks again!

> > > **David Healey** (2026-10-09 19:44, votes 0): Yes, specifically GNPS-NIST14-MATCHES is allowed, because it has been in the GNPS open repository for many years and we won't require everyone to remove it from their GNPS library dumps.  Allowed for library matching and training.
> > > 
> > > However, I believe NIST would consider any newly created such datasets to be derivatives and in violation of their license.

> **David Healey** (2026-10-07 19:33, votes 0): @joakim thank you, interesting question.  I'm inclined to say yes, this would be a derivative of NIST and NIST does not allow derivatives.  And it would give you annotated data that is only available because of access to NIST.  But if you point me to the dataset in question I will take a look in more depth, there may be a well established exception.


---

## [745758] A question about the test set's composition rather than the metric: the assumption every class-3 estimate is linear in

Anh-Vu Mai-Nguyen · posted 2026-10-04 07:32 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745758

Hi, 

Community discussion has estimated the split of test molecules between 


(a) present in common structure databases, 
(b) present in the training spectra, 
and (c) absent from both, but I cannot find an official figure. 

Are you able to say roughly what fraction of the test molecules are not present in public structure databases? Even an order of magnitude would help us decide whether a de novo generation stage is worth building. 

Thanks.

> **Marie Killian** (2026-10-05 21:59, votes 0): We will not provide the breakdown of the test set, but our hope is that there are enough novel structures to make it worth working on them.


---

## [745715] Visible test.parquet molecule_ids appear to leak class-1 answers

Zihao Ou · posted 2026-10-03 23:07 · last comment None · votes 22 · comments 11 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745715

A public notebook (imranarif536/casmi26-v44-pairtail-locked-top1, V3, 0.417) hard-codes the 400 visible molecule_id → SMILES pairs (the structures of the train spectra copied into the dummy test file) and forces them to rank 1 for every row, unguarded; its previous version scored 0.402. That is only possible if (a) the hidden rerun reuses the visible molecule_ids and (b) for a substantial share of ids the dummy row's structure equals the hidden truth. Forks are spreading (two dozen teams at 0.416–0.418). Could you confirm whether molecule_ids are shared between the visible file and the hidden set, and shuffle/remap them before the final rerun? We are not using this and would prefer a level field.

> **inversion** (2026-10-07 19:43, votes 4): There is no overlap in IDs between train and test, or between dummy test and rerun test. It's a relatively low-observation test set, so participants should be careful that they don't interpret noise with causation.

> **Patrick Chan** (2026-10-03 23:44, votes 3): Can the admin confirm if the shuffle/remap will be done? Above is accurate according to my test.

> **Ranger789** (2026-10-06 10:45, votes 2): +1 from our team. We don't use the visible molecule_id to structure pairs in any form, neither in submissions nor for diagnostics, and we'd welcome a remap or shuffle of the molecule_ids before the final rerun (ideally with the visible placeholder built from structures outside the hidden set), so the final leaderboard reflects identification from the spectra alone. Thanks for raising this.

> > **MarvinTMB** (2026-10-09 05:33, votes 0): A remap before the end would be great

> **Amin** (2026-10-04 03:15, votes 1): +1 from our team. We do not use the visible molecule_id → structure pairs in any way (ids only join rows in our pipeline), and we would welcome a shuffle/remap of the ids before the final rerun so the final leaderboard reflects spectrum-based identification only. Could the hosts also confirm whether the hidden rerun currently reuses the visible ids?

> **kenneth uchegbu** (2026-10-05 13:07, votes -2): are you in need of a team member?

> **kenneth uchegbu** (2026-10-05 13:01, votes -2): please can anyone give a guide on how to use neural networks alongside the morgan, maccs fingerprints on how to retrieve structures and also how to go about the ranking.

> **MY** (2026-10-06 18:24, votes 0): Anyone from hosts gonna answer??

> **Raagav Anand** (2026-10-05 07:11, votes 0): My tests re-confirm this. Can something be done about this? 
> People who use the visible molecule ID will get a huge advantage, atleast in the open test cases
> 
> I'm optimistic that those types of predictions will fail in the hidden test cases, but it's fairly easy to just a run a check beforehand and operate differently on hidden test cases, so I wouldn't back this too much
> 
> Ty in advance

> **Pratham** (2026-10-04 10:16, votes 0): Good finding. Hosts should clarify this.

> **Bharath Varma** (2026-10-04 06:19, votes 0): +1: please remap the test molecule_ids (or confirm they are not shared) before the final rerun
> 
> Thanks @NicholasOOO for raising this. Our team doesn't use the visible molecule_id → structure pairs either, and we'd also prefer a level field.
> 
> As described above, the visible test.parquet is a placeholder built from training spectra, so each visible molecule_id can be joined back to a known structure. If the hidden rerun reuses the same IDs, and the placeholder structure matches the hidden truth for some of them, ranking those structures first raises the score without any spectrum-based identification.
> 
> Two small requests to the hosts:
> 
> Could you confirm whether the hidden rerun currently uses the same molecule_id values as the visible file?
> If it does, please remap or shuffle the IDs (and ideally build the visible placeholder from structures that aren't in the hidden set) before the final private rerun.
> 
> Thanks for looking into this. It would be great for the final leaderboard to reflect identification from the spectra alone.


---

## [745645] Getting started

Naseem Akhtar · posted 2026-10-03 13:31 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745645

Anybody, please tell me which is the best AI application for learning Data Science??? Or I should learn from KAGGLE COURSES???

> **Naseem Akhtar** (2026-10-03 13:59, votes 0): And also the best application to learn cheminformatics??


---

## [745615] Non-commercial inputs: prize-ineligible only, or also excluded from the final leaderboard and medals?

Amin · posted 2026-10-03 12:07 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745615

Hi David and the Enveda team,
Thank you for the licensing note in the welcome post (741359) and for the NIST ruling (744470). One point is still unclear,
and it affects what teams build for their final selections.
Several public notebooks near the top of the public leaderboard attach datasets whose Kaggle licence is "Other
(non-commercial)" or CC BY-NC-SA, for example mirrors of ChEBI / LIPID MAPS and some pretrained-model and candidate-pool
datasets. The notebook authors point this out themselves.
The Competition-Specific Rules (5.a.3) say a winner "does not need to grant an open source license" for input data or
pretrained models with an incompatible licence. The welcome post says solutions built on data or tools that cannot be
commercially licensed "will not be eligible to win", and that you "reserve the right to disqualify any submission that
does not comply".
Could you clarify:


Is a solution that uses non-commercial-licensed inputs (and no NIST) only ineligible for prizes, or will it also be
removed from the final private leaderboard and medal ranking?
If a top-ranked team is prize-ineligible for this reason, does the prize pass to the next prize-eligible team, as in
the Foundational Rules ("Determining Winners", 7.b: "In the event a potential winner is disqualified for any reason,
the Submission that received the next highest score rank will be chosen as the potential winner")?
How will compliance be checked for teams that do not claim a prize, i.e. medal positions?
For prize-seeking teams, does the welcome-post guidance take precedence over section 5.a.3? In other words, should
every non-commercial input (data, pretrained weights, candidate databases) be treated as not allowed?
A clear answer now would help everyone plan their final submissions.
Thank you!

> **Marie Killian** (2026-10-13 20:13, votes 0): Open-source datasets with noncommercial licensing provisions are permitted, provided they otherwise comply with the competition rules. A noncommercial license does not automatically make a solution ineligible for prizes or medals.
> 
> All submissions must comply with the competition rules, regardless of whether a team is pursuing prizes or medals. Submissions found to be noncompliant may be disqualified and removed from the leaderboard. 
> 
> If a potential winner is disqualified, prize eligibility will be determined according to the competition’s Foundational Rules.


---

## [745604] Question on open-weight models: DreaMS

Truthseeking · posted 2026-10-03 11:18 · last comment None · votes 0 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745604

Question on open-weight models: DreaMS

Hi David, a quick licence check on the DreaMS model (Bushuiev et al., Nat. Biotechnol. 2025). Its weights are published under CC BY 4.0 (Zenodo 10997887). It was pretrained on public GNPS spectra (GeMS) and fine-tuned on about 25k MoNA spectra. The paper states that no NIST20 spectra were used for training, but NIST20 was used to evaluate the fine-tuned embedding model.

Is a model whose weights never trained on NIST, but whose checkpoint was evaluated on NIST20, acceptable under the NIST rule?
Is DreaMS acceptable for final submissions given its MoNA fine-tuning data?
Thanks!

> **Marie Killian** (2026-10-05 19:29, votes 0): Thanks for clarifying! Yes, DreaMS weights are allowed.

> **** (2026-10-05 22:41, votes 0): 


---

## [745468] Problem is in Isomer identification + Off-the-shelf LLM's are really bad at this task

Adarsh · posted 2026-10-03 06:06 · last comment None · votes 8 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745468

In more than 95% of my validation examples, my model is able to predict the correct molecular formula, but fails to differentiate between the isomers.


When I asked Claude Opus 5.5 High, these were its guesses:-



Funnily, the correct answer was ranked last among the di-hydroxy anthraquinones :)

Goes to show off-shelf LLM's aren't very good at this

But once you can determine the molecular formulas for majority of the cases, you can try measuring the molecular formulas of the fragments itself and judge the plausibility of producing those fragments given the original formula of the whole molecule, collision energy, population prior of the fragments over libraries, etc…

Trying this next.

> **Pratham** (2026-10-03 14:54, votes 0): Thank you!


---

## [745228] Newer public releases of GNPS / MassBank / MoNA: allowed as external data if we keep only CC0 / CC BY records?

Amin · posted 2026-10-02 19:06 · last comment None · votes 2 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745228

Hi David / Enveda team,

train.parquet includes snapshots of the GNPS, MassBank and MoNA libraries. The current public releases of these libraries contain some spectra and structures that are not in train.parquet. Examples are the per-library downloads at external.gnps2.org, MassBank release 2026.03 (GitHub / Zenodo) and the MoNA download exports.

Each record in these libraries carries its own licence:

. most records are CC0 or CC BY;
. some are CC BY-NC, CC BY-NC-SA or CC BY-NC-ND;
. a few libraries are NIST-derived (for example GNPS-NIST14-MATCHES) or HMDB-derived.
For a prize-eligible solution:


May we use the current public releases as external data, both for training and as a reference library at inference? We would keep only records whose own licence allows commercial use and redistribution (CC0, CC BY), and drop every non-commercial or no-derivatives record and every NIST- or HMDB-derived library.

Are CC BY-SA records acceptable too, or should we drop them as well?

If neither is acceptable, should external spectra be limited to what is already in train.parquet?


Thank you.

> **Marie Killian** (2026-10-05 19:27, votes 0): Thanks for clarifying! Newer releases of public datasets are fine to use and CC BY-SA records are acceptable.


---

## [745148] Enveda-180 Zenodo release (21346580) — 816 structures absent from train.parquet: hidden test, or filtered out?

Zihao Ou · posted 2026-10-02 14:12 · last comment None · votes 3 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745148

Following thread 743569 (the Zenodo release may be used), we compared record 21346580 with train.parquet. 816 InChIKey14 with standard-adduct spectra (3,193 spectra; 408 with [M+H]+) are absent from train under the competition's stereo-stripped tautomer canonicalisation; about 2,900 further structures appear only with in-source-fragment adducts ([M−H2O+H]+ etc.). Before using the release as external data we would like to know: are any of these 816 structures part of the hidden test set, or were they excluded from the competition data for another reason (QC, adduct filter, snapshot date)? We ask so as not to profit from an unintended overlap.

> **Marie Killian** (2026-10-05 19:27, votes 0): They likely were filtered out in the train.parquet preparation. Data in the Zenodo release of Enveda-180 are fine to use.


---

## [745134] ICEBERG PubChem atlas (predicted spectra from a NIST'23-trained model) — usable as a spectral library?

Zihao Ou · posted 2026-10-02 12:38 · last comment None · votes 0 · comments 11 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745134

The MIT Coley group's ICEBERG atlas (iceberg-ms.mit.edu) offers downloadable predicted MS/MS spectra for 91,424,208 PubChem structures. The page states "All NIST'23 structures are excluded to avoid license conflict", and the ms-pred README distributes the NIST'23-trained ICEBERG weights only on proof of a NIST licence, while the MassSpecGym-trained weights are open. The atlas page states no data licence. Two readings: (a) the atlas spectra are model outputs publicly offered by the authors, so a solution may use them as an in-silico library, as with CFM-ID/ISDB (thread 743774); (b) outputs of NIST-trained weights fall under "any solution using or trained on NIST" (thread 744470) and are ineligible. Which reading applies to atlas-predicted spectra used only as library entries?

> **QuantQT** (2026-11-01 11:03, votes -1): Thanks for confirming that the ICEBERG PubChem atlas is permitted. Does that still hold under the Oct 30 guidance in topic 753662, that solutions can be disqualified if the models generating pre-built intermediates used impermissible data? The question that opened this thread describes the atlas as generated with NIST’23-trained weights. Or is the atlas an explicit exception? An answer would help teams plan their final selections. Thank you

> > **Marie Killian** (2026-11-17 21:58, votes 0): ICEBERG PubChem atlas is permitted provided you include the code used to retrieve spectra.

> **VUMANIAcom** (2026-10-17 05:37, votes -1): Hi Marie / David, thank you for the 10-14 and 10-16 answers on the ICEBERG PubChem atlas. One last compliance point for a prize-eligible solution:
> 
> The atlas spectra come from NIST'23-trained ICEBERG weights that are not public (the ms-pred README releases them only on proof of a NIST licence). The atlas page states no data licence and excludes NIST'23 structures.
> 
> 
> May a solution ship, as a private Kaggle dataset attached to the notebook, precomputed atlas predictions for the candidate structures it can reach (the pool/candidate universe), together with the script that queries iceberg-ms.mit.edu (WebDAV / query_smiles) to rebuild them? Is that "generation code + access to permitted data" for the reproducibility rule, even though the generating weights are NIST-trained and cannot be retrained by a reviewer?
> Would a much smaller artifact be acceptable: only the atlas MEMBERSHIP list (InChIKey-14 of the structures in the atlas, no spectra), used as a candidate feature?
> Or must atlas-like spectra be regenerated inside the notebook with the public MassSpecGym ICEBERG weights?
> A yes/no for each is enough. Thanks!

> > **Marie Killian** (2026-10-28 01:42, votes 0): Yes, the atlas spectra are model outputs publicly offered by the authors and can be used. You may include these predictions in a private Kaggle Dataset, provided you include the code used to retrieve and process them.
> > Yes, the membership list can be used.
> > No, that is not necessary.

> **Young Uk Song** (2026-10-15 05:48, votes -1): Thank you for the clear answer on this topic. One follow-up, so that a prize-eligible solution can comply when it is shipped: the atlas page states no data licence. If a solution uses atlas spectra as library entries, may it include only the subset it uses (the predicted spectra of its candidate structures) as a private Kaggle dataset attached to the submission notebook, as described in topic 749209 for PubChem data? Or should such spectra instead be regenerated within the solution with the public MassSpecGym-trained ICEBERG weights?

> > **Marie Killian** (2026-10-16 16:43, votes 0): It should be fine to provide the notebook with only the predicted spectra as a dataset, but include the code used to generate those spectra. You don't need to regenerate them within the notebook, but we do require that you provide sufficient documentation for reproducibility (training code and access to permitted data) .

> **RangerSnow** (2026-12-03 19:24, votes 0): You ruled that predicted spectra available from the ICEBERG PubChem atlas without a NIST licence may be used, including as training data, if the retrieval code is shipped. Does the same hold for MARINA-DB (Zenodo record 23467495, CC BY-NC 4.0)? It We would use it as training data for our own model and ship our processing code.

> **Marie Killian** (2026-10-14 19:04, votes 0): The first reading applies. The atlas spectra are model outputs publicly offered by the authors and can be used.

> > **WEI ZIHE12** (2026-10-30 14:07, votes -1): Follow-up to your answer in this thread (2026-10-28): may the ICEBERG PubChem atlas spectra also be used as training data or as a teacher for our own models (for example, to train or distill our own spectrum predictor or spectrum encoder), provided we include the code used to retrieve and process them? Or would a model trained on these predictions count as a NIST-derived model under the 2026-10-17 clarification?

> > > **Marie Killian** (2026-11-17 21:54, votes 0): Predicted spectra that are available from ICEBERG without a NIST license are allowed to be used as training data.

> > > **Nidhal** (2026-11-18 01:28, votes -1): This is incredibly helpful for those of us building spectrum-to-structure models or attempting to bridge the gap for Class 2 / Class 3 (novel) molecules. It’s great to know we can leverage these model outputs as a teacher model without violating the NIST restrictions.


---

## [745103] Question on leaderboard hidden data

OrDant · posted 2026-10-02 09:08 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745103

Is the public/private leaderboard split balanced by molecule type? Does the hidden test hold about 1,500 or about 2,500 spectra?


---

## [745072] Prize eligibility: code and weights shared in public Kaggle datasets with an "Other (non-commercial)" licence

gennexuslabsDDM · posted 2026-10-02 03:27 · last comment None · votes 9 · comments 24 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745072

Hi David and the Enveda team,

Many public notebooks in this competition run inference code and model weights stored in public Kaggle datasets. Examples are ahmedberatozer/casmi26-v4b-models, 
  -fpnet-full1, -v2-pool, -v3-models, -iceberg and -glacier. Their licence field is "Other". The v4b-models description says the assets are for use "under the 
  (respective) source licenses (non-commercial, with attribution)", because they are derived from the competition training data (CC BY-NC) and COCONUT (CC BY 4.0). The 
  training scripts for the weights are not published.

We have two questions about prize-eligible solutions:


Does Foundational Rule 6.b (Public Code Sharing) also cover code that was shared publicly for this competition inside Kaggle datasets? That rule says shared code is 
deemed licensed under an OSI-approved licence that does not limit commercial use. If it does, a winning solution could include that code and deliver it under the MIT 
winner licence.

Under rule 2.5.3, can a winning solution use those published pretrained weights as they are? We would deliver our own training and inference code plus references to 
the public datasets, even though the code used to train the weights is not public.

A short answer would help the many teams building on the public notebooks. Thank you!

> **Mansur Nurmukhambetov** (2026-10-11 22:36, votes 1): Hi @ahmedberatozer , thank you for publishing the casmi26 v4b/v2/fpnet datasets, they made this competition much more accessible. Following David's clarification that train.parquet-derived artefacts are fine to use (above), the one open point for prize eligibility is the code itself: the casmi / fe_v4 package inside these datasets has no licence file, and winners must license their solution MIT. Would you be willing to add an explicit MIT or Apache-2.0 licence for the code (and confirm the weights may be redistributed)? That would let everyone build on your work in prize-eligible solutions. Many thanks!

> **David Healey** (2026-10-09 20:42, votes 1): Hello, thank you for your patience.
> 
> 
> train.parquet should be considered open source, as it is a compilation of open sourced libraries. (The noncommercial provision on the kaggle data license was intended to cover the test data). So any datasets that are only noncommercial by inheriting from train.parquet are fine to use. As are the large molecule libraries like PubChem and COCONUT that are generally treated as open source, and in general most of the external datasets that are prominently published as open source are fine to use.  Our concerns about data are mostly about the proprietary datasets with very restrictive redistribution licenses, like NIST and the proprietary libraries from the mass spectrometer manufacturers. 
> 
> Regarding penalties, we retain the option to disqualify any solutions that are not in compliance with the rules. This includes removal from the leaderboard. 
> 
> I will get back to you when I know more about the compliance check scope, but developing your solutions on the datasets you have mentioned here should be fine.

> **Mike.X** (2026-10-06 07:40, votes 1): Looks like the organizers aren’t going to do anything about it.

> > **nofreewill42** (2026-10-07 06:59, votes 0): So it's possible you think that the top 100 will be eliminated and the first without using anything forbidden is 101th, getting 1st price? and then looking for the 2nd who hasnt gone against the rules, then 3rd etc?

> > > **MarvinTMB** (2026-10-09 05:21, votes 0): Why do you assume all the top is using forbidden code/data?

> > > **gennexuslabsDDM** (2026-10-09 06:08, votes 1): Thanks for stopping by, and congrats on 0.484, that's a seriously impressive lead! Agreed, nobody should assume that. This thread only asks the hosts to clarify 
> > >   ▎ which licenses are prize-eligible, so every team can pick compliant final submissions. Looking forward to learning from your write-up after the competition!
> > > 🤣the god is here.

> > > **sixk_tagged** (2026-10-09 09:05, votes 0): Well done on the lead, I hope you keep breaking highs <3

> **Asan Ashirov** (2026-10-04 05:07, votes 1): Adding to the questions above: several of these datasets (for example ahmedberatozer/casmi26-v4b-models, casmi26-v2-pool and casmi26-fpnet-full1) contain code together with models and tables derived from train.parquet, which you have confirmed can be open-sourced (threads 742265 and 743236).
> 
> 
> If an author publicly relicenses such a dataset under MIT, Apache-2.0 or CC0, can it then be used in a prize-eligible solution?
> For assets that keep a non-commercial licence: does using them only forfeit prize eligibility, or can it also affect leaderboard placement and medals?
> 
> Thank you!

> **Truthseeking** (2026-10-02 11:35, votes 1): Hi David, a follow-up on the question above. Several public notebooks use ahmedberatozer/casmi26-v4b-models, -v3-models, -fpnet-full1 and -v2-pool. As far as we can tell they contain models and candidate pools trained or built only on train.parquet and COCONUT (CC BY 4.0), but their description says "non-commercial, with attribution", which seems inherited from the competition data's CC BY-NC licence. Given your earlier answer that models trained on train.parquet are fine for solutions, could you confirm these datasets are acceptable in a prize-eligible solution? Thanks.

> **Mike.X** (2026-10-02 06:57, votes 1): I also have a few questions below.🤣
> 
> 
>   
>     Public code in Kaggle datasets
>     Does Foundational Rule 6.b also apply to source code shared publicly through a Kaggle Dataset? If so, is that code treated as commercially usable even when the dataset says “Other” or mentions non-commercial terms?
> 
>     Public pretrained weights
>     Can prize-winning solutions use publicly available pretrained weights if those weights or their README are subject to non-commercial terms, or must the weights themselves be commercially licensed?
> 
>     Reproducibility requirement
>     For third-party pretrained checkpoints, is it enough to reproduce the final submission using the published weights, or must winners also be able to reproduce the training process that created those weights?
> 
>     Non-commercial external data
>     Can a prize-winning solution use a public candidate database licensed CC BY-NC / CC BY-NC-SA, or would that make the solution ineligible even though the dataset is publicly accessible?

> **Truthseeking** (2026-10-25 22:41, votes 0): Thank you for the clarification that train.parquet-derived datasets are fine to use, and that developing on the datasets named in this thread is acceptable.
> 
> One point remains open from the follow-up in thread 742265: for the winner's package (rule 2.8), is it sufficient to cite and link the public v3 dataset (ahmedberatozer/casmi26-v3-models), which includes the model definition and inference code under MIT but does not include the original training loop (no optimizer, no backward pass)?
> 
> Specifically: does the winner's package need to include the training script that reproduces the v3 weights, or is the public inference code plus a link to the dataset sufficient?

> > **nofreewill42** (2026-10-27 15:17, votes 0): I'm pretty sure that for a prize winner the training run needs to be reproducible.

> > **Marie Killian** (2026-10-27 21:23, votes 0): The winner's package would need to include the training script that reproduces the v3 weights. As we have stated, for any weights used, the original training code and access to permitted training data must be available.

> **Truthseeking** (2026-10-21 18:38, votes 0): In discussion 745072 you wrote: “A team cannot use shared weights without the original training code.” Our solution would use two third-party components whose training code is not published: ahmedberatozer/casmi26-fpnet-full1 (FPNet weights trained on the competition training data) and the feature set in prvsiyan/casmi26-ranker-features. We can provide our own inference and ranking code and cite both datasets, but not the original training code for either. Under your ruling, are these components eligible for a prize-eligible solution? If not, does retraining equivalent models with our own published code and permitted data satisfy the rule?

> > **Marie Killian** (2026-10-27 21:20, votes 0): Without the original training code, these components are not eligible. But if you retrain equivalent models with your own published code and permitted data, that would satisfy the rule.

> **kowero** (2026-10-12 22:30, votes 0): Hi David and the Enveda team,
> 
> Thanks for the clarifications in this thread. Before we choose final submissions, we want to make sure a solution built partly on public competition datasets is prize-eligible. Could you confirm each point (a yes/no per item is enough)?
> 
> 
> Third-party model weights trained only on train.parquet. For example ahmedberatozer/casmi26-fpnet-full1 and the FPNet weights inside casmi26-v4b-models / v3-models. You said datasets derived from train.parquet are fine. Rule 2.8 asks winners to provide code to reproduce the solution. If the original training code for such weights is not public, is it enough that we (a) retrain equivalent weights with our own published training code, or (b) would using the published weights as-is also be acceptable?
> 
> Engine code published in public competition datasets without an explicit licence file (e.g. the casmi package in casmi26-v4b-models). Does rule 6.b ("code publicly shared for the competition is deemed OSI-licensed") cover using it in a winning solution, provided we release our full solution under MIT?
> 
> Publisher-applied CC BY-NC-SA labels on datasets derived only from train.parquet plus CC0 or CC BY sources (e.g. prvsiyan/casmi26-ranker-features, prvsiyan/coconut-casmi26-candidates). Our plan is to rebuild these ourselves from the primary sources (COCONUT CC0, NCBI PubChem, train.parquet), so we would not ship the labelled files. Is a rebuilt equivalent fine?
> 
> Components we will not use, for completeness: anything NIST-derived, NPAtlas (CC BY-NC), HMDB data records (spectra or structure rows taken from HMDB as candidates or training examples), and MassBank/MoNA records marked NC/ND. Items 5 and 6 below are separate cases we are unsure about.
> 
> FRIGID weights (CC BY-NC). Topic 746430 asked this and is still open. Are they usable in a prize-eligible solution, or should we treat them as excluded like NIST?
> 
> Permissively licensed generative models whose decoder was pretrained on HMDB structures (e.g. DiffMS, MIT code and weights). Is the HMDB pretraining a problem for eligibility?
> 
> 
> If anything above would make a solution ineligible, we would rather know now and rebuild that part.
> 
> Thank you!

> > **Marie Killian** (2026-10-14 18:26, votes 1): Hi @kowero Thank you for asking for clarification!
> > 
> > 
> > A winning solution can include third party weights, including those shared by other competitors, only if it provides the original training code and access to the permitted data needed to reproduce them. A team cannot use shared weights without the original training code. Alternatively, teams may retrain equivalent models themselves using permitted data and provide their own training code.
> > Use of public competition datasets and code shared by other competitors is allowed, provided they are derived from permissible sources and comply with applicable licensing requirements. For pretrained model weights, the original training code and access to the permitted training data needed to reproduce them must also be available.
> > Yes.
> > Open datasets with noncommercial provisions are permitted. Datasets that are proprietary, paywalled, or have restrictive licensing terms that prohibit their use or the required redistribution of derived artifacts are not permitted. NPAtlas and HMDB are acceptable. NIST and NIST-derived models or datasets are not permitted except for previously approved sources.
> > The official FRIGID checkpoints are allowed with a reference to the authors’ public training code and data.
> > HMDB is allowed (see 4) so pretraining on HMDB does not cause a problem for eligibility. Please note that winning teams must provide the original training code and access to the permissible training data needed to reproduce the weights used.

> **kenneth uchegbu** (2026-10-09 08:30, votes 0): please who can help me with the reson why code has been saying submission error for like 4 submissions now? what could possibly be wrong?

> > **Shehab Alshehabi** (2026-10-09 09:54, votes 0): Are you sure you are following the submission format correctly? Have you checked your notebook produces a submissions.csv in the correct format?
> > 
> > From the competitions page:
> > 
> > 
> >   Fewer than 25 guesses is allowed but there is no penalty for a wrong guess beyond the rank it occupies. A submission is rejected if it is missing the molecule_id or smiles column, is empty, contains nulls in either column, repeats a molecule_id, or gives more than 25 semicolon-separated guesses for any molecule.
> > 
> > 
> > That said I had two notebook submissions that were rejected a few days ago that worked fine when I resubmitted.

> > > **kenneth uchegbu** (2026-10-09 10:49, votes 0): ok. Thank you very much. i will do that.

> **Gisel Regina Benítez Calvillo** (2026-10-09 01:33, votes 0): Hi David and the Enveda team, thank you for the clarification in thread 745841 that models trained on train.parquet and redistributed artifacts are fine. Could you please confirm how this applies to ahmedberatozer/casmi26-v4b-models, casmi26-v3-models, casmi26-v2-pool and casmi26-fpnet-full1, whose descriptions still contain a non-commercial source note? It would also help to confirm casmi26-pubchem-tier, which lists its licence as Other and identifies PubChem as its source.
> 
> The remaining distinction seems to be code versus data/weights: is the bundled casmi/fe_v4 source code covered by Rule 6.b when shared inside a public Kaggle Dataset, or does Rule 6.c require an explicit OSI-approved software licence from its author? The v4b LICENSE-NOTICE.txt appears specific to DreaMS.
> 
> For the Rule 2.8 winner deliverables, are published third-party checkpoints plus a team's own training/inference code and documented dataset references sufficient when the original checkpoint training scripts are unavailable?
> 
> Could you also clarify whether compliance is checked only for selected final submissions or for earlier experimental submissions too? This would help teams make compliant final selections while the dataset-specific questions remain open. Thank you.

> **Subhranil Paul** (2026-10-07 14:17, votes 0): Hi, thank you for publishing the casmi26 code and datasets. They've been a huge help to many of us in this competition.
> 
> A quick licensing question: the casmi / fe_v4 code inside casmi26-v4b-models (and the related v2/v3 datasets) doesn't seem to include a licence file for the code itself. The LICENSE-NOTICE.txt covers DreaMS, and the dataset's "other / non-commercial" note mentions data and models.
> Since the competition rules ask that any open-source code used in a winning solution be under an OSI-approved licence, would you consider adding an explicit code licence, for example MIT or Apache-2.0, to these datasets? That would make it clear for everyone building on your work, and keep teams that use it eligible.
> Thanks again for sharing!

> **Jusamonix** (2026-10-07 05:46, votes 0): Hi David, +1 to the open questions in this thread. Two points that have not been asked yet:
> 
> 
> Scope of the compliance review. Will the end-of-competition check look only at the two submissions a team selects for final scoring, or at every submission the team has made? Many teams use these public datasets for experiments now and plan to replace them before the final selection, so knowing the scope would let them do that safely.
> Timing. Could you share roughly when the broader announcement on leaderboard and medal eligibility you mentioned in 745841 will be posted?
> 
> Thank you!

> **Shalini S** (2026-10-07 02:07, votes 0): Hi David, thank you for the Oct 5 clarification in thread 745841 that train.parquet "can be treated effectively as open-source and any model trained on it is fine, redistributed artifacts are fine."
> 
> I'd like to confirm how that applies to the public datasets asked about here: ahmedberatozer/casmi26-v4b-models, -v3-models, -v2-pool and -fpnet-full1. As far as we can tell, they contain models and candidate tables derived only from train.parquet and COCONUT (CC BY 4.0). Their Kaggle licence field is "Other", and the training scripts for some of the weights are not published.
> 
> Could a prize-eligible solution use these artifacts as published, treating them like other public pretrained models (as with ICEBERG/GLACIER)? We would deliver our own code, cite the datasets, and identify the components we did not retrain ourselves. Or does the winner obligation to deliver training code mean the submitting team must retrain those weights from train.parquet?
> 
> Thank you!


---

## [745070] Claude COT gives you a clue on how to get the solution

hengck23 · posted 2026-10-02 02:56 · last comment None · votes 16 · comments 7 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745070

I am impressed (even chatgpt says it is impressive)

> **hengck23** (2026-10-04 15:50, votes 2): in summary:
> [(mz,intensity) … ] --> [(mz,intensity, fragment formula) …] --> smiles 
> 
> hints:
>  fragment formula must obey mz is mass/charge value

> > **hengck23** (2026-10-04 15:57, votes 0): iterative refinement (precursor --> fragment --> precursor --> fragment … ), high resolution, make use of different energy
> > another advantage is that this method can use sythetic data (chemically generated fragementation)

> > > **hengck23** (2026-10-04 16:16, votes 0): my idea is hard SIRUS to netural SIRUS:

> > > **hengck23** (2026-10-04 16:32, votes 0): anology:
> > > 
> > > 
> > > MSA = retrieved spectrum from precursor weight   
> > > coevolution = chemical fragmentation

> **hengck23** (2026-10-02 03:20, votes 2): i hope to do something like peak --> fragment loss, then fragment --> assemble to molecule; instead of just directly ms/ms --> molecule

> > **耶✌** (2026-10-02 17:29, votes 0): Yes, I'm thinking along the same lines. The end-to-end task of predicting SMILES is just too difficult. Instead, based on the fragment losses and the observed m/z values, we can predict the combinations of lost molecular formulas. Moreover, for classic substructures like benzene rings, the abundance at m/z 91 almost always indicates the presence of a benzene ring in the molecule. We can compile these kinds of prior knowledge into statistics and let the model learn from them.

> **hengck23** (2026-10-02 02:57, votes 1): answer is correct!


---

## [745056] Gemini learning 

Naseem Akhtar · posted 2026-10-02 00:11 · last comment None · votes 0 · comments 4 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745056

What if I learn every concept from Gemini to go through this competition??

> **nofreewill42** (2026-10-02 07:21, votes 1): then you will probably have a better chance as if you didn't do this.
> you might wanna use chatgpt and claude as well.

> > **Naseem Akhtar** (2026-10-02 07:32, votes 0): Is Gemini not good enough?

> > > **Naseem Akhtar** (2026-10-02 07:39, votes 0): And from where did you learn everything about Data Science and Machine Learning?

> > > **nofreewill42** (2026-10-02 14:43, votes 0): I would use either Codex or Claude Code if I were you.
> > > I "learned" some things from my jobs mainly plus having random side-projects.


---

## [745029] Understanding the actual task 

hengck23 · posted 2026-10-01 20:43 · last comment None · votes 27 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745029

In the commercial world, this is called “understanding your customer.” ChatGPT is quite good at doing market research.  

I looked more closely at the competition description and focused on the phrase “natural product structures” from mass spectra. I then asked ChatGPT to investigate what Enveda is really interested in.  

does this look familiar to our 3 class of test set??  


Here are some Enveda papers/resources you should not miss:  


Butler et al., “MS2Mol: A transformer model for illuminating dark chemical space from mass spectra.”
Their goal is de novo prediction of natural metabolites that are not present in existing databases.

They also introduced EnvedaDark, a benchmark of 226 natural products that were absent from major databases.  

MS2Prop: A machine learning model that directly predicts chemical properties from mass spectrometry data for novel compounds.  

PRISM, Enveda’s current foundation model: 
https://enveda.com/news/pr-enveda-biosciences-announces-microsoft-collaboration-and-reveals-foundation-model-to-read-and-translate-chemistry/  

https://www.bruker.com/en/landingpages/bdal/customer-insight-enveda.html  

https://pubs.acs.org/jnprdf/article/89/9/2436/5428694/Chemotaxonomic-Map-of-Labdane-Diterpenoids-in

example of dark chemical prior

"timsTOF is the combination of high-resolution MS + fast MS/MS + ion mobility, which fits complex natural-product profiling very well."


There is much more information available. It may be worth asking your AI agent to research Enveda’s papers, platform, and view of natural-product chemical space.  

Some useful natural-product structure databases to investigate are COCONUT, LOTUS, and NPAtlas.
The key point is that “natural product structures” may be a very important clue about the target distribution of this competition.  

just my guess. take with a pinch of large grains of salt …

> **Patrick Chan** (2026-10-01 23:03, votes 1): Hi hengck23, Thanks for the interesting share! As usual, very good insights. Usually in specialized domains, customized transformers perform way better than large generalized model.

> **Raagav Anand** (2026-10-02 02:56, votes 0): some of this i had but the articles were really interesting and helpful! thanks a lot

> **Naseem Akhtar** (2026-10-02 00:27, votes 0): Should we team up here . I am a data scientist and ML Engineer.


---

## [744893] DreaMS : structure from spectrum retrival demo

hengck23 · posted 2026-10-01 09:41 · last comment None · votes 15 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744893

Three test datasets =  three different problems, three different solutions:

1 — known structure, known public spectra libraries : retrival

2 — known structure, no public spectra : prediction  (think of it as "interpolating train data" in closeset)

3 — novel structure : de novo generation  

"DreaMS : structure from spectrum retrival demo" is for problem one .

demo notebook: https://www.kaggle.com/code/hengck23/dreams-structure-from-spectrum-retrival-demo

1) input precursor_mz + spectra

2) use NN to make embeddings

3) search KNN matches in a database using cosine distance ( in the demo, we use "MassSpecGym_DreaMS_embeddings")     

original repo and credits:  https://github.com/pluskal-lab/DreaMS 


in the results above:


input : Precursor mz, spectrum (blue)  
output (top1 match) : Ref molecule,name,ID, spectrum (red)

> **hengck23** (2026-10-02 16:45, votes 1): i can use dreams basically as a fast probe without training: how much coverage is the hidden PUBLIC test set with the reference dataset?
> 
> version 1: reference = MassSpecGym
> 
> version2: reference = kaggle enveda-180
> 
> version3: reference = kaggle non enveda-180

> > **** (2026-10-05 15:06, votes 0): 

> **** (2026-10-01 13:21, votes 0): 


---

## [744612] Team making 

Naseem Akhtar · posted 2026-09-30 14:30 · last comment None · votes -4 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744612

Is there anyone to team up here??

> **kenneth uchegbu** (2026-10-01 13:45, votes 0): just drop your Linkedin handle

> **kenneth uchegbu** (2026-10-01 13:45, votes 0): yes boss. I am very much ready.

> **Mohit** (2026-09-30 18:23, votes 0): Yepp we can do it


---

## [744556] Are solution SMILES stereo-stripped like train normalized_smiles?

Yohann Roux · posted 2026-09-30 09:13 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744556

Hi, a quick question for the organizers: are the reference SMILES in the hidden test set written without stereochemistry, like normalized_smiles in train.parquet?

I ask because the metric's key (InChIKey14 after RDKit tautomer canonicalization) can differ for the same molecule depending on whether stereochemistry is written or not. Minimal example with RDKit 2026.03.3:

from rdkit import Chem
from rdkit.Chem.MolStandardize import rdMolStandardize

te = rdMolStandardize.TautomerEnumerator()
key = lambda s: Chem.MolToInchiKey(te.Canonicalize(Chem.MolFromSmiles(s)))[:14]

with_stereo = "C=C1C[C@@H](OC(=O)[C@@]2(C)O[C@H]2C)[C@H]2C(=C)C(=O)O[C@@H]2[C@H]2C(C)=CC(=O)[C@@H]12"
without     = "C=C1CC(OC(=O)C2(C)OC2C)C2C(=C)C(=O)OC2C2C(C)=CC(=O)C12"
print(key(with_stereo), key(without))  # KOJSSZPTECJRNW SRMRLHNLDDQJLJ
</pre>
Both SMILES share the same standard InChIKey first block (DBYQNZJJUBKANY), but get different metric keys. So a correct structure could be scored as wrong depending on how it is written. Could you confirm how the solution SMILES are normalized, or whether several spellings are accepted in such cases?

Thanks!

> **David Healey** (2026-09-30 14:59, votes 0): Great point!  Yes, solutions are stereo-stripped before canonicalization.


---

## [744470] Chasing medals with price ineligible sources

greySnow · posted 2026-09-29 22:59 · last comment None · votes 21 · comments 20 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744470

Well, pretty much this. Is using NIST dataset, gated weights etc. is going to be enforced somehow on gold medals? My Claude agent insist we need the NIST based model for better score 🤣 Since I don't care about the money, I might as well go and do it if I can (?) Who knows maybe this is what top teams do already 😁😅

> **MarvinTMB** (2026-10-09 18:27, votes 5): You do not need NIST or any additional data for a better score.

> **Chen Ken** (2026-10-16 07:10, votes 2): Could you clarify two source-provenance cases for prize eligibility?
> 
> 
> MassSpecGym's supplement describes NIST20/23-assisted filtering of public-library spectra and states that NIST spectra were not disclosed or used in subsequent analyses. Does using NIST only to remove suspect public spectra make downstream weights trained on the retained public data ineligible? This is distinct from training on NIST spectra or NIST-derived pseudoannotations. The question concerns the filtering step; it does not assert that any particular checkpoint's entire lineage has been verified.
> 
> The Rules, section 2.5.a, provide an exception from relicensing incompatible input data and pretrained models, while the welcome announcement says external resources must allow commercial use and redistribution. For features derived solely from the provided competition training data, does a public contributor's noncommercial/share-alike label prevent use or reproduction of a winning model, or does the competition-data exception apply?
> 
> 
> Sources: MassSpecGym supplement, Rules, welcome announcement.

> > **Marie Killian** (2026-11-22 02:43, votes 0): Sorry for the delay in answering these questions!
> > 
> > 
> > Yes, MassSpecGym is allowed. 
> > As clarified in https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330, data with noncommercial licenses can be used in prize-eligible solutions, provided they comply with other competition rules.

> **David Healey** (2026-09-29 23:42, votes 6): I’m sorry, the NIST dataset is not permitted for solutions, any solution using or trained on NIST will be disqualified.  It is not freely available and its  license has restrictions on redistribution of itself or derivatives, including model weights.

> > **M Sato** (2026-09-30 01:19, votes 4): I understand that prize-eligible teams are required to disclose their methods, which should make it possible to review their data sources. However, is there any way to verify compliance for participants who are not eligible for prizes and are therefore not required to disclose their methods?

> > **greySnow** (2026-09-30 05:57, votes 10): How do you exactly plan to enforce this rule? We as participants don't have to disclose our solutions. In this sense, un-enforceable limitation actually put all the undisclosed results in qurstion (=every solution except those that disclose for price- and even 1st place don't have to disclose afaik he can just forgo the price, keeping his place and medal)
> > 
> > In LEAP there was a similar situation with a limitation that was enforceable only for disclosed solution, and after the competition ended the host said he want to enforce it for all gold range at the very least but turn out that by kaggle rule he cannot force non-price participanta to disclose their solutions and so it was enforced only for price-receiving participants, putting the legitimacy of all non-price medals in question.
> > 
> > This is not a theoretical question, when this competition finish every rule-abiding participant may very well ask himself if all the people above him did not use some NIST or similar source.
> > 
> > Well this is not the first time a competition is in such a situation….IDK I just don't like this uncertainty when its so easy to 'cheat'. All the people chasing medals should be aware to the situation (unless they are here mainly for price, then it's not a problem)

> > > **nofreewill42** (2026-10-01 09:06, votes 0): So if I understand it correctly (I'm new here), there is a possibility to cheat from inside kaggle's submission framework? How severe is it? If someone is just here for a medal, and they cheat, and they dont want to get caught and earn a medal, they wanna aim for landing outside the prize pool so their cheating wont be detected and keep the medal?

> > > **nofreewill42** (2026-10-01 09:07, votes 0): Is this "cheat" that severe?

> > > **nofreewill42** (2026-10-01 09:37, votes 0): if yes its that severe then how'bout hyperparam tuning and covering it up? lol, dont do that. if your medals are mainly from "cheatable" competitions, thats suss af

> > **yuanzhe zhou** (2026-10-01 11:16, votes 5): How would the host review solutions? Restricting data usage is very hard.

> > > **Sangram Patil** (2026-11-20 09:42, votes 0): space tech identification system

> > **Kurapapa** (2026-11-20 04:26, votes 0): Hi David and Marie,
> > 
> > I'd like to ask for clarification on two points regarding the NIST restriction discussed on September 29.
> > 
> > Our candidate-ranking pipeline uses a feature derived from PubChem depositor-source metadata, rather than NIST mass spectra themselves.
> > 
> > Specifically, the public dataset dmitriigluzdov/casmi26-pubchem-popularity-prior includes a combined flag indicating whether a molecular structure has a PubChem substance record deposited by at least one of these sources:
> > 
> > 
> > NIST Mass Spectrometry Data Center
> > MoNA
> > MassBank Europe
> > 
> > The flag indicates the existence of a substance record associated with one or more of these depositors. It does not contain the underlying mass spectra. Our pipeline uses this flag to apply a ranking bonus to candidate structures.
> > 
> > However, the three sources are combined into a single flag, so we cannot determine which depositor contributed to the flag for any given structure.
> > 
> > Could you please clarify the following?
> > 
> > 
> > Does using this combined PubChem depositor-source flag as a candidate-ranking feature fall under the competition's prohibition on NIST data?
> > 
> > If this usage is prohibited, and NIST cannot be separated from the other two sources, would removing the entire combined flag be necessary to comply with the rule?
> > 
> > 
> > If there are any relevant conditions or distinctions, a brief explanation would be greatly appreciated.
> > 
> > Thank you for your guidance.

> > > **Marie Killian** (2026-11-22 02:37, votes 0): If this information is available through PubChem, then it is allowed.

> **Yan Zhou** (2026-09-30 06:05, votes 2): This brings back some bad memories from the NeurIPS - Open Polymer Prediction 2025 competition.

> > **greySnow** (2026-09-30 06:28, votes 0): It was the same there too? How the situation enfolded?

> > > **Yan Zhou** (2026-09-30 06:45, votes 1): Yeah, it was pretty similar. There were the same concerns about external data and whether non-prize medalists would actually be checked.
> > > 
> > > In the end, I don’t remember anyone being disqualified over external data. Though honestly, that became a pretty minor issue compared to everything else that went wrong in that competition 😅

> > > **greySnow** (2026-09-30 06:59, votes 0): This is what I don't like with bio competitions..sigh

> **hengck23** (2026-10-02 01:53, votes 1): Another Kaggle competition called "Detect illegal use of forbidden training data (e.g., inducing poison data in hidden test data)". I think some papers claim to "detect" training data, maybe it is possible

> **PC Jimmmy** (2026-09-30 16:35, votes 0): When I was looking for additional data it seemed like the NIST price was outrageous.  Am I thinking of the wrong data set?

> > **greySnow** (2026-09-30 19:54, votes 0): Well a lot of people already would have access to it through lab/work/friends in a lab/work


---

## [744446] Exact duplicate MS/MS spectra with conflicting structure labels in train.parquet

Benedek Brandschott · posted 2026-09-29 20:38 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744446

I found 22 pairs of rows in train.parquet where the complete ms2_mzs and ms2_normalized_intensities arrays are exactly identical, but the inchikey14 labels differ. The 44 rows involve six pairs of distinct constitutional isomers. Within each pair, the precursor, adduct, instrument and collision-energy fields also match; one row comes from msdial and the other from riken.
For example, zero-based row positions 1573990 (msdial, Bergapten, BGEBZHIAGXMEMV) and 2371049 (riken, Xanthotoxin, QXKHYNVANLEOEG) share the same 13-peak spectrum at 19.5 eV. Rows 1573996 and 2371042 show the same label conflict at 6.5 eV. Another pair, 1607879 and 2194008, shares a 21-peak spectrum at 40.0 eV despite different structure labels.
The data description mentions removal of exact duplicate spectra. Were duplicates with different structure labels intentionally retained? Could you check the original library accessions or provenance for these records and advise whether either label should be corrected, or whether these rows should be excluded from training?
These are zero-based row positions in my train.parquet file (SHA-256: 9423f90ec08b941a9646b535bf0606183e86ff0c5a297978f5a70693d41bcd98).

> **Yanamii** (2026-10-07 05:38, votes 0): @davidhealeyenveda A related validation question: could a mapping from spectrum_id to the original library accession or acquisition group be made available? For a Class-1 validation set, the same structure needs to remain in the reference library, but copies of one measurement distributed through different libraries should stay in the same split. An acquisition-level identifier would help distinguish those cases, including spectra with slightly different rounding or filtering. If that provenance is unavailable, is there a recommended way to form an independently acquired query/reference split from the released data?


---

## [744417] What we've learned so far: the answer usually isn't in the library

Truthseeking · posted 2026-09-29 19:21 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744417

We've written up our progress so far and would really value feedback. In short: library matching scores zero once whole structures are held out; PubChem contains the answer for about 96% of our held-out spectra, but leaves around 10,000 candidates each; and simple single-bond fragmentation gives a real but modest ranking signal (16.7% top-25 against 8.9% for a mismatched-spectrum control).

The notebook has the summary, figures and four open questions: https://www.kaggle.com/code/truthseeking/casmi-2026-progress-report
The full 377-page record is here: https://www.kaggle.com/datasets/truthseeking/casmi-2026-experiment-compendium

We'd especially like to hear how others handle fragment rarity, matching tolerance and isomer separation.


---

## [744343] trick: train a smiles to MS/MS predictor too!

hengck23 · posted 2026-09-29 13:10 · last comment None · votes 20 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744343

Old experienced kaggler will know what this is for! Maybe ChatGPT and Claude know too.  

required for competition:

backward : generator(MS/MS, adduct) = smiles (de novo)

useful:

forward:  predictor(smiles, adduct)= MS/MS

(especially open-source predictor)

> **Barno Barno** (2026-09-29 18:58, votes 2): i remember a comment from a past competition that their winners generated 1TB or more training data

> **hengck23** (2026-10-01 21:56, votes 0): Enveda’s GrAFF-MS model
> Efficiently predicting high resolution mass spectra with graph neural networks
> https://proceedings.mlr.press/v202/murphy23a/murphy23a.pdf
> 
> note: "We train our model on the NIST-20 tandem MS library"
> https://github.com/murphy17/graff-ms

> > **hengck23** (2026-10-01 22:04, votes 0): my orginal idea is some RSI harness  + forward/backward spectrum to molecule modelling.
> > But it seems this idea has been partially explored
> > 
> > https://github.com/ChrisTho23/dMSdMol   
> > 
> > QOUTE: "Since models for both the forward (e.g., CFM-ID and GrAFF-MS) and backward problem (e.g., MS2Mol) have already been developed, we found this two-way approach to be very promising. We pursued a cycle contrastive GAN architecture, which allows us to create mappings between mass spectra and molecular structures, learning directly from the data in both directions."


---

## [744338] Are the publicly released GLACIER weights trained on MassSpecGym eligible for a prize-eligible solution?

Zero · posted 2026-09-29 12:57 · last comment None · votes 1 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744338

The weights are publicly released by the official coleygroup/ms-pred repository as open-source MassSpecGym-trained GLACIER weights, and are separate from the NIST-trained checkpoints that require a NIST license.
Repository: https://github.com/coleygroup/ms-pred
Could the organizers confirm that these MassSpecGym-trained GLACIER weights are compatible with the competition’s commercial-use / redistribution requirements?

> **Barno Barno** (2026-09-29 16:02, votes 1): Based on the hosts previous answer , i dont   see why not. MassSpecGym is allowed so is any model derived from that. https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742991#3527946

> **David Healey** (2026-09-29 18:28, votes 0): Yes, MassSpecGym is allowed, so is GLACIER

> > **Zero** (2026-09-30 02:58, votes 0): ok thank you


---

## [744172] A sharper trap hiding inside "don't analyze the visible test file

interface kotian · posted 2026-09-28 21:20 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744172

Building on Udam's lessons-learned post above (the "don't analyze the visible test.parquet" warning), we hit a nastier variant of the same trap that cost us a full submission, and it's specific enough that it's easy to miss even if you already know the general warning.
 The trap: if you build any candidate source as an offline static artifact that's filtered/keyed to the masses or
 formulas found in the visible test.parquet, that artifact is dead weight at grading time. The hidden file substituted in at scoring is a completely different set of molecules, so a mass-filtered static lookup keyed to the placeholder's masses matches essentially nothing. Your pipeline doesn't crash and doesn't error; it just silently falls back to whatever your baseline does when that data source is empty, and you get your baseline score back with the "new feature" looking like it did nothing at all.
 We only caught it because a fixed configuration scored identical to three decimal places against the exact baseline it should have clearly beaten a coincidence too precise to explain any other way. The fix: any data-source construction that depends on target masses/formulas has to happen live, inside the scored run, computed from whatever test file is actually present when the code executes, never precomputed from the visible placeholder file, even indirectly through a "prefetch" or cached lookup step.
 If your score plateaus exactly at your no-extra-data baseline after adding some mass/formula-keyed external source, this might be why it's worth checking before concluding the data source itself doesn't help.
 Also happy to compare notes with anyone working the candidate-generation-expansion angle, or team up if it makes sense, feel free to reply or DM.


---

## [744011] Test is 100% timsTOF, train is 46%: a train/test shift checklist before you build a reference library

Md Kishor Morol · posted 2026-09-28 08:58 · last comment None · votes 5 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744011

I compared the metadata of the current train.parquet with the visible test.parquet. The spectra arrays aren't needed for any of this. A few differences matter for anyone building a retrieval library or training on train:





train (2.54M spectra, 276k molecules)
visible test (1,213 spectra, 400 molecules)




Instrument
46% timsTOF, 30% Orbitrap, the rest QTOF / ion trap / QqQ
100% timsTOF


Adducts
52% [M+H]+, 18% [M-H]-, 13% dimers ([2M+Na]+, [2M+H]+, [2M-H]-)
79% [M+H]+, 16% [M-H]-, no dimers


Precursor m/z
median 350, but min 2 and max ~2.4 million
245–460, median 329


Collision energy
same energies written as 60, 60.0 and [60.0]
clean 20 / 40 / 60 and stepped 20,40,60 (plus negatives)



What I'd do with it:


Weight or filter by instrument. Fragmentation differs between Orbitrap (HCD) and timsTOF (CID), so a timsTOF-only (or timsTOF-weighted) reference set is probably a better match for test. Instrument names come in ~15 spellings (QTOF, qTof, qtof, LC-ESI-QTOF, …), so normalise them first.
Drop dimer adducts from the library, or at least from the candidate ranking. None of them appear in test.
Drop impossible precursors. Anything outside roughly 50–2,000 m/z is a unit or parsing error.
Parse collision energy into numbers before using it as a feature. Otherwise 60, 60.0 and [60.0] look like three different settings.
Build CV from the same slice: positive and negative mode in about the test's 80/20 ratio, [M+H]+ / [M-H]- dominant, with precursors 240–470. And split by inchikey14, never by spectrum, or the same molecule ends up on both sides.

One caveat: this is the visible test file. The hidden test used at scoring may be larger, but a code competition's visible test is usually drawn the same way.

Numbers come from a metadata-only script (no spectra loaded). Happy to share it if useful, and if you've seen the timsTOF-only subset help or hurt your CV, I'd like to hear it.


---

## [743974] All you need is a good ranker

Adarsh · posted 2026-09-28 05:11 · last comment None · votes 29 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743974

When I started this competition, I thought the hardest issue would be finding the right molecule. Turns out, the bottleneck is the ranker. (of course, excluding Regime C)

For instance, my CV scores MRR @ 25 : 0.584 in Regime B and 0.846 in Regime A

Among them, number of molecules not in my top 25 are very low:- (below are CV MRR scores)





On an unrelated note, it's so sad to see instances where the true structure isnt part of my guesses, but the guesses my pipeline makes is so close



Also, feel free to use my ranker if it helps anyone : https://claude.ai/artifact/VAQDJb8q7hLFyhv66hWMNL
(It is still at Phase-0 and very unstable, so if anyone is using it, please share some feedback)

It is very useful to visualize and see where you went wrong and its very fun to visualize these molecules

> **Zejun_** (2026-09-28 14:52, votes 1): Your dashboard is amazing! Simple but informative, did you use AI to make it? Could you open source the UI or prompt?

> > **Adarsh** (2026-09-30 18:03, votes 0): Thank you !
> > 
> > Yes, the app was made by Claude code. I'm still building it, it's not very user-friendly right now ;-;

> **kenneth uchegbu** (2026-10-01 19:33, votes 0): please what is the path to Concatenate key spectral metadata as tabular features: precursor_mz, ionization_mode, adduct (one-hot encoded), collision_energy_ev, and instrument_type.


---

## [743774] CFM-ID 4 pretrained models (trained on METLIN) — eligible for prize-winning solutions?

gennexuslabsDDM · posted 2026-09-27 00:45 · last comment None · votes 2 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743774

Hi David, a follow-up to threads 741912 (CFM-ID spectra generated from COCONUT structures are compliant) and 742193 / 742991 (weights derived from proprietary libraries such as NIST or METLIN are not eligible).

The ESI models shipped with CFM-ID 4 (cfm-pretrained-models/cfmid4 in the Bitbucket repo, and the Docker image) were trained on METLIN. The CFM-ID 4.0 paper states: "We used experimental ESI-MS/MS data obtained from the Scripps Research Institute's Metlin MS database to train CFM-ID 4.0" (Wang et al., Anal. Chem. 2021). The same stock models produced the public ISDB in-silico spectral libraries (CC BY 4.0) that some participants may be using.

Could you clarify which reading is right for a prize-eligible solution?
(a) CFM-ID 4 as shipped, and spectra predicted with its stock models (including ISDB), are fine because the tool itself is LGPL and publicly available; or
(b) the stock models count as METLIN-derived weights and are not eligible, so CFM-ID could only be used after retraining (cfm-train) on open data such as train.parquet or MassSpecGym.

Thanks — better to know now than at solution review.

> **David Healey** (2026-09-27 17:57, votes 0): Thanks for this question. CFM ID 4 is fine.  It's published by a major lab in a major journal, so we'll proceed with the assumption that the authors had permission to distribute the weights.


---

## [743569] Is Enveda's public Enveda-180 Zenodo release allowed as external data?

michael duong · posted 2026-09-26 08:34 · last comment None · votes 1 · comments 4 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743569

Hi David / Enveda team,

A short question on external data. Enveda's Enveda-180 spectral library is public on Zenodo (record 21346580, CC BY 4.0). Is it allowed as external data in a prize-eligible solution, both for training models and as a reference library at inference?

Related to 743368: will the hidden evaluation spectra include precursor ion mobility (1/K0 or CCS), or keep the same columns as the provided test.parquet?

Thank you.

> **David Healey** (2026-09-27 17:51, votes 0): Yes you can use the Zenodo release

> > **michael duong** (2026-09-28 01:54, votes 0): Thanks David, that answers the first part. Could you also confirm the second question: will the hidden evaluation spectra include precursor ion mobility (1/K0 or CCS), or keep exactly the same columns as the provided test.parquet? Thank you.

> > > **Marie Killian** (2026-09-28 17:37, votes 0): No, the test set does not include 1/K0 or CCS. It has the same columns as provided in test.parquet.

> **PC Jimmmy** (2026-09-27 15:18, votes 0): I was under the impression that the enveda-180 library is part of the train data now.  Have you found differences?  
> 
> From the data page
> 
> enveda-180    1,153,785   182,941 Enveda's published dataset, acquired on the same Bruker timsTOF as the test set. Consistent and instrument-matched, but the chemistry is synthetic drug-like screening compounds, a different region of chemical space from the test molecules.


---

## [743395] Possible one-electron offset in positive-mode m/z

Bryce Hedelius · posted 2026-09-25 22:31 · last comment None · votes 3 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743395

In the Enveda-180 processing code, the positive-mode m/z calibrants are sodium formate clusters built as SOME_POLYMER_UNIT_MZ * num + SODIUM_MAYBE_MZ (calibration.py, line 45), with SODIUM_MAYBE_MZ = 22.989769 (line 14).

That is the mass of the neutral Na atom (NIST). Subtracting one electron (0.55 mDa, CODATA) gives Na⁺ = 22.989221 Da, so every positive cluster reference is 0.55 mDa too heavy. The negative-mode clusters use HCOO⁻ = 44.998203 Da, which correctly includes the electron.

The released data is consistent with this. Fragment masses read 0.49 mDa higher in [M+H]⁺ spectra than in [M−H]⁻ spectra, and the gap is roughly the same at every m/z.

If your peak matching tolerance is 0.01 Da or more, this won't affect you. It matters more for tight fragment-formula matching. Subtracting ~0.5 mDa from positive-mode MS2 m/z values corrects it.

Could the organizers confirm whether the hidden test spectra went through the same calibration?

> **David Healey** (2026-09-29 19:51, votes 2): Thank you for your patience on this.  Tracking down which test spectra were processed with this version.


---

## [743368] Are ion-mobility / CCS fields available for the evaluation spectra?

Vedrin Jeliazkov · posted 2026-09-25 19:08 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743368

@davidhealeyenveda (sorry to ping — question for the organizers)

Hi! Thank you for the quick clarifications this week, they've been very helpful.

A data-schema question: the frames list TimsTOF-style instrument_type values, and Enveda's own public releases (e.g. the enveda-180 dataset) carry a precursor ion-mobility field — but the train.parquet / test.parquet frames we receive contain no IM / 1/K0 / CCS columns. Could you confirm whether the source spectra behind the evaluation (hidden) set carry precursor ion-mobility or CCS values at all, and whether such a field is intended to be exposed (or was deliberately excluded from the task inputs)?

We ask because collision cross-section looks like a natural tie-breaker for isomer pairs in this task, and we'd like to know whether exploring that direction is meaningful for the final scoring set before investing in it. If it's deliberately excluded, that's a perfectly good answer — we just want to build against the right assumptions.

Thanks a lot for your time and for running the competition!

> **David Healey** (2026-09-27 18:01, votes 0): Its deliberately excluded; the test set has no CCS values.


---

## [743254]  Lessons from ~30 submissions: where the MRR actually goes

Udam Liyanage · posted 2026-09-25 11:44 · last comment None · votes 14 · comments 4 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743254

We've spent a lot of submissions learning what does and doesn't move the score in this competition. No code or solution here, just measurements and pitfalls that might save others some time.


Don't analyse the visible test file. As the data page says, test.parquet is a placeholder drawn from train.parquet, and submissions are re-run on a hidden file. Statistics or outputs computed on the visible file tell you nothing about the score. We lost two submissions to this before re-reading the data page.

Evaluate exactly like the metric. Matching is on InChIKey14 after RDKit tautomer canonicalisation. Deduplicate your candidate list with the metric's key, not raw InChIKeys, or you waste slots on tautomers of the same structure. On our holdout, about 8% of molecules had a tautomer copy of the truth under a different PubChem key.

Most database-route errors are isomer errors. When the true structure is in our candidate list but not ranked first, the wrong winner has the same molecular formula about 98% of the time. Formula scoring and mass windows aren't the lever; separating constitutional isomers is. A small "same-formula isomer panel" (truth plus its best-scoring isomers) made a much more sensitive development metric than overall MRR.

Mass window width barely matters on timsTOF. On instrument-matched timsTOF spectra, 99% of precursor masses were within about 5 ppm. Going from 8.5 to 10 ppm left candidate counts essentially unchanged: the window is full of exact-mass isomers anyway.

Curated NP databases didn't add coverage beyond PubChem ∪ COCONUT for us. For public-library molecules missing from PubChem ∪ COCONUT, ChEBI, LIPID MAPS and NPAtlas contained none of them. Membership flags in curated databases also looked great on public holdouts and hurt on the leaderboard (holdout molecules are over-represented in curated DBs).

Be careful with "novel molecule" simulations. Deleting the true structure from the database and asking whether a derivative generator recovers it overstated reach about 3× for us, compared with molecules that are genuinely absent from the databases. Validate novelty work on real absent molecules. In our hands, adding generated candidates to the final list has not yet paid off on the leaderboard, even when only inserted for molecules predicted to be novel.

Know your noise floor. One test molecule is worth about 0.0025 MRR. Retraining the same GBDT ranker with a different random seed moved our holdout MRR by up to ±0.007. Compare averages over several seeds, and don't chase differences below about 0.005.

Your two best proxies can disagree. We track a public-library class-2-style holdout and a small timsTOF natural-product panel. For one change the public holdout predicted the leaderboard gain while timsTOF was flat. For another, the reverse. When a change targets natural-product chemistry specifically, the timsTOF panel was the better predictor for us. Watch both.

For database candidates, the remaining errors are about connectivity. Once the formula is right, similarity signals that don't "see" how atoms connect plateau quickly. Evidence that depends on the structure itself (in-silico fragmentation and similar) is where we found gains.


Good luck everyone, and happy to discuss.

> **NeckBeard** (2026-09-29 11:54, votes 0): Thank you for this — the isomer-panel point in particular changed what we work on. Three questions, and some measurements of our own in return.
> 
> 1. How do you construct the same-formula isomer panel?
> 
> You describe it as "truth plus its best-scoring isomers". We currently use all same-formula candidates from our pool (median 46 per molecule, 90th percentile 168). Do you cap it to a small top-N, and scored by which channel? We are unsure whether a small panel is more sensitive because it removes easy decoys, or whether it risks selecting for whatever channel was used to pick the isomers.
> 
> 2. Did your in-silico fragmentation gains show up on the leaderboard, or only offline?
> 
> We improved our fragmentation scorer and measured +0.065 MRR (0.324 to 0.388, paired t = 4.6, n = 241) on our isomer panel. Given a leaderboard noise band of roughly ±0.02, a single submission cannot tell us whether that transferred — ours moved 0.341 to 0.336, i.e. nothing. Did an offline fragmentation gain of comparable size move your leaderboard score, and by roughly how much?
> 
> 3. Is PubChem net-positive in your candidate pool?
> 
> You mention "PubChem ∪ COCONUT". Our pool is training structures ∪ COCONUT only, so Class-2 molecules present in PubChem but not COCONUT are unreachable for us. A public measurement here reports full-PubChem expansion (top-50 isomers by a fingerprint model) dropping LB from 0.335 to 0.205. Do you find PubChem net-positive, and if so what keeps the extra decoys from eating the recall gain — a curated subset, a formula constraint, or ranking changes?
> 
> 
> What we measured, in exchange. Isomer panel, 241 enveda-np-examples molecules, all same-formula candidates, paired t-tests. Baseline is the common MetFrag-lite formulation: all cleavages equal, sqrt intensity, 0.01 Da tolerance, H shifts -2..+2.
> 
> What helped:
> 
> 
> 
> 
> change
> dMRR
> t
> 
> 
> 
> 
> down-weight 2-bond cleavages (x0.6 vs 1-bond)
> +0.030
> +2.6
> 
> 
> linear intensity instead of sqrt
> +0.017
> +2.0
> 
> 
> tolerance 0.005 Da instead of 0.01
> +0.005
> +1.0
> 
> 
> H shifts -2..+3 instead of -2..+2
> +0.010
> +1.2
> 
> 
> all four combined
> +0.065
> +4.6
> 
> 
> 
> What did not help:
> 
> 
> 
> 
> change
> dMRR
> t
> 
> 
> 
> 
> bond-cleavage propensity weights
> -0.002
> -0.1
> 
> 
> allowing 3-bond cleavages
> -0.031
> -2.1
> 
> 
> penalising fragments reachable many ways
> -0.015
> -2.3
> 
> 
> subtracting a chance-match baseline
> ~0
> -
> 
> 
> 
> The propensity weights were hand-written from ordinary fragmentation chemistry: aromatic bonds nearly unbreakable, heteroatom-adjacent bonds favoured, benzylic and carbonyl-alpha positions favoured, ring bonds discounted. They did nothing, and they diluted the parsimony effect when combined with it. The pattern we read is that parsimony helps and hand-written cleavage chemistry does not — the useful signal is "how few cleavages does this candidate need", not "which bond should break".
> 
> On isotopes. The MS2 peak lists retain the precursor and its M+1 / M+2, since peaks up to precursor + 2 Da are kept. Restricted to spectra where the precursor is above 30% of the base peak and the collision energy is low, log(observed M+1/M0) = 0.998 * log(theoretical) - 0.083 with residual sd 0.251 — essentially unbiased, so carbon count is recoverable to about +-25%. But it is usable for only ~41% of molecules and adds only +0.011 MRR on top of precursor mass alone, so we dropped it. M+2 is suppressed about 9x and is unusable.

> > **Udam Liyanage** (2026-09-29 12:43, votes 0): Thanks for sharing this, and especially for publishing the ablation with t-values. Answers below as far as I can.
> > 
> > 
> > Panel construction. Ours is the truth plus its best-scoring wrong same-formula candidates, capped at a few dozen and ordered by our first-stage ranking. Yes, the small panel is more sensitive: it drops the easy decoys that dilute differences between scorers. You're right about the risk, though. Whatever channel picks the rivals biases the panel toward that channel's blind spots. We deal with it by never trusting one panel: the same change has to hold on panels built from different datasets, and on the full candidate lists, before we believe it.
> > 
> > Offline vs leaderboard. Fragmentation gains did reach the leaderboard for us, but only the large ones, confirmed on held-out molecules the scorer never saw. Our rule of thumb: offline gains below about 0.03 were invisible on the public leaderboard, and several panel gains shrank a lot once combined with our other features. So your 0.341 → 0.336 doesn't surprise me. With about 130 public molecules, one submission can't separate +0.02 from zero. We rely on held-out molecules much more than on the leaderboard.
> > 
> > Candidate pool. Net positive for us, but only together with a ranking step that can handle same-formula decoys. A bigger pool raises recall and makes the isomer problem harder at the same time, so how much it helps depends mostly on how well you rank within a formula. Adding many decoys without that step can easily cost more than it gains, which fits the number you quote.
> > 
> > 
> > Your parsimony finding matches ours: "how few cleavages does this candidate need" carried more signal than hand-written bond-propensity rules. Thanks also for the isotope analysis. It's a neat result, even if the payoff turned out small.

> > > **NeckBeard** (2026-09-29 13:01, votes 0): Thank you — this was more useful than I expected, and one sentence of it made us go back and re-measure.
> > > 
> > > Your "held-out molecules the scorer never saw" caught a real mistake of ours. We had tuned four fragmentation hyperparameters (cleavage-count weight, intensity exponent, mass tolerance, H-shift range) by grid search on the same 241-molecule panel we then reported the t-value from. So our +0.065 was a selected maximum, not an out-of-sample gain.
> > > 
> > > We rebuilt panels from four other query sets, kept the configuration frozen, and re-ran:
> > > 
> > > 
> > > 
> > > 
> > > panel
> > > baseline MRR
> > > ours
> > > dMRR
> > > t
> > > n
> > > 
> > > 
> > > 
> > > 
> > > enveda-np-examples (tuning set)
> > > 0.324
> > > 0.388
> > > +0.065
> > > 4.60
> > > 241
> > > 
> > > 
> > > gnps
> > > 0.576
> > > 0.607
> > > +0.031
> > > 1.99
> > > 250
> > > 
> > > 
> > > riken
> > > 0.406
> > > 0.427
> > > +0.020
> > > 1.66
> > > 250
> > > 
> > > 
> > > mona + msdial
> > > 0.385
> > > 0.424
> > > +0.039
> > > 2.82
> > > 250
> > > 
> > > 
> > > massbank
> > > 0.474
> > > 0.481
> > > +0.008
> > > 0.64
> > > 250
> > > 
> > > 
> > > pooled, held out
> > > 
> > > 
> > > +0.023 ± 0.007
> > > 3.45
> > > 1000
> > > 
> > > 
> > > 
> > > So tuning on the evaluation panel inflated the effect by about 2.8x. The direction holds on all four held-out panels, so the improvement is real, but it is +0.023, not +0.065.
> > > 
> > > That lands right under your threshold — and it predicts our leaderboard result exactly. We submitted the change and went 0.341 to 0.336, i.e. nothing. Your rule of thumb ("below about 0.03 was invisible") and our honest held-out number agree, which is the most reassuring thing we've measured in this competition so far.
> > > 
> > > One follow-up, if you don't mind: is your ~0.03 threshold measured on the isomer panel scale, or on full candidate lists / a predicted-LB scale? Panel MRR and full-list MRR differ by a lot in our setup (0.32 vs 0.37 for the same scorer, and panel size varies 10x between query sets), so we're not sure we're comparing against the same yardstick.
> > > 
> > > On the candidate pool. Your point that a bigger pool only pays off "together with a ranking step that can handle same-formula decoys" is something we had set ourselves up to miss: we deliberately submitted the pool change and the fragmentation change as separate single-variable experiments, which by your account should show nothing for either. We have just added PubChemLite CC0 (+385,760 structures not already in COCONUT, pool 712k -> 1,074k) and will test it both alone and combined with the fragmentation scorer. Will report both numbers here.
> > > 
> > > Thanks also for the panel-construction detail. We will add a capped, first-stage-ranked variant alongside the all-candidates one, and adopt your rule of requiring a change to hold on several panels before believing it. That rule alone would have saved us a submission.

> > > **Udam Liyanage** (2026-09-29 17:28, votes 0): Great follow-up, and an honest re-measurement. The drop from +0.065 to +0.023 once the tuning panel is excluded is exactly the kind of thing that's easy to miss.
> > > 
> > > On the yardstick: our ~0.03 is on the leaderboard's scale, meaning full candidate lists scored end to end, not panel MRR. It mostly reflects the public leaderboard's noise. With roughly 130 molecules, the standard error of the difference between two submissions is around 0.016, so anything much below two of those can't be told apart from zero.
> > > 
> > > A panel gain shrinks twice before it reaches that scale:
> > > 
> > > 
> > > Dilution. Only the molecules whose outcome is actually decided among same-formula isomers can move. In our setup that's roughly a third, so a +0.03 panel gain is worth on the order of +0.01 overall.
> > > Overlap. Part of a new scorer's signal is usually already carried by the rest of the pipeline, so the combined gain is smaller than the gain alone.
> > > 
> > > Your +0.023 held-out panel gain landing on 0.341 → 0.336 is therefore what we'd expect. As a rough conversion, multiply a panel gain by the share of your molecules that are isomer-limited, then discount for overlap.
> > > 
> > > Good luck with the PubChemLite test. Testing it together with the fragmentation change is the right call.


---

## [743236] Delivering models trained on the Competition Data

Asir Can Aslan · posted 2026-09-25 10:01 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743236

Hi, two questions about the winner's obligations.


Model weights: our neural networks, LightGBM rankers and a reference spectral library are trained on or derived from the Competition Data (CC BY-NC 4.0). Rule 2.5.a says that for input data with an incompatible licence we do not need to grant an open-source licence. Should we deliver these weights to the Sponsor under MIT together with the code, or under that clause (code under MIT; weights and derived data delivered only to the Sponsor, not published)?

Private datasets: our notebook uses private Kaggle datasets that we build in advance (a PubChem mass index, a COCONUT table, a reference library built from train.parquet, and the model weights). For the winner package, is it acceptable to share these datasets privately with the Sponsor, together with the scripts that rebuild them from the public sources? PubChem Extras files are updated continuously, so a rebuild would use a newer snapshot.


Thank you!

> **David Healey** (2026-09-25 23:00, votes 0): The Competition Data in train.parquet is a compilation of open-source databases, and so models trained on it can be open-sourced.   Sorry for the licensing confusion on that; the test data when it is released will be restricted to noncommercial use. 
> 
> I'm not sure I fully understand the question, but the winning solutions should be open-sourced.  And the artifacts you describe seem acceptable open-source-derived solutions.


---

## [743234] Using COCONUT as a candidate database

Asir Can Aslan · posted 2026-09-25 10:00 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743234

Hi, and thank you for hosting this competition.

You confirmed in the thread "External structure databases for Class 2 retrieval" that PubChem structures for retrieval are acceptable for prize-eligible solutions. Could you confirm the same for COCONUT?

We use the public COCONUT 2.0 download, which COCONUT releases under CC BY 4.0 (its download page says CC0), for candidate structures and natural-product features. COCONUT's documentation also says that the rights to the original data remain with the source collections, and some collections have their own terms (for example, FooDB is listed as CC BY-NC 4.0).

Is COCONUT's own licence sufficient, or should structures that come only from collections with non-commercial terms be excluded?

Thank you!

> **David Healey** (2026-09-25 17:33, votes 0): Yes, COCONUT's own license is sufficient.


---

## [743064] I am Kenneth by name and i am a graduate of chemistry that has been into machine for over 4 months. i am looking for people that want to join my team so we can put heads together to secure the bag. Thank you. now

kenneth uchegbu · posted 2026-09-24 19:34 · last comment None · votes -2 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743064

Please try to respond


---

## [742991] Do MassSpecGym-trained open weights satisfy the training-data licence rule?

Marc Silveira · posted 2026-09-24 14:17 · last comment None · votes 2 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742991

Hi David / Enveda team,

A clarification request on the open-weights rule from discussion 742193 ("open-weight models are acceptable only if distributed in compliance with the licence for the data they were trained on"), because it decides whether several publicly available models can be used in a prize-eligible solution.

The case: MassSpecGym (Bushuiev et al., NeurIPS 2024) is released by its authors under MIT on Hugging Face and GitHub, and its datasheet states no third-party restrictions. Several open models are trained on it and released with permissive code licences — e.g. ICEBERG 2.1's MassSpecGym checkpoints (coleygroup/ms-pred, MIT; the README labels them "open-source" and separately gates the NIST-trained weights behind proof of a NIST licence), and the MIST encoders released with FRIGID.

The ambiguity: MassSpecGym was assembled from MoNA, MassBank and GNPS. MassBank licenses per record and includes CC BY-NC / SA entries; the GNPS library exports it draws on include third-party imports such as HMDB (non-commercial terms). The aggregate dataset's declared licence is MIT; some of its constituent records carry stricter terms.

The question: for rule 742193, is compliance judged against the declared licence of the training dataset as released by its authors (MIT here), or against the record-level licences of the dataset's upstream sources? Concretely: are ICEBERG 2.1 / MIST weights trained on MassSpecGym acceptable in a solution released under MIT?

A general principle would help everyone plan, since this affects any model trained on the public spectral libraries, including ones several teams are already using. Thanks — and thanks for the fast answers so far.

> **David Healey** (2026-09-25 04:00, votes 1): Thank you for asking.  For the purposes of solution eligibility, we consider MassSpecGym and models trained on it and released with permissive licenses as fair game.
> 
> For the aforementioned rule, what we had in mind to avoid are datasets like NIST, whose licenses aggressively restrict distribution of model weights  (or proprietary commercial datasets like  METLIN, or those distributed by the mass spectrometer companies). I am not aware of prominent open-sourced pretrained models that are trained on those datasets; most of them are not even downloadable.  But if they do exist they would not be eligible.  I hope this helps with calibrating the level of data restrictiveness we are thinking of.  I will add this distinction to the other thread.  Happy to continue answering for specific cases like these.

> **علي الخليفاوي** (2026-09-25 06:41, votes 0): وضعت قانون في صفحتي يبين نوع العنصر او الجسيم من خلال اطياف المادة وكان التطابق 99بالمئة


---

## [742789] My submission is showing scoring... for last 3hrs is this normal?

Pratham · posted 2026-09-23 13:31 · last comment None · votes 0 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742789

submission.csv is running from last 3 hours.

> **Moran Zavdi** (2026-09-27 20:35, votes 0): ok, my is running 1 hour

> **Victor Sung** (2026-09-27 20:07, votes 0): My submissions also takes a few hours for this competition.

> **sarathchi** (2026-09-23 14:31, votes 0): Is your notebook running a big transformer job?


---

## [742463] All submissions since Sep 16 fail or score 0 - hidden test rerun issue

woldy · posted 2026-09-22 06:27 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742463

My full-pipeline notebooks have failed every submission since Sept 16 evening (previously scored fine, best 0.233), while the same kernel versions run cleanly interactively. Minimal kernels (passthrough, byte-exact train lookup, offline wheel installs + model loading) all score fine, so the rerun channel and attached datasets are healthy - only the full pipeline fails, now wrapped in fallbacks so it scores 0.000 instead of throwing. Since interactive runs on pinned inputs succeed, the difference is the hidden test itself. Could the hosts check the server-side rerun logs for my submissions (woldywei/casmi26-evidence-v12..v17)? Thanks!

> **inversion** (2026-09-23 23:20, votes 0): We are unable to provide individual support for unsuccessful runs. This is a list of things that might help.
> 
> https://www.kaggle.com/code-competition-debugging


---

## [742278] Test spectra appear verbatim in train.parquet (all 400 molecules).

Odim David Emeka · posted 2026-09-21 05:19 · last comment None · votes -5 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742278

Hi Enveda team,
While building a spectral library baseline I found that the test spectra are present unchanged inside train.parquet, which makes the labels recoverable. Flagging it early so it can be corrected rather than sat on.
What I found
Every one of the 1,213 rows in test.parquet has a byte-identical counterpart in train.parquet: the ms2_mzs and ms2_normalized_intensities arrays match exactly, not approximately. Those matches cover 400 of 400 test molecules, and all of them come from the enveda-180 ingest library. 399 of the 400 map to a single inchikey14; one (m_6ebcf9) matches two different structures.
How to reproduce
Hash the raw peak arrays on both sides and intersect:

import hashlib, numpy as np, pandas as pd, pyarrow.parquet as pq
def sig(mzs, ins):
  h = hashlib.blake2b(digest_size=16)
  h.update(np.asarray(mzs, dtype=np.float64).tobytes())
  h.update(np.asarray(ins, dtype=np.float64).tobytes())
  return h.hexdigest()
test = pd.read_parquet("test.parquet")
test_sigs = {sig(m, i) for m, i in
           zip(test.ms2_mzs, test.ms2_normalized_intensities)}
pf = pq.ParquetFile("train.parquet")
cols = ["inchikey14", "ms2_mzs", "ms2_normalized_intensities", "ingest_lib"]
hits = 0
for rg in range(pf.metadata.num_row_groups):
  df = pf.read_row_group(rg, columns=cols).to_pandas()
  hits += sum(sig(r.ms2_mzs, r.ms2_normalized_intensities) in test_sigs
              for r in df.itertuples())
print(hits)   # 1215 rows matching 1213 test spectra
</pre>

  **
  A quicker smell test: run any binned-cosine library search of test against train. Every test molecule returns a best match of exactly 1.000. For comparison, the same code on a held-out split of train (query spectra removed from the library) gives a median around 0.94 — so 1.000 across the board is the tell.
  Why it matters
  As it stands, a lookup table scores close to the 1.0 ceiling on MRR@25 without doing any structure elucidation, which isn't the task you set. I haven't submitted a solution built on this, and I'm not posting the recovered structures.

  Happy to share more detail privately if useful.

> **PC Jimmmy** (2026-09-21 17:12, votes 2): test.parquet — the spectra to identify. One row per spectrum; the structure is not given. Note: the file you see is comprised of examples from the training dataset; it will be replaced by the hidden test set during re-run, and will be approximately the same size.
> 
> Is this the reason for your finding?
> 
> Also - sharing more detail privately sounds a bit like a violation of the rules.  Hopefully you just meant you would be happy to discuss in more detail in this post if folks have questions.


---

## [742275] External data rules: free pretrained checkpoints trained on NIST-derived spectra

Ghaisan · posted 2026-09-21 04:47 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742275

Hi, a question about Rule 2.6.a, which says external data must be "publicly available and equally accessible … at no cost".

Several published MS/MS models release their pretrained checkpoints for free under permissive licences (MIT or Apache), but their training spectra came partly from NIST-derived collections (for example NPLIB1), which are not free to obtain.

Are such checkpoints acceptable for use in a winning submission, given that the checkpoint itself is free and publicly available but part of the data it was trained on is not?

Thank you!

> **Frenio Redeker** (2026-09-23 02:10, votes 0): My sense is that pretrained models published under MIT or Apache licenses are fine if their public release wasn't in itself in violation of the licenses of their underlying training data.
> 
> Edit: Just pasting an exchange from a different thread  below since it seems relevant.
> 
> 
> Rules on Open weights?
> 
> Barno Barno:
> 
> "Are all open weights models fair game or does one have to check & make sure if their training corpus/training data source is openly available ?"
> 
> David Healey (Competition Host):
> 
> "Good question. We can’t blanket approve all open weights models. It should be fine as long as the open weight model is distributed in compliance with the license for the data it was trained on.
> 
> For example there are proprietary commercial mass spec data sets that restrict redistribution of themselves or derivatives like model weights. Publishing such model weights under an open source license would still be in violation."


---

## [742274] Clarification on scoring edge cases and novelty-class definitions

Ghaisan · posted 2026-09-21 04:46 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742274

Hi, thanks for hosting this competition. A few clarification questions so that local validation can match the official evaluation exactly:


Empty entries in the prediction list. How does the evaluator treat an empty entry inside the semicolon-separated list, for example A;;B? Is B counted at rank 2 or rank 3? And does a trailing ; count as a guess, or could such a row be rejected?

Reference implementation of the metric. Would you be able to share the evaluation code, or a reference implementation, including the exact RDKit 2026.03.3 tautomer canonicalisation settings used before taking the InChIKey first block? That would let everyone reproduce the scoring precisely.

Novelty classes and COCONUT. The data page defines class 2 as structures in PubChem or COCONUT, and class 3 as structures not in PubChem at all. Can a class 3 molecule be present in COCONUT (in COCONUT but not in PubChem), or is class 3 absent from both databases?


Thank you!

> **David Healey** (2026-09-23 00:04, votes 0): Hi, and thank you for participating!
> 
> 
> Empty entries are discarded before ranks are assigned. A;;B is read as two guesses, so B is at rank 2, not rank 3. A trailing ; is not a guess and does not affect your score;
> 
> The evaluation code is linked in the Overview section.  It is here: https://www.kaggle.com/code/metric/casmi-mean-reciprocal-rank. 
> 
> Class 3 is absent from both PubChem and COCONUT.


---

## [742265] Clarifications: eligibility of public model weights, live grader version, accepted GPUs

Fernando Faria · posted 2026-09-21 03:16 · last comment None · votes 0 · comments 4 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742265

Three questions for the hosts/staff, so teams don't find out late.

1. Public artifacts derived from train.parquet. Some public Kaggle datasets contain model weights or ranker-training rows that were produced from train.parquet (CC BY-NC 4.0) and are labelled CC0 by their uploader. Given thread 741844 and the MIT winner license: may a prize-eligible solution use such third-party artifacts as published, or must the weights be trained by the submitting team from train.parquet? Does the answer change for weights a team trained itself on train.parquet?

2. Grader version. Is the live scorer identical to the published metric/casmi-mean-reciprocal-rank (v13)? In v13, an unparseable guess only consumes a rank position, and I checked locally with RDKit 2026.03.3 that filler after the correct answer does not change the score. One forum post (thread 742088) reports a submission padded with filler SMILES scoring 0.000, so I'd like to be sure the live grader treats invalid SMILES the same way.

3. Accelerators. The Overview says "GPU Notebook <= 9 hours" without naming a GPU. Are P100 sessions accepted for submissions, or only T4? (Some earlier Kaggle code competitions refused P100.)

Thanks!

> **Abhinav Kumar** (2026-10-04 08:01, votes 0): Thanks, David, that's very helpful on pretrained weights. One follow-up on code, so teams don't find out late:
> some public models are loaded through small Python files (a model definition and a featurization module) that
> carry no licence header, and the dataset licence field says "Other". For a prize-eligible solution, do such
> files need an explicit OSI-approved licence (rule 3.6.c), or is attaching them to a public competition notebook
> enough (3.6.b)? And for winners (2.8), is citing and linking public weights sufficient, or must the winner's
> package include training code that reproduces them?

> > **Marie Killian** (2026-10-14 19:59, votes 0): Hi @abhinavkumar93 ! 
> > 
> > Use of public competition datasets and code shared by other competitors (including code files inside public models) is allowed, provided they come from permissible sources and comply with applicable licensing requirements. 
> > 
> > For pretrained model weights, citing or linking the weights alone is not sufficient. The original training code and access to the permitted training data needed to reproduce them must also be available.

> **Marie Killian** (2026-09-28 14:46, votes 0): We've clarified 2 and 3:
> 
> 2: The live scorer is identical to the published casmi-mean-reciprocal-rank v13. It has not changed. We are investigating the concerns raised in the thread you referenced.
> 
> 3: The P100s have been sunsetted. Here's a post with the announcement and suggestions of alternative options. (https://www.kaggle.com/discussions/product-announcements/735239)

> **David Healey** (2026-09-25 04:15, votes 0): I will address #1, and we'll double check with the Kaggle hosts on #2 and #3.
> 
> Yes, any open source models trained on train.parquet are fair game.  train.parquet is compiled from open source libraries and we are essentially just redistributing them with some minor touching up and normalization.


---

## [742193] Rules on Open weights?

Barno Barno · posted 2026-09-20 16:41 · last comment None · votes 1 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742193

Are all open weights models fair game or does one have to check & make sure if their training corpus/training data source is openly available ?

> **David Healey** (2026-09-25 04:10, votes 1): I will add here some clarification about what we have in mind.  Many datasets (MassSpecGym perhaps) are functionally open source and many prominent open source models train on them.  These are fine for solutions, as are any models trained on this competitions train.parquet, which is compiled from open-source data.  (enveda-np-examples we neglected to assign a specific license to but should also be considered open source)
> 
> The most illustrative example of a dataset that would be restricted is NIST.  NIST is not freely available (must be purchased), and its license heavily restricts any kind of redistribution of itself or derivatives including trained model weights.  There are also fully commercial datasets like METLIN and those distributed by the mass spec companies (Thermo, Bruker, SciEx).  Also to avoid.

> **David Healey** (2026-09-20 22:21, votes 0): Good question. We can’t blanket approve all open weights models. It should be fine as long as the open weight model is distributed in compliance with the license for the data it was trained on. 
> 
> For example there are proprietary commercial mass spec data sets that restrict redistribution of themselves or derivatives like model weights. Publishing such model weights under an open source license would still be in violation.


---

## [742186] Looking for teammates/ Chemistry & ML Background. I am a graduate of Pure and Industrial Chemistry that has 5 months of ML experience. I seek people who are very good at feature engineering, data analysis and chemistry.

kenneth uchegbu · posted 2026-09-20 15:29 · last comment None · votes 1 · comments 22 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742186

Please who has a good idea of what the competition entails?

> **Zach Chn** (2026-09-24 21:46, votes 1): I work in bio/protein ML and would like to collab: https://www.linkedin.com/in/zachary-cohen-220a96343/

> > **Kwabena Ntiamoah Larbi** (2026-09-24 22:29, votes 0): Check out Ntiamoah Kwabena Larbi’s profile on LinkedIn https://gh.linkedin.com/in/kwabena-larbi

> **Kwabena Ntiamoah Larbi** (2026-09-22 09:46, votes 0): I'm doing my Bsc Mining Engineering and have done some Machine learning projects from Thrive Africa. you can see one of them in the link https://github.com/kwabenantiamoahlarbi-art/smart-crop-advisor. I'd like to join your group.

> **DAVID ANOKEHI** (2026-09-22 00:04, votes 0): I would like to join your team. I’m David, bsc in soil and environmental management, Msc in Computer Engineering, Msc in Soil science. I’m a research Data scientist. Currently working on a lot of ML model. Hit me up if needed.

> > **kenneth uchegbu** (2026-09-22 12:26, votes 0): this is nice. Kindly Drop your Linkedin handle so we can talk better.

> **Belaid moudni** (2026-09-21 22:50, votes 0): i would like to join you****

> > **kenneth uchegbu** (2026-09-22 12:27, votes 0): drop your linkedin handle for more conversation

> > > **Belaid moudni** (2026-09-22 15:14, votes 0): www.linkedin.com/in/belaid-moudni-558965ab

> **RISHAV KUMAR** (2026-09-20 17:38, votes 0): hi @kennethuchegbu I have done my btech in material science and I am working as a data scientist currently. I am looking for people who want to win this competetion. Would u like to join me ?

> > **kenneth uchegbu** (2026-09-20 17:46, votes 0): i would like to join you. I think Adenaya too that just replied to me will like to join too

> > **Evsprakash** (2026-09-23 02:13, votes 0): hi.  can  you share your details.

> > > **kenneth uchegbu** (2026-09-24 04:08, votes 0): i am kenneth uchegbu on Linkedin

> **Adenaya Tobiloba** (2026-09-20 16:57, votes 0): Hi Kenneth.

> > **kenneth uchegbu** (2026-09-20 17:44, votes 0): Good evening my chief. U down right?

> > > **Adenaya Tobiloba** (2026-09-20 20:10, votes 0): Yeah I am, boss.

> > > **kenneth uchegbu** (2026-09-21 04:40, votes 0): ok my chief. A guy also replied to this my post so i guess we are three now. If you see this now, you can respond or you can respond later in the day.

> > > **Adenaya Tobiloba** (2026-09-21 18:47, votes 0): Alright boss. I am tobiloba_is_coded on Discord.

> > > **kenneth uchegbu** (2026-09-22 03:33, votes 0): what of on your Linkedin handle?. I will also advise to study all the requirements of the competition first. That is what i am currently doing now.

> > > **Adenaya Tobiloba** (2026-09-22 08:51, votes 0): I had done that.
> > > I am a Biochemistry Undergrad with some experience in Cheminformatics and some months well into DS. 
> > > Other details can be discussed in a private team chatroom.

> > > **kenneth uchegbu** (2026-09-22 12:20, votes 0): ok now. please do you have a Linkedin account where we can continue this conversation.

> > > **Kwabena Ntiamoah Larbi** (2026-09-24 22:28, votes 0): I've done the work last 2 or 3 days ago. But I couldn't run all the codes because it consumed my all my CPU power and RAM and still demanded more.

> > > **** (2026-09-24 23:30, votes 0): 


---

## [742171] What architecture is working best here?

Rishav Yadav · posted 2026-09-20 13:54 · last comment None · votes 4 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742171

Hey everyone,Just started looking into this problem. What model architectures are you guys finding the most success with?Are simple baselines doing the trick, or is it worth jumping straight into more advanced models? Would love to know what's working for you so far.Thanks!

> **Riya Dahal** (2026-09-29 16:08, votes 0): Not sure of the model architectures yet, but random forest as an algorithm seemed to perform much better for us than others.


---

## [742088] Dissecting the 0.32-0.34 plateau: what four probe submissions measured

Victor alexandre  · posted 2026-09-19 17:55 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742088

Hi everyone —

Like many of you, I plateaued around 0.32-0.34 with the analog-propagation + HistGBR ranker family. Instead of guessing what to improve, I spent four submissions as measurement probes (each a legal submission containing only real candidate SMILES, never filler). Sharing the numbers because they bound what any reranking trick can achieve.

Setup. Fork of the public analog-propagation baseline (pool = train structures + COCONUT + ChEBI/LIPID MAPS, ~712k, ±8.5 ppm window, 31-feature ranker). Visible test = 400 molecules. MRR@25 metric.

The probes:

Probe    Submission content  Score   What it measures
A2    only the library twin at rank 1 (1 guess)   0.275   twin correct in 110/400 rows (27.5%)
B2    only the ranker's #2 candidate at rank 1 (1 guess)  0.055   ranker-#2 correct in 22/400
C    only the original ranks 3-25, promoted (23 guesses) 0.059   ~24 answers live in ranks 3-25
full    normal top-25   0.324   baseline
What falls out:

The perfect-rerank ceiling of this pipeline's top-25 is ≈ 0.40 on the visible test (~160/400 answers present somewhere in the 25). We extract 0.324 = 81% of it; public-LB leaders at 0.36x are extracting ~90%. So either their ordering is near-perfect, or their pool contains more answers (higher ceiling). Either way:

Any experiment that only reorders the existing top-25 fights over at most +0.076. Pool quality is the bigger lever — consistent with the pool-size analysis in the analog-propagation notebook (bigger windows and blind PubChem expansion measurably hurt).

Filler guesses poison a row (measured 0.000, twice). Padding a row with junk SMILES to reach 25 candidates scored the whole submission 0.000 — invalid entries appear to be counted as ranked guesses at the grader. Single-real-guess rows are safe (probes A2/B2 scored exactly as expected). If your submission scores a suspicious hard zero, check for unparseable or filler strings.

Structural proximity ≠ learned probability, and they capture different answers. Reordering ranks 2-25 by Tanimoto-to-twin instead of ranker probability scored 0.324 again — an exact tie — yet the selected tail sets differed in ~90% of rows. Two different answer sets, same total. This is an argument for blending the signals rather than choosing one.

Ranker seed noise is ±0.006. HistGBR with random_state=None gave 0.292 vs 0.298 on identical submissions (this is also noted in the analog-propagation notebook). Pin seeds and average; differences under ~0.01 on the LB are noise, not signal.

Open question for the community: has anyone measured the "answer present in top-25" rate for an expanded pool? I'm trying to estimate how much of the missing ~60% is pool-limited (class 2 reachable by better retrieval) vs genuinely class 3.

Good luck everyone — see you on the private LB.

> **DancingLumberjack** (2026-09-19 18:07, votes 0): Your ceiling agrees with ours from the other direction. Taking the forum's class shares (16 / 45 / 39), a retrieval-only solution cannot exceed 0.16 + 0.45 = 0.61 even with a perfect pool and perfect ranking, and with our measured class-2 ranking we land near 0.44 — so your ~0.40 top-25 ceiling and that arithmetic are describing the same wall from opposite sides.
> 
> One thing worth separating in your conclusion. We ran the same decomposition on held-out natural products under a class-2 condition (structure removed from every library, InChIKey14-wide): rank-1 0.580, rank-2 only 0.070, ranks 3–25 only 0.051, and the truth is in the top 25 for 96 % of queries — we extract 73 % of that ceiling. Our recall failures are 1.6 %. That looks like it contradicts you, and it does not: our held-out structures are 99.6 % COCONUT-covered by construction, so our CV literally cannot measure database coverage. Your 0.40 says the visible test's truths reach the list for ~40 % of molecules while ~61 % are retrievable in principle — the missing ~21 points are either not in the pool or never ranked into it, and a CV built from covered structures will never show it.
> 
> On expanding the pool: we measured PubChem two ways. As a full candidate source it moved the leaderboard +0.002; restricted to the tail slots (16–25, leaving ranks 1–15 untouched) it moved +0.001. Both inside the resubmission noise. So at least for the 150–1,200 Da PubChem slice, "more candidates" did not convert into score for us — the extra structures are either outside that slice or beyond what our scorer can rank at ~6,000 candidates per query, where it reaches MRR 0.27 on its own.
> 
> Which leaves the split you are asking about: of the mass your probes show missing, how much is class 3 (in no database, so no pool fixes it) versus class 2 that a better pool would reach. We do not know either, and it decides whether the next work is retrieval or generation.


---

## [742087] Adduct labels: Enveda's are clean, the library's are not (numbers)

DancingLumberjack · posted 2026-09-19 17:51 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742087

We measured whether "wrong adduct label" is a recall problem worth handling in candidate generation. Library-wide it looks like one: 6.9 % of NP-library rows in train.parquet (174,977 of 2,532,125) have a labelled-adduct neutral mass more than 10 ppm from the true structure, and on a 40,000-row random sample of those an alternative adduct hypothesis lands within 10 ppm for 40.1 %. But 12,043 of the 16,037 rescues are [M+CH2O2-H]- (formate) mislabels — a GNPS/MassBank curation artefact, not an acquisition effect.

Per molecule on the Enveda-curated enveda-np-examples structures (the set that shares the hidden test's provenance): 0 of 250 miss the truth under their labelled adduct. On a GNPS-heavy held-out set: 8 of 350 miss, 7 rescuable.

Two takeaways: (1) do not spend effort in candidate generation on adduct re-hypothesis for the test — Enveda label their own adducts correctly; (2) if you train on the library, the formate mislabels are worth cleaning or down-weighting.

> **Frenio Redeker** (2026-09-24 01:42, votes 0): Thank you, that's helpful. Two questions:
> 
> 
> How many of the 174,977 rows whose neutral mass is more than 10 ppm off can be explained with low mass accuracy measurements, e.g. they were acquired on a triple quadrupole instrument?
> 
> Does the majority of the formate mislabels have a uniformly wrong label or are they all over the place?
> 
> 
> Thanks again!


---

## [742082] GPU quota (30 H/week) is not enough

ممدوح · posted 2026-09-19 17:25 · last comment None · votes 0 · comments 4 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742082

GPU quota (30 H/week) is not enough 
our competition is complicated
I need to try a lot to improve my score
please if u can

> **Frenio Redeker** (2026-09-22 03:13, votes 1): I think 30 h/week is very generous and I'm super grateful for Kaggle providing the compute for free. You can get an additional 20 h/week of TPU time if you use an accelerator agnostic framework.

> **Truthseeking** (2026-09-19 21:40, votes -1): 16 hr days may do it.  Keep going.

> **Barno Barno** (2026-09-20 15:52, votes 0): buy google colab , u get 15hr extra in kaggle on the 10$ plan.

> > **Truthseeking** (2026-09-20 19:02, votes 0): Will try that, because Claude and codex £20 plan don’t cut it.  Have cline plan too.  We are restricted so much.


---

## [742055] Six variants, one plateau at 0.33–0.34: what am I missing? 

starkhushi · posted 2026-09-19 09:56 · last comment None · votes 2 · comments 8 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742055

Hi everyone. I've been working my way up the retrieval ladder and have now hit a wall I can't reason my way past. I'm hoping the more experienced people here (Grandmasters, Masters, and anyone with a real mass-spec background) can tell me which of my assumptions is wrong.
My modeling notebook, which covers the retrieval pipeline up to the gated library term, is here: CASMI 2026 Modeling Retrieval.

How I got here
With my own pipeline (candidate pool = train ∪ COCONUT, entropy library search, analog propagation, in-silico fragmentation):




Step
Public LB




Spectral library search
0.158


+ COCONUT candidates ranked by analog propagation
0.223


+ newer COCONUT release
0.243


+ gated library term
0.250


+ in-silico fragmentation channel
0.283


I then moved to the stronger public pipeline by @prvsiyan (four channels + fingerprint model + calibrated ranker). Huge credit to him: it's the best-documented work in this competition.




Where I'm stuck
Every change I've tried since then lands inside a band the size of the noise:




Variant
Public LB




A. Public pipeline as published
0.335


B. + the popular fork's settings (8.5 ppm, sim⁴, 100 analogs, W1 0.45, ChEBI/LIPID MAPS)
0.335


C. + two extra fingerprint models I trained (new seeds), 4-model ensemble
0.337


D. My two models instead of the originals
0.330


E. C + derivative candidates (±O, ±CH₂, ±hexose, +acetyl, ±2H applied to strong analogs)
0.335


F. Two-ranker engine (prvsiyan ranker 0.65 + @megayak's 7-library ranker 0.35), as published by @haideptry
0.323


For scale: prvsiyan measured that resubmitting the same notebook moves the score by ~0.006 because of the ranker's random seed. So everything from 0.330 to 0.337 is effectively one number, while the top of the LB is at 0.36.




The three things I don't understand
1. My fingerprint models looked much better offline, then did nothing on the LB.
I rebuilt the training data and trained two more spectrum→fingerprint models. On my held-out split (a random 2% of structures) they reached hard-negative top-1 of 0.694 and 0.640. Swapping them in alone scored lower (0.330) than the originals. My guess is that a random structure split is far too easy: near-identical molecules leak across it. How are you splitting validation for the fingerprint model — by scaffold, by source library, or by something else?
2. The domain gap.
The test set is 100% timsTOF, and the public fingerprint models reportedly score ~0.80 on the public libraries they were trained on but ~0.49 on held-out timsTOF natural products. I'm now fine-tuning the existing models with half of every batch drawn from timsTOF spectra, validating on enveda-np-examples. But the only large timsTOF source is enveda-180, which is drug-like chemistry. Is instrument matching worth more than chemistry matching here? Has anyone seen fine-tuning on enveda-180 help or hurt?
3. Is ~0.34 a ceiling for retrieval?
Derivative candidates fired on the hidden test and still didn't help (0.337 → 0.335). A bigger pool keeps hurting (PubChem is catastrophic, as prvsiyan measured). That makes me suspect a large share of the hidden test is Class 3, which retrieval can never reach. For those above 0.35: is the gain coming from better ranking of the same pool, from a different pool, or from generating structures?

What I'd most like to hear

A validation setup that actually orders configurations the way the LB does. The enveda-np-examples split doesn't, for me.
Whether anyone has made a de novo / generative component add anything, given the "generation can hurt before it helps" argument in another thread.
From anyone with MS/MS experience: is there a physics-based signal (isotope patterns, charge-carrier rules, collision-energy behaviour) that the four current channels ignore?
Thanks in advance.

> **DancingLumberjack** (2026-09-19 17:52, votes 3): Your third question — "is ~0.34 a retrieval ceiling, and are the top teams gaining from better ranking, a different pool, or generation?" — is answerable from CV, and our answer is ranking, not the pool. Numbers, then the method, because the method is the part that took us longest to get right.
> 
> We ran a per-query failure taxonomy on 250 held-out natural-product structures under the class-2 condition (every spectrum of the held-out structure removed from every library — see below). Of the queries not ranked first:
> 
> 
> 
> 
> bucket
> queries
> MRR headroom
> 
> 
> 
> 
> truth absent from the candidate set (recall)
> 4 (1.6 %)
> +0.016
> 
> 
> truth present, ranked 2–25
> 100 (40 %)
> +0.274
> 
> 
> truth present, ranked > 25
> 6 (2.4 %)
> +0.024
> 
> 
> 
> Ranking beats recall about 17:1 in available MRR. Expanding the pool cannot buy what is not missing: of the 4 recall failures, 2 were formula mismatches, 1 fell outside a ±10 ppm window, 1 is absent from COCONUT.
> 
> Two details inside the ranking bucket that surprised us:
> 
> 
> The truth is usually not short of analog evidence — its mass-shifted analog score is already ~90 % of the best candidate's (median), and only 2 % of ranking failures are analog-poor. Stronger analog propagation is not what separates the truth from the isomer that beat it.
> The winner is usually not a close analogue of the truth — median Tanimoto between them is 0.48, only 20 % above 0.7. These are structurally different molecules of the same formula.
> 
> So the plateau looks like isomer discrimination after analogs have spoken, and the failures are concentrated: 36 of our 250 sit at rank 2 and 23 at rank 3.
> 
> On fingerprint models that look better offline and do nothing on the leaderboard. Two measurement traps cost us real submissions:
> 
> 
> A random 2 % split of structures is contaminated. The 250 enveda-np-examples structures also have 55,599 spectra in riken / gnps / mona / massbank / pluskal_ms2 / msdial / drug_plus / masaryk. Holding out by ingest_lib, or by a random split that only removes some rows, leaves the structure in the library and a plain spectral search finds it. Hold out by InChIKey14 across every library, and check it: run your library search on the holdout and require zero exact InChIKey14 self-matches (we get best cosine 0.000). If it returns any, every number downstream is inflated.
> 
> Your CV probably has more spectra per molecule than the test — and the fix has a trap in it. The public test copy averages 3.03 spectra per molecule; our held-out sets average 4.34 and 4.99. Resampling CV molecules to the test's count distribution — rebuilding the fingerprint scores and any cross-spectrum aggregates from the same sample — gives the honest effect size at test-like counts, and that is the right instrument for ranking candidate features against each other. For one aggregation feature we measured +0.019 at our own counts and +0.0065 ± 0.0033 count-matched (5 draws).
> The trap: those two numbers are on different scales, so whatever you use to translate a CV delta into an expected leaderboard delta must be built from CV numbers measured the same way. We mixed them once — applied a translation fitted on full-count CV to a count-matched CV number — and under-predicted a submission by 4×. Measured consistently it was fine: full-count CV predicted +0.006 for that feature and the leaderboard moved +0.008, inside the resubmission noise you and prvsiyan measured.
> Two practical notes: a single resampled draw is worth ±0.011 on this metric, so one draw is not evidence — average five or more; and capping k at the spectra a molecule actually has drags the realised mean below your target (we landed at 2.5 aiming for 3.03 before compensating), so report the sampler's realised mean next to the test's.
> 
> 
> On the domain gap. Worth checking what the instrument label selects in your pool before fine-tuning on it. In train.parquet there are 1,154,969 timsTOF rows and 1,153,785 of them are enveda-180; only 1,184 lie outside it, and those belong to the 250 np-examples structures. So "fine-tune on timsTOF" is in practice "fine-tune on enveda-180 chemistry" — it can teach the instrument's fragmentation style but not natural-product chemistry, and the 0.80-vs-0.49 gap you are seeing is at least partly a chemistry gap wearing an instrument label.
> 
> On the noise floor: your reading matches ours. Our last several submissions span 0.318–0.327 and only the ends of that range are distinguishable; we treat anything under ~0.006 as unmeasurable from one submission.

> > **starkhushi** (2026-09-20 14:34, votes 2): This is extremely helpful, especially the 17:1 ranking-vs-recall result. That changes how I’m thinking about the plateau — I was leaning toward missing candidates/Class 3, but your failure taxonomy suggests there’s much more to gain from isomer discrimination and ranking.
> > 
> > The InChIKey14 holdout point is also exactly the validation issue I suspected. I’ll rebuild my fingerprint validation around that and match the spectra-per-molecule distribution to the test before judging new features.
> > 
> > Really appreciate you sharing the actual numbers and methodology — this gives me a much more concrete direction to test.

> > **alex chilton** (2026-09-21 19:03, votes 2): Our numbers match DancingLumberjack's almost exactly, from a separate pipeline, so the
> > diagnosis looks solid rather than like anyone's holdout artifact:
> > 
> >                                      DancingLumberjack        us
> > np-examples spectra in 8 other libs          55,599          55,599
> > spectra/molecule, holdout                 4.34 / 4.99          4.74
> > truth ranked >25                            6 (2.4%)        6 (2.4%)
> > truth at rank 2                                   36              42
> > median Tanimoto(truth, winner)                  0.48          0.4919
> >  fraction above 0.7                             20%             26%
> > </pre>
> > The oracle version of their 17:1, on 249 held-out natural products under the same class-2
> > condition (every spectrum of the truth removed from every library, library route asserted
> > at exactly 0.0000):
> > 
> > shipped                                          MRR@25 0.7315
> > same-formula blockers removed                           0.9869
> > truth at rank 1 everywhere                              1.0000
> > </pre>
> > So perfect same-formula separation is 95.1% of the total gap. Everything else combined,
> > including recall, is worth 0.013. Of about 83 candidates in a window, roughly 66 share the
> > truth's formula. In the rank-2 cases specifically, 40 of 42 blockers carry the truth's exact
> > formula and 69% have a different Murcko scaffold. Mass and composition cannot separate them
> > by construction.
> > Answering your question 3 directly: for us the gain is not in the pool. NPAtlas adds 1,113
> > structures our pool lacks (0.16% growth), 45 of them inside the test's 279-374 Da band, and
> > zero holdout truths. LOTUS: 97.5% already contained, zero truths added. That is consistent
> > with DancingLumberjack's recall bucket.
> > What I can contribute is negative results, since they are what cost us the most time. Seven
> > things aimed at same-formula separation, each measured marginally against the shipped ranker
> > with an out-of-fold control that must read exactly +0.0000:
> > 
> > fragment channel (MetFrag-lite)   +0.00367, and leave-one-out says the whole channel
> >                                  is +0.0025, i.e. free to delete
> > connectivity scoring              +0.0000 check-half, 0 of 10 splits positive
> > formula/sub-formula gate          +0.0000, the fit half chose weight 0.0 in all 10 splits
> > collision-energy depth            80.3% separation on isomers -> 4 molecules of 249 move
> > S-CNLF (base neutral loss)        truth reaches its own base loss 45.4% vs decoys 18.6%,
> >                                  but fails its own test 54.6% of the time
> > ICEBERG as a learned feature      +0.0015 in the >100-candidate stratum
> > ring-cut infeasibility            passes a paired test on the blocked pairs (18 of 24
> >                                  unrelated ones, 75.0%, p=0.023) and delivers
> >                                  -0.00178 marginally, 3 molecules of 247
> > </pre>
> > The pattern is the same every time. A real separation on a selected cohort, then nothing
> > once it competes with the ranker's own probability. The coverage column explains it: these
> > features discriminate on a third to a half of pairs, and the ranker is already right on most
> > of those.
> > DreaMS was the strongest instrument we tried and it does not clear the bar either. It
> > separates same-molecule from same-formula spectrum pairs at AUC 0.88 in general, but on our
> > actual blocked pairs, using measured spectra on both sides, the truth is closer than the
> > blocker in only 20 of 42. Below chance. Split out, it is 51.9% on different-scaffold pairs
> > (n=27) and 40.0% on near-twins. A structure encoder trained against a frozen DreaMS teacher
> > can at best place a candidate where its own spectrum sits, so that number caps the whole
> > approach.
> > Two method notes that cost us submissions, in case they are useful:
> > An AUC against a selected subpopulation is not an MRR. We had a feature at 80.3%
> > truth-above-isomer that moved 4 molecules of 249. The selection is what makes it look large.
> > A decoy control has to differ in the one property under test and match everything else. We
> > tested a halogen isotope signal by scanning for peak pairs at the 37Cl spacing, controlled
> > it with half-integer mass offsets, and got a 100x separation. Then we validated against known
> > structures: 8.5% precision. Half-integer offsets fall in the gaps between peak clusters and
> > cannot fire whether the signal is real or not. The control could not fail.
> > So the question I would most like answered, same as yours but narrower: has anyone got
> > anything to work on two same-formula molecules with different scaffolds, measured marginally
> > against a ranker rather than as a standalone AUC? Seven attempts here say the shipped
> > channels have already extracted whatever those signals contain, and I would like to be wrong
> > about that.

> > > **starkhushi** (2026-09-22 06:12, votes 0): No, nothing worked here either. Two data points in the same direction:
> > > 
> > > Fragmentation, as a choice rather than an AUC. On a leak-checked class-2 split, only the cases where the truth is in the top 3 but not first (n=72, SE 0.056), asking each variant to pick one of three. Random = 0.333:
> > > 
> > > explain - chance coverage   0.292
> > > +-1 H / 0 H (strict)        0.250
> > > +-2 H, 0.01 Da (as used)    0.222
> > > fewer fragment masses       0.181
> > > </pre>
> > > Nothing above chance — your "+0.0025, free to delete" from another angle. Notebook
> > > 
> > > On your intrinsic-metric point. Fine-tuned the public FPNet checkpoints on timsTOF: held-out np-examples hard-negative top-1 0.459 → 0.491 (merged), 0.433 → 0.464 (single); board 0.337 → 0.328. Same shape as your 26.5% for −0.135 MRR.

> > > **alex chilton** (2026-09-22 18:52, votes 0): I am getting a little traction with Mist - its a component in the iceberg frigid_pretrained_checkpoints - not a lot but i have been playing around with it…have a play - would be interested if you find anything concrete - I am off hiking for 3 weeks so i guess all will be revealed and different when i return!

> > **Nebou Rocket** (2026-10-11 10:11, votes 0): Thank you for the detailed explanation. I have a question: why did you reduce the number of spectra per molecule to 3?

> **Evsprakash** (2026-09-19 14:08, votes -3): Area
> Criticality
> Why
> 
> 
> 
> 
> MS/MS interpretation
> 🔴 Very high
> You must infer molecular structure from fragment ions rather than simply identify a known compound.
> 
> 
> Machine learning
> 🔴 Very high
> The problem naturally supports supervised, unsupervised/self-supervised, and potentially reinforcement-learning approaches.
> 
> 
> Chemical knowledge
> 🔴 Very high
> Fragmentation rules, neutral losses, adducts, formula constraints and substructures strongly affect predictions.
> 
> 
> Large-scale data processing
> 🔴 Very high
> ~2.5 million spectra and ~275k structures require efficient preprocessing and indexing.
> 
> 
> Spectral similarity/search
> 🔴 Very high
> Class-1 compounds can potentially be recovered through reference-spectrum matching.
> 
> 
> Structure retrieval
> 🔴 Very high
> Class-2 molecules require connecting spectra to external chemical databases.
> 
> 
> De novo prediction
> 🔴🔴 Extreme
> Class-3 compounds aren't in PubChem, so database lookup alone cannot solve them.
> 
> 
> Multi-spectrum aggregation
> 🔴 Very high
> One molecule can have 1–16 spectra; you need one final ranked list per molecule.
> 
> 
> Model validation
> 🔴 Very high
> Random spectrum-level splitting can produce misleadingly good results because the same molecule may occur in multiple spectra/libraries.
> 
> 
> Computational resources
> 🟠 High
> 3 GB input is manageable, but training large neural models from scratch can become computationally expensive.

> **** (2026-10-11 08:04, votes 0): 


---

## [742042] train.parquet appears to genuinely exclude molecule_id / spectrum_id - can you confirm this is intentional?

Abhishek Jain · posted 2026-09-19 06:13 · last comment None · votes 3 · comments 7 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742042

Hi David / team,

Quick schema clarification on train.parquet vs. the Data page description.

The Data page states:


test.parquet has 12 columns (explicitly listing molecule_id and spectrum_id among them)
train.parquet has 18 columns, described as "the test columns above, plus" normalized_smiles, inchikey / inchikey14, molecular_formula, ingest_lib, adduct_orig, precursor_error_ppm, num_peaks

That "plus" list is 8 distinct columns once inchikey and inchikey14 are counted separately (they are separate columns in the actual file). So:


12 (test) + 8 (train-only) = 20, which doesn't match the stated 18
12 − 2 (molecule_id, spectrum_id) + 8 = 18, which matches exactly

And this second calculation is exactly what I see in the real downloaded train.parquet: df.dtypes shows 18 columns, and neither molecule_id nor spectrum_id is among them (both are present in test.parquet as expected).

Could you confirm that molecule_id/spectrum_id are intentionally excluded from train.parquet, and the "plus" wording in the Data page just wasn't updated to say so explicitly? Just want to make sure this isn't a corrupted download on my end before building further pipeline logic around it.

Thanks!

> **Tim** (2026-09-24 01:26, votes 0): I should say up front that I came to this competition without a mass spectrometry
> background, so treat the framing here as a question rather than a finding. The
> numbers are from my own run, and I am reasonably confident in those. What they mean
> in practice is where I would appreciate a correction.
> 
> Frenio's explanation of the missing IDs matches what I ran into. The part I got
> stuck on is what you use in their place, since training spectra also come in groups,
> the same molecule appearing at several collision energies and under different
> adducts. The obvious grouping key is inchikey14. What I did not expect is that it is
> not the key the scorer compares against.
> 
> Scoring passes both your SMILES and the answer through RDKit tautomer
> canonicalization before reducing to the InChIKey14, and the inchikey14 column shipped
> in train.parquet is not canonicalized. I canonicalized the 66,490 distinct structures
> across the natural product libraries, and 2,904 of them, about 4.4%, came back with a
> different key. Those 66,490 shipped-distinct structures also collapse to 63,449
> canonically distinct ones, so roughly one structure in 22 has a twin the scorer would
> treat as identical.
> 
> If I am reading that correctly, it cuts two ways. Deduplicating 25 candidates on the
> shipped column would spend slots on molecules the scorer already counted, and
> matching retrieved structures against it could miss a correct answer sitting in the
> library under a different tautomer. I have switched to computing the canonical key
> for everything, which is slow but only has to happen once.
> 
> My actual question: is this something people working with spectral libraries already
> treat as standard, or is the shipped column usually close enough in practice that it
> does not matter? I may be solving a problem that experienced people here already
> route around without thinking about it.
> 
> To your point about the description, train.parquet does have 18 columns with
> neither identifier among them: ingest_lib, normalized_smiles, inchikey, inchikey14,
> molecular_formula, ionization_mode, instrument_type, adduct, adduct_orig,
> precursor_mz, precursor_error_ppm, ms2_mzs, ms2_normalized_intensities, num_peaks,
> base_peak_intensity, collision_energy_ev, collision_energy_orig,
> collision_energy_orig_units.

> **kenneth uchegbu** (2026-09-20 17:40, votes 0): please how do i about creating a team?

> > **Tim** (2026-09-24 02:16, votes 0): I think you are technically on a team just based on the "rules" of this competition, which mention that everyone is a team even if it is a team of one. To make updates and add members to your team: go to the Team tab at the top of the competition page, just after Rules. 
> > 
> > From there, you can rename your team, flip the toggle under "Let others know you're looking for
> > teammates" so your status shows on the leaderboard, and send invitations by searching
> > a username or team name. The person/people you invite also must be participants, so they have to have joined the competition already, I believe.

> > > **kenneth uchegbu** (2026-09-24 04:10, votes 0): Thank you very much. I really appreciate

> > > **Tim** (2026-09-24 23:37, votes 0): My pleasure :D

> **Frenio Redeker** (2026-09-20 03:06, votes 0): The way I understand it molecule_id is given so you can pool your SMILES predictions for different spectra belonging to the same molecular structure, because sumission.csvs will be rejected if they contain more than one row for each unique molecule (see quote below). Both molecule_id and spectrum_id are just identifiers for the test spectra and there is no need for them in the train set. According to the  dataset description each test spectrum should have a unique spectrum_id and multiple spectra can have the same molecule_id. The number of unique molecule_ids should be 400.
> 
> Quote from competition overview: "Fewer than 25 guesses is allowed but there is no penalty for a wrong guess beyond the rank it occupies. A submission is rejected if it is missing the molecule_id or smiles column, is empty, contains nulls in either column, repeats a molecule_id, or gives more than 25 semicolon-separated guesses for any molecule."

> > **Abhishek Jain** (2026-09-21 19:25, votes 0): Thanks for clarifying on as Competition Description was confusing to say Train dataset will have additional 6 columns… Anyways thanks a lot for responding


---

## [742011] chemberta is allowed

ممدوح · posted 2026-09-18 22:26 · last comment None · votes 0 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742011

is chemberta  allowed to be used in my notebook

> **Navneet** (2026-09-19 02:06, votes 0): Is it? @mamdouhbarkat

> **David Healey** (2026-09-19 01:13, votes 0): Yes, chemberta is open source


---

## [741984] Why no one is using encoder-decoder models ?

RISHAV KUMAR · posted 2026-09-18 18:38 · last comment None · votes 2 · comments 7 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741984

Hi was going through the code and all the shared code is around some ranker model. 
Why no one is training a encoder decoder based model?

> **Whisper Last** (2026-09-20 00:23, votes 0): Do you you mean a spectrum2SMILES model? Generated SMILES might not be valid, while ranker models always choose valid ones.

> > **kiro** (2026-09-20 09:02, votes 0): how can ranker models rank novel structures tho? if the inchikey14 is not present in available datasets?

> > > **RISHAV KUMAR** (2026-09-20 17:31, votes 0): yes same doubt
> > >  @whisperlast

> > **RISHAV KUMAR** (2026-09-20 17:33, votes 0): yes, spectrum 2 smiles. the shared code by the organizers have an encoder decoder architecture

> > **RISHAV KUMAR** (2026-09-20 17:35, votes 0): also can we generate the output through the model and then validate that compound is valid and then only give our top candidates something like this.

> **Kamran Heydarov** (2026-09-18 21:08, votes 0): it takes long time

> > **RISHAV KUMAR** (2026-09-20 17:32, votes 0): long time to compte or like long time to build it ?


---

## [741912] Clarification on External Data Usage & Licensing (COCONUT / CFM-ID) for CASMI 2026

Endark Wang · posted 2026-09-18 11:20 · last comment None · votes 1 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741912

Hi everyone,

I’m preparing to participate in Enveda CASMI 2026 – Molecule ID From Mass Spectra and I’d appreciate clarification on two compliance-related points regarding external resources:
﻿
1) External data generated with COCONUT / CFM-ID

The competition rules allow “External Data” if it is publicly available and equally accessible (or meets the “Reasonableness” standard). If a participant generates in-silico spectra features/representations locally using COCONUT and CFM-ID (both publicly obtainable), would that be considered compliant under the External Data policy—especially if the participant does not redistribute the generated spectra files, but instead runs the pipeline locally?
﻿
2) Licensing implications for a winning submission (MIT requirement)

If someone’s winning solution must be released under MIT, how should we handle dependencies with licenses such as LGPL (if applicable to the specific CFM-ID/COCONUT implementation/version)? Concretely:


Is it acceptable to rely on an LGPL-licensed tool/model only at runtime (end-users can install it themselves), without including that tool’s code in the submission repository?
Are there any specific obligations we should expect if we publish a repository that calls external tools/models?
﻿
Thanks in advance for any guidance—happy to provide more details about the exact pipeline and versions I plan to use.

> **David Healey** (2026-09-19 02:53, votes 0): 1.) Spectra generated from COCONUT structures with CFM-ID is fine; compliant with the external data policy.
> 
> 2.) LGPL-licensed runtime dependency is fine also. 
> 
> Specific obligations: none that I can think of other than what is in the rules, particularly to make sure all versions are documented to be reproducible. But if you have any specific other possibilities you're wondering about, we're happy to address them. 
> 
> (guidance for solution eligibility not legal advice)

> **** (2026-09-26 07:45, votes 0): 


---

## [741876] Clarification on private external compute

Alaa Mostafa · posted 2026-09-17 22:35 · last comment None · votes 3 · comments 6 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741876

Hello,

Could the organisers please clarify whether an individual participant may process the competition data in a secure private third-party cloud-computing environment solely for model training or inference?

The environment would be accessible only to the participant. The competition data would not be published or shared with anyone outside the participant’s official Kaggle team.

Would this comply with the competition’s Data Access and Data Security rules?

Thank you.
Alaa

> **Navneet** (2026-09-18 15:37, votes 1): Thank you for the Clarification on private external compute @onlineopp

> > **Alaa Mostafa** (2026-09-18 16:29, votes 1): Thank you. To avoid any misunderstanding, could one of the competition hosts please provide a direct yes-or-no confirmation:
> > 
> > Am I permitted to upload the competition training files to a private Hugging Face repository, train the model using Hugging Face cloud compute, and bring the resulting model weights back into Kaggle for submission inference?

> **David Healey** (2026-09-18 04:47, votes 1): You are referring to the competition training data?  Yes, my understanding is that can be processed and trained on on a cloud environment.

> > **Alaa Mostafa** (2026-09-18 14:49, votes 0): Hi David. Yes, I am referring to the competition training data.
> > 
> > Could you please confirm specifically whether I am allowed to upload the competition training data to my private Hugging Face storage, process it and train models in the Hugging Face cloud environment, then use the resulting model weights or training outputs in my Kaggle submission notebook?

> > > **David Healey** (2026-09-19 02:59, votes 0): Yes, you can do that.

> **Jessie Grubaugh** (2026-09-18 02:12, votes -2): 3n+1=1+3*n
> *N=10
> P√np=npp=0
> A+b=c=a=-(-c+b


---

## [741874] [Dataset + Notebook] 139K harmonized MassBank spectra + fingerprints —  ready-to-use reference library for retrieval baselines

Samar Talwar · posted 2026-09-17 22:19 · last comment None · votes 4 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741874

Packaged 139,744 MS/MS spectra (20,204 unique structures) from public MassBank
records into one clean reference library for this competition — precursor m/z,
adduct, ion mode, full peak lists, plus precomputed Morgan + MACCS fingerprints
per structure. Includes 648 spectra from the actual CASMI 2012/2016 challenge
subsets.

Useful if you're building spectral-matching or retrieval-based baselines and
don't want to write a MassBank parser from scratch.

Dataset:  
Notebook (spectral-matching retrieval baseline + EDA): 

The notebook's baseline correctly retrieves the true structure at rank #1 on
a held-out example — happy to extend with CCS/RT data if that'd be useful,
let me know.


---

## [741857] External structure databases for Class 2 retrieval: is a formula-filtered PubChem subset prize-eligible?

dead_signals_lab · posted 2026-09-17 20:06 · last comment None · votes 3 · comments 4 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741857

Question on external structure databases for candidate retrieval.

The data description defines Class 2 as structures "in PubChem or the natural-products database COCONUT, so it is reachable by database retrieval." COCONUT is CC0, so that side is clear.

For PubChem, NCBI's policy page notes that some records carry depositor copyright and that NCBI cannot grant third-party redistribution rights. Since inference runs with internet disabled, any use of PubChem in a submission requires packaging a subset (e.g. formula-filtered structures / InChIKeys) as a Kaggle Dataset, i.e. redistributing it.

Two questions for the hosts:


Is a formula-filtered PubChem subset, packaged as a public Kaggle Dataset for offline retrieval, acceptable for a prize-eligible solution under the winner-license requirements?
If not, should participants restrict candidate databases to CC0 / CC-BY sources such as COCONUT, ChEBI and LIPID MAPS?

A clear answer either way would help everyone build compliant pipelines early rather than discovering an issue in December. Thanks!

> **David Healey** (2026-10-11 02:06, votes 1): Yes, submitting subsets of PubChem is fine for prize-eligible solutions.

> **David Healey** (2026-09-18 04:42, votes 1): Yes, thank you for asking. PubChem structures for retrieval are acceptable for prize-eligible solutions.

> > **Mazzutti** (2026-10-10 20:44, votes 0): Follow-up on PubChem use, for a yes/no from the hosts.
> > 
> > You confirmed above that PubChem structures are acceptable for retrieval. Does the same hold for PubChem's literature links, used as a ranking feature?
> > 
> > Concretely: for each candidate structure we count the distinct PubMed IDs that PubChem links to it (the public CID-PMID file on the PubChem FTP site), and use that count as one term when ranking candidates. No text from the papers is used, only the count. The file is free, public, and equally available to all participants.
> > 
> > Is a solution that uses these counts prize-eligible? Several public notebooks use a similar popularity prior, so a clear answer would help many teams before final selection.

> **ممدوح** (2026-09-17 22:45, votes 0): i think it is not just a complexity, learning from top can make better world progress


---

## [741851] Scoring implementation clarification

Burhan Çalık · posted 2026-09-17 19:30 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741851

Two questions about how submissions are scored, so that local validation lines up with the leaderboard.

1) Is the scoring code, or the exact RDKit call sequence and settings, documented anywhere? Locally I count a guess as correct when the first 14 InChIKey characters match after: Chem.MolFromSmiles(smiles), then rdMolStandardize.TautomerEnumerator().Canonicalize(mol), then Chem.MolToInchiKey(mol)[:14], using RDKit 2026.03.3 with the default CleanupParameters (maxTautomers=1000, maxTransforms=1000, tautomerRemoveSp3Stereo=True). If the official pipeline differs anywhere, for example an extra standardization or sanitization step before canonicalization, different enumerator parameters, or a different key length, local scores would drift from the leaderboard.

2) Do guesses that RDKit cannot parse, or guesses that reduce to a key already used earlier in the same row, still take up their rank position? I drop unparseable SMILES and deduplicate by the canonical key before writing, so I do not rely on either behaviour, but it affects how I read my own submissions.

Thanks!

> **inversion** (2026-09-19 01:48, votes 0): I added a link to the scoring notebook in the Evaluation section of the Overview page.


---

## [741844] Pretrained Models with Commercially Restricted Data

Azam Hussain · posted 2026-09-17 18:50 · last comment None · votes 0 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741844

Are pretrained models released under a commercially permissive license (e.g. MIT) eligible if some of the data used by the original authors to train the publicly released checkpoint has non-commercial restrictions, assuming competitors do not themselves use or redistribute that restricted dataset?

> **David Healey** (2026-09-18 04:34, votes 1): Thank you for bringing up this question. The main question with model weights is whether the license for the data in question allows redistribution (even noncommercial redistribution) of derivatives like model weights.  If so, then you should be fine to use it.

> > **Azam Hussain** (2026-09-18 16:42, votes 0): Thank you!

> > > **ممدوح** (2026-09-18 22:03, votes 0): to host:
> > > can u  be  clearer
> > > u can define allowed datasets&models


---

## [741815] Question on test set: known vs novel molecules

Tyree Jones393 · posted 2026-09-17 16:18 · last comment None · votes 1 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741815

Hi — competing as tyreejones393. Quick question on the brief: "both known and novel molecules" — am I reading right that part of the test set is structures absent from public libraries? If so, that sets the ceiling for pure retrieval approaches, which is useful to know going in. Appreciate you all putting this one on. Natural products is the right fight.

Best,
Tyree

> **Rishav Yadav** (2026-09-17 16:21, votes 2): Yeah exactly, you got it right! Some of the test molecules are completely novel and not in any public database (not even in PubChem). So pure library search will definitely hit a ceiling at some point, and we'll need some de novo / generative approach to catch the rest. Best of luck!

> > **Tyree Jones393** (2026-09-17 16:36, votes 1): Appreciate the straight answer — that's exactly what I needed going in. Confirms the build: retrieval where the library reaches, chemistry-first ranking where it doesn't. Good luck to you too.


---

## [741791] Can I use Java + Vulkan for the training, or do I explicitly have to use PyTorch and similar

Xelvant · posted 2026-09-17 13:03 · last comment None · votes 0 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741791

I had a question regarding the competition's submission environment

I am considering to use Java and Vulkan using LWJGL's bindings as the backend for the compute and training, rather than CUDA/PyTorch directly, as I want to participate using a programming language I am best suited around

Would a competition submission be allowed to:


Install/use a JDK available in the notebook environment, or otherwise execute a Java application from the notebook?
Load LWJGL's native libraries?
Initialize the NVIDIA Vulkan driver and create a Vulkan compute device/queue?
Use the assigned competition GPU through Vulkan for arbitrary compute workloads?
Include the required native Vulkan/LWJGL binaries with the submission if they are redistributable and compatible with the competition's licensing requirements?

I would still use the Kaggle Notebook as the submission entry point and produce the required "submission.csv", the actual tensor/ML computation would be performed by my Java/Vulkan backend.

Is this technically supported in the competition's GPU submission environment, or are GPU submissions restricted to the CUDA/Python ecosystem?

I'm mainly trying to determine whether Vulkan GPU compute is viable before building the model around it. Thanks!

> **inversion** (2026-09-19 01:43, votes 1): The short answer is, I don't know that anyone's done it. It might be possible? But you'd have to experiment.

> > **Xelvant** (2026-09-19 15:46, votes 0): Fair enough, thanks for the clarification. I already have a Java + Vulkan backend ready, and I wanted to test on how well it performs in a real benchmark


---

## [741756] Data leak: every test spectrum appears verbatim in train.parquet

Nipon Sriwasut · posted 2026-09-17 07:12 · last comment None · votes -6 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741756

Hi organizers, and thanks for putting this competition together — reviving CASMI is a great thing to do.

I want to flag a leak I ran into while profiling the data, before it distorts the leaderboard. All 1,213 spectra in test.parquet are present in train.parquet as bitwise-identical rows, and those train rows carry normalized_smiles, inchikey14 and molecular_formula. That makes all 400 test molecules resolvable by exact lookup, with no modeling involved.

I'm reporting this rather than using it, and I haven't submitted anything based on it.

What I found
1,213 / 1,213 test spectra have an exact match in train.parquet.
Matches are bitwise identical — same num_peaks, and ms2_mzs / ms2_normalized_intensities compare equal under np.array_equal, not merely within a tolerance.
All 1,213 matches come from a single source library: enveda-180, instrument_type == 'timsTOF'.
400 / 400 test molecules are resolved, each to exactly one inchikey14 — the molecule_id → inchikey14 mapping is 1:1, with no conflicts across the multiple spectra belonging to a molecule.
The adduct field agrees between the test row and its matched train row in 100% of cases.

How to reproduce
Prefilter on peak count and precursor m/z, then compare the raw arrays:
`import numpy as np, pandas as pd, pyarrow.parquet as pq

test = pd.read_parquet("test.parquet")
test["n"] = test.ms2_mzs.apply(len)
by_n = {}
for pos, n in enumerate(test.n.values):
    by_n.setdefault(int(n), []).append(pos)

cols = ["num_peaks", "precursor_mz", "inchikey14", "normalized_smiles", "ms2_mzs",
        "ms2_normalized_intensities"]
pf = pq.ParquetFile("train.parquet")
hits = {}
for rg in range(pf.metadata.num_row_groups):
    df = pf.read_row_group(rg, columns=cols).to_pandas()
    for row in df.itertuples(index=False):
        for pos in by_n.get(int(row.num_peaks), ()):
            if pos in hits or abs(row.precursor_mz - test.precursor_mz.values[pos]) > 1e-4:
                continue
            if np.array_equal(np.asarray(row.ms2_mzs),
                              np.asarray(test.ms2_mzs.values[pos])):
                hits[pos] = row.inchikey14          # <- the answer
    if len(hits) == len(test):
        print("all matched at row group", rg + 1)   # -> 9
        break
print(len(hits), "/", len(test))                    # -> 1213 / 1213`

Runs in a few minutes — it stops at row group 9 of 21, because by then every test spectrum has already been matched.

Worked examples
molecule_id    spectrum_id adduct  precursor m/z   peaks   formula recovered from train
m_005e53    s_4d19d522  [M+H]+  375.0709    183 C18H19BrN2O2
m_006153    s_3c74e9fe  [M+H]+  342.1569    219 C17H19N5O3
m_00b5aa    s_04dffc2a  [M+H]+  307.2023    244 C17H26N2O3
I'm deliberately not posting the recovered structures or the full mapping.

Why it matters
A plain spectral-library lookup against enveda-180 scores close to MRR@25 = 1.0 without learning anything about structure elucidation, which is the opposite of what the competition is trying to measure. Anyone who runs a routine nearest-neighbour baseline will stumble into this by accident, so the leaderboard will stop being informative fairly quickly.

Suggested fix
Remove the test molecules from train.parquet by inchikey14 — not just the identical spectra, since other replicate spectra of the same compounds are also in enveda-180 and would still allow near-exact retrieval. It would also be worth confirming that the intended held-out set really is disjoint from the public library at the structure level (ideally scaffold-level too), since the interesting part of CASMI is performance on molecules that are not in any reference library.

Happy to share my verification script or re-run the check against a re-released dataset if that's useful.

> **c-number** (2026-09-17 07:47, votes 5): test.parquet — the spectra to identify. One row per spectrum; the structure is not given. Note: the file you see is comprised of examples from the training dataset; it will be replaced by the hidden test set during re-run, and will be approximately the same size.
> 
> 
> https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/data

> **Shair Khan ✪** (2026-09-20 20:30, votes 1): Huge thanks for responsibly flagging this before the leaderboard got totally ruined! Finding that $100\%$ bitwise match with the enveda-180 library is a massive save for everyone trying to build actual $de$ $novo$ models.Really hope the organizers update train.parquet soon so we can get back to proper evaluation!

> **** (2026-09-17 11:59, votes 0): 


---

## [741745]  [0.339 Top 1 Solution] 4-Channel Mass-Shifted Analog Propagation & Neural Bayes Reranking

haideptry · posted 2026-09-17 05:16 · last comment None · votes 21 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741745

[0.339 Top 1] 4-Channel Mass-Shifted Analog Propagation & Neural Bayes Reranking
Hi everyone!

I wanted to share a post-mortem of my current approach for CASMI 2026 and some of the ideas that helped me move from:

0.149 → 0.193 → 0.205 → 0.239→ 0.339

At the moment, this places me at Rank 1 on the Public Leaderboard.

For anyone interested in the full implementation, I also published the main notebook here:

👉 0.339 Top 1: 4-Channel Transformer Analog Ensemble

And a companion analysis / review:

👉 SOTA 0.339 Review & Methodology


1. My Current View: The Spectrum Retrieval Problem Has Multiple Tiers
One of the main observations from my experiments is that the 400 test molecules do not appear to behave like a single homogeneous retrieval problem.

My current working hypothesis is that they can roughly be divided into three groups:




Cohort
Rough Share
Description
Useful Strategy




Tier 1 — Library Match
~10–15%
Spectrum / precursor can be matched directly in available reference libraries
Exact spectral matching


Tier 2 — Database Known
~45–55%
The exact spectrum is new, but related structures can be found in natural-product databases
Analog propagation + neural reranking


Tier 3 — Novel / De Novo
~30–40%
Structural isomer or scaffold is difficult to recover from existing databases
Substructure reasoning + in-silico fragmentation



This was important for me because a pipeline relying only on train.parquet quickly reached a plateau around the ~0.15 region.

That led me to focus much more heavily on candidate retrieval outside the training set, followed by multi-stage reranking.

The percentages above are only my current estimates, not ground truth, so I would be very interested to hear whether others are seeing a different distribution.


2. The 4 Channels in My Pipeline
My current pipeline combines four different sources of evidence:

Query Spectrum
      │
      ├── Precursor Mass / Adduct Filtering
      │        │
      │        └── Candidate Pool
      │
      ├── Channel 1: Exact Spectral Matching
      │
      ├── Channel 2: Mass-Shifted Analog Propagation
      │
      ├── Channel 3: Chemical / Substructure Heuristics
      │
      └── Channel 4: Spectrum → Fingerprint Transformer
                       │
                       ▼
                 Neural Reranking
                       │
                       ▼
              Multi-feature Ranking
                       │
                       ▼
             HistGBM Ensemble
                       │
                       ▼
             Dynamic Confidence Gating
                       │
                       ▼
                 Top-25 Candidates
</pre>
Channel 1 — Exact Library Matching
The first stage is still conventional spectral retrieval:


precursor mass filtering
spectral entropy similarity
cosine similarity
reference peak matching

When the correct compound is already represented in a reference library, this channel is extremely strong.


Channel 2 — Mass-Shifted Analog Propagation
This was one of the biggest improvements for me.

Instead of asking only:


  “Do I have the exact spectrum?”


I also ask:


  “Do I have related molecules whose spectra can provide structural evidence?”


For Tier 2 candidates, I observed many cases where related natural products differ by relatively interpretable transformations such as:


±CH₂
±OH
±Hexose
other common modifications

I therefore search for related spectra within a mass-shift window and propagate structural information through molecular similarity.

One of the scores I use is:

$$
\text{AnalogScore}(c)
=
\sum_{a \in \text{Analogs}}
\text{Sim}(q,a)^4
\cdot
\text{Tanimoto}(f_c,f_a)
$$

where:


q = query spectrum
a = analogous reference spectrum
Sim(q, a) = spectral similarity between the query and the analog
f_c = molecular fingerprint of candidate c
f_a = molecular fingerprint of analog a
Tanimoto(f_c, f_a) = fingerprint similarity between the candidate and the analog

The intuition is that good spectral analogs should provide useful structural priors even when the exact molecule is absent.


3. Channel 3 — Chemical Heuristics / MetFrag-Lite
I also added several explainable chemical checks to remove candidates that look good from a purely statistical perspective but are chemically implausible.

The current version includes:


approximate bond dissociation reasoning
neutral-loss matching
substructure consistency
simple in-silico fragmentation rules

This channel is not intended to completely solve structure elucidation.

Instead, it mainly acts as a candidate filter / prior before the final ranking stage.


4. Channel 4 — Spectrum-to-Fingerprint Transformer
This turned out to be one of the most interesting additions in my pipeline.

I trained a small 6-layer Transformer, which I call FPNet, to predict logits:

$$
z \in \mathbb{R}^{6930}
$$

corresponding to 6,930 fingerprint bits.

The model therefore learns:

$$
\text{MS/MS Spectrum}
\rightarrow
\text{Fingerprint Distribution}
$$

Rather than directly generating a molecule, I use the predicted fingerprint representation as another source of evidence for candidate ranking.


5. Why the Neural Score Can Be Extremely Fast
Assuming independent Bernoulli fingerprint bits, the log-likelihood of a candidate fingerprint $f_c$ can be written as:

$$
\log P(f_c \mid S)
=
f_c \cdot z
+
\sum_i \log \sigma(-z_i)
$$

For a fixed query spectrum, the second term is constant across all candidates.

Therefore:

$$
\text{Score}_{\text{neural}}(c)
=
f_c \cdot z
$$

This is useful because the entire candidate set can then be scored using a vectorized matrix multiplication.

In practice, this makes it cheap to evaluate tens of thousands of candidates after retrieval.


6. Final Ranking
I combine the different signals into a ranking matrix with 31 features, including information from:


exact spectral similarity
analog relationships
precursor mass differences
molecular similarity
chemical heuristics
Transformer fingerprint scores
other retrieval statistics

I then use a HistGradientBoosting ensemble with:


4 seeds: (0, 1, 2, 3)
2 calibrated prior settings

followed by a confidence-based gating stage.

The final system produces the ranked Top-25 candidate SMILES used for submission.


7. What Did NOT Work
A few approaches looked promising initially but ended up making the ranking worse.

Blind PubChem isomer expansion
Expanding the candidate space too aggressively introduced a large number of synthetic / irrelevant decoys.

In my experiments, this hurt the ranking of the more difficult classes.

Curated natural-product databases such as COCONUT 2.0, ChEBI and LipidMaps were much more useful for my particular pipeline.

Overly Wide Mass Windows
I also experimented with wider precursor mass tolerances.

My current results suggest that a very wide window adds too many decoys, while a tighter window around ±8.5 ppm provided a better precision/recall trade-off for the data I was using.

Again, this is an empirical observation from my experiments rather than a universal rule.


8. What I Am Still Trying to Figure Out
Even at 0.339, I don't think the problem is solved.

The biggest open question for me is Tier 3:


  How can I recover truly novel structures when neither the exact molecule nor a useful close analog exists in the reference databases?


Some directions I am currently interested in include:


better in-silico fragmentation
substructure assembly
graph-based candidate generation
stronger spectrum-to-structure models
contrastive learning between spectra and molecular fingerprints
better uncertainty estimation for dynamic channel weighting
retrieval models specifically trained for structural analogs


9. Feedback & Ideas Are Very Welcome
This is still very much an experimental pipeline, so I would love to hear what other competitors think.

If you spot:


a flaw in my current reasoning
a feature that may be leaking information
a better retrieval strategy
a database I should consider
a different ensemble / reranking approach
or simply an experiment you think would be interesting

please leave a comment.

I'm also happy to try new ideas suggested by the community and report the results back in this discussion.

It would be great to turn this into a collaborative experiment log rather than just a post about my current score.

Thanks for reading, and good luck everyone! 🚀


---

## [741666] My Learning Roadmap for the Enveda CASMI 2026 Kaggle Competition

Mahmoud saad Elgharib · posted 2026-09-16 16:46 · last comment None · votes 30 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741666

I’m still a beginner and learning step by step, and I’m not participating in this competition at the moment. However, I found the chemistry + data science side of this problem very interesting, so I decided to organize the topics and resources that I think could be useful for understanding this type of challenge.

I may misunderstand some parts, so corrections and recommendations from people working in computational chemistry, metabolomics, mass spectrometry, and machine learning are very welcome.

My goal here is not to present a solution, but to build a learning roadmap.


1️⃣ Cheminformatics

Understanding molecules computationally:


SMILES
Molecular structures
Molecular fingerprints
Molecular descriptors
Molecular similarity

🐍 Main tool: RDKit

📚 Resources:


RDKit Documentation: https://www.rdkit.org/docs/
RDKit Book: https://www.rdkit.org/docs/RDKit_Book.html
RDKit Python Getting Started: https://www.rdkit.org/docs/GettingStartedInPython.html

RDKit provides functionality for fingerprints, molecular similarity, descriptors, chemical features, and many other cheminformatics tasks.


2️⃣ QSAR / QSPR & Molecular Property Prediction

Using molecular representations and machine learning to predict chemical properties.

Useful topics:


Molecular descriptors
Fingerprints
Regression / classification
Molecular property prediction
Dataset splitting
Cross-validation

🐍 Tools:
RDKit + Scikit-learn + DeepChem

📚 Resource:


DeepChem Tutorials: https://deepchem.io/tutorials/
DeepChem Book: https://deepchem.io/

DeepChem includes tutorials covering molecular fingerprints, molecular featurization, graph convolutions, dataset splitting, and molecular machine learning.

📄 Research:


Analyzing Learned Molecular Representations for Property Prediction: https://arxiv.org/abs/1904.01561


3️⃣ Molecular Representation Learning

A molecule can be represented in many ways:

SMILES → sequence
Fingerprint → vector
Molecule → graph
Chemical descriptors → numerical features

The interesting question is: which representation captures the information needed by the model?

📚 Useful resources:


DeepChem Molecular ML tutorials: https://deepchem.io/tutorials/
RDKit Book: https://www.rdkit.org/docs/RDKit_Book.html

📄 Research:


Analyzing Learned Molecular Representations for Property Prediction: https://arxiv.org/abs/1904.01561


4️⃣ Graph Neural Networks for Chemistry

Representing:

Atoms → Nodes
Bonds → Edges

Then using message passing to learn molecular representations.

🐍 Tools:


PyTorch Geometric: https://pytorch-geometric.readthedocs.io/
DGL: https://www.dgl.ai/
RDKit: https://www.rdkit.org/

📄 Research:


Graph Neural Networks for Molecules: https://arxiv.org/abs/2209.05582
Geometric Deep Learning: https://arxiv.org/abs/2104.13478

PyTorch Geometric provides a framework for GNNs and geometric deep learning, while research on molecular GNNs covers property prediction, molecular optimization, generation, and related tasks.


5️⃣ Mass Spectrometry / MS/MS ⭐

For this competition, this is one of the areas I would study most carefully.

Important concepts include:


MS1 / MS2
Precursor ions
Fragment ions
m/z
Peak intensity
Adducts
Ionization modes
Collision energy
Mass tolerance
Spectral similarity
Spectral libraries

🐍 Python tools:

matchms
https://matchms.readthedocs.io/

GitHub:
https://github.com/matchms/matchms

matchms is designed for importing, processing, cleaning, and comparing tandem mass spectra.


6️⃣ Spectral Similarity & Spectral Embeddings

Instead of treating a spectrum as just a list of peaks, machine learning can learn relationships between fragments.

One interesting approach is Spec2Vec, inspired by Word2Vec.

GitHub:
https://github.com/iomega/spec2vec

Tutorial / practical notebooks:
https://github.com/iomega/spec2vec_gnps_data_analysis

The repository includes practical notebooks for processing MS/MS data, calculating spectral similarities, and building molecular networks.

📄 Research:
Spec2Vec: Improved mass spectral similarity scoring through learning of structural relationships

https://doi.org/10.1371/journal.pcbi.1008724


7️⃣ Molecular Identification From MS/MS

This is especially relevant to the competition.

The general problem can be viewed as:

Mass spectrum → possible molecular candidates → rank candidates

Important concepts:


Molecular formula prediction
Structure identification
Candidate generation
Candidate ranking
Spectral matching
Fragmentation patterns

One important ecosystem to study is SIRIUS + CSI:FingerID.

GitHub:
https://github.com/sirius-ms/sirius

SIRIUS documentation:
https://v6.docs.sirius-ms.io/

SIRIUS can use isotope and fragmentation information for molecular-formula identification and integrate tools such as CSI:FingerID for structure identification.


8️⃣ Spectral Libraries & External Chemical Data

Potentially useful sources for understanding and experimenting with MS/MS data include:

🧪 GNPS
https://gnpsdocs.readthedocs.io/

GNPS provides spectral-library search, molecular networking, public MS/MS datasets, and tools for MS/MS identification and analysis.

🧪 MassBank of North America (MoNA)
https://mona.fiehnlab.ucdavis.edu/

MoNA provides downloadable mass-spectral collections, including experimental and LC-MS/MS spectra.

🧪 NIST Chemistry WebBook
https://webbook.nist.gov/chemistry/

NIST provides mass spectra for more than 33,000 compounds along with other chemical and physical data.


9️⃣ Machine Learning for MS/MS

This is where chemistry and ML become particularly interesting.

Possible approaches include:


Classical spectral similarity
Fingerprint-based retrieval
Neural networks
Contrastive learning
Spectral embeddings
Transformer-based models
Candidate retrieval + reranking

One interesting open-source example is MIST, which works with MS/MS spectra and molecular candidates.

GitHub:
https://github.com/samgoldman97/mist

The repository includes examples for candidate ranking and embedding mass spectra into a continuous representation space.


🔟 Molecular Networking

Another useful concept is molecular networking.

Instead of analyzing every spectrum independently:

Spectrum → Spectrum similarity → Network → Molecular families

GNPS documentation:
https://gnpsdocs.readthedocs.io/en/latest/networking/

This represents spectra as nodes and spectral similarities as connections, allowing related molecules to form molecular families.


1️⃣1️⃣ Computational Chemistry + Machine Learning

For deeper study:


Molecular simulation
Quantum chemistry
Molecular descriptors
3D molecular representations
ML approximation of expensive calculations

📄 Useful research:


Molecular Property Prediction: A Multilevel Quantum Interactions Modeling Perspective
https://arxiv.org/abs/1906.11081

This is probably a deeper direction rather than the first thing I would study for understanding the competition.


1️⃣2️⃣ Chemometrics

The statistical side of chemical data:


PCA
PLS
Feature selection
Dimensionality reduction
Regression
Classification
Experimental variation

🐍 Tools:

NumPy + Pandas + SciPy + Scikit-learn

This area is useful because chemical datasets are not only an ML problem; understanding measurement variability and experimental structure is also important.


1️⃣3️⃣ Spectroscopy + Machine Learning

A broader area worth exploring:


Mass spectrometry
NMR
IR
Raman
UV/Vis

The ML pipeline can often look like:

Raw/processed spectrum → preprocessing → representation → model → identification/prediction

For this competition, however, I would focus primarily on MS/MS rather than trying to study every spectroscopy field at once.


📚 A few resources I would prioritize

If I had to organize the learning path, I would start with:


RDKit
https://www.rdkit.org/docs/

DeepChem
https://deepchem.io/

matchms
https://matchms.readthedocs.io/

GNPS
https://gnpsdocs.readthedocs.io/

Spec2Vec
https://github.com/iomega/spec2vec

SIRIUS
https://github.com/sirius-ms/sirius

MoNA
https://mona.fiehnlab.ucdavis.edu/

NIST Chemistry WebBook
https://webbook.nist.gov/chemistry/

MIST
https://github.com/samgoldman97/mist

DeepChem Book
https://deepchem.io/



🧠 What I am trying to understand

After reading more about this competition, I think the interesting part is not simply:

«"Train a neural network on spectra."»

There are several layers:

Chemical structure
↓
Ionization / adduct
↓
Precursor ion
↓
Fragmentation
↓
MS/MS spectrum
↓
Spectral representation
↓
Candidate retrieval
↓
Candidate ranking
↓
Molecular identification

And this makes the problem interesting from both the chemistry and machine learning perspectives.

I also want to understand the validation strategy carefully before making assumptions about preprocessing or modeling. Things such as source-library overlap, adducts, collision energy, noise, and differences between chemical classes can potentially affect how well a model generalizes.

I’m still learning, so I may have some things wrong. If you have experience with mass spectrometry, metabolomics, cheminformatics, computational chemistry, or ML for chemistry, I would really appreciate corrections, resources, or recommendations.

I’m sharing this mainly as a learning roadmap, not as a competition solution.

Thank you for reading, and good luck to everyone participating in the competition!


---

## [741659] Possible incentive gap in MRR@25: generation can hurt before it helps

Mahou Lettuce · posted 2026-09-16 15:43 · last comment None · votes 3 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741659

I noticed a potentially important issue when looking at the strongest public retrieval baselines.

At first glance, Class 3 naturally suggests adding a de novo generator: generate novel structures, merge them with database candidates, and let a ranker choose among all of them. But under the current MRR@25 metric, this is not necessarily a free improvement. In fact, unless both the generator and the cross-source ranker are already quite strong, adding novel candidates can reduce the expected score.

The reason is simply the shape of MRR:

$$\mathrm{score}(r)=\frac1r.$$

Moving a correct candidate from rank 1 to rank 2 costs 0.5. Moving it from rank 2 to rank 3 costs another 0.167. By contrast, successfully recovering a previously unsolved Class-3 molecule only at rank 5 gains 0.2. So one generated false positive that pushes a confident rank-1 database hit to rank 2 can wipe out the benefit of multiple successful but lower-ranked de novo discoveries.

This matters because the public retrieval baselines are already quite strong on cases where the truth is in the candidate pool. One public notebook (https://www.kaggle.com/code/octaviograu/enveda-molecule-evidence-ranking) reports roughly 0.94 MRR / 0.99 Recall@25 in its Class-1-like validation, and about 0.55 MRR / 0.92 Recall@25 for its learned Class-2-like ranker. When the true structure is removed from the pool, its Class-3-like score is exactly zero—yet this retrieval-only system still obtains a very competitive public leaderboard score.

There is also direct evidence of candidate dilution. Another public baseline (https://www.kaggle.com/code/prvsiyan/analog-propagation-casmi-2026-baseline) reports that expanding its candidate pool with PubChem isomers reduced Class-2 MRR from about 0.52 to 0.35, even though the larger pool should improve raw candidate coverage. The extra near-duplicate decoys hurt ranking more than the additional recall helped. A neural generator would create a similar problem, potentially with an even harder and distribution-shifted set of decoys.

So there seems to be a metric-induced incentive gap: unless a system can reliably detect when retrieval has failed and can calibrate generated candidates against database candidates well enough to avoid disturbing already-correct top ranks, the MRR-optimal strategy may be to protect retrieval performance and effectively give up on much of Class 3, and possibly on the hardest part of Class 2.

This does not mean de novo generation is useless. It suggests that the important problem is not just generation, but safe candidate augmentation: confidence gating, calibrated fusion, or only allowing generated candidates to enter high ranks when there is strong evidence that the database pool is insufficient.

For participants, I think this is worth keeping in mind before simply merging generated structures into an existing candidate pool.

For the organizers, if strong Class-3 performance is a central scientific objective of the challenge, it may also be worth considering whether overall MRR alone fully aligns the leaderboard incentives with that objective. Reporting class-stratified MRR, a macro-average across the three classes, or an additional Class-3 metric could make genuine de novo structure elucidation more directly rewarded.


---

## [741641] 230 peaks, 18 that matter: a guide to reading CASMI spectra

starkhushi · posted 2026-09-16 11:32 · last comment None · votes 10 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741641

A lot of us joined this competition as ML people, not chemists. The data looks like two arrays of numbers per row, and it's hard to know which of those numbers matter. Here's the short version I wish I'd had on day one, with real numbers from this competition's files.

1. What the instrument actually does
Think of it as weighing the pieces of a smashed object to work out what the object was.


Ionise. The molecule picks up (or loses) a small charged group so the instrument can steer it.
Select. The instrument isolates ions of one mass. This is the precursor.
Smash. The precursor is collided with gas and breaks into fragments.
Weigh. It records the mass-to-charge ratio (m/z) and abundance (intensity) of every fragment.

A row in train.parquet / test.parquet is one run of that experiment: precursor_mz from step 2, and the aligned arrays ms2_mzs + ms2_normalized_intensities from step 4.

2. The precursor is not the molecule's mass — undo the adduct first
The instrument weighs the ion, not the molecule. The adduct column tells you what was attached. Subtract it to get the neutral mass, the number you can compare against a candidate structure.




Adduct
Meaning
Neutral mass M =




[M+H]+
gained a proton
precursor − 1.00728


[M+Na]+
gained sodium
precursor − 22.98922


[M-H]-
lost a proton
precursor + 1.00728


[M+CH2O2-H]-
gained formic acid, lost a proton
precursor − 44.99820



Worked example from test.parquet: a spectrum with precursor 375.0709 and adduct [M+H]+ gives M = 375.0709 − 1.00728 = 374.0636 Da.

Why it matters: a molecule measured as [M+Na]+ in one library and [M+H]+ in another has different precursor m/z values but the same neutral mass. Compare on neutral mass and the two meet; compare on precursor m/z and they never will.

How precise is this? Very. In the visible test file, molecules measured with more than one adduct agree on the neutral mass to a median of 1.3 ppm, which is about 0.0005 Da at 350 Da. So a ±10 ppm window around the neutral mass is plenty.

3. Peaks: most of what you see is noise
Intensities are normalised so the tallest peak (the base peak) equals 1.0. The test spectra look rich: a median of 230 peaks. But 93% of those peaks are below 1% of the base peak. After dropping everything under 1%, the median spectrum has just 18 peaks.

So the first preprocessing step, a relative-intensity floor, changes your input more than any model choice will.

4. Fragments and neutral losses: two views of the same break
When a molecule breaks, one piece keeps the charge (you see it as a fragment peak) and the other flies off uncharged (invisible, but you can infer its mass):

$$\text{neutral loss} = \text{precursor m/z} - \text{fragment m/z}$$

Losses are often more informative than fragments, because they name the chemical group that fell off:




Loss (Da)
What fell off
Tells you




18.0106
H₂O
a hydroxyl group


17.0265
NH₃
an amine


43.9898
CO₂
a carboxylic acid


46.0055
HCOOH
formic acid / carboxyl


162.0528
C₆H₁₀O₅ (hexose)
a sugar attached: very common in natural products



A neat consequence: a molecule and the same molecule with an extra –OH have different fragment m/z values but many identical losses. That's why feature sets that include a neutral-loss channel find structural relatives much better.

5. Collision energy: how hard you hit it
Higher energy means more breakage and smaller fragments. You can see it directly in the test file. The intensity-weighted average fragment m/z, as a fraction of the precursor (positive mode, median):




Energy
Avg fragment / precursor




20 eV
0.64


40 eV
0.44


60 eV
0.36



So low-energy spectra show big pieces (close to the whole molecule) and high-energy spectra show small building blocks. They're complementary, not redundant.

6. One molecule, many spectra
Scoring is per molecule_id, and a molecule usually has several rows: different energies (20, 40, 60 eV and a merged spectrum), different adducts, sometimes both polarities. In the visible test, 97 of 400 molecules have positive and negative spectra. Treat each row as another camera angle on the same object and combine the evidence, rather than predicting from one row.

7. Three gotchas that catch ML people

The collision-energy sign flips in negative mode. collision_energy_orig stores negative-mode energies as negative numbers (-40), while collision_energy_ev is positive ([40.0]). Use collision_energy_ev.
The precursor peak is often missing. Only 56% of test spectra contain a peak at the precursor m/z. Treat precursor_mz as metadata, not as a peak you can count on.
Stereochemistry is free. The metric compares the first block of the InChIKey (connectivity only) after tautomer canonicalisation. Two SMILES differing only in @/@@ count as the same answer, and as the same wasted slot if you submit both.

Where to go from here

EDA notebook: charts for all of the above across the 11 source libraries (noise floors, adducts, energies, neutral losses).
Modeling notebook: turns these ideas into a working pipeline: neutral-mass candidate retrieval, spectral library search, and ranking structures that have never been measured.

What confused you most when you first opened the data? I'm happy to add a section for it.

> **nafspf** (2026-09-30 04:52, votes 0): Thanks for sharing the info, I don't have a good chemistry background and have a few questions for the training.parquet
> 
> 
> I checked unique adduct, and found one being [Cat]2+, how does it relate to M if I would like to compute neutral mass?
> 
> 2.
> If I look at 57th row, adduct is [M+Na]+, precursor is 303.2319. When I use normalized_smiles to calculate mass with codes below,
> 
> smiles = casmi_all_df['normalized_smiles'].iloc[57]
> mol = Chem.MolFromSmiles(smiles)
> Descriptors.ExactMolWt(mol)
> </pre>
> the returned mass is 302.2245802, from what you wrote, the neutral mass should be 303.2319 − 22.98922 > 302.2245802. It seems the adduct is maybe [M+H]+ or do I just misunderstand your guide?
> 
> In fact, it seems that the training.parquet has many errors like this if I check in this way. There are some cases the precusor_mz is about twice than the normalized smiles while adduct and adduct_orig indicates M instead of 2M. Is it normal for this to happen in chemistry data collection; I guess adduct is manually given during the collection process?
> 
> 3.
> Probably 2 has resulted from your statement that 
> 
> 
>   The precursor peak is often missing. Only 56% of test spectra contain a peak at the precursor m/z. Treat precursor_mz as metadata, not as a peak you can count on
> 
> 
> In that sense, does it mean the Mass Spectra data in general (or the hidden test data) do not have reliable precursor_mz and adduct as a mean to compute neutral mass? I suppose checking mass is an important way to see if a guessed SMILES is valid/reasonable.


---

## [741607] COCONUT Dataset

Priyanshu Sinha · posted 2026-09-16 05:12 · last comment None · votes 3 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741607

I found this datasource https://coconut.naturalproducts.net/download which might be helpful. I created a kaggle dataset so that it can be attached to notebook. Feel free to explore and use it.

https://www.kaggle.com/datasets/pri2si17/coconut-natural-products-2026-09/data

> **Abiram Bharathi S.A** (2026-09-17 16:12, votes 0): This Dataset is conneted with this competiton or not


---

## [741597] Using 250 enveda-np-examples structures as CV doesn't seem very helpful (CV-LB thread)

Adarsh · posted 2026-09-16 03:21 · last comment None · votes 7 · comments 4 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741597

Using this dataset doesnt seem to have a good correlation with LB. Anyone else have any suggestions on a good candidate dataset to use as CV which correlated well with LB they would like to share?

> **haideptry** (2026-09-16 04:35, votes 3): The correlation breaks mainly because enveda-np-examples is leaking across other libraries, and because the actual test set is dominated by Class 2 and Class 3 rather than Class 1.
> 
> 
> Holding out enveda-np-examples by library name does not actually hold out its structures
> 
> If the CV pipeline simply filters out rows where ingest_lib == 'enveda-np-examples' and uses them as validation queries, the holdout is still heavily contaminated. In fact, all 250 of those natural product structures are already present in other libraries such as riken, gnps, mona, massbank, and pluskal_ms2.
> 
> Because of that, a direct spectral library search can immediately find the same structures from those other sources, giving an inflated CV score of around 0.33–0.37. A simple sanity check is to run the spectral library search on the holdout set. If it returns any exact matches, then the holdout is contaminated.
> 
> 
> The test set is mostly Class 2 and Class 3, not Class 1
> 
> The test set is roughly composed of:
> 
> 
> Class 1 (~16%): Compounds that already have reference MS/MS spectra in public libraries. Spectral entropy can reach around 0.93 MRR on this group, but this class only contributes roughly 0.151 to the LB.
> Class 2 (~45%): Known natural products found in databases such as COCONUT or PubChem, but with no reference spectrum in the training data.
> Class 3 (~39%): Novel natural products.
> 
> So when you evaluate mainly on enveda-np-examples, where library hits are available, you are effectively testing a Class 1 benchmark. That explains why the CV can reach 0.35+ while the Public LB stays around 0.15–0.16.
> 
> It also explains why making the model more aggressive about library matching can actually hurt the leaderboard. The model gets better at Class 1, but that improvement does not help much on the much larger Class 2 portion, and can even make candidate ranking worse there. That is likely what happened when the LB dropped from 0.152 to 0.145.

> > **Adarsh** (2026-09-16 11:07, votes 0): Thanks a lot,
> > 
> > 
> >   The test set is roughly composed of:Class 1 (~16%): Compounds that already have reference MS/MS spectra in public libraries. Spectral entropy can reach around 0.93 MRR on this group, but this class only contributes roughly 0.151 to the LB.
> >   Class 2 (~45%): Known natural products found in databases such as COCONUT or PubChem, but with no reference spectrum in the training data.
> >   Class 3 (~39%): Novel natural products.
> > 
> > 
> > How do we know this? Is this given somewhere?

> > > **haideptry** (2026-09-16 15:32, votes 3): The hosts (Enveda) did not explicitly give the exact percentages in the competition description. They only described the setup qualitatively in the Overview:
> > > 
> > > 
> > > The ~400 scored molecules are partitioned into three regimes: (1) has reference spectra in public libraries, (2) known structures in PubChem/COCONUT without reference spectra, and (3) novel natural products.
> > > 
> > > The exact numbers (~16% Class 1, ~45% Class 2, ~39% Class 3) were analyzed and shared by @prvsiyan in their public notebook (Analog Propagation - CASMI 2026 baseline):
> > > 
> > > 1. Deriving Class 1 share (~16%)
> > > If you submit a pure spectral library search (only predicting matches from train.parquet with zero database fallback), the public leaderboard score lands at 0.151.
> > > 
> > > On a rigorously held-out simulation of Class 1 (molecules that are in the library, tested across different instruments/libraries), modern spectral entropy similarity achieves an MRR@25 of ~0.92 – 0.93.
> > > 
> > > Because Class 2 and Class 3 contribute exactly 0.00 to a library-only submission, the expected score is simply:
> > > $$\text{Score} = f_1 \times \text{MRR}_1$$
> > > $$0.151 \approx f_1 \times 0.93 \implies \mathbf{f_1 \approx 16.2\%}$$
> > > 
> > > 
> > > 2. Deriving Class 2 share (~45%)
> > > 
> > > Adding COCONUT retrieval and mass-shifted analog propagation increases the LB from 0.151 → 0.245.
> > > 
> > > On a held-out Class 2 simulation, analog propagation achieves ~0.521 MRR@25, while COCONUT 2.0 covers ~99.6% of the in-domain plant natural products in enveda-np-examples.
> > > 
> > > Using the estimated Class 2 contribution:
> > > 
> > > 0.094 ≈ f2 × 0.996 × 0.521
> > > 
> > > gives f2 ≈ 18%, so the ~45% estimate depends on the broader calibration/assumptions in @prvsiyan’s analysis rather than this equation alone.
> > > 
> > > 
> > > 3. Class 3 (~39%)
> > > The remaining ~39% is attributed to genuinely novel compounds that are absent from standard natural-product databases and therefore require approaches such as de novo generation or structural assembly.

> > > **Adarsh** (2026-09-16 17:24, votes 0): Oh, okay, this is public LB-probed. Got it, thanks. Might be a long-shot that this would be hold in the pvt. test set but nevertheless, thanks. This helps


---

## [741548] CASMI 2026 · Interactive Data Explorer

zyvren · posted 2026-09-15 19:01 · last comment None · votes 8 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741548

Made a data explorer notebook for getting a feel for the data before modelling. 


It shows an interactive page with 48 molecules from the training set, where you can click through each structure and compare its spectra across collision energies, adducts and source libraries. 
You can also change the peak filters and watch the similarity score change, or try a little ranking game that uses the same 1/rank scoring as the competition metric.   

If you're new to this competition(like me) or to mass spectrometry data in general, it's an easy way to see what the data actually looks like before writing any code. It only uses training data with known labels, so it's for exploring, not for predictions. Feedback welcome.

> **zulfikar.khalwaniev** (2026-11-04 03:44, votes 0): thanks sir 🫡


---

## [741471] Please re-download training data

inversion · posted 2026-09-15 14:38 · last comment None · votes 9 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741471

There has been a small update to the training data, adding water loss adducts to some of the samples. It is recommended that you re-download the file.

> **Abiram Bharathi S.A** (2026-09-17 16:13, votes 0): I cant able to add The input file in kaggle notebook


---

## [741423] 10 things the CASMI 2026 data told me (EDA notebook)

starkhushi · posted 2026-09-15 07:25 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741423

I went through the training library and the visible test file in detail and wrote it up as a notebook with charts for everything below: CASMI 2026 EDA + Library Search. Here are the findings I found most useful. Train numbers come from the notebook run and the data page; test numbers come from the visible test.parquet.

The training library
1. It is eleven datasets, not one. 2,539,575 spectra of 275,810 structures, but each ingest_lib has its own instruments, collision-energy convention, m/z precision and noise floor. Spectra per structure vary widely between libraries, so a row-level split puts the same compound on both sides. Split on inchikey14.

2. enveda-180 dominates, and it is a chemical island. It holds about 45% of spectra and 66% of structures, and it is the only large library on the test instrument (timsTOF). But the data page describes it as drug-like screening chemistry, a different region of chemical space from the natural-product test molecules, and the notebook's Jaccard heatmap shows how little it shares with the other libraries. You can have instrument match or chemistry match, but not both. enveda-np-examples (1,151 spectra, 250 structures) is the one small bridge.

3. A formula is not an answer. The training set has 51,291 unique molecular formulas for 275,810 structures, about 5.4 structures per formula on average, and the distribution is long-tailed (see the notebook). Exact mass narrows the search, but ranking within the mass window is where the work is.

The test spectra
4. Test spectra look rich, but it is mostly noise floor. The median test spectrum has 230 peaks, yet 93% of all test peaks are below 1% of the base peak (77% below 0.1%). After a 1% floor the median is 18 peaks, and after a 0.1% floor it is 52. Your intensity threshold changes the input far more than anything else in preprocessing.

5. The precursor peak is often missing. A peak within 0.01 Da of precursor_mz appears in only 56% of test spectra. Treat precursor_mz as metadata, not as a peak you can rely on. About 3% of peaks sit slightly above the precursor, within the documented +2 Da isotope allowance.

6. Different adducts of one molecule agree on the neutral mass extremely well. 108 of the 400 visible molecules were measured with more than one adduct. Their neutral masses (precursor − adduct offset) agree to a median of 1.3 ppm (90th percentile 3.1 ppm). That makes the multi-adduct consensus mass a very reliable anchor, and it also sanity-checks your adduct table.

7. Many molecules are measured in both polarities. Of the 400 visible molecules, 276 have only positive-mode spectra, 27 only negative, and 97 both. Positive and negative spectra of the same molecule carry complementary fragments, and the metric scores per molecule, so this evidence can be combined.

Collision energy
8. Collision energy behaves exactly like physics says. Intensity-weighted mean fragment m/z divided by precursor m/z (visible test, positive mode, median): 0.64 at 20 eV, 0.44 at 40 eV, 0.36 at 60 eV. The merged 20,40,60 spectrum sits at 0.57, much closer to the low-energy end than to an average of the three.

9. Watch the sign in negative mode. In negative mode, collision_energy_orig is stored as negative values (-20, -60,-40,-20), while collision_energy_ev is positive ([20.0], [20.0, 40.0, 60.0]). If you parse the original column you will feed negative energies to your model. Use collision_energy_ev.

10. The full energy ladder is not guaranteed. Visible test spectra use 20/40/60 eV plus a merged spectrum, but only 24% of molecules have the complete positive-mode set (20, 40 and 60 eV plus the merged spectrum). Most have a subset, so pooling logic should not assume a fixed ladder. Per the data page, the hidden test can have 1–16 spectra per molecule.

One caution about the visible test file
The visible test.parquet is made of training examples (per the data page), and it doesn't look like the hidden test. Its neutral masses span 246–439 Da (median 327), while the hidden test is described as 157–1,159 Da (median 348). Its adducts are mostly [M+H]+ (959) and [M-H]- (193), and it contains only 7 of the 10 documented adducts. Anything mass- or adduct-dependent that you calibrate on the visible file may not hold for the hidden set.


The notebook also covers adduct coverage in train versus test, the collision-energy unit mix per library, peak-count and precursor-error distributions per library, the most frequent neutral losses in natural-product spectra (water, CO₂, formic acid, hexose …), and how many structures fall inside a 10 ppm window. Corrections welcome if anything looks off.

> **** (2026-09-19 20:40, votes 0): 


---

## [741404] A complete statistical tour of the data (EDA notebook)

José Freitas · posted 2026-09-15 01:33 · last comment None · votes 35 · comments 3 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741404

I went through this dataset column by column and wrote the whole thing up in a public notebook. Sharing it here because three of the findings change how you should set up your validation, and it seems better if we all start from the same picture of the data.

https://www.kaggle.com/code/josefreitasalvesneto/casmi-2026-a-complete-statistical-tour

A few things you may want to know before you write any preprocessing code:

The public leaderboard is measuring the wrong thing. The data page says the test file is "comprised of examples from the training dataset" — it turns out to be enveda-180 rows, and the ones I checked are byte-for-byte identical to training spectra. That library is drug-like screening chemistry, not the natural products the prize is decided on. I would not read anything into a public score.
Test spectra only look 10x richer than training spectra. Median 230 raw peaks vs 27 — but 82% of the test peaks are below 1% relative intensity, and at a 1% floor the two land at 18 and 14. The apparent train/test shift is mostly noise floor.
A plain library search already scores MRR@25 = 0.907 on natural products that have reference spectra. Novelty Class 1 is close to solved without any learning, which means the entire score differential is in Classes 2 and 3.
The notebook also covers the 11 source libraries and how little they overlap, chemical space, adducts, collision energy, neutral losses, and where the labels wobble. Every number is computed in the notebook, so you can check any of it yourself.

Corrections very welcome — if something looks wrong, tell me and I will fix it. Good luck, everyone.

> **David Healey** (2026-09-15 16:06, votes 8): Thanks for making this notebook, and welcome to CASMI 2026!
> 
> Just to clarify something about the public leaderboard and test.parquet: the public leaderboard score is calculated not on the contents of the test.parquet downloadable dummy file (which as you say just contains a sample of Enveda-180 spectra and is there to demonstrate the size and scope and structure of the test data), but rather on the public split of the Hidden test set provided to your submission notebook.

> **Mahmoud saad Elgharib** (2026-09-15 17:11, votes 3): Thank you for sharing this detailed analysis. @josefreitasalvesneto I’m still a beginner and learning step by step, but I’m very interested in the chemistry + data science side of this competition.
> I’m currently trying to organize the main areas that could be useful for this type of problem, including:
> 
> 
> Cheminformatics
> Molecular structures, SMILES, fingerprints, molecular descriptors, similarity search.
> Python: RDKit
> QSAR / QSPR
> Predicting molecular or chemical properties using machine learning.
> Python: RDKit + Scikit-learn
> Molecular Property Prediction
> Predicting properties such as activity, toxicity, solubility, and other molecular characteristics.
> Python: RDKit + Scikit-learn / PyTorch
> Molecular Representation Learning
> Learning useful representations from SMILES, fingerprints, molecular graphs, and molecular features.
> Python: RDKit + PyTorch / TensorFlow
> Graph Neural Networks for Chemistry
> Representing atoms as nodes and chemical bonds as edges.
> Python: PyTorch Geometric / DGL + RDKit
> AI for Drug Discovery
> Virtual screening, molecular activity prediction, hit discovery, and lead optimization.
> Python: RDKit + DeepChem
> Molecular Generation / Generative Chemistry
> Using generative models to create or modify molecules with desired properties.
> Python: RDKit + PyTorch + Transformers / diffusion models
> Chemical Reaction Prediction
> Reaction prediction, reaction classification, retrosynthesis, and reaction-condition prediction.
> Python: RDKit + reaction datasets + Transformer models
> Molecular Optimization
> Optimizing molecules toward specific chemical or biological objectives.
> Python: RDKit + Bayesian Optimization / evolutionary optimization
> Virtual Screening
> Searching large chemical libraries and ranking compounds that may match a target.
> Python: RDKit + similarity search + Mranking
> Computational Chemistry + Machine Learning
> Combining computational chemistry, molecular simulations, and ML.
> Python: RDKit + DeepChem + scientific Python tools
> Chemometrics
> Applying statistics and machine learning to chemical and experimental data.
> Python: NumPy + Pandas + Scikit-learn + SciPy
> Spectroscopy + Machine Learning
> Working with NMR, IR, Raman, and mass-spectrometry data.
> Python: NumPy + SciPy + Scikit-learn + PyTorch
> Materials Informatics
> Using data science and ML to discover and predict properties of materials and compounds.
> Python: pymatgen + Matminer + Scikit-learn / PyTorch
> I’m also trying to collect books, research papers, courses, official documentation, GitHub repositories, Python libraries, datasets, and practical notebooks for each section, so I can understand both the theory and the implementation.
> Your analysis of the validation setup, source-library overlap, noise floor, adducts, collision energy, and especially the Class 1 vs. Classes 2–3 difference is very helpful. I’ll definitely go through the notebook carefully before making assumptions about preprocessing or validation.
> I’m still learning, so I may not understand everything correctly yet, but I’d really appreciate any corrections or recommendations from people with more experience in computational chemistry and mass spectrometry.
> Thank you again for sharing your work and helping everyone start from a better understanding of the data. 🙏
> Good luck with the competition!

> **** (2026-10-10 20:27, votes 0): 


---

## [741359] Welcome to CASMI 2026!

David Healey · posted 2026-09-14 19:17 · last comment None · votes 30 · comments 15 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741359

Welcome to CASMI 2026! Identifying molecules from their mass spectra is one of the most important challenges in life sciences, but the number of machine learning scientists who have worked on mass spectra is very small relative to the size and importance of the scientific problem. This creates a great opportunity to have a large impact in a short amount of time. Hence this competition!  

The kinds of methods that have been developed in recent years against standing benchmarks like MassSpecGym span a wide variety of approaches that resemble those used across technology and life sciences. We are very excited to see the approaches this community comes up with to tackle this problem. We are especially excited to be providing spectra for many molecules whose structures have not been previously described. 

A note on external data and licensing

We want everyone to have a fair and enjoyable competition, so a quick reminder on the use of external data and models.

Per the competition rules, the winning solution cannot include any licenses that would otherwise prohibit (EDIT)   redistribution. When you submit a winning solution, you grant us, the Competition Sponsor, a license to that solution and represent that you have the unrestricted right to grant it. Any external data, models, or tools you rely on must be compatible with that license.

We're aware that datasets exist which carry licenses that fall into this category, i.e. terms that (EDIT) restrict  redistribution. These should be avoided. Solutions built on data or tools that (EDIT) are not open source  will not be eligible to win, and we reserve the right to disqualify any submission that does not comply or can’t be reproduced with allowed data and tools.

As always, any external data used must be free to use, publicly available and equally accessible to all participants.

Special thanks to the Kaggle team Ashley, Walter, and Addison for all their support!

Happy modeling! 

EDIT 17 Oct 2026 please see the discussion topic here.  Open source external data with noncommercial provisions are acceptable
https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330

> **Hancando** (2026-11-12 10:11, votes 0): Alternatively, would you be able to provide a full ready-to-submit codebase you’ve retired, which achieves a score above 0.4? I’ve been experimenting for nearly a month, yet my score remains under 0.2. I’d really appreciate your help. Thank you very much.

> > **Oktavianus Misro Adrianto** (2026-11-12 11:14, votes 0): Click the "Code" section. There are plenty.

> **kenneth uchegbu** (2026-10-09 08:28, votes 0): please who can help me with the reson why code has been saying submission error for like 4 submissions now?

> > **Oktavianus Misro Adrianto** (2026-10-17 11:30, votes 0): Maybe check your internet connection.

> **Amirah Alimi** (2026-10-03 12:41, votes 0): Looking to form or join a team for CASMI 2026 - need two more people.
> 
> Where I'm at: I've completed a thorough EDA pass on the training data molecule-level train/validation splitting (to avoid spectra from the same structure leaking across both sets), rebalancing the heavy spectra-per-molecule skew, checking precursor mass and adduct coverage against the test set's documented ranges, and isolating a systematic adduct-mislabeling bug that was corrupting ~40k rows (traced to an adduct-standardization error, fixed rather than discarded). Background: final-year Biochemistry student, currently a Machine Learning Engineering intern, comfortable in Python and ML fundamentals, with real domain chemistry knowledge to bring to structure elucidation. Worth noting this is my first Kaggle competition specifically, though not my first serious ML project.
> 
> What I need: two teammates who'll engage seriously and contribute real work I'm not filtering by experience level, just looking for genuine commitment. Complementary skills that would help a lot: cheminformatics/RDKit experience, deep learning or generative modeling (spectrum-to-structure especially), or bandwidth to help split up retrieval-baseline and modeling work.
> 
> Comment or DM if you're interested, or if you've got a team with a spot open.
> 
> — Dara

> > **kenneth uchegbu** (2026-10-03 16:25, votes 0): i already responded to your message. can you hmu on Linkedin for further discussion. Username: Kenneth Uchegbu

> > **Luis Angel Urdez Rojas** (2026-10-04 05:43, votes 0): Please contact me Angel Urdez

> > **TICY** (2026-10-06 04:56, votes 0): Hi Amin,
> > 
> > I saw your team-up post. I work on text-based person search (TBPS) — cross-modal retrieval, embedding learning, and re-ranking, so analysing retrieval baselines is squarely in my area, and it's what you said you're looking for help with.
> > 
> > The part of your post that stuck with me most was the ~40k-row systematic adduct mislabeling you traced back to the adduct-standardization step. Bugs like that quietly destroy a retrieval pipeline, and I've spent a lot of my own time guarding against the equivalent failure on the retrieval side.
> > 
> > On time — I want to be concrete rather than vague about this:​
> > 
> > I can commit weekday evenings plus most weekends from now until the Dec 7 merge deadline, and through the Dec 14 final submission.
> > I'd rather show up steadily than in occasional heroics. In a competition like this, consistency compounds more than intensity.
> > I don't expect to be the strongest person on the team. I just want to actually deliver my part and not leave anyone waiting on me.
> > What I'd bring:​
> > 
> > Retrieval-side modelling — candidate scoring, cross-modal embedding alignment, re-ranking, and ensemble selection under a submission runtime budget.
> > Validation infrastructure — this is my strongest area. Leakage in a validation split is the most common way retrieval pipelines lose quietly, so I've put a lot of work into split design and leakage self-checks. I'd like to build a harness that can actually tell configurations apart, rather than just report one number.
> > Pipeline and kernel iteration offline, so experiments don't eat into submit-time budget.
> > On division of labour:​ the chemistry side — molecular formula inference, isomer disambiguation, adduct standardisation — is where I'm weakest and where you're strongest. I'd want you leading that, and me handling retrieval and validation.
> > 
> > One more thing: there's a thread on hard-coded molecule_id → SMILES mappings (discussion 745715) that a couple dozen teams appear to be using. I don't want any ambiguity around our submission, so I'd exclude that line entirely. Happy to compare notes on how to handle it if you've seen that discussion too.
> > 
> > You mentioned you're looking for two more people. If you have someone in mind, I'd be glad to talk with them too.

> > > **Amirah Alimi** (2026-10-06 09:10, votes 0): Amirah Alimi contact

> **Naseem Akhtar** (2026-10-02 00:18, votes 0): What if I learn every concept from Gemini?? Means of python , data science and every skill needed?? Is it that reliable or I should use some different app?? Please guide me.

> > **kenneth uchegbu** (2026-10-02 20:45, votes 0): Using gemini is very reliable. Also, you will need to watch youtube tutorials or register for a course that will be guiding you on how to go about learning. Lastly, practice with previous competitions from kaggle

> **kenneth uchegbu** (2026-10-01 19:28, votes 0): please what technique do i use to Concatenate key spectral metadata as tabular features: precursor_mz, ionization_mode, adduct (one-hot encoded), collision_energy_ev, and instrument_type.

> **** (2026-11-12 10:08, votes 0): 

> **** (2026-11-12 10:02, votes 0): 

> **** (2026-09-17 11:37, votes 0): 


---

## [740671] How to get started + Competition's Official Discord

Ashley Oldacre · posted 2026-09-10 18:30 · last comment None · votes 10 · comments 19 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/740671

Welcome! 

Information for newbies
New to machine learning and data science? No question is too basic or too simple. Feel free to start your own thread, or use this thread as a place to post any first-timer clarifying questions for the Kaggle community to help you with!

New to Kaggle? Take a look at a few videos to learn a bit more about site etiquette, Kaggle lingo, and how to enter a competition using Kaggle Notebooks. Publish and share your models on Kaggle Models!

Participants under 18 years old: If you are under 18 years old and want to participate in this competition, you need to submit a couple of forms:


Form #1: Parent/Guardian consent for minor's use of kaggle.com. You only have to fill this out once, and it is valid for any competitions on Kaggle. If you already filled this out in the past, you can move on to the next form. 
Form #2: Parent/Guardian consent for minor's participation in Kaggle competition. You have to fill out form #2 for this and any future competitions you want to join. 
Kids under 13 years of age are not allowed to participate on Kaggle. If you have any questions, please leave a comment and we'll follow up with you!

Looking for a team? Express your interest in joining a team through our Team Up feature.

Remember: Kaggle is for everyone. Whether you're teaming up or sharing tips in the competition forum, we expect everyone to follow our Kaggle community guidelines.

Competition's Official Discord
In addition to this competition forum, you can continue the discussion in our official Kaggle Discord Server here:

discord.gg/kaggle
The Discord is a great place to ask getting started questions, chat about the nuances of this competition, and connect with potential team mates. Learn more about Discord at our announcement here. Here are a few things to keep in mind though:

1. Discord Competition Channels are 'Public' - Don't Share Private Information

Discord channels for specific competitions are considered 'public' spaces where you are allowed to talk about competition details. Please remember that private sharing of competition code or data outside of your team is, as always, not permitted. Code sharing must always be done publicly through the Kaggle forums/notebooks.

2. Discord Competition Channels are Not Monitored by Staff - Keep Important Information on the Kaggle Forums

Kaggle Staff and Hosts running competitions will not monitor Discord or be available to answer questions in Discord. This is intended to be a more casual space to discuss competitions and help each other. Please keep important questions, insights, writeups, and other valuable conversation on the Kaggle forums. 

Happy modeling!

> **Kurokawa** (2026-11-11 12:02, votes 0): Dear Kaggle, one of my submissions are queued over 2 days. i could not find a way to stop it. please force it to be fail. thank you.

> **kenneth uchegbu** (2026-10-09 08:29, votes 0): please who can help me with the reson why code has been saying submission error for like 4 submissions now? Thank you very much

> **Amirah Alimi** (2026-10-03 10:39, votes 0): Looking to form or join a team for CASMI 2026 - need two more people.
> 
> Where I'm at: I've completed a thorough EDA pass on the training data molecule-level train/validation splitting (to avoid spectra from the same structure leaking across both sets), rebalancing the heavy spectra-per-molecule skew, checking precursor mass and adduct coverage against the test set's documented ranges, and isolating a systematic adduct-mislabeling bug that was corrupting ~40k rows (traced to an adduct-standardization error, fixed rather than discarded). Background: final-year Biochemistry student, currently a Machine Learning Engineering intern, comfortable in Python and ML fundamentals, with real domain chemistry knowledge to bring to structure elucidation. Worth noting this is my first Kaggle competition specifically, though not my first serious ML project.
> 
> What I need: two teammates who'll engage seriously and contribute real work I'm not filtering by experience level, just looking for genuine commitment. Complementary skills that would help a lot: cheminformatics/RDKit experience, deep learning or generative modeling (spectrum-to-structure especially), or bandwidth to help split up retrieval-baseline and modeling work.
> 
> Comment or DM if you're interested, or if you've got a team with a spot open.
> 
> — Amirah

> > **kenneth uchegbu** (2026-10-03 10:53, votes 0): Hey Amirah. I am very much interested. You can hit me up on Linkedin with Kenneth Uchegbu or Whatsapp 08100168681

> > > **kenneth uchegbu** (2026-10-03 10:54, votes 0): I have been into machine learning for 5 months now and i am very much eager to learn any difficult thing and win the price

> **kenneth uchegbu** (2026-10-01 19:25, votes 0): please what is the route to Concatenate key spectral metadata as tabular features: precursor_mz, ionization_mode, adduct (one-hot encoded), collision_energy_ev, and instrument_type.

> > **Naseem Akhtar** (2026-10-01 19:32, votes 0): Can we team up?

> **Naseem Akhtar** (2026-09-30 14:12, votes 0): Is there anyone to team up with me to                                  do this competition together?

> > **PC Jimmmy** (2026-09-30 16:14, votes 0): I suggest you fill out more of your profile- improves the chances that someone from your school/country/etc will want to join up with you.  Blank profiles are poor advertising.

> > > **Naseem Akhtar** (2026-09-30 16:16, votes 0): But what should I write when I don't know anything?

> > > **PC Jimmmy** (2026-09-30 16:27, votes 0): Male here - sorry dude :)
> > > 
> > > Your profile - fill out your schooling etc.  For example on my profile
> > > 
> > > Mineral Engineer - Colorado School of Mines
> > > Captain - US Army Corps of Engineers
> > > PPG Industries - Quality Engineer, Quality Manager
> > > PGW LLC - Manufacturing Technology Coordinator
> > > Retired - Consultant Automotive Glass Fabrication
> > > 
> > > You can immediatly tell I might be old but am a graduate engineer, etc.
> > > 
> > > Consultant at Retired
> > > Pittsburgh, Pennsylvania, United States
> > > Joined 9 years ago · last seen in the past day
> > > 
> > > You can also see that I am from Pittsburgh - GO Steelers.
> > > 
> > > When posting to seek a team I also share my key strengths.
> > > 
> > > Work local on 4 Dual GPU machines with i9 Intel on Ubuntu
> > > 
> > > A new strength might be how many LLM's you have subscribed to
> > > 
> > > I have subscriptions to claude, chatgpt and gemmi pro.
> > > 
> > > Team mates are a huge risk for folks.  If you been here for a while like I have you would have had some great team mates and some who ghosted you.   So the more folks can learn from your profile the lower the risk of teaming up with you.

> > > **Naseem Akhtar** (2026-09-30 16:31, votes 0): Can you help me get connected to some female mentor??

> > > **Naseem Akhtar** (2026-09-30 16:32, votes 0): Please can you do so???

> > > **PC Jimmmy** (2026-10-01 16:16, votes 0): Sorry - don't know any on that level.

> **Naseem Akhtar** (2026-09-30 14:07, votes 0): I am just a newbie here starting to learn python. I need female buddies to start my coding journey with. I am very interested in this competition and ready to give full time to it. Just need the whole roadmap and guidance. Anyone please guide me.

> > **kenneth uchegbu** (2026-10-01 19:20, votes 0): Have you built any machine learning project before?

> > > **Naseem Akhtar** (2026-10-01 23:45, votes 0): No, I haven't built any project.

> > > **kenneth uchegbu** (2026-10-03 03:45, votes 0): ohhh. it is going to be a difficult one then. cause even me that has built some projects is finding it difficult

> > > **Naseem Akhtar** (2026-10-03 04:34, votes 0): But I am just ready to give my full time to it by leaving everything else.
