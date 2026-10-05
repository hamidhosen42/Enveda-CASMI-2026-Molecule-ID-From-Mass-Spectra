# Enveda CASMI 2026 — Molecule ID From Mass Spectra
## Deep Competition Analysis, Public Solution Review, Validation Strategy & Experiment Roadmap
### বাংলা বিশ্লেষণ
**Research snapshot:** 5 October 2026  
**Competition:** https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra

---

# Executive Summary

Enveda CASMI 2026 একটি multi-stage **small-molecule structure identification** problem। LC-MS/MS spectra থেকে unknown molecule-এর 2D chemical structure identify করতে হয় এবং প্রতি `molecule_id`-এর জন্য সর্বোচ্চ 25টি ranked SMILES submit করতে হয়।

সবচেয়ে কার্যকর architecture family:

```text
MS/MS spectra
→ preprocessing
→ adduct-aware neutral mass
→ spectral retrieval + PubChem/COCONUT retrieval + analog engine
→ candidate union
→ spectrum→fingerprint model
→ candidate feature engineering
→ LightGBM/GBDT ranker
→ ICEBERG/GLACIER same-formula reranking
→ confidence gating
→ InChIKey14 deduplication
→ Top-25
```

বর্তমান public landscape-এ strongest directly verifiable notebook family প্রায় **0.406 Public MRR@25** পর্যন্ত গেছে। আপনার `casmi26-v4m-inference` Public Score **0.378** এবং এটি already strong hybrid family-এর অংশ। তাই scratch থেকে replacement নয়; বরং **validation, OOF ranker alignment, candidate union, adduct-aware fusion, same-formula reranking এবং meta-ranking** সবচেয়ে promising next step।

---

# 1. Competition Objective

Input:
- precursor `m/z`
- adduct
- ionization mode
- collision energy
- fragment `m/z`
- fragment intensity
- এক molecule-এর multiple spectra

Output:
- প্রতি `molecule_id`-এর জন্য সর্বোচ্চ 25টি SMILES
- best guess first

Problem type:

```text
spectral retrieval
+
candidate retrieval
+
learning-to-rank
+
limited de-novo identification
```

Official overview:  
https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/overview

---

# 2. Dataset

Training set:
- ~2.5M MS/MS spectra
- ~275k unique structures
- one row per spectrum

Hidden test:
- ~1,500 spectra
- ~400 molecules
- 1–16 spectra per molecule
- median ~3 spectra
- all on Bruker timsTOF
- mass ~157–1,159 Da
- median ~348 Da

Official data page:  
https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/data

---

# 3. Target Variable

Train label:

```text
normalized_smiles
```

Evaluation exact raw SMILES string দিয়ে হয় না।

Matching pipeline:

```text
SMILES
→ RDKit tautomer canonicalization
→ InChIKey
→ first 14 characters = InChIKey14
→ compare
```

Pinned RDKit:

```text
2026.03.3
```

অর্থাৎ target essentially **2D atom connectivity**।

---

# 4. Hidden Novelty Classes

## Class 1
Public spectral library-তে reference MS/MS আছে।

Best route:

```text
spectral retrieval
```

## Class 2
Public spectrum নেই, কিন্তু structure PubChem/COCONUT-এ আছে।

Best route:

```text
mass/formula constrained DB retrieval
→ FPNet
→ ranker
→ fragment-aware reranking
```

## Class 3
Structure PubChem-এ নেই।

Best route:

```text
analog search
→ constrained generation/editing
→ fragment consistency
```

Hidden class mixture leaderboard instability-এর বড় কারণ।

---

# 5. Evaluation — MRR@25

```text
MRR@25 = mean(1 / first_correct_rank)
```

| Rank | Score |
|---:|---:|
| 1 | 1.000 |
| 2 | 0.500 |
| 3 | 0.333 |
| 5 | 0.200 |
| 10 | 0.100 |
| 25 | 0.040 |
| >25 | 0 |

Key insight:

```text
Rank 2 → Rank 1 = +0.50
Rank 25 → Rank 10 = +0.06
```

তাই Top-1/Top-3 ranking quality অত্যন্ত গুরুত্বপূর্ণ।

Diagnostic decomposition:

```text
Final MRR
≈
Candidate Recall
×
Conditional Ranking Quality
```

---

# 6. Submission Format

```csv
molecule_id,smiles
m_001,SMILES_A;SMILES_B;SMILES_C
```

Rules:
- maximum 25 candidate
- every `molecule_id` exactly once
- no null
- no duplicate molecule ID
- file name: `submission.csv`

Wrong candidate-এর direct penalty নেই, কিন্তু wrong candidate truth-এর সামনে থাকলে MRR কমে।

Final step:

```text
candidate SMILES
→ metric-compatible InChIKey14
→ deduplicate connectivity
→ Top25
```

---

# 7. Timeline and Prize

- Start: 14 Sep 2026
- Entry deadline: 7 Dec 2026
- Team merger deadline: 7 Dec 2026
- Final deadline: 14 Dec 2026

Prizes:

| Place | Prize |
|---:|---:|
| 1 | $16,000 |
| 2 | $12,000 |
| 3 | $9,000 |
| 4 | $7,000 |
| 5 | $6,000 |

Total: **$50,000**

---

# 8. Code Competition Constraints

- Notebook-only submission
- CPU <= 9h
- GPU <= 9h
- Internet disabled
- public external data allowed
- public pretrained models allowed
- output must be `submission.csv`

Recommended:

```text
offline:
- train models
- precompute embeddings
- build candidate DB
- build mass index
- build fingerprints

final Kaggle notebook:
- load everything
- infer
- rerank
- submit
```

---

# 9. Important Rules

- maximum team size = 5
- 5 submissions/day
- maximum 2 final submissions
- private code sharing outside team prohibited
- winner may need full code + documentation
- external tools/data must satisfy accessibility/reasonableness rules
- license conflicts can affect prize eligibility

Rules:
https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/rules

---

# 10. Training Source Landscape

| Source | Spectra | Structures | Notes |
|---|---:|---:|---|
| enveda-180 | ~1.15M | ~182.9k | same timsTOF, synthetic/drug-like |
| pluskal_ms2 | ~527k | ~46.8k | Orbitrap, multi-CE |
| RIKEN | ~347k | ~15.9k | plant specialised metabolites |
| GNPS | ~221k | ~45.8k | natural-product heavy |
| MassBank | ~102k | ~9.2k | curated |
| MoNA | ~92k | ~11.7k | community |
| SpectraVerse | ~51k | ~9.6k | harmonized |
| MS-DIAL | ~41k | ~9.1k | multi-instrument |
| drug_plus | ~2.5k | ~2.5k | pharmaceutical |
| enveda-np-examples | 1,151 | 250 | closest domain match |
| masaryk | 652 | 416 | standards |

Key domain tradeoff:

```text
enveda-180:
instrument match high
chemistry match weaker

GNPS/RIKEN:
instrument mismatch possible
chemistry match stronger
```

---

# 11. Test Adducts

Important adducts include:

```text
[M+H]+
[M+NH4]+
[M-H2O+H]+
[M-2H2O+H]+
[M+Na]+
[M+K]+
[M-H]-
[M-H2O-H]-
[M+CH2O2-H]-
[M+Cl]-
```

Never hard-code assumptions from only positive/negative polarity।

Use:

```text
precursor m/z + adduct transformation
→ neutral mass
```

---

# 12. Preprocessing

Candidate preprocessing experiments:

- relative intensity floor
- remove peaks > precursor + isotope tolerance
- minimum peak count
- top-N peaks
- top-K per 50 Da window
- deisotoping
- sqrt/log intensity scaling

Suggested grid:

```text
intensity threshold = 0.1%, 0.5%, 1%, 2%
top-N = 64, 128, 256
```

Always validate molecule-level।

---

# 13. Visible test.parquet Trap

Downloadable `test.parquet` real leaderboard test নয়।

It is a placeholder/train-derived test and hidden test replaces it at Kaggle rerun।

Therefore:

```text
visible test score
≠
Public LB score
```

Important discussion:
https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741404

Your 0.378 Public Score is meaningful hidden-public score।

---

# 14. Public vs Private Leaderboard

Approximate split:

```text
Public ≈ 33%
Private ≈ 67%
```

Because total hidden molecules ~400 and MRR is nonlinear, leaderboard can be volatile।

Tiny public improvements should not automatically drive model selection।

---

# 15. Leakage Risks

## Random spectrum split
Do not split rows randomly।

Bad:

```text
train = molecule X spectrum at 20eV
valid = molecule X spectrum at 40eV
```

## Cross-library identity leakage
Same `InChIKey14` may appear in many libraries।

## Tautomer/stereo leakage
Different SMILES may share scoring key।

## Near-spectrum duplicate leakage
Near-identical spectra can cross folds।

## OOF feature leakage
Validation ranker features must come from models that did not train on validation molecules।

## DB-prior leakage
Popularity/database-membership features may learn data-source composition instead of chemistry।

---

# 16. Best Validation Strategy

Primary splitter:

```text
GroupKFold / StratifiedGroupKFold
group = InChIKey14
```

Useful stratification:
- source library
- mass bin
- polarity
- adduct
- instrument
- NP/non-NP source

---

# 17. Validation A — Class-1 Proxy

Goal: spectral library retrieval।

Design:
- query spectrum held out
- exact duplicate removed
- optionally retain independent spectrum from another library

Metrics:
- MRR@25
- Top1
- Top3
- Hit@25

---

# 18. Validation B — Class-2 Proxy

Most important।

For validation molecule:

```text
remove all spectra from train/reference
keep structure in candidate DB
```

Then run full pipeline:

```text
spectrum
→ fingerprint
→ DB retrieval
→ ranker
→ forward-model reranking
```

Metrics:

```text
CandidateRecall@25
CandidateRecall@100
CandidateRecall@500
CandidateRecall@5000
ConditionalMRR
MRR@25
Top1
Top5
```

---

# 19. Validation C — timsTOF Natural Product Panel

Use a fixed domain-matched holdout।

Good source:

```text
enveda-np-examples
```

But never train on the same structures if using as validation।

This panel is critical because hidden test is natural-product-like + timsTOF।

---

# 20. Validation D — Class-3 Stress Set

Do not just delete a known molecule from the DB and call it novel।

Better:
- truly PubChem/COCONUT-absent molecules
- historical DB snapshot
- post-snapshot molecules
- strong scaffold holdout
- external chemical novelty benchmark

---

# 21. Same-Formula Hard Panel

Create a dedicated set where:

```text
truth is in candidate pool
AND
multiple candidates share exact formula
AND
connectivity differs
```

Metrics:

```text
SameFormula Top1
SameFormula Top3
SameFormula MRR
```

This is likely one of the most informative validation panels in the competition।

---

# 22. Seed Sensitivity

Use at least 5 seeds।

Track:

```text
mean MRR
std
min
max
fold consistency
```

A public participant reported seed-driven movement around ±0.007 in some ranker settings।

Therefore:

```text
+0.002
```

is not enough evidence।

---

# 23. Distribution Shift Detection

Use adversarial validation between source domains and target-like holdout।

Features:
- precursor mass
- adduct
- collision energy
- peak count
- intensity entropy
- DreaMS embedding
- FPNet latent representation

Methods:
- classifier AUC
- PCA/UMAP
- MMD
- neighbor source composition

---

# 24. Public Kaggle Notebook Landscape

| Rank | Notebook | Author | Public/Best | Main Idea | CV |
|---:|---|---|---:|---|---|
| 1 | CASMI 26: From Spectra to Structures | Dmitrii Gluzdov | 0.406 | hybrid v4g-style + validation assets | numeric CV not verified |
| 2 | Multi-Engine Fusion & Spectral Reranking | Igor Zharov | best 0.403 / current ~0.394 | multi-engine fusion | N/A |
| 3 | Enveda CASMI 2026 | Evgeny Dvorkin | best ~0.401 | DreaMS + FP + ranker | N/A |
| 4 | v4n + Engine Fusion + Union | Seyit Kaan Gunes | 0.399 | candidate union/fusion | N/A |
| 5 | casmi26-v4m-inference | Ahmed Berat Özer | 0.378 | FPNet + GBDT + PubChem + ICE + GL | partial/simulation |
| 6 | Enveda 0.37 lb score | Kozykorpesh | 0.370 | derived hybrid | N/A |
| 7 | apex-sovereign-fusion-v51 | Thái Văn Tài | 0.356 | fusion | N/A |
| 8 | Protected Bio-DB Tail | Den Pugovkin | best ~0.347 | bio DB + 2 rankers | partial |
| 9 | Two-Ranker Adduct-Shifted Engine | Raunak Dey | 0.342 | dual ranker | N/A |
| 10 | CASMI26 Next Direct W088 | Jiachen Li | 0.341 | two-ranker | N/A |
| 11 | Fast Spectral Cosine Baseline | haideptry | 0.339 | cosine/analog hybrid | N/A |
| 12 | two-ranker postprocessor CPU | uninhibited-scholar | 0.339 | post-ranker | N/A |
| 13 | CASMI26 Two Rankers One Engine | megayak | 0.337 | dual GBDT | N/A |
| 14 | Analog Ranker | Berat Erol ÇELİK | 0.337 | analog ranker | N/A |
| 15 | Four-Channel Ranker + Tautomer Dedup | Den Pugovkin | 0.333 | multi-channel | N/A |

No CV number has been invented where it could not be verified।

---

# 25. Strong Notebook References

## Dmitrii Gluzdov
https://www.kaggle.com/code/dmitriigluzdov/casmi-26-eda-search-model/notebook

Observed:
- verified public ~0.406
- identity-disjoint validation assets
- natural-product panel assets
- hybrid architecture

Overfit risk: **Medium**

---

## Igor Zharov
https://www.kaggle.com/code/flexonafft/casmi26-confidence-gated-analog-generation/notebook

Observed:
- historical best ~0.403
- current lower than historical best
- multi-engine fusion + reranking

Overfit risk: **Medium-High**

Reason:
many iterations and best/current divergence can indicate leaderboard sensitivity।

---

## Seyit Kaan Gunes
https://www.kaggle.com/code/seyitkaangunes/casmi26-v4n-engine-fusion-union-lb-0-399

Observed:
- ~0.399
- candidate union
- multiple engines
- fusion

Overfit risk: **Medium**

---

## Your V4M
https://www.kaggle.com/code/hosen42/casmi26-v4m-inference

Observed:
- Public Score: **0.378**
- FPNet
- candidate pool
- 4 LightGBM rankers
- PubChem channel
- ICEBERG
- GLACIER
- confidence gate

Overfit risk: **Medium**

---

# 26. V4M Reverse Engineering

High-level:

```text
molecule spectra
→ neutral mass
→ FPNet
→ ~710k candidate pool
→ feature extraction
→ 4 LightGBM rankers
→ Top ~60
→ ICEBERG
→ GLACIER
→ gated PubChem injection
→ Top25
```

This is already a sophisticated production stack।

---

# 27. V4M Weaknesses

## Final FPNet / ranker mismatch
If ranker was trained using another FP model, retrain ranker from OOF features generated by the exact final FPNet।

## Polarity-only merge
Prefer:

```text
(mode, adduct)
```

groups।

## Equal spectrum weighting
Use spectrum quality।

## Fixed ICE/GL weights
Learn them OOF or use as meta-ranker features।

## Fixed PubChem slots
Replace with unified candidate meta-ranker।

---

# 28. Important Discussion — Lessons from ~30 Submissions

https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743254

Most valuable findings:

1. visible test should not guide model selection
2. metric-level dedup matters
3. same-formula connectivity confusion is a major bottleneck
4. wider mass windows often give little benefit
5. blindly adding more DBs can hurt
6. DB membership features can overfit
7. fake Class-3 simulations are optimistic
8. seed variance can be material
9. two different validation proxies can disagree
10. structure-dependent fragmentation matters

---

# 29. Important Discussion — Statistical Tour / Organizer Clarification

https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741404

Key insight:

Public LB does not use the downloadable dummy test।

Class-1 library retrieval can be extremely strong, so much of leaderboard differentiation likely comes from Class-2/3।

---

# 30. Other Important Discussions

Training data update:
https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741471

External compute:
https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741876

Mass calibration discussion:
https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743395

---

# 31. External Resource — DreaMS

https://github.com/dcmcshan/dreams

Useful as:
- pretrained spectrum encoder
- cosine similarity feature
- latent domain-shift analysis
- nearest-neighbor feature

Recommended:
Start frozen।

---

# 32. External Resource — MassSpecGym

https://huggingface.co/datasets/structure-epflai/MassSpecGym

Useful for:
- retrieval benchmarking
- chemical-generalization splits
- external validation
- de-novo generation benchmarking
- spectrum prediction

---

# 33. External Resource — MIST

https://github.com/samgoldman97/mist

Concept:

```text
MS/MS
→ molecular fingerprint
→ candidate ranking
```

Highly relevant to Class-2।

---

# 34. External Resource — MIST-CF

https://github.com/samgoldman97/mist-cf

Use:

```text
spectrum → formula posterior
```

Recommendation:
Use formula probability as soft feature, not hard filter।

---

# 35. External Resource — ICEBERG / GLACIER

https://github.com/coleygroup/ms-pred

ICEBERG example:
https://github.com/Isotopiq/ICEBERG-MS2-Prediction

Best use:
same-formula isomer reranking।

---

# 36. External Resource — COCONUT

https://coconut.naturalproducts.net/download

Recommended role:

```text
natural-product candidate DB
```

Use together with PubChem।

---

# 37. External Resource — PubChem

Downloads:
https://pubchem.ncbi.nlm.nih.gov/docs/downloads

Sources:
https://pubchem.ncbi.nlm.nih.gov/sources/

Use:
mass-indexed Class-2 candidate retrieval।

Document snapshot and provenance।

---

# 38. Strongest Public Architecture Pattern

```text
query spectra
  ↓
preprocessing
  ↓
adduct-aware neutral mass
  ↓
spectral search ───────┐
PubChem/COCONUT ───────┼→ candidate union
analog engine ─────────┘
  ↓
spectrum→fingerprint
  ↓
candidate features
  ↓
GBDT ranker
  ↓
Top 50–100
  ↓
ICEBERG / GLACIER
  ↓
confidence gating
  ↓
InChIKey14 dedup
  ↓
Top25
```

---

# 39. Why It Works

## Spectral retrieval
Best when reference spectra exist।

## FPNet
Converts spectrum into structural feature evidence।

## Mass/formula constraints
Reduce candidate space।

## GBDT
Combines heterogeneous features well।

## ICE/GL
Distinguish same-formula candidates via predicted fragmentation।

## Candidate union
Recovers truths missed by one engine।

## Confidence gating
Protects high-confidence library hits।

---

# 40. Feature Priority

## Tier 1
```text
neutral mass
ppm error
adduct
ionization mode
spectral similarity
FPNet score
analog score
```

## Tier 2
```text
formula posterior
same-formula group size
DreaMS similarity
fragment matches
neutral losses
CE statistics
cross-spectrum agreement
```

## Tier 3
```text
ICEBERG score
GLACIER score
engine rank
candidate-source count
RRF score
uncertainty
```

## Dangerous priors
```text
DB popularity
publication count
source membership
hand-built NP priors
```

---

# 41. Detecting Public LB Overfit

Warning:

```text
CV flat
NP panel flat
Public +0.005
```

Likely noise।

Warning:

```text
1 seed positive
4 seeds negative
```

Unstable।

Keep changes when:

```text
OOF ↑
NP panel ↑ or stable
SameFormula MRR ↑
multi-seed stable
Public directionally consistent
```

---

# 42. Candidate Recall Dashboard

Per engine:

```text
Recall@25
Recall@50
Recall@100
Recall@500
Recall@1000
Recall@5000
```

Then:

```text
ConditionalMRR = MRR | truth in candidate pool
```

Interpretation:

- low recall → candidate-generation problem
- high recall, low ConditionalMRR → ranking problem

---

# 43. Experiment Roadmap

| ID | Experiment | Expected CV | LB Potential | Overfit Risk | Compute | Decision |
|---|---|---|---|---|---|---|
| E0 | Freeze V4M 0.378 | baseline | none | Low | Med | KEEP |
| E1 | Build robust validation | score re-baseline | none | Low | Med | MUST |
| E2 | Adduct-aware multi-spectrum fusion | +0.003–0.012 | small-med | Low | Med | high priority |
| E3 | Same-formula hard-negative FPNet | +0.005–0.020 | high | Med | High | high priority |
| E4 | Retrain ranker using final FPNet OOF | +0.002–0.010 | med | Low-Med | Med-High | high priority |
| E5 | Formula + DreaMS features | +0.003–0.015 | med | Med | High | promising |
| E6 | Independent engine OOF blend | +0.005–0.015 | high | Low-Med | High | high priority |
| E7 | Candidate union + RRF | recall↑ | high | Med | Med | high priority |
| E8 | OOF meta-ranker | +0.005–0.020 | very high | Med | High | very high priority |
| E9 | Pseudo-label | uncertain | uncertain | High | High | mostly reject |
| E10 | Multi-seed final ensemble | +0.005–0.015 | private-oriented | Low-Med | High | final |

---

# 44. E0 — Freeze V4M

Freeze:
- model hashes
- ranker hashes
- candidate DB hash
- PubChem snapshot
- RDKit version
- ICE/GL versions

Goal:
future delta reproducibility।

---

# 45. E1 — Validation Suite

Create:

```text
folds.parquet
class1_proxy
class2_proxy
np_panel
same_formula_panel
class3_stress
```

Dashboard:

```text
MRR@25
Top1
Top3
Top5
Hit@25
Recall@100
Recall@5000
ConditionalMRR
SameFormulaMRR
seed std
```

---

# 46. E2 — Adduct-aware Multi-spectrum Fusion

Replace:

```text
positive-only merged
negative-only merged
```

with:

```text
(mode, adduct) groups
```

Add:
- CE mean/min/max/std
- number of spectra
- adduct agreement
- quality weighting

Low-risk chemistry-driven change।

---

# 47. E3 — Same-formula Hard-negative FP Training

For each query:

```text
positive = truth
negative = same formula / same mass / high FP similarity / wrong connectivity
```

Possible loss:

```text
fingerprint BCE
+
contrastive/ranking loss
```

This directly attacks the apparent bottleneck।

---

# 48. E4 — Final FPNet-aligned Ranker

Pipeline:

```text
final FPNet
→ strict OOF predictions
→ candidate features
→ LightGBM ranker
```

Compare:
- binary objective
- LambdaRank
- pairwise objective

Select using MRR@25।

---

# 49. E5 — Formula + DreaMS

Features:

```text
formula rank
formula probability
candidate formula probability
DreaMS cosine
DreaMS neighbor rank
embedding density
```

Do not hard-filter by formula।

---

# 50. E6 — Independent Engine Blend

Engines:

```text
A: V4M FPNet/ranker
B: dual-ranker/analog
C: DreaMS/spectral
```

Use strict OOF predictions।

---

# 51. E7 — Candidate Union + RRF

RRF:

```text
RRF(c) = Σ 1 / (k + rank_engine(c))
```

Goal:
improve candidate recall with independent errors।

---

# 52. E8 — Meta-ranker

Features:

```text
base score/rank
PubChem rank
analog rank
DreaMS rank
formula probability
ppm error
ICE score
GL score
candidate source count
same-formula group size
engine agreement
uncertainty
```

Model:

```text
LightGBM LambdaRank
```

This should gradually replace manual gates and fixed slots।

---

# 53. E9 — Pseudo-labeling

Currently low priority because train already has millions of labelled spectra।

Use only if:
- high-confidence spectral hit
- exact precursor/adduct
- multiple engines agree

Otherwise reject।

---

# 54. E10 — Final Robust Ensemble

```text
confidence router
→ class-specialized engines
→ candidate union
→ RRF
→ formula/mass features
→ ICE/GL same-formula rerank
→ OOF meta-ranker
→ metric dedup
→ Top25
```

Use multiple seeds।

---

# 55. Recommended Final Ensemble

Conceptual:

```text
30–40% FPNet/GBDT engine
20–30% independent analog/dual-ranker
15–25% spectral/DreaMS engine
```

Then:

```text
candidate union
→ RRF
→ meta-ranker
→ ICE/GL only when needed
```

These percentages are conceptual, not fixed deployment weights।

---

# 56. Class-specific Routing

## Class-1-like
Strong spectral hit:
- protect it
- reduce ICE/GL intervention
- no aggressive generation

## Class-2-like
Use full stack:
- PubChem
- COCONUT
- FPNet
- formula
- ranker
- forward-model rerank

## Class-3-like
Only after reliable novelty validation:
- analog edits
- constrained generation
- lower-rank insertion unless highly confident

---

# 57. Approaches to Avoid

Avoid:

1. random spectrum KFold
2. visible dummy-test optimization
3. blindly widening ppm window
4. blindly adding structure DBs
5. hard formula filter
6. fixed PubChem slot injection tuned on LB
7. global ICE/GL override
8. unvalidated generated Top-5 candidates
9. single-seed conclusions
10. +0.002 LB as evidence
11. source-membership priors without stress testing
12. early pseudo-labeling
13. ranker/FPNet feature mismatch
14. outdated train data
15. unclear external-data licensing

---

# 58. Best Current Public Approach

Strongest directly verified public family:

```text
multi-engine retrieval
+
FPNet / learned spectrum representation
+
candidate union
+
GBDT rankers
+
same-formula fragmentation rerank
+
confidence gating
```

Direct notebook reference:
https://www.kaggle.com/code/dmitriigluzdov/casmi-26-eda-search-model/notebook

---

# 59. Best Validation Strategy

Recommended:

```text
5-fold InChIKey14 GroupKFold
+
explicit Class-2 simulation
+
timsTOF natural-product panel
+
same-formula panel
+
genuine Class-3 stress set
+
5-seed evaluation
```

Model-selection priority:

```text
mean OOF MRR
NP-panel MRR
SameFormula MRR
seed stability
```

Public LB comes after these।

---

# 60. Top 10 Experiments for Your 0.378 V4M

Recommended order:

1. **E1 — Robust validation suite**
2. **E2 — Ranker retrain with final FPNet OOF features**
3. **E3 — Adduct-aware multi-spectrum fusion**
4. **E4 — Same-formula hard-negative FPNet**
5. **E5 — Formula posterior features**
6. **E6 — Independent second engine**
7. **E7 — Candidate union + RRF**
8. **E8 — OOF meta-ranker**
9. **E9 — DreaMS features**
10. **E10 — Multi-seed final ensemble**

---

# 61. Step-by-Step Path from 0.378 Toward 0.40+

```text
Step 1
Freeze 0.378 baseline

Step 2
Build trusted validation

Step 3
Measure candidate recall ceiling

Step 4
Retrain ranker with final FPNet OOF features

Step 5
Add adduct-aware spectrum fusion

Step 6
Add formula + DreaMS evidence

Step 7
Add independent candidate engine

Step 8
Candidate union + RRF

Step 9
Attack same-formula errors with ICE/GL + hard negatives

Step 10
Train OOF candidate meta-ranker

Step 11
Multi-seed confirmation

Step 12
Use Public LB only as directional evidence

Step 13
Keep 2 final submissions:
- conservative/private-robust
- slightly aggressive
```

No score gain can be guaranteed; the goal is robust private-LB improvement rather than blindly chasing public MRR।

---

# 62. Decision Framework

| Result | Interpretation |
|---|---|
| CV ↑, NP ↑, LB ↑ | strong keep |
| CV ↑, NP ↑, LB flat | probably keep |
| CV ↑, NP ↑, LB slightly ↓ | maybe still keep for private |
| CV flat, NP flat, LB ↑ | likely LB noise |
| CV ↓, LB ↑ | dangerous |
| SameFormula ↑, global flat | potentially useful |
| Recall ↑, MRR ↓ | ranking pollution |
| one seed ↑ only | unstable |
| all seeds small ↑ | trustworthy |

---

# 63. Final Recommendation for Your Pipeline

Do not discard V4M।

Recommended evolution:

```text
0.378 V4M
→ reliable OOF validation
→ final-FPNet-aligned ranker
→ adduct-aware molecule representation
→ independent candidate union
→ same-formula hard-negative learning
→ formula + DreaMS features
→ calibrated ICE/GL reranking
→ OOF meta-ranker
→ multi-seed ensemble
```

The real target is not simply:

```text
Public 0.40+
```

The real target is:

```text
strong Private Leaderboard robustness
```

---

# 64. Reference Links

## Competition
- Overview: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/overview
- Data: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/data
- Rules: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/rules
- Leaderboard: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/leaderboard

## Discussions
- Lessons from submissions: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743254
- Statistical tour / hidden-test clarification: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741404
- Training data update: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741471
- External compute: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741876
- Mass calibration: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743395

## Public Notebooks
- Dmitrii: https://www.kaggle.com/code/dmitriigluzdov/casmi-26-eda-search-model/notebook
- Igor: https://www.kaggle.com/code/flexonafft/casmi26-confidence-gated-analog-generation/notebook
- Seyit: https://www.kaggle.com/code/seyitkaangunes/casmi26-v4n-engine-fusion-union-lb-0-399
- Your V4M: https://www.kaggle.com/code/hosen42/casmi26-v4m-inference

## External Resources
- DreaMS: https://github.com/dcmcshan/dreams
- MassSpecGym: https://huggingface.co/datasets/structure-epflai/MassSpecGym
- MIST: https://github.com/samgoldman97/mist
- MIST-CF: https://github.com/samgoldman97/mist-cf
- ms-pred / ICEBERG / GLACIER: https://github.com/coleygroup/ms-pred
- ICEBERG example: https://github.com/Isotopiq/ICEBERG-MS2-Prediction
- COCONUT: https://coconut.naturalproducts.net/download
- PubChem downloads: https://pubchem.ncbi.nlm.nih.gov/docs/downloads
- PubChem sources: https://pubchem.ncbi.nlm.nih.gov/sources/

---

# 65. Verification Notes

- Unverified notebook/CV claims have not been presented as facts.
- Missing CV is marked `N/A` rather than invented.
- Historical `Best Score` and current score should be distinguished.
- External GitHub-reported LB values should be treated as self-reported unless independently confirmed on Kaggle.
- Record version IDs, hashes, and dates for every experiment.
- Public LB is not a substitute for molecule-disjoint validation.

---

**End of report**
