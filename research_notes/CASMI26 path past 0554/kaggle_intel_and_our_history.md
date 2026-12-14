# Kaggle intelligence on CASMI 2026 top approaches, and our team's experimental history (as of 2026-11-23)

Method note. Discussion content was pulled read-only through the Kaggle internal API (`discussions.DiscussionsService/GetTopicListByForumId` and `GetForumTopicById`, forum 11293906) on 2026-11-23: 177 topics, of which 54 with activity since 2026-11-04 were read in full with comments. The leaderboard was downloaded on 2026-11-23 (5,834 teams). Kernel lists for 26 top-30 usernames were queried. Older discussion analysis (146 topics, 389 comments up to 2026-11-03) comes from our own notes in `work/discussions/notes_part1.md` / `notes_part2.md` and `experiment/DISCUSSION_ANALYSIS_AND_EXPERIMENTS.md`. Local sources are linked by absolute path. Discussion base URL: `https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/<id>`.

Abbreviations used below: LB = public leaderboard. C1/C2/C3 = the host's novelty classes (C1 = structure has public library spectra, C2 = in PubChem/COCONUT without public spectra, C3 = in neither). IK14 = first 14 characters of the InChIKey, the metric's identity key.

---

## Q1. What have top-20 teams and the hosts revealed in the discussion forum?

### Takeaway
None of the top-20 teams has said anything about method in public. None of them has a public notebook either. The host posts are almost all about eligibility and reproducibility. Late November rulings loosened several earlier restrictions: GNPS-NIST14-MATCHES is allowed, released checkpoints are allowed if their training code and data exist, LLM use is allowed, and one disqualified final does not sink the other. The only data facts available come from the host's metric and electron-mass answers and from participants' estimates of the public/private split and the class mix.

### Cited Findings

**Leaderboard snapshot (downloaded 2026-11-23)**
- 5,834 teams. #1 Shehab Alshehabi 0.554 (301 submissions); #2 democat 0.542; #3 Oleksandr Parfionov 0.539; #4 Savko 0.532; #5 Legends 0.530 (5 members); #6 HMC_Stevelee 0.525; #7 goonew 0.525 (89 subs); #8 (Korean university team) 0.524; #9 Muku 0.523; #10 minhtu.mt.mt 0.523 (51 subs); #20 yjsshisfsf 0.514. Rank 50 = 0.508. Ranks 75, 100, 150 and 200 are all 0.505, a huge tie. Our team Hack2Publish is at rank 174 with 0.505 — [Kaggle leaderboard](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/leaderboard), API download 2026-11-23.
- Earlier leader history: #1 0.537 on 11-06, 0.540 on 11-10, 0.549 on 11-17, 0.554 on 11-23 (all Shehab Alshehabi) — [MEMORY casmi26-standing-and-findings.md](/Users/md.hamidhosen/.claude/projects/-Users-md-hamidhosen-Documents-Kaggle-Enveda-CASMI-2026---Molecule-ID-From-Mass-Spectra/memory/casmi26-standing-and-findings.md)

**Top teams' public footprint**
- Kernel list API for this competition, queried for 26 top-30 usernames: shehabalshehabi, w1326627677 (democat), parfyon, savchenko, all 5 Legends members, stevelee2531, goonew, ryosukesaito, minhtu123, pjmathematician, wuliaokaola, huytngo, sggpls, agentili, marvintmb and others all have 0 public kernels. The only exception is yjsshisfsf (#20), with 2 October kernels (`casmi26-v19e3`, `casmi26-v15e3`, last run 2026-10-21) — Kaggle API `/api/v1/kernels/list?competition=…&user=…`, 2026-11-23.
- Back on 2026-10-29: "No member of the top ten teams is the author of any of the 1009 public notebooks" — [busyaprime write-up, inside heliosli 0.508 notebook](https://www.kaggle.com/code/heliosli/public-inference-pipeline-v4-final) (local copy `work/top508/`)
- Shehab Alshehabi (#1) posted only non-technical comments: one on exception-vs-scoring-error semantics in [756912](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/756912) and banter in [746302](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746302): "I'm certainly giving it my best effort!"
- MarvinTMB was LB #1 on 2026-10-09 and is #29 now (0.510). Their estimate: "My analytical estimate is around 0.76, with a more realistic maximum probably around 0.55", "broke it down by class and did some extrapolations from my model's accuracies." Zhenyu Zhang: "maybe 0.55-0.65, it depends on the proportion of the class3" — [746302](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746302)

**Test-set composition and the public/private split (participant estimates; the host has not confirmed any of these)**
- The public/private split is 31:69: "The fact that the public/private split is 31:69 rather than a round number..." k256.dev speculates that C3 may be concentrated in the private split ("only a guess... idle speculation"). The host only said all three classes appear in both sets — [755039](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755039); [748882](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748882)
- A precedent was cited in the same thread: in Bengali.AI the organizers put 88.4% of out-of-dictionary items in the private split, and "Only 13 of the public top 50 also made the private top 50". Suggestion: "reweight their per-class MRR@25 on held-out molecules and see whether giving Class 3 more weight changes your pick" (Georgy Mamarin, 2026-11-16) — [755039](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755039)
- Class shares fitted from LB scores with class-simulated CV: C1 ~28%, C2 ~20%, C3 ~52% (Bull). Aryan Awasthi's cosine-only estimate puts C1 at ~16% — [748524](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748524), as summarised in [notes_part1.md](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/work/discussions/notes_part1.md)
- Host: "Class 3 is absent from both PubChem and COCONUT" (David Healey) — [742274](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742274). Host: "By definition, class 3 structures are not in PubChem at all and must be predicted de novo" (Marie Killian) — [748552](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748552)
- Still unanswered: was the C3 lookup done on the full InChIKey or on the 2D skeleton / metric key? If on the full key, "a Class 3 molecule may still share its 2D skeleton with a PubChem entry, so database search could find it" (zyvren, 2026-11-22) — [761105](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761105)
- Public board size is ~125–132 molecules. One molecule moving from rank 2 to rank 1 ≈ +0.004, missing → rank 1 ≈ +0.008, and rerun variance is ≈ ±0.002 — [lb_research_2026-11-21_v2.pdf](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/lb_research_2026-11-21_v2.pdf); "The private board is about 2.2× larger" (kozykappa) — [761171](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761171)

**Data and metric facts from the host**
- The scorer counts MRR from the first match and strips stereo before scoring. Adding extra guesses below an unchanged rank 1 never lowers the score — [746878](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746878). Empty entries are discarded, so "A;;B" puts B at rank 2 — [742274](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742274)
- The hidden test m/z is electron-mass corrected; train is not. Subtract 0.000548 Da from positive-mode Enveda-180 m/z to align them — [748882](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748882), [746954](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746954)
- Dummy test IDs and rerun test IDs never overlap — [745715](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745715). The hidden test row count is not 400 — [749412](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749412)
- Collision energy: "The value is the nominal value"; "a list means..." (David Healey, 2026-11-05) — [753419](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753419)
- Transduction over the unlabelled test spectra at inference is allowed — [752297](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752297)

**External data, NIST and reproducibility rulings (newest first)**
- 2026-11-22, Marie Killian: "You may use a publicly shared checkpoint, but you remain responsible for ensuring that the training code and permitted data are available and that the model and final solution are reproducible, with reasonable allowance for variability due to random seeds." — [750330](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330)
- 2026-11-22: "Bit-identical reproducibility is not required if the solution can be reproduced within a reasonable delta." Also: "One submission being disqualified does not automatically disqualify the other. Leaderboard position and prize eligibility will be based on eligible submissions." — [748882](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748882). Recommendation: "select both submissions if you want to control which ones are considered" — [753502](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753502)
- 2026-11-21: retraining with ahmedberatozer/casmi26-training-code is permitted, and "Reusing released weights directly is also allowed, provided the original training code and permitted data are available"; "DreaMS checkpoint ssl_model.ckpt is allowed." — [760397](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760397)
- 2026-11-21, on the extlibs samartalwar MassBank-harmonized (CC BY-NC-SA), taeyangg4/casmi26-extlib-gnps-full (CC BY-NC-SA) and takumuhata/casmi26-extlib (CC0): NC licences are allowed. "Reproducibility is required. You must provide the data and code necessary to reproduce all parts of your solution, including intermediate artifacts." "Yes, data from GNPS-NIST14-MATCHES is permitted." "Historical CASMI records are permitted." — [760376](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760376)
- 2026-11-16 / 2026-11-21: "GNPS-NIST14-MATCHES in GNPS is fine to use"; "GNPS-NIST14-MATCHES has been an approved source as well"; MassSpecGym and MIST models are fine (2026-11-11) — [757307](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/757307)
- 2026-11-21: a PubChem depositor flag that includes NIST MSDC: "Yes, this is allowed." — [760328](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760328)
- 2026-11-22: "Yes, the use of LLMs is allowed, including sharing competition data and code with them" — [760683](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760683). GLMR/JESTR checkpoints are allowed if "publicly available with documented original training code and permissible data" — [750330](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330)
- 2026-11-17: "ICEBERG PubChem atlas is permitted provided you include the code used to retrieve spectra"; "Predicted spectra that are available from ICEBERG without a NIST license are allowed to be used as training data." — [745134](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745134)
- 2026-11-17: fixed index lists shipped in datasets: "There needs to be justification for the choice of indices." — [758233](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/758233)
- 2026-11-11, David Healey: "Intermediate data and models need to be reproducible. If we can't reproduce it because parts of the generating code is missing, the solution is open to being disqualified. Use others' intermediate data artifacts at your own risk." — [753662](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753662); "Solutions that load intermediate data artifacts without being able to reproduce those artifacts are not reproducible." — [756893](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/756893)
- 2026-10-17: NC open data is allowed. "NIST is not permitted, as it is not open or freely available and the data including derivatives such as model weights cannot be redistributed." "We reserve the right to check all solutions for compliance and remove from the competition participants found in violation." — [750330](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330)
- 2026-10-27: "We reserve the right to remove submissions that are not reproducible from the leaderboard, regardless of ranking"; "Yes, the leaderboard would be updated accordingly." — [748882](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748882)
- Earlier in October: `fpnet_full1` and `prvsiyan/casmi26-ranker-features` without training code were called "not eligible" — [745072](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745072). Allowed list: PubChem incl. CID-PMID/SID/Patent counts, COCONUT, LOTUS, NPAtlas, MassSpecGym + ICEBERG/GLACIER/MIST, DreaMS SSL, official FRIGID checkpoints, TabPFN, Enveda-180 Zenodo release (816 structures not in train), newer GNPS/MassBank/MoNA releases — [DISCUSSION_ANALYSIS_AND_EXPERIMENTS.md](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/experiment/DISCUSSION_ANALYSIS_AND_EXPERIMENTS.md) §1.2
- CORRECTION 2026-12-14: ANSWERED by the host (Marie Killian, authorType HOST, 2026-11-23 in 761105): "MassSpecGym-trained models, including the ICEBERG and GLACIER checkpoints, are allowed." (experiment/runs/TICV/audit/761105.json). Original note: Unanswered at 2026-11-23: whether MassSpecGym ICEBERG/GLACIER weights are tainted because their collision-energy labels were imputed by a NIST'20-trained ICEBERG (FOAM paper, arXiv 2602.07709) — [761105](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761105). Also unanswered: whether fine-tuning an open-weights LLM is allowed — [760387](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760387)

**Practical gotchas raised by participants**
- Forked kernels may contain a silent IS_RERUN / scoring-detection switch that takes a no-op path. Hash-diff your outputs against earlier submissions (Jacob Cascone) — [760172](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760172)
- Notebooks and submissions stuck in the queue for days are a Kaggle-side problem — [759394](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/759394), [759398](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/759398)
- An LLM isomer reranker scored above baseline locally but "took a clear hit on the leaderboard"; it was weak on sugar/glycoside cases (You WeiLin) — [759873](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/759873)
- Class 1 in the hidden test is cross-instrument: timsTOF vs other instruments has a median entropy similarity of ~0.90, against ~0.99 between public libraries. Simulate C1 by hiding the whole instrument family. A LightGBM lambdarank beats the hand formula "mainly on class 2". Realistic C3 validation must remove the neighbours too, because "in COCONUT the median Tanimoto similarity to the nearest neighbour is about 0.81" (Yohann Roux / Majyles; public LB 0.313) — [756504](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/756504), [GitHub Majyles/kaggle-casmi-2026](https://github.com/Majyles/kaggle-casmi-2026)

### Inferences
- The top 20 (0.514–0.554) run private methods. Nothing on the forum explains the 0.049 gap from the 0.505 public frontier to #1. On ~128 public molecules, 0.049 ≈ 6 molecules going from missing to rank 1, or ≈ 12 going from rank 2 to rank 1.
- Five-plus teams sit at ≥0.530 and the cluster from ~#11 to #20 is at 0.514–0.523. So there is probably more than one independent route above the public stack, not a single trick.
- The eligibility picture softened in late November. Released checkpoints are OK when their training code and data exist, GNPS-NIST14-MATCHES is OK, and one ineligible final does not cancel the other. That lowers the risk of our AQ lineage, but intermediate artifacts without generation code (v4b ranker tables, prvsiyan rank_train.npz, megayak rows, fixed index lists) are still explicitly "at your own risk".
- The GNPS-NIST14-MATCHES rulings suggest the NIST-row filter in AQ6/AQ7 was not strictly required. It cost nothing on LB (AQ4 0.500 = AQ6 0.500), so keeping it is harmless.

### Gaps
- No public statement from any top-20 team about method, candidate sources, or what moved their score. I found no top-team write-up or GitHub repository.
- The host has never disclosed class proportions or the exact public/private percentage; the 31% figure comes from participants and the leaderboard page. The C3 lookup key is unanswered.
- Comments with deleted authors show as "None" in the API dump. A few late-thread replies may be missing.

---

## Q2. Which ideas gave measured gains in public notebooks (idea → public-LB delta), and which failed?

### Takeaway
The public frontier rose from 0.335 (Sep 18) to 0.508 (heliosli, private weights) / 0.505 (kozykappa, all public). Recent steps were adding new evidence or new priors on ranks 2–25: APRIOR +0.003, FR-after-P5 +0.002, E180X +0.001, NPX +0.004. Earlier big steps were forward models, a second engine, metric-correct dedup, pools with a popularity prior, the extlib rank-1 overlay and the test-set network. Every late gain is ≤ one molecule. Moving rank 1 aggressively, replacing calibrated models, or inserting generated candidates high in the list lost almost every time.

### Cited Findings

**Recent ladder (Nov 17–23), each row one scored submission**
- taeyangg4 stack on guhongbin v589 (0.487): extlib rebuild 0.487 (+0.000) → FR 3-25 learned fragment re-ranker 0.488 (+0.001) → P5 tail (Engine-1 rerun, new candidates at ranks 3-25) 0.490 (+0.002) → neighbour network λ 0.35 before the overlay 0.494 (+0.004) → network D-L1 with train known-structure nodes 0.495 (+0.001) — [taeyangg4 0.495](https://www.kaggle.com/code/taeyangg4/casmi26-lb-0-495-network-fr-p5-tail), table reproduced in [goodpjw2008 0.501](https://www.kaggle.com/code/goodpjw2008/enveda-casmi-stack-aprior-uniq-lb-0-501) (local `work/top501/`)
- goodpjw2008 measurements on the 0.495 base (refs given):
  - verbatim 0.495
  - UNIQ 1.0 / 1.1 (two margins): 0.495
  - + overlay checks: 0.495
  - extlib rank-1 overlay switched OFF: 0.488 (−0.007)
  - + APRIOR ranks 2-25: **0.498** (+0.003)
  - APRIOR-G (prior allowed to change rank 1): **0.459** (−0.036)
  - rerun from the public notebook: 0.498
  - + E180X: 0.499
  - omerfarukmerey "FR after P5": 0.500
  - FR after P5 + E180X: **0.501**

  Source: [goodpjw2008 0.501](https://www.kaggle.com/code/goodpjw2008/enveda-casmi-stack-aprior-uniq-lb-0-501). APRIOR = LightGBM adduct-pattern prior trained inline on 183k enveda-180 molecules, applied as −1.5 ln(rank) + 0.5 loglik on ranks 2-25.
- omerfarukmerey 0.500 = goodpjw2008 v3 (0.498) with only the FR 3-25 cell moved after the P5 tail, plus an 8.2 h guard — [omerfarukmerey 0.500](https://www.kaggle.com/code/omerfarukmerey/casmi26-0-500-aprior-stack-fr-after-p5-tail)
- E180X rule: enveda-180 is a synthetic library. "4 of its 182,941 structures are among the 151,885 LOTUS natural products and 46 are in COCONUT"; "Of the 250 NP examples, 0 are in enveda-180, 233 are COCONUT structures and all 250 have spectra in the other train libraries". Non-NP enveda-180 structures go to the end of every list (rank 1 included); other train-only non-NP structures go to the end of ranks 2-25 — [goodpjw2008 0.501](https://www.kaggle.com/code/goodpjw2008/enveda-casmi-stack-aprior-uniq-lb-0-501)
- kozykappa NPX, 0.501 → **0.505** (+0.004): LightGBM p(NP | structure), with positives from `natural_products.parquet` (COCONUT/LOTUS/NPAtlas) and negatives from non-NP enveda-180, ~25k per class. Features are stereo-free Morgan counts r=2 (1024 bits) plus Fsp3, ring, heteroatom, halogen, amide and chiral counts. Ranks 2–25 get −1.5·ln(rank) + 0.35·clip(logit p, −4, 4). Rank 1 changes only if the leader has p < 0.02, appears in no NP table, and a table NP with p > 0.6 sits at ranks 2–5. The layer is gated: median p ≥ 0.6 on the 250 held-out np-examples and AUC ≥ 0.9 ("My runs: AUC 1.0, median p 1.0, 91% above 0.5"). It runs after UNIQ and before E180X — [761171](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761171), [kozykappa casmi26-lb-0-505](https://www.kaggle.com/code/kozykappa/casmi26-lb-0-505)
- kozykappa's non-movers:
  - APRIOR retrained with test-matched labels (~3 vs ~4.6 spectra/molecule) plus extra ion forms: 0.500 → 0.500
  - APRIOR weight 0.75: no help
  - final clean-up pass (metric-key dupes, impossible masses): no change
  - local MassBank/GNPS validation set "disagreed with the LB (neural consensus layers hurt locally but help on LB)"
  - "Public datasets attached to some higher-scoring notebooks contain random demo weights"

  Source: [761171](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761171)
- kozykappa's open ideas: an `np_pathway` family prior fitted on the 250 examples; CV-calibrate the NPX weight and its rank-1 rule on the 250; merge NPX and APRIOR into one learned ranks 2–25 reranker — [761171](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761171)
- heliosli 0.508 ("Public Inference Pipeline — v4 Final", v372704058, 2026-11-22) = heliosli's own 0.477 Spectral-Parallax base + FRIGID / rr3 FREEZE / p1 gate / CV-JOINT (mode swap) / M5 overlays + the AQ4-style stack (APEX, NNET, FR after P5, APRIOR, UNIQ), without NPX/E180X. 6 of 16 data sources are hidden private versions, and the public heliosli datasets are "PUBLIC-DEMO" random weights, so it is not reproducible — [heliosli 0.508](https://www.kaggle.com/code/heliosli/public-inference-pipeline-v4-final); our analysis in [MEMORY](/Users/md.hamidhosen/.claude/projects/-Users-md-hamidhosen-Documents-Kaggle-Enveda-CASMI-2026---Molecule-ID-From-Mass-Spectra/memory/casmi26-standing-and-findings.md) (11-23 entry)
- Historical heliosli measurement: rr3, a learned same-formula reranker (GNN + transformer on fragment-matched peaks) with FREEZE rails (train structures keep their slots, since the model scores them 0.34 SD low), took 0.468 → 0.480 (+0.012). Their newer-library overlay "xl" added +0.002 — [TOP3_NOTEBOOK_ANALYSIS.md](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/experiment/TOP3_NOTEBOOK_ANALYSIS.md) §1, §3.1

**Earlier ladder (Sep–Nov), from the lb_research v2 PDF (public LB values)**
- 0.341→0.350: ChEBI + LIPID MAPS added to the pool (+0.009)
- ICEBERG forward-model re-score: +0.004…0.012
- GLACIER z-fusion: +0.007…0.011
- deeper PubChem screen + popularity prior: +0.013
- second ranker engine + ICE union + weighted RRF: +0.015…0.017
- GLACIER on [M+H]+ only: +0.008
- metric-identity (IK14) dedup + safe tail: **+0.030** (0.403→0.433)
- E006 bundle: +0.056 (not ablated)
- Engine-2 rank-2 insert + PubChem promotion: +0.011
- PubChemLite pool: +0.005
- "Closing the Evidence Gap" consolidated pipeline: +0.009 (→0.465)
- sanpier neural scorer RRF 0.25 + leader-safe V2: +0.003
- ranks 2–25 at neural weight 0.75: +0.004
- fragment-check leader moves from V2 order: +0.005 (→0.477)
- dedup fill + neural z-ensemble + timsTOF mass prior: +0.004
- extlib rank-1 overlay TAU 0.85→0.80: +0.006 (→0.484)
- v589 extlib (2.55M spectra): +0.003 (→0.487)
- N-1c test-set network LAM 0.25: +0.001; LAM 0.35: +0.004 (→0.492)

Source for all rows: [lb_research_2026-11-21_v2.pdf](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/lb_research_2026-11-21_v2.pdf) §2

**Measured public-LB losses (single change on a scored base)**
- train-membership prior (train structures first): −0.077
- NX isomer reranker at weight 2: −0.058 (0.472 → 0.414)
- neural weight 0.75 at rank 1: −0.047
- own isomer ranker's pick at rank 2 (flexonafft v3): 0.492 → 0.368
- PubChem join with POP_LAM 0: −0.035
- ICEBERG/GLACIER weight 2.0: −0.034
- 7 own FPNet retrains swapped in: −0.007…−0.024
- learned isomer reranker RR8 (V8 RR/BOTH): −0.020…−0.021
- own neural scorer replacing the public one: −0.020 (ensembled with it instead: +0.001)
- long-trained final_model.pt: −0.019
- FPNet fold-mean in the main engine: −0.015
- extra spectral libraries promoted to rank 1 (flexonafft v5/v6): −0.014
- FPNet TTA: −0.009
- POOL-GEN generated candidates at ranks 2–5: −0.001…−0.003
- UNIQ, LOTUS/NP final layer, extlib TAU 0.75/0.90, K_PEAKS: ±0.000

Source: [lb_research PDF](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/lb_research_2026-11-21_v2.pdf) §3

- busyaprime's 13 runs on the 0.468 base:
  - leader-rule tweaks: 0.477 → 0.473–0.477
  - rank-1 neural weight 0.50: 0.448; 1.00: 0.359
  - long-trained model: 0.472 → 0.453
  - NX reranker: 0.414

  Source: [busyaprime write-up](https://www.kaggle.com/code/busyaprime/lb-0-477-two-0-472-fixes-merged-the-right-way), copy inside `work/top508/`
- bgunshui: own scorer replacing the public one 0.460, ensembled with it 0.480 (+0.001); un-gating PubChem 0.466; outer candidates 20→40 + rescue 0.471 — bgunshui notebook text embedded in [goodpjw2008 0.501](https://www.kaggle.com/code/goodpjw2008/enveda-casmi-stack-aprior-uniq-lb-0-501)
- alexchilton 60 one-knob arms on the 0.495 base: 4 gained > +0.002 (max +0.006), 34 lost (worst −0.047) — [alexchilton 60 arms](https://www.kaggle.com/code/alexchilton/casmi26-0-495-what-moved-the-board-60-arms), via the PDF
- From the forum: Class 3 generation (biotransformation, MC isomers, xTB) gave +0.004–0.011 locally and 0 on LB; ungated generation −0.010 ([753400](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753400), [755089](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755089)). Bigger pools (18M/97M) gave +0.11 locally and +0.003 on LB ([752735](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752735))

### Inferences
- The NPX and E180X gains both come from one domain fact: the hidden test is extract natural products, while the biggest train library (enveda-180) is synthetic. Priors that encode "what an NP from this campaign looks like" are working: APRIOR (adduct behaviour), NPX (NP-likeness), E180X (synthetic demotion). Further priors in this family (pathway or family frequency, NP-likeness calibrated on the 250, a single joint ranks 2–25 learner) are the most direct public-proven continuation. Each is likely worth ≤ 0.005 public.
- The repeated lesson across sources: protect rank 1. Add signals on ranks 2–25 (or 3–25). Ensemble own models rather than replacing calibrated ones. Layer order matters (FR after P5 +0.002; network before overlay +0.004).

### Gaps
- No public notebook explains anything above 0.508. The heliosli 0.508 layers cannot be measured because their weights are private.
- The single-run nature of every late step (+0.001 to +0.004) means none is statistically established. Rerun variance is ±0.002.

---

## Q3. lb_research_2026-11-21_v2.pdf (the user's research note): summary

### Takeaway
This is a 1,563 + 343 notebook survey, dated 2026-11-21. Its conclusion: public-LB gains came from new evidence channels, new candidate sources, or correctness fixes. Re-weighting knobs and swapping in retrained models did not help. It recommended rebasing to taeyangg4's 0.495 and then APRIOR, which the team did (now 0.505).

### Cited Findings
- Scope: 1,563 public notebooks (322 authors) pulled 2026-11-15, plus 343 run 11-15 to 11-21 (68 read in full), public ablations, our submissions and the forum. The public board is ~30% of the test (~125–132 molecules) — [PDF](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/lb_research_2026-11-21_v2.pdf) header
- Summary of big gains:
  - forward models ≈ +0.03
  - second ranker engine + fusion ≈ +0.017
  - metric-identity dedup with safe tail +0.030
  - pools and priors ≈ +0.03
  - external-library overlay ≈ +0.009
  - test-set neighbour network ≈ +0.007

  Source: PDF §1
- "Retraining a public model and swapping it in lost every time. Seven own FPNet retrains lost −0.007 to −0.024. An own neural scorer used alone lost −0.020. The same scorer ensembled with the public one gained +0.001." — PDF §1
- Lessons:
  1. Add a signal; don't re-weight one.
  2. Keep rank 1 safe.
  3. Don't feed calibrated parts different inputs.
  4. Ensemble own models; don't replace with them.
  5. Order of layers matters.
  6. Pick finals on large, repeated gains.

  Source: PDF §5
- Rules section: NC open data is allowed; NIST and its derivatives are not. Questions it listed as open, about hosted AI assistants, retrained FPNet/DreaMS and the NIST depositor flag, have since been answered yes by the host (see Q1) — PDF §6; [760683](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760683), [760397](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760397), [760328](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760328)
- Next steps it proposed:
  1. Rebase to taeyangg4 0.495, reproduced on two other accounts (alexchilton 58517542, goodpjw2008 58528646).
  2. Add one ranks 2–25 signal at a time (APRIOR, all-adduct network, refuted-leader rule), with kozykappa's leak-free local validation set as a dev check.
  3. For own models: K-fold → full refit → seed ensemble → OOF stacking, entered only as an ensemble member.

  Source: PDF §7
- It lists kozykappa's leak-free local validation set: MassBank + CC0 extlib, structures seen in training removed, 75% NPs, 157–1,159 Da, 10 adducts, ~400 molecules — PDF §2b; [kozykappa local validation set](https://www.kaggle.com/code/kozykappa/enveda-casmi-2026-local-validation-set). kozykappa later reported that this set disagreed with the LB — [761171](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761171)

### Inferences
- Steps 1–2 of the PDF plan have been carried out (AQ1 0.498 → AQ4 0.500 → AQ7 0.505). The all-adduct network (our AQ3) tied. The refuted-leader rule was not tested by us, and sachchidanandadaki later dropped it from their notebook (MEMORY 11-22).

### Gaps
- The PDF does not cover NPX, E180X or heliosli 0.508, which all came after 11-21.

---

## Q4. Our own experimental history: what was tried, what gained, what failed, open leads

### Takeaway
Team best went 0.341 (09-26) → 0.417 → 0.478 → 0.481 → 0.487 → 0.490 → 0.492 → 0.495 → 0.498 → 0.500 → **0.505** (AQ7, 11-23). Almost all of that climb came from adopting public layers. Our own-idea gains were only the N-1c network LAM sweep (0.488 → 0.490, and 0.492 with LAM 0.35, which came from another team's notebook). More than 40 own-idea probes tied or lost. Every offline bench we built failed to predict LB direction: replay, NP-holdout, C2, rp3, NB4, NPV, XN and IJ1.

### Cited Findings

**Team-best timeline**
- 0.341 (09-26, fork) → 0.417 (10-05, V44 fork) → 0.478 (11-01) → 0.480 (11-03) → 0.481 (EB1/EB2 mass prior, 11-06) → 0.487 (teammate v589 extlib, 11-09) → 0.488 (EH1 = public N-1c) → 0.490 (EH2 LAM 0.40, 11-14) → 0.492 (EL4 LAM 0.35, 11-16) → 0.495 (taeyangg4 fork, 11-19) → 0.498 (AQ1 APRIOR+UNIQ, 11-22) → 0.500 (AQ4 FR-after-P5, 11-23) → 0.500 (AQ6 = AQ4 + NIST-row filter) → **0.505 (AQ7 = AQ6 + NPX + E180X, ref 58755879, 11-23)** — [MEMORY](/Users/md.hamidhosen/.claude/projects/-Users-md-hamidhosen-Documents-Kaggle-Enveda-CASMI-2026---Molecule-ID-From-Mass-Spectra/memory/casmi26-standing-and-findings.md)
- AQ7 matches kozykappa's 0.505 and is the current final-submission candidate (NIST-clean). The user's earlier final picks were EL4 + EL7 (11-18). The 11-19 proposal was to swap in the 0.495 fork — MEMORY (11-18, 11-19, 11-23 entries)

**Own ideas that gained or tied on LB**
- N-1c network LAM curve on v589: 0 0.487 | 0.15 0.487 | 0.25 0.488 | 0.35 0.492 | 0.40 0.490 | 0.50 0.484 | 0.80 0.473 | 1.00 0.472. Sharp peak at 0.35–0.40 — MEMORY 11-14/11-16
- Ties (exactly 0.000):
  - EB1/EB2 mass prior: +0.001
  - EC1 newer-library overlay
  - ED3–ED6 single-knob probes
  - EF1–EF5 (dual-mode guard, LOTUS, promos, extlib 0.825, mass ranks 2-4)
  - EL7 C3 network-delta generation
  - EL9 FRIGID top-3 at ranks 2-4
  - TP12/TP20 (more P5 parents)
  - AP3 LIB_TAU 0.85, AP6 TAU 0.75, AP7 E01b MassBank adduct precursor, AP8 APEX window 20 ppm
  - AQ2 UNIQ off, AQ3 all-adduct network
  - AQ6 NIST filter

  Source: MEMORY

**Own ideas that lost on LB (Δ vs their base)**
- EXP-1a fold-safe FPNet ×5 in the 0.478 engine: 0.441 (−0.037). The ranker is calibrated on fpnet_full1 features — [RESEARCH_REPORT_0481_TO_0537.md](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/experiment/RESEARCH_REPORT_0481_TO_0537.md) §4
- E-A LightGBM isomer reranker (panel +0.085 OOF vs MetFrag-lite) at ranks 2–25: EA1 0.477 (−0.004), EA2 0.475 (−0.006) — same, §4
- EB3 tri-force neural 0.475 (−0.006)
- ED1 replay-tuned 0.469 (−0.012)
- ED2 neural weight 1.0: 0.478 (−0.003)

  Source: same, §8 and §10
- Neural swaps:
  - ED7 NN1 ep80: 0.470 (−0.011)
  - ED8 NN2 blend: 0.451 (−0.030)
  - EG public/v80 0.4/0.6: 0.480; 0.25/0.75: 0.476; v80 only: 0.467
  - EI1–EI3 twin swaps: −0.011 to −0.017
  - EL8b NN5 + library gate (neural 1/1 when lib < 0.9): **0.386 (−0.106)**

  Source: MEMORY 11-09 to 11-17
- EE1–EE4 probes on the zz3 copy: 0.476–0.483 vs 0.487 — MEMORY 11-10
- N-1c structural tweaks:
  - EL6 v2 (pin + vote + 2 rounds; C2 +0.014): 0.488 (−0.004)
  - EL2/EL3 LAM tails: 0.485/0.484

  Source: MEMORY 11-16
- EL10 EA2 ranks 2–25 reranker (rp3 +0.005): 0.490 (−0.002) — MEMORY 11-18
- NL1 network τ 0.5 / K 20 (rp3 +0.0025): 0.494 (−0.001)
- NF1 FR with rank 2 unlocked (rp3 +0.010): 0.487 (**−0.008**)

  Source: MEMORY 11-19
- Library-neighbour generation insert (NB4 bench EV ≈ +0.05):
  - LGA (rank 2): 0.489
  - LGB (gated rank 2): 0.490
  - LGC (rank 3): 0.494

  All below 0.495 — MEMORY 11-20
- APEX probes on 0.495:
  - AP1 TAU .85: 0.488
  - AP2 TAU .90: 0.488
  - AP4 APEX off: 0.488
  - AP5: 0.488

  So the whole APEX gain (+0.007) comes from cosine 0.80–0.85 promotions — MEMORY 11-21

**Benches built, and why each failed calibration**
- Replay RP2–RP4 (MassBank/GNPS, np-examples): leaked by pretrained components; concordance with LB pairs 1/5. RP3 MRR 0.753 / hit25 0.99 — MEMORY 11-08
- NP holdout for the neural scorer: anti-concordant with LB (NP MRR 0.223/0.373/0.468 → LB 0.481/0.470/0.451) — [RESEARCH_REPORT](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/experiment/RESEARCH_REPORT_0481_TO_0537.md) §11
- C2 bench (234 np-examples vs real pool candidates):
  - popularity-biased: truth is the most popular candidate for 156/234; pop alone MRR 0.794
  - matched the LAM trend only up to 0.40
  - wrong for neural and for N-1c v2

  Source: MEMORY 11-14
- rp3 network/FR benches (NB1/NB2): did not transfer. 16 of 80 molecules were mis-keyed, so ~63 were effectively used — MEMORY 11-19
- NPV-C1 / C2 (full 0.495 notebook on np-examples as pseudo-test):
  - C1: MRR 0.942 / top1 0.912 / rec25 0.988 (saturated)
  - C2: inner 0.918 → final 0.851, i.e. every layer lowered MRR, contradicting LB

  Source: MEMORY 11-20
- XN bench (400 extlib structures not in train): baseline 0.571, pre-APEX 0.599, final 0.477. It can only see the cost of APEX — MEMORY 11-21
- IJ1 isomer judge (fold-0 leak-free): it trains fine, but on the real 0.495 lists every rank-1 swap rule loses (e.g. SPEC>0 +18/−103), so it was rejected — MEMORY 11-21
- Critical: the visible `test.parquet` gives 0 APEX hits ≥ 0.80 while the hidden test does give hits, so the visible test ≠ hidden spectra. Any static check on visible data is uninformative — MEMORY 11-21

**Data facts our team established**
- The visible test.parquet is 1,213 enveda-180 train rows, a decoy. The hidden test is ~400 NPs, timsTOF, 157–1,159 Da, 10 adducts — MEMORY (09-26)
- After electron-mass correction, both modes centre near −0.4 ppm, not −1.5 — [TOP3_NOTEBOOK_ANALYSIS.md](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/experiment/TOP3_NOTEBOOK_ANALYSIS.md) §1
- enveda-180 = 1.15M timsTOF spectra / 183k structures. Its structures are not NPs (np_coconut 0, pop 1.4) vs np-examples (np_coconut 1.0, pop 12.8) — MEMORY 11-17. This is the same insight E180X/NPX later monetised.
- Library expansion is dead: MoNA NP libraries add only 124 structures not in train or extlib. GNPS2 NIH-NP Round 2 has 4,810 structures, 99.6% already in train. The extlib (GNPS full) adds 142,527 structures not in train, but only 721 of them are in the pool — MEMORY 11-20/11-21

**Open leads recorded in our files and the forum**
- NP-prior family extensions on top of AQ7: np_pathway / family frequency prior; CV-calibrated NPX weight and rank-1 rule on the 250 examples; a joint NPX + APRIOR + FR ranks 2–25 learner — [761171](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761171)
- Private-split robustness, i.e. final-pick logic: reweight per-class held-out MRR toward Class 3 before picking ([755039](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755039)). Keep both finals reproducible ([748882](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748882))
- Eligible-pipeline line (EXP-1b): retrain the ranker on fold-safe OOF rows and rebuild the pool / PubChem tier with our own scripts. Never completed — [DISCUSSION_ANALYSIS_AND_EXPERIMENTS.md](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/experiment/DISCUSSION_ANALYSIS_AND_EXPERIMENTS.md) §4. The late-November host rulings (Q1) reduce the urgency, but intermediate tables without generation code remain "at your own risk".
- RGEA (leak-free regime-gated evidence aggregation) and the IEEE Access paper are paused. The user said on 11-21 that the paper is not a priority — MEMORY 11-21
- Unexplored resources: Enveda-180 Zenodo release (816 structures not in train) — [743569](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743569); a public "casmi26-e180-not-in-train" dataset listed as a library by Rishabh Bafna — [760347](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/760347); MIST / GLMR / JESTR checkpoints (allowed) — [750330](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330)

### Inferences
- The team's offline benches have a perfect record of failing to predict the LB direction. The only reliable signal has been public LB single-change probes, at ~±0.004 granularity. The remaining budget is ~20 days × 5 submissions. Only cheap single-layer additions on AQ7 are realistic unless a fundamentally new evidence source is found.
- Our own E180X-style finding on 11-17 (enveda-180 is not NP chemistry) was the insight that others monetised for +0.005 (E180X + NPX). Domain-shift priors are where our analysis was right and early.

### Gaps
- No per-class breakdown of our 0.505 exists. We cannot say how much of it comes from C1 vs C2 vs generated C3 hits.
- AQ8 (heliosli 0.508 verbatim with demo weights) built but never submitted. Its real score with demo weights is unknown.

---

## Q5. Oracle ceiling: how often is the correct answer in our candidate lists, and is the gap to 0.554 recall or ranking?

### Takeaway
For C1/C2-like molecules, recall@25 is near-saturated in every bench (96–99%). The C1/C2 loss is ranking, mostly same-formula isomers at rank 1. C3, which the host defines as absent from PubChem and COCONUT, has structurally zero recall in our database pool, since every pool row has a PubChem CID; only generation can reach it. All generation attempts, ours and public, have been ~0 on LB. The gap to 0.554 is therefore either better rank-1 isomer decisions on C1/C2 or real C3 generation hits. The public data cannot separate the two, but simple class arithmetic says top teams either get some C3 right or C3 is a smaller share of public than the 52% estimate.

### Cited Findings

**Recall and coverage numbers (our files)**
- RG1 candidate windows: truth in window 98.8% (TR, 24,000 train 'hold' queries), 100% (T1, np-examples), 99.8% (T2, XN) — MEMORY 11-21 RG1 entry. These queries are pool members by construction, so recall is optimistic.
- NPV-C1 (0.465 inner pipeline, np-example rows removed from train): rec25 0.988, MRR 0.942, top1 0.912. Remaining errors are 13 rank-2 isomers — MEMORY 11-20
- rp3 replay: hit25 0.99; truth in list by plain IK14 for 79/80 — MEMORY 11-08, 11-19
- COCONUT non-train coverage in our pool: 97.5% — MEMORY 11-14
- "All 710,701 pool rows have a PubChem CID → Class 3 (not in PubChem, ~52% of public per discussion) only via generation" — MEMORY 11-21

**Generation recall (C3 proxies)**
- Truth generated from top-K train-library spectral neighbours (36 rules, 1–2 steps) on 234 np-examples: K1 20.5%, K3 38%, K5 44%, K10 50.4% — MEMORY 11-19 (NB3)
- NB4: truth rank among products, top-1 48% / top-3 67%. Class-3 sim insert at rank 2: C3 MRR 0 → 0.114 with C2 0.800 → 0.777 — MEMORY 11-20. On LB, LGA/LGB/LGC were 0.489/0.490/0.494 vs 0.495 (no transfer).
- Test-network anchors: truth generated for 34% of networked molecules; EL7 LB tie — MEMORY 11-16
- blaise yonga: 65 rules, ≤2 steps, 15 analogs. Truth generated 46% (no Tanimoto limit) / 32% (≤0.70) / 16.5% (≤0.55); class-3 MRR 0.080/0.056/0.030 — [753400](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753400) via [notes_part1.md](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/work/discussions/notes_part1.md)

**Ranking-vs-recall decompositions (forum)**
- alex chilton oracle on 249 held-out NPs (C2 condition): shipped 0.7315; with same-formula blockers removed 0.9869. "Same-formula separation is 95.1% of gap" — [742055](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742055) via [notes_part2.md](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/work/discussions/notes_part2.md)
- DancingLumberjack C2 CV (250 NPs, all spectra purged): rank-1 0.580, rank-2-only 0.070, ranks 3–25 0.051, truth in top-25 96%, recall failures 1.6% — [742088](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742088) via notes_part2.md
- Ranking-to-recall headroom ratio ~17:1; 40 of 42 rank-2 blockers have exactly the truth's formula — [DISCUSSION_ANALYSIS_AND_EXPERIMENTS.md](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/experiment/DISCUSSION_ANALYSIS_AND_EXPERIMENTS.md) §3.3
- Pathik failure ledger, n=500 honest-recall split: not in any DB 21.6%, in window but outside top-25 14.8%, ranks 2–25 39.4%, rank 1 23.8%; MRR 0.3448 (0.4420 conditional on in-window) — [752735](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752735) via notes_part1.md
- Marco Pereira: PubChem coverage of answers 90.45% on his evaluation; COCONUT/PubChemLite/ChEBI/LIPID MAPS add 0.1%; "~11% of answers not in PubChem" — [748552](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748552) via notes_part1.md
- heliosli toy model: recall ~78% — [RESEARCH_REPORT](/Users/md.hamidhosen/Documents/Kaggle/Enveda%20CASMI%202026%20-%20Molecule%20ID%20From%20Mass%20Spectra/experiment/RESEARCH_REPORT_0481_TO_0537.md) §1
- Bigger pools: +0.11 local, +0.003 LB — [752735](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752735)
- Popularity: +0.50 MRR on the np-examples split (all with public spectra), +0.075 on LB; answer #1 by popularity for 67% of S1 vs ~0% of S2 — [748524](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748524) via notes_part1.md
- Ceiling opinions: MarvinTMB "analytical ... 0.76, realistic maximum ~0.55" — [746302](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746302)

### Inferences
- **Arithmetic check.** Suppose C3 were 52% of public and scored 0. Then even perfect C1/C2 gives ≤ 0.48, below our 0.505 and well below 0.554. So either (a) C3's share of the public board is lower (score = (1−s)·m: at m ≈ 0.9 for C1/C2, our 0.505 implies s ≲ 0.44 and 0.554 implies s ≲ 0.38), or (b) existing layers already hit some C3 molecules. The P5 tail / Engine-1 generate step and the heliosli FRIGID insert could do this. Bull's 52% was fitted with a pool lacking PubChem, so it likely overstates C3. This is an inference; no source confirms either branch.
- **For C1/C2,** recall is not the bottleneck (≥96% in-window across independent benches). The loss is rank-1 isomer choice: rank-2 isomer errors, popularity-driven leaders, and cross-instrument C1 matches. Every public attempt to change rank 1 with a learned isomer model lost badly on LB (−0.02 to −0.12). The top teams presumably have a much better spectrum ↔ structure isomer discriminator, or a calibrated gate on when to trust it. Our observation that the pipeline's "leaky" rank 1 beats a leak-free judge (IJ1) suggests memorised C1/C2 evidence is already strong, so the remaining errors are hard.
- **For C3,** recall is 0 by construction without generation. Generation recall of 20–50% is achievable offline, but conversion to rank-1 hits is low, and inserting at ranks 2–3 cost C2 on LB. If C3 is concentrated in the private split (speculation, [755039](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755039)), generation's value on private could exceed what public shows.
- **Most likely reading:** the 0.505 → 0.554 gap is mostly ranking on C1/C2 (rank-1 decisions), plus an unknown C3 component. Given the 0.049 gap ≈ 6–12 molecules on public, a team with a stronger isomer discriminator and a modest C3 hit rate could account for it. Neither can be proven from public information.

### Gaps
- There is no oracle measurement on the real hidden test. The visible test is a decoy and the hidden spectra differ (APEX 0 hits on visible vs hits on hidden). All recall numbers are proxies: np-examples, pool-member panels, held-out library structures.
- We have no measurement of recall@25 for our actual AQ7 lists on a C3-like (neighbour-purged) panel. Yohann Roux recommends this harder protocol ([756504](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/756504)); none of our benches used it.
- Local scorer scripts (e.g. `work/npv/score_local.py`) could compute recall@25 from saved NPV/XN answer files. They were not run here, because of the read-only constraint and the user's no-run rule.
