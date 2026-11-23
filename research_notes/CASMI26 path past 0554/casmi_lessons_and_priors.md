# CASMI lessons and candidate-database priors for natural-product MS/MS identification

Research date: 2026-11-23. About 20 tool calls. Contest year is given on every item. The CASMI 2026 rules part also uses the project's own notes (`README.md`, `Enveda_CASMI_2026_Full_Deep_Analysis_Bangla.md`) because the Kaggle pages did not render for the fetcher (overview returned only the title; the slug `enveda-casmi-2026` returned 404).

NIST check: none of the results below depend on NIST data. CASMI 2016 Category 3 allowed spectral-library metadata. The library cited is MoNA, which is public and not NIST. MetFrag2.2's benchmark used 473 spectra and is not described as NIST. The SIRIUS/CSI:FingerID training sets include GNPS/MassBank and, in commercial builds, NIST, so the pretrained-model numbers may carry NIST in training. That matters only if SIRIUS models were reused, and they are not used here.

## Q1. CASMI 2016 / 2017 / 2022 / 2024-25: winners, methods, and the effect of metadata

### Takeaway
Across past CASMI rounds, the largest gain came from metadata, not from better MS/MS scoring. In **CASMI 2016**, the ChemSpider reference count alone ranked 143/208 correct at top 1, which beat every MS/MS-only method (best 70/208). An equal-weight fusion of six MS/MS methods (82 top-1) plus RT and references reached 164 top-1. CSI:FingerID (SIRIUS) won the in-silico categories in **2016** (top-1 count) and **2017**. The catch is that CASMI test sets were dominated by well-known, well-cited compounds, so the reference prior was unusually strong there.

### Cited Findings
**CASMI 2016** (208 challenges from 188 substances, 127 pos / 81 neg; Schymanski et al. 2017, J Cheminform 9:22) — [PMC5368104](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368104)
- Category 2 (in-silico fragmentation only), winner by gold medals: Team Brouard, **CSI:IOKR_A**, "86 wins (41%)" in the text. Table 3 shows 73 gold, so the paper contradicts itself. — [PMC5368104](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368104)
- Category 2 top-1 counts: **CSI:FingerID (Team Dührkop) 70 (34%)**, CSI:IOKR_A 62, MS-FINDER 46. Best top-10 was CFM_orig with 123 (59%). Every method had the correct candidate in the top 10 for at least 49% of challenges. Negative mode top-1: MS-FINDER 14, CFM 12, CSI:IOKR 9. — [PMC5368104](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368104)
- Category 3 (all information allowed) winner: Team Kind, **MS-FINDER + metadata**, 146 top-1 (~70%), with top 10 above 80%. Team Allen (CFM-ID + metadata) was second with 120. — [PMC5368104](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368104)
- **Metadata on its own:** the ChemSpider reference count ranked **143 top-1, 177 top-3, 196 top-10 (median rank 1)**. Lowest ChemSpider ID (an "oldest compound" proxy) gave 113 top-1. MoNA spectral library match gave 70 top-1. Retention time on its own gave **1** top-1. — [PMC5368104](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368104)
- Team Allen went from 39 top-1 (Cat 2) to 120 top-1 (Cat 3) by adding metadata. Team Kind's database-membership bonus was +10 per hit in HMDB, ChEBI, FooDB, DrugBank and a local plant DB. The paper does not report a separate patent effect. — [PMC5368104](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368104)
- **Fusion:** an equal-weight combination of the six Cat 2 entries gave **82 top-1**, better than every single entry (best 70). Adding RT and references raised it to **164**. Adding MoNA on top changed nothing (164). In negative mode, MetFrag + CFM gave 20 top-1, versus 9 and 12 for each alone. — [PMC5368104](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368104)
- Natural products: Category 1 (18 challenges) contained natural products, but many "did not ionize well", so Categories 2 and 3 were dominated by well-known anthropogenic substances. No participant ranked abietic acid first. — [PMC5368104](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368104)
- Post-contest result: MetFrag 2.4.5 with statistical fragment-annotation scoring went from 5 to **21 top-1** and from 39 to **55 top-10** on 87 CASMI 2016 spectra. It beat the winner CSI:IOKR and was best in negative mode. — [Ruttkies et al. 2019, BMC Bioinf, PMC6612146](https://pmc.ncbi.nlm.nih.gov/articles/PMC6612146)

**MetFrag2.2 (2016, outside CASMI; 473 HR-MS/MS spectra)**
- MS/MS only, against PubChem: MetFrag 30 top-1, CFM-ID 43 top-1. Adding references and retention information gave **420 top-1 (89%) with ChemSpider** and **336 (71%) with PubChem**, and up to 343 when combined with CFM-ID. The metadata terms were reference, data-source and patent counts from PubChem/ChemSpider. — [Ruttkies et al. 2016, J Cheminform, PMC4732001](https://pmc.ncbi.nlm.nih.gov/articles/PMC4732001)

**CASMI 2017** (blog post, not the official results paper)
- SIRIUS/CSI:FingerID (Kai Dührkop) won **Cat 1 (Best Structure ID on Natural Products), Cat 2 (in-silico only) and Cat 4 (automatic candidate ranking)**. They did not enter Cat 3. In Cat 4, CSI:FingerID got **66/198 (33.3%)** correct, which the post calls more than 6x the best non-CSI:FingerID entry. CASMI 2017 data had no isotope patterns, so SIRIUS often missed the correct formula, which then removed the correct structure. — [Jena bioinformatics blog](https://bio.informatik.uni-jena.de/2017/11/casmi-2017-results-are-out)

**CASMI 2022** (Fiehn lab; held for Metabolomics 2022, Valencia)
- Raw LC-MS/MS (pos/neg) for **500 compounds**, with RT and m/z given. It was described as a trial "to gauge which methods are used by the community". Scoring covered several parts, including adducts, formulas and class. — [Fiehn lab CASMI 2022](https://fiehnlab.ucdavis.edu/casmi)
- The results page returned HTTP 403 to the fetcher. A search snippet lists Nikolic_POSO / Nikolic_KUCA entries with about 87% / 84% adduct accuracy and 3% / 10% class accuracy; the snippet itself says these are approximate because the table is garbled. — [CASMI 2022 results](https://fiehnlab.ucdavis.edu/casmi/casmi-2022-results)
- A 2023 preprint reports SIRIUS formula annotation on CASMI 2022 positive mode and a re-ranking that beat out-of-the-box SIRIUS by about 18%. — [arXiv 2307.08240](https://arxiv.org/pdf/2307.08240v1.pdf)

### Inferences
- In 2016, a reference-count prior on its own (143/208) did twice as well as the best MS/MS scorer (70/208). That gap comes from the test-set composition, which was well-known commercial standards. Enveda's hidden set is natural products, many of them "Class 2" (in PubChem/COCONUT but with no public spectrum) or "Class 3" (not in PubChem). A citation prior should help much less there and can hurt rare NPs (see Q3).
- Equal-weight fusion of different scorers beat every single scorer in 2016 (82 vs 70). This supports rank or score fusion of different engines over choosing one.
- RT alone was almost useless as a ranker in 2016 (1 top-1). It works only as a weak additional term.

### Gaps
- No peer-reviewed CASMI 2022 paper was found, and the 2022 results page blocked the fetcher (403), so 2022 per-category winners and their top-1 numbers are missing.
- No CASMI 2024 or 2025 round was found.
- The official CASMI 2017 results paper was not retrieved. Only the winner's own blog post was.
- No CASMI paper isolates the effect of patent count alone.

## Q2. Candidate priors: references, database membership, COCONUT/LOTUS, taxonomy, NP-likeness

### Takeaway
The strongest NP-specific evidence comes from taxonomically informed scoring (Rutz et al. 2019). On 2,107 NP spectra it raised SIRIUS top-1 from 46.3% to about 71.6%, and ISDB-DNP from 10.2% to about 71.7%. It needs the sample's source organism, which Enveda's test data probably does not provide. Restricting the search to a biological or NP database (COSMIC-style) is the general SIRIUS practice. Reference counts work for well-known compounds and penalize rare or emerging ones.

### Cited Findings
- **Taxonomically informed scoring (2019):** benchmark of 2,107 spectra (unique structure, one species-level source; DNP structure-organism pairs matched to GNPS and other libraries).
  - Top-1 before → after: ISDB-DNP 214 → 1,510, SIRIUS 975 → 1,508, MS-Finder 180 → 546.
  - Union of the three tools at rank 1: 52.7% → 84.8%.
  - F1 rose about 7x for ISDB-DNP, 3x for MS-Finder and 1.5x for SIRIUS.
  - Method: rescale each score to 0–1, then add one bonus for the closest matching taxon level. Bayesian-optimised bonuses: family 0.81, genus 1.62, species 2.55.
  - Caveats: the benchmark favours ISDB-DNP (same DNP database); GNPS spectra were in SIRIUS training; it helps specialised metabolites, not ubiquitous ones; the DNP is commercial.
  - [Rutz et al. 2019, Front Plant Sci, PMC6824209](https://pmc.ncbi.nlm.nih.gov/articles/PMC6824209/)
- **TIMA / LOTUS:** the TIMA R package carries this method forward. Its default structure-organism library is LOTUS, with more than 650k pairs (eLife 10.7554/eLife.70780). It accepts SIRIUS and GNPS/ISDB outputs. — [TIMA GitHub](https://github.com/taxonomicallyinformedannotation/tima)
- **COSMIC (2021/22):** pairs CSI:FingerID search of a chosen structure DB with a confidence score (an SVM over calibrated scores, using PubChem candidates as decoys). It found 1,715 high-confidence annotations absent from spectral libraries across 17,400 experiments. — [PMC8926923](https://pmc.ncbi.nlm.nih.gov/articles/PMC8926923); [Jena blog](https://bio.informatik.uni-jena.de/2021/10/cosmic-has-appeared-in-nature-biotechnology/)
- **Popularity-prior pitfall:** in one MetFrag evaluation, PubMed and patent counts gave rare or emerging environmental compounds "very low metadata scores". Number of data sources is called the most universal popularity indicator. — [Milman & Zhurkovich 2021, PMC8074313](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8074313/)
- In CASMI 2016, membership in HMDB, ChEBI, FooDB, DrugBank or a plant DB (+10 per DB) was part of the winning Cat 3 entry (MS-FINDER + metadata, 146 top-1). — [PMC5368104](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368104)

### Inferences
- If the test spectra have no organism metadata, the taxonomic prior cannot be used directly. A weaker substitute is a "known NP" prior: membership in COCONUT or LOTUS, or the number of organisms reporting the structure. This substitute has not been tested in any source found, so treat it as a hypothesis to validate.
- A raw PubChem citation or patent count should be used as a capped or log feature inside a learned ranker, not as a strong additive term. The test set is NPs whose true structures may have few citations.

### Gaps
- Found no quantitative paper showing that NP-likeness (Ertl NP-score) or NPClassifier class priors improve candidate top-1 rate. No specific source was found.
- Found no head-to-head top-1 for PubChem vs. biodatabase restriction in COSMIC or SIRIUS.

## Q3. Combining scores (fusion, learning-to-rank, calibration) and pitfalls

### Takeaway
Simple equal-weight fusion of different MS/MS scorers beat every single scorer in CASMI 2016. The big jumps came from adding metadata, and MetFrag-style weighted linear scores were the standard approach. The documented pitfall is that popularity terms dominate and bury rare true structures.

### Cited Findings
- CASMI 2016: equal-weight fusion of six methods gave 82 top-1, against a best single method of 70. Adding RT and references gave 164. — [PMC5368104](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368104)
- MetFrag2.2 combines fragmenter, reference/patent and RT terms as a weighted sum of normalised scores. With CFM-ID added it reached 343 top-1 on PubChem. — [PMC4732001](https://pmc.ncbi.nlm.nih.gov/articles/PMC4732001)
- LC-MS2Struct (2022) is a structured-prediction model that combines MS2 scorers with observed retention order across features. The published abstract reports up to 106% better annotation accuracy (bioRxiv: up to 66.1%, and 95.9% for stereo variants). It was trained on 4,327 MassBank molecules. — [Bach et al. 2022, Nat Mach Intell](https://orbilu.uni.lu/bitstream/10993/54236/1/Bach_etal_2022_LCMS2Struct_s42256-022-00577-2.pdf)
- Popularity pitfall: see the Q2 entry for [PMC8074313](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8074313/).
- COSMIC confidence scores are not probabilities, and FDR at a fixed threshold varies between datasets. — [PMC8926923](https://pmc.ncbi.nlm.nih.gov/articles/PMC8926923)

### Inferences
- For MRR@25, reciprocal-rank or score fusion of different engines is a well-supported low-risk step. The weights of prior terms should be tuned on a bench that looks like the hidden NP classes, not on library-known compounds; otherwise the prior's weight comes out too high.

### Gaps
- Found no CASMI paper that tests learning-to-rank against linear fusion head to head.

## Q4. Isomer discrimination (same formula)

### Takeaway
MS/MS-based fingerprint or fragmentation-tree scoring (CSI:FingerID) was the best single in-silico method in 2016 and 2017. Orthogonal measurements help only modestly. RT alone gave almost nothing (1/208 top-1 in 2016). A predicted CCS at ±3% removes about 28% of candidates on average, but benefits fewer than half of the features.

### Cited Findings
- CSI:FingerID led the 2016 Cat 2 top-1 count (70/208) and got 33.3% in 2017 Cat 4. — [PMC5368104](https://pmc.ncbi.nlm.nih.gov/articles/PMC5368104); [Jena blog](https://bio.informatik.uni-jena.de/2017/11/casmi-2017-results-are-out)
- A statistical fragment-annotation model in MetFrag raised top-1 from 5 to 21 on 87 CASMI 2016 spectra. — [PMC6612146](https://pmc.ncbi.nlm.nih.gov/articles/PMC6612146)
- CCS (2023, Anal Chem): a ±3% predicted-CCS filter removed about 28% of candidates on average, and fewer than half of the features benefited. Prediction RMSE is often above 2%. — [PMC10440795 / PubMed 36595469](https://pubmed.ncbi.nlm.nih.gov/36595469/)
- Retention order combined with MS2 (LC-MS2Struct) gives up to 106% better accuracy, but it needs several features from the same LC run. — [Bach et al. 2022](https://orbilu.uni.lu/bitstream/10993/54236/1/Bach_etal_2022_LCMS2Struct_s42256-022-00577-2.pdf)

### Inferences
- The hidden set is from timsTOF, which measures ion mobility. If the test parquet carries ion mobility or CCS values, a predicted-CCS consistency term is a plausible weak reranker (about 28% candidate pruning at ±3%), but the gain is uncertain. Check whether the data includes the field.

### Gaps
- Found no source with a top-1 gain from CCS alone for natural-product isomers.

## Q5. CASMI 2026 (Enveda × Kaggle)

### Takeaway
This is a Kaggle code competition run by Enveda (David Healey et al.): predict 2D structures from timsTOF LC-MS/MS of about 400 hidden molecules, natural products according to the project notes, scored by MRR@25 on tautomer-canonical InChIKey14. No organiser description of the test-set origin or the novelty-class proportions was found beyond the three classes.

### Cited Findings
- Task and metric: up to 25 SMILES per `molecule_id`, best first. MRR@25 is computed after RDKit tautomer canonicalisation and InChIKey14 match (project notes pin RDKit 2026.03.3). Train is about 2.5M spectra / 275k structures. Test is about 400 molecules / 1,500 timsTOF spectra. Prize pool is $50k, $16k for first. Dates are 14 Sep to 14 Dec 2026, with entry and merge deadline 7 Dec. — [community README](https://raw.githubusercontent.com/ibnmarzuk/casmi26-molecule-id/main/README.md); [digg summary](https://digg.com/ai/49z7ok8u)
- Three hidden novelty classes:
  - Class 1: in public spectral libraries.
  - Class 2: structure in PubChem/COCONUT, no public spectrum; formula-based retrieval.
  - Class 3: not in PubChem; needs de novo or analog generation.
  - [community README](https://raw.githubusercontent.com/ibnmarzuk/casmi26-molecule-id/main/README.md); project note `Enveda_CASMI_2026_Full_Deep_Analysis_Bangla.md` §4
- Rules from the project notes, taken from the Kaggle rules page:
  - Notebook only, internet off, ≤9 h CPU/GPU.
  - Public external data and pretrained models are allowed, subject to accessibility and reasonableness; license conflicts can affect prize eligibility.
  - 5 submissions/day, 2 final picks, team size ≤5.
  - Prizes: $16k/$12k/$9k/$7k/$6k.
  - Official page: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra
- I could not find casmi-contest.org pages for 2026. Search returned nothing from that domain.

### Inferences
- The past CASMI lesson that reference count dominates applies mainly to Class 1 and to well-known Class 2 compounds. For Class 2/3 NPs, NP-database membership (COCONUT/LOTUS) and structural plausibility are likely better priors than citation counts. This is inference, not tested evidence.

### Gaps
- The NIST rule wording was not verified directly; the Kaggle pages did not render. The assignment says NIST is forbidden, and none of the methods cited above need NIST data.
- Found no published description of how Enveda's hidden test molecules were sourced (extract origin, organisms) or of the class proportions.
