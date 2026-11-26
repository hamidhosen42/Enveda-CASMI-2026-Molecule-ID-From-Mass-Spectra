# All discussions: enveda-casmi26-molecule-id-mass-spectra (51 topics, 126 comments), newest first


---

## [761644] Sharing our school project code (CASMI 2026)

antonin63 · posted 2026-11-24 20:48 · last comment None · votes 6 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761644

As required by the competition rules on public code sharing, here is the code of a school project (M2, Autumn School on Machine Learning) built on this competition: a kNN on MS/MS spectra to predict Morgan fingerprints, then retrieval in COCONUT with a precursor-mass penalty. Public LB around 0.25.
https://github.com/AntoninR-cmd/Ecole_Automne_conference_Machine_Learning/tree/main/CASMI

website : https://ecole-automne-data-science.netlify.app/


---

## [761171] +0.004 from a learned "natural-product likeness" prior (0.501 → 0.505): what worked, what didn't, and ideas

Kozykorpesh · posted 2026-11-23 05:26 · last comment None · votes 11 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761171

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

## [753775] Reproducibility: are checkpoints published by other participants (without training code) treated as public pretrained models?

Elazar fuchs · posted 2026-10-29 09:27 · last comment None · votes 0 · comments 2 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753775

Follow-up to 748065 / 748270: several public notebooks load trained models that other participants published as Kaggle datasets (for example gradient-boosted rankers, fine-tuned fingerprint networks and precomputed feature tables) whose training code and training data have not been published. Are such checkpoints treated like public pretrained models (as the MassSpecGym ICEBERG/GLACIER checkpoints are), so that a team using them is compliant? Or must a team that uses them be able to retrain them from allowed data with code it can deliver? In the second case, is it enough to deliver our own training code and our own retrained weights, even though they are not identical to the public checkpoint?

> **Marie Killian** (2026-11-22 04:04, votes 0): You may use publicly shared datasets and checkpoints, provided they comply with the competition rules. Participants remain responsible for providing the original training code and permitted data and ensuring that the model and final solution are reproducible. Bit-identical reproducibility is not required if the solution can be reproduced within a reasonable performance delta. 
> 
> Alternatively, you can use your own retrained weights and provide the code and permitted data used to train them.

> **** (2026-10-29 10:48, votes -1): 


---

## [753662] Question on reproducibility: are public notebooks that rely on datasets without generation code eligible?

blaise yonga · posted 2026-10-28 22:16 · last comment None · votes 1 · comments 9 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753662

hanks for the clarifications on reproducibility. I would like to check one case so teams can plan their final submissions.

Several high-scoring public notebooks attach datasets whose generating code is not published, for example megayak/casmi26-simulated-ranker-rows, prvsiyan/casmi26-ranker-features and dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets.

If a submission uses such a dataset as an input (frozen data, not trained weights), is it eligible for prizes and for the private leaderboard?
Would it be enough to provide, for the winning solution, the training code for the models and the code that generates each dataset, or is a pre-built dataset without its generating code not acceptable at all?
Is the answer the same for datasets derived from simulators (for example ICEBERG or GLACIER outputs) when the simulator weights were trained on MassSpecGym only?
A short reply would help many of us choose between a reproducible pipeline and a public one. Thanks!

> **sylow** (2026-11-06 08:14, votes -1): Thank you for clarifying that intermediate files and models must be reproducible. A related question on licensing.
> 
> The public datasets ahmedberatozer/casmi26-iceberg and ahmedberatozer/casmi26-glacier package the ms-pred inference code and the MassSpecGym-trained ICEBERG / GLACIER weights (MIT, which you approved in 748882) together with files written by the dataset author: pure-torch stand-ins for DGL / torch_scatter / LinSATNet (shim/), the runner scripts (ice_runner.py, gl_runner.py) and glue modules (fuse.py, gl_fuse.py). These files have no stated license (the dataset's license field is "Other"), although their provenance is documented in the dataset.
> 
> We use them to run ICEBERG / GLACIER at inference, and our GLACIER fine-tuning code (our own, from the released checkpoint) also runs inside that runner environment.
> 
> Is it acceptable for a final submission to depend on these files as they are? If not, we will replace them with our own code before the deadline.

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

## [750330] Clarification regarding permitted external data sources

David Healey · posted 2026-10-17 19:42 · last comment None · votes 32 · comments 6 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330

Hi all,

We’ve received many inquiries regarding use of external data, and have decided to remove the restriction on noncommercial license open source data (for example, CC-BY-NC). We have  been approving them each individually anyway, but from here on, solutions can use external data that is open sourced with noncommercial provisions.  I will edit the welcome message accordingly.

External data that is not open source, is not freely available to all, or is proprietary remains against the rules. We have in particular received questions regarding NIST.  NIST is not permitted, as it is not open or freely available and the data including derivatives such as model weights cannot be redistributed.

As a reminder, we reserve the right to check all solutions for compliance and remove from the competition participants found in violation. 

Thanks all, and happy modeling!

David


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

## [748540] COCONUT natural products with Morgan + MACCS fingerprints (no pickle)

Aryan Awasthi · posted 2026-10-12 12:59 · last comment None · votes 0 · comments 0 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748540

I’ve shared 436k COCONUT 2.0 natural products, sorted by mass, with precomputed Morgan-2048 + MACCS fingerprints in plain Parquet/NumPy, so there’s no pickle to load and no RDKit needed to use them. The description has a 10 ppm window example and code to add the training structures yourself (they can’t be redistributed).

Dataset: https://www.kaggle.com/datasets/aryanawasthiteykik/casmi26-coconut-morgan-maccs-fingerprints
It matches the outputs of my spectrum→fingerprint model: https://www.kaggle.com/datasets/aryanawasthiteykik/casmi26-spectrum-to-fingerprint-mlp

Credit to @prvsiyan 's COCONUT candidates dataset and to the COCONUT team. Feedback welcome.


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

## [745148] Enveda-180 Zenodo release (21346580) — 816 structures absent from train.parquet: hidden test, or filtered out?

Zihao Ou · posted 2026-10-02 14:12 · last comment None · votes 3 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745148

Following thread 743569 (the Zenodo release may be used), we compared record 21346580 with train.parquet. 816 InChIKey14 with standard-adduct spectra (3,193 spectra; 408 with [M+H]+) are absent from train under the competition's stereo-stripped tautomer canonicalisation; about 2,900 further structures appear only with in-source-fragment adducts ([M−H2O+H]+ etc.). Before using the release as external data we would like to know: are any of these 816 structures part of the hidden test set, or were they excluded from the competition data for another reason (QC, adduct filter, snapshot date)? We ask so as not to profit from an unintended overlap.

> **Marie Killian** (2026-10-05 19:27, votes 0): They likely were filtered out in the train.parquet preparation. Data in the Zenodo release of Enveda-180 are fine to use.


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

## [744446] Exact duplicate MS/MS spectra with conflicting structure labels in train.parquet

Benedek Brandschott · posted 2026-09-29 20:38 · last comment None · votes 0 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744446

I found 22 pairs of rows in train.parquet where the complete ms2_mzs and ms2_normalized_intensities arrays are exactly identical, but the inchikey14 labels differ. The 44 rows involve six pairs of distinct constitutional isomers. Within each pair, the precursor, adduct, instrument and collision-energy fields also match; one row comes from msdial and the other from riken.
For example, zero-based row positions 1573990 (msdial, Bergapten, BGEBZHIAGXMEMV) and 2371049 (riken, Xanthotoxin, QXKHYNVANLEOEG) share the same 13-peak spectrum at 19.5 eV. Rows 1573996 and 2371042 show the same label conflict at 6.5 eV. Another pair, 1607879 and 2194008, shares a 21-peak spectrum at 40.0 eV despite different structure labels.
The data description mentions removal of exact duplicate spectra. Were duplicates with different structure labels intentionally retained? Could you check the original library accessions or provenance for these records and advise whether either label should be corrected, or whether these rows should be excluded from training?
These are zero-based row positions in my train.parquet file (SHA-256: 9423f90ec08b941a9646b535bf0606183e86ff0c5a297978f5a70693d41bcd98).

> **Yanamii** (2026-10-07 05:38, votes 0): @davidhealeyenveda A related validation question: could a mapping from spectrum_id to the original library accession or acquisition group be made available? For a Class-1 validation set, the same structure needs to remain in the reference library, but copies of one measurement distributed through different libraries should stay in the same split. An acquisition-level identifier would help distinguish those cases, including spectra with slightly different rounding or filtering. If that provenance is unavailable, is there a recommended way to form an independently acquired query/reference split from the released data?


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

## [743395] Possible one-electron offset in positive-mode m/z

Bryce Hedelius · posted 2026-09-25 22:31 · last comment None · votes 3 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743395

In the Enveda-180 processing code, the positive-mode m/z calibrants are sodium formate clusters built as SOME_POLYMER_UNIT_MZ * num + SODIUM_MAYBE_MZ (calibration.py, line 45), with SODIUM_MAYBE_MZ = 22.989769 (line 14).

That is the mass of the neutral Na atom (NIST). Subtracting one electron (0.55 mDa, CODATA) gives Na⁺ = 22.989221 Da, so every positive cluster reference is 0.55 mDa too heavy. The negative-mode clusters use HCOO⁻ = 44.998203 Da, which correctly includes the electron.

The released data is consistent with this. Fragment masses read 0.49 mDa higher in [M+H]⁺ spectra than in [M−H]⁻ spectra, and the gap is roughly the same at every m/z.

If your peak matching tolerance is 0.01 Da or more, this won't affect you. It matters more for tight fragment-formula matching. Subtracting ~0.5 mDa from positive-mode MS2 m/z values corrects it.

Could the organizers confirm whether the hidden test spectra went through the same calibration?

> **David Healey** (2026-09-29 19:51, votes 2): Thank you for your patience on this.  Tracking down which test spectra were processed with this version.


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

## [741851] Scoring implementation clarification

Burhan Çalık · posted 2026-09-17 19:30 · last comment None · votes 1 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741851

Two questions about how submissions are scored, so that local validation lines up with the leaderboard.

1) Is the scoring code, or the exact RDKit call sequence and settings, documented anywhere? Locally I count a guess as correct when the first 14 InChIKey characters match after: Chem.MolFromSmiles(smiles), then rdMolStandardize.TautomerEnumerator().Canonicalize(mol), then Chem.MolToInchiKey(mol)[:14], using RDKit 2026.03.3 with the default CleanupParameters (maxTautomers=1000, maxTransforms=1000, tautomerRemoveSp3Stereo=True). If the official pipeline differs anywhere, for example an extra standardization or sanitization step before canonicalization, different enumerator parameters, or a different key length, local scores would drift from the leaderboard.

2) Do guesses that RDKit cannot parse, or guesses that reduce to a key already used earlier in the same row, still take up their rank position? I drop unparseable SMILES and deduplicate by the canonical key before writing, so I do not rely on either behaviour, but it affects how I read my own submissions.

Thanks!

> **inversion** (2026-09-19 01:48, votes 0): I added a link to the scoring notebook in the Evaluation section of the Overview page.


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


---

## [741548] CASMI 2026 · Interactive Data Explorer

zyvren · posted 2026-09-15 19:01 · last comment None · votes 8 · comments 1 · https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741548

Made a data explorer notebook for getting a feel for the data before modelling. 


It shows an interactive page with 48 molecules from the training set, where you can click through each structure and compare its spectra across collision energies, adducts and source libraries. 
You can also change the peak filters and watch the similarity score change, or try a little ranking game that uses the same 1/rank scoring as the competition metric.   

If you're new to this competition(like me) or to mass spectrometry data in general, it's an easy way to see what the data actually looks like before writing any code. It only uses training data with known labels, so it's for exploring, not for predictions. Feedback welcome.

> **zulfikar.khalwaniev** (2026-11-04 03:44, votes 0): thanks sir 🫡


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
