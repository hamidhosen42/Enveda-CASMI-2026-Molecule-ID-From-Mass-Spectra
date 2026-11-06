# CASMI26 forum notes — part1.md (most recently active half, posts 2026-09-14 .. 2026-11-03)

Source: work/discussions/part1.md (2,337 lines, read fully). Citation format: [topic id, author].
Host accounts: David Healey (HOST), Marie Killian (host staff answering on behalf of hosts), inversion (Kaggle ADMIN).
Everything below that is not a host quote is participant-reported and unverified unless stated.
Dates mentioned in-thread: team-merge deadline Dec 7, final submission Dec 14 [741359, TICY comment; 750572, yves mouaha] (participant-stated, not host).

---------------------------------------------------------------------------------------------------
## 1. Official / host statements and rule clarifications
---------------------------------------------------------------------------------------------------

### 1.1 NIST and NIST-derived content — forbidden
- "I'm sorry, the NIST dataset is not permitted for solutions, any solution using or trained on NIST will be disqualified. It is not freely available and its license has restrictions on redistribution of itself or derivatives, including model weights." [744470, David Healey, 2026-09-29]
- "NIST is not permitted, as it is not open or freely available and the data including derivatives such as model weights cannot be redistributed." [750330, David Healey, HOST post 2026-10-17]
- Criterion = gradients, not corpus listing: "If the model weights aren't a derivative of NIST then they are not in violation of the nist license so should be fine." [748799, David Healey]; "The relevant question is whether NIST-derived data was used to train the weights." [749217, Marie Killian]
- MassSpecGym checkpoints: "Only checkpoints whose training data excludes NIST-derived spectra are allowed (except for the previously approved exception for GNPS-NIST14-MATCHES)." [749217, Marie Killian]
- GNPS-NIST14-MATCHES exception: "Yes, specifically GNPS-NIST14-MATCHES is allowed ... Allowed for library matching and training. However, I believe NIST would consider any newly created such datasets to be derivatives and in violation of their license." [745832, David Healey]. General version: "if it was on GNPS well before the competition started (say, 6 months), and hasn't been taken down, its fair game." [745832, David Healey]
- GNPS/MassBank/MoNA releases: "can generally be used as distributed. However, competitors should avoid using data known to violate applicable licensing requirements, including restrictions on NIST-derived data." [749217, Marie Killian]
- Explicitly confirmed allowed (NIST criterion): DreaMS ssl_model.ckpt (Zenodo 10997887), GLACIER official MassSpecGym checkpoint, ICEBERG official MassSpecGym checkpoints (gen and inten_contr): "Yes, all of those are allowed." [749217, Marie Killian, 2026-10-16]
- SIRIUS / CSI:FingerID: "correct, not allowed" [751373, David Healey]
- MassSpecGym supplement NIST-assisted filtering question asked but NOT answered in this half [744470, Chen Ken].

### 1.2 Non-commercial / open data
- "We've ... decided to remove the restriction on noncommercial license open source data (for example, CC-BY-NC) ... from here on, solutions can use external data that is open sourced with noncommercial provisions." "External data that is not open source, is not freely available to all, or is proprietary remains against the rules." [750330, David Healey, 2026-10-17]
- Welcome post edited 17 Oct to strike "commercial use or"; remaining constraint: no licences that prohibit redistribution; "any external data used must be free to use, publicly available and equally accessible to all participants." [741359, David Healey]
- "train.parquet should be considered open source ... any datasets that are only noncommercial by inheriting from train.parquet are fine to use." [745072, David Healey]; "any model trained on it is fine, redistributed artifacts are fine." [745841, David Healey]
- Not limited to named list: "Competitors are not limited to the external datasets that have been explicitly approved by name. Other publicly available datasets may be used, provided they comply ..." [748552, Marie Killian]
- Named allowed: GLACIER/ICEBERG, DreaMS, ChEBI/LIPID MAPS [745841, David Healey]; NPAtlas and HMDB [745072, Marie Killian]; LOTUS and NPAtlas as structure sources [748882, Marie Killian]; PubChemLite [751373, David Healey]; DiffMS (HMDB-pretrained) and DualLGD weights "allowed" [750252, Marie Killian]; MS2DeepScore 2.0 / FIORA-OS type models trained only on public libraries "allowed" [751373]; chemical language / graph models pretrained on PubChem structures "allowed" [751373]; MIST checkpoints Zenodo 23303289 (MIT, MassSpecGym; "aug" uses GLACIER-MSG sims) "yes allowed" [751373, David Healey]; FRIGID official checkpoints (Zenodo 19685145, CC BY-NC) allowed "with a reference to the authors' public training code and data" [746430 and 748882, Marie Killian]; FRIGID third-party mirrors (MS-GPT) only if training code/data available [746430, Marie Killian]; TabPFN v2 and 2.5+ eligible [748882, Marie Killian]; CC-BY-NC-SA datasets "should be fine" [748363, David Healey]; MassSpecGym/MoNA/GNPS-cleaned trained models and models trained on train.parquet released with solution "all fine" [748357, David Healey]; Enveda-180 Zenodo release fine [748270 table citing 745148].
- PubChem: candidate structures yes; "PubChem-derived statistics are permitted as ranking features"; uploading as Kaggle dataset OK, "does not need to be public during the competition" but must be included with a prize-eligible solution; ground truths possibly in PubChem — "No. PubChem is an allowed resource." [749209, Marie Killian]. CID-PMID, CID-Patent, CID-SID counts allowed [748882; 750461, Marie Killian]; "Per compound counts calculated from publicly available PubChem data are permitted. Any information gathered by following references in PubChem would depend on the licensing of that particular source." [748882, Marie Killian]
- ICEBERG PubChem atlas (iceberg-ms.mit.edu, 91.4M predicted spectra from NIST'23-trained ICEBERG, NIST'23 structures excluded): "The first reading applies. The atlas spectra are model outputs publicly offered by the authors and can be used." [745134, Marie Killian, 10-14]. Can ship as private Kaggle Dataset "provided you include the code used to retrieve and process them"; membership list (IK14) "can be used"; regeneration with MSG weights "not necessary" [745134, Marie Killian, 10-28]. OPEN/unanswered: whether this survives the 10-30 "models generating intermediates" rule [745134, QuantQT 11-01] and whether atlas spectra may be used as training/teacher data [745134, WEI ZIHE12 10-30]. Treat atlas-as-training as risky.
- Candidate lists from another model: "If you are using candidate lists from another pretrained model, but the model weights themselves were not used to generate those lists, then if the candidate list falls within the regulations for permitted data, that candidate list can be used." [749397, Marie Killian]
- Candidate-formula as model input: "using molecular formulas for candidate structures as inputs to an eligible pretrained model is permitted." [745832, Marie Killian]
- Newer source versions: "You are welcome to use more recent updates of the data sources used in train.parquet." [750684, Marie Killian]

### 1.3 Reproducibility of weights / intermediates (the critical one for us)
- "the requirement applies to all weights, including competitor released weights trained on train.parquet. You need to have access to the original training code to include weights in your solution." [750612, Marie Killian, 10-19]
- "A team cannot use shared weights without the original training code. Alternatively, teams may retrain equivalent models themselves using permitted data and provide their own training code." [745072, Marie Killian to kowero, 10-14]
- Specifically on ahmedberatozer/casmi26-fpnet-full1 and prvsiyan/casmi26-ranker-features: "Without the original training code, these components are not eligible. But if you retrain equivalent models with your own published code and permitted data, that would satisfy the rule." [745072, Marie Killian, 10-27]
- v3 weights: "The winner's package would need to include the training script that reproduces the v3 weights." [745072, Marie Killian, 10-27]
- Third-party fine-tunes (e.g. DreaMS fine-tune without recipe): "would not be permitted." [749217, Marie Killian, 10-16]; fine-tuned DreaMS shared without fine-tuning code: "No, a team cannot use the fine-tuned weights unless they can provide the original training code and access to the permitted data" [748882, Marie Killian to Jusamonix, 10-14]
- Citing/linking not enough: "For pretrained model weights, citing or linking the weights alone is not sufficient." [742265, Marie Killian]
- Intermediates: "We need the code that generates the intermediates as well" [751373, David Healey]; bit-for-bit not required: "its sufficient to just make sure the code and permitted data are there ... we would ask that you provide a version number or download date" [751373, David Healey, 10-26]
- Candidate tables modified from the original download: "you should provide code to document the steps taken." [748882, Marie Killian, 10-27]
- Pre-built datasets (most recent general rule): "As any external data, pre-built datasets are fine to use as long as they are free and openly accessible and they were not trained on or built from proprietary data. If its found that the models that generate those intermediates were using impermissible data, then the solutions can be disqualified." [753662, David Healey, 10-30]. Participants note this seems to conflict with the stricter weights rulings; follow-ups (weights-only datasets, partial code releases, megayak/prvsiyan ranker rows) are UNANSWERED as of 11-03 [753662 ONO RYOSUKE, Marco Pereira; 753900 Shishir Adhikari; 754292, 754574, 754610, 754732, 753775, 753502 all unanswered].
- Original author publishing code later suffices: "If the original training code and permissible training data is available for full reproducibility by the end of the competition, yes, those weights would be allowed." [748882, Marie Killian, 10-21]; author-published code (e.g. public notebook) sufficient even if not bit-identical: "2. Yes, that is sufficient." [748882, Marie Killian to LeeDongHyuk, 10-27]
- Participant report: prvsiyan released original training scripts for fp-models-v2 and builder for casmi26-ranker-features on Oct 31, "while noting that some original input versions and paths no longer exist" [753662, ONO RYOSUKE] — sufficiency not ruled on.
- Penalty: "We reserve the right to remove submissions that are not reproducible from the leaderboard, regardless of ranking, which would affect the final leaderboard and medal eligibility." [752541 David Healey 10-26; 748882 Marie Killian 10-27]; leaderboard re-ranked after removals: "Yes, the leaderboard would be updated accordingly." [748882, Marie Killian]
- Scope: "We reserve the right to check any and all submissions." [748882]; earlier: "I believe the compliance check only applies to the selected submissions" [748065, David Healey]. Earlier non-reproducible submissions "will not be eligible to win but will not disqualify your future submissions", unless "evidence that a team is knowingly using ineligible data and/or weights on unselected submissions" [748882, 745841, Marie Killian]. Unanswered: one-of-two-selections-reproducible case [753502].
- Participants' practical view: compliance historically checked only for prize (sometimes gold) [752541, PC Jimmmy; greySnow re LEAP]. Not official.
- Pretrained-model releases (MSG GLACIER/ICEBERG, DreaMS): sufficient to deliver checkpoint + reference to authors' training code/data + own fine-tune/inference code; no need to re-run pretraining [748882, Marie Killian]. 2.5.a.3 covers permitted pretrained weights at inference, reproducibility still required [749397, Marie Killian].
- Code inside public Kaggle datasets usable if from permissible sources and licence-compliant [748882, 742265, Marie Killian].
- Private datasets for preprocessed external data: fine during competition [749799, PC Jimmmy (participant); 749209, Marie Killian (host)].

### 1.4 Inference-time / test usage
- "Yes, automated, unsupervised processing across test spectra at inference time is allowed." [752297, Marie Killian]; same "yes its allowed" [751373, David Healey]. Example cited: clustering test spectra, letting a confident test ID inform similar test molecules.
- Test-time weight/embedding updates on test spectra: asked, UNANSWERED [748882, WEI ZIHE12 10-30].
- EnvedaDark (Enveda's set of NPs absent from DBs) allowed? UNANSWERED [754732].
- BMDMS-NP (2,739 plant NPs, ~289k spectra, no data licence) — UNANSWERED [748882, WEI ZIHE12].

### 1.5 Scorer and environment facts
- "The live scorer uses first-match MRR and is identical to the published scorer (casmi-mean-reciprocal-rank v13). Adding valid, distinct guesses after an unchanged rank-1 guess will not lower that row's MRR score, provided the submission passes validation and is scored successfully." [748882, Marie Killian]. Also v13 confirmed [742265].
- Metric: guesses canonicalised (stereo removed, tautomer-canonical InChIKey first block), loop stops at first match [748029, Aryan Awasthi reading metric source]. Note a participant cites "v14" [748029, Antriksh Arya]; host says v13.
- Rejection rules: missing molecule_id/smiles column, empty, nulls, repeated molecule_id, >25 guesses [745072, Shehab Alshehabi quoting competition page].
- Electron-mass correction: "applied only to the hidden test set (not the Enveda-180 data in train.parquet or the Enveda-180 Zenodo release). To apply the same correction to those datasets, subtract 0.000548 Da from positive-mode m/z values." [748882, Marie Killian]
- Rerun: "All notebooks that were submitted before the update to the metric and the hidden test set have been rescored." [749430, inversion ADMIN, 10-14]. RemoveStereochemistry metric fix mentioned [748552, Marco Pereira].
- P100 sunset: "The P100s have been sunsetted." [742265, Marie Killian]
- Environment: unpinned copy of a 0.441 notebook on Python 3.13 image scored 0.427; pinned copy 0.441 — "Pin to original environment" [749908, Aryan Awasthi]. (Relevant: Kaggle image is now Py3.13.)
- Failing assert in last cell -> Kaggle silently scores the previous submission.csv; hidden test size differs from visible 400 — never hard-code 400 [749412, Antriksh Arya].
- GPU stages in public pipelines are not bit-reproducible; identical code 0.437 vs 0.440 [748029, Aryan Awasthi].

### 1.6 Test/LB facts from hosts
- Class categories: "We will not release the information about class categories. Note that these categories were used to describe the test set and in no way impact scores." [750684, Marie Killian]
- "participants should expect members of all three classes in both sets." (split details not revealed) [748882, Marie Killian]
- "By definition, class 3 structures are not in PubChem at all and must be predicted de novo." [748552, Marie Killian]
- Public/private 31%/69% (participants' statement, consistent across threads) [755039, k256.dev; 748882 WEI ZIHE12].

---------------------------------------------------------------------------------------------------
## 2. Techniques reported as helping (numbers, baseline, credibility)
---------------------------------------------------------------------------------------------------

Credibility scale: A = offline paired CV with stated n + LB agreement; B = LB-only on ≥2 bases or probe-based; C = single LB delta ≤ 1 molecule (noise); D = anecdote.

2.1 Forward-model coverage (ICEBERG/GLACIER evidence on more molecules) — biggest repeatable step in leader lineage: "+0.008 each" from "giving the ICEBERG/GLACIER simulators evidence on more molecules (N1A proxies, the N1 challenger)". Second-hand from dariushafshar's 481-version public-chain table [752356, Aryan Awasthi]. Credibility B (multiple LB steps, but second-hand; 0.008 ≈ 1 molecule each). Caveat: Bull found ICEBERG rerank +0.02 on class 2 overall but "about 0 when measured only on structures not in MassSpecGym" [748524, Bull] — i.e. part of simulator value may be memorisation on MSG structures.

2.2 PubChem promotion thresholds: "+0.006 once" [752356, Aryan Awasthi citing dariushafshar]; 0.446+ notebooks vs 0.443 differ by "a lower PubChem promotion threshold (rel > 150), a metric-identity-exact engine-2 rank-2 insert, and the CC-BY ChEBI/LMSD candidate set" [749908, Aryan Awasthi]. Credibility B/C.

2.3 Engine-2 top-1 inserted at rank 2 when it disagrees with final #1 (dedupe by metric key): E006 0.440→0.442, v7c 0.441→0.443 [749412, Antriksh Arya]. Masked probe: on disagreements final wins ~13:3; swapping engine-2 to rank 1 scored 0.403. Engine-1 top-1 at rank 3: neutral. Credibility B (two bases, probe-backed, mechanism can't lose rank-1 hits). Likely already in v4-lineage (we should check).

2.4 Candidate-level PubChem gate + features-frozen generation ("genfix") on 0.464 base: 0.465 (+0.001, both changes together) [752356, Aryan Awasthi]. Genfix: keep engine-1 run frozen, second wider generation (20 parents × 100/parent, 500 total), insert only new structures at first-run score minus δ=2. On "thin class-1" bench ungated gen20 pushed correct answer off rank 1 in 18/270 (6.7%), genfix 0/270. Ungated gen20 cost −0.010 on LB. Credibility C for gain (+0.001), but useful safety check: list-relative features (ranks, z-scores, gap-to-best, softmax, formula share) reshuffle top-5 in ~half of molecules when new candidates are added.

2.5 Fragment-explanation features as relative ranker features: explained intensity of 1–2 bond cuts (±2 H, 10 ppm), as gap-to-best within molecule, was single most important ranker feature: no-public-spectra split S2 0.502→0.627; analog features → 0.660. On LB the same steps were "+0.03 to +0.04" [748524 and 749251, Aryan Awasthi]. Base was his own independent engine (~0.27 LB alone), not the v4 lineage. Credibility B for direction (direction matched every time, size never). Also: "ranking with a different model than the ranker was trained on cost me ~0.02 LB" [749251].

2.6 Independent engine via RRF (own spectrum→FP MLP + ranker over PubChem/COCONUT), metric-identity RRF with source top-1 protected: 0.437→0.438 [749251, 748029, Aryan Awasthi]. Credibility C (+1 molecule at most). Pathik: FP ranker standalone 0.1475→0.1847 but fused paired +0.0017 (t=0.36) [752735, Pathik Patel].

2.7 Fingerprint ranker added: +0.0093 local (t=2.41), +0.019 LB [752735, Pathik Patel] — base 0.28–0.30 (weak pipeline). Credibility C for us.

2.8 Generation from analogs (MC isomer rewiring from same-formula known structures, FPNet-like FP scoring): +0.006 to +0.011 local, "no visible change on the LB" [755089, Toshiko Miyake]. Engine-1's generator could produce correct structure for 100/130 DB-absent molecules given suitable parents, default uses 6 nearest parents; testing 12/20/30 (no results reported) [750241, Kino Lutor]. Only 7/130 at rank 1. Credibility: generation potential only.

2.9 Class-3 lever "consistent tiny leaderboard gains" +0.003–0.004, hoped next +0.007–0.010, method undisclosed [751300, Tra Crew]. Credibility D.

2.10 Pinning Docker environment (Py3.12 + matching RDKit): copy 0.427 vs pinned 0.441 [749908, Aryan Awasthi]. Credibility B (direct comparison; mechanism plausible). HIGH relevance to us on Py3.13.

2.11 Mock scorer from held-out train molecules, calibrated against own submissions; "predict exactly the last 15 or so submission scores" [751356, Tra Crew]. Credibility D (claimed, no details).

2.12 Class-weighted local validation: weight per-class local MRR by fitted shares (28/20/52); first such estimate 0.334 vs LB 0.322 [748524, Bull]. Credibility B (one check). Pool = COCONUT + train only (no PubChem).

---------------------------------------------------------------------------------------------------
## 3. Negative results (did NOT help)
---------------------------------------------------------------------------------------------------

3.1 Engine-2 max_depth 6→7 on 0.464 base: 0.456 (−0.008); had given +0.003/+0.004 on older bases [752356, Aryan Awasthi].
3.2 Ungated gen20 (wider generation feeding list-relative features): −0.010 LB [752356, Aryan Awasthi].
3.3 ~20 other tweaks in the leader lineage (gate thresholds, a sixth slot, LOTUS and popularity weights): flat [752356 citing dariushafshar].
3.4 Engine-2 top-1 swapped to rank 1: 0.403 vs 0.440 [749412, Antriksh Arya]. Engine-1 top-1 at rank 3: neutral 0.442.
3.5 Inserting PubChem candidates at fixed ranks (5th, 10th…): +0.01–0.02 local, LB 0.295→0.288 [748524, Bull] — "there appear to be almost none" PubChem-only test molecules (in his framing; note Bull's pool has no PubChem). Caution: with PubChem channel already in our pipeline this conclusion may not transfer.
3.6 Rule-based biotransformation (65 rules, ≤2 steps, 15 spectral analogs) for class 3: truth generated 46% (no Tanimoto limit) / 32% (≤0.70) / 16.5% (≤0.55); class-3 MRR 0.080/0.056/0.030 at penalty 20; costs 0.004–0.011 on in-pool molecules; expected net +0.004 to +0.010 if 20% class 3 — not used [753400, blaise yonga]. n=248 NP panel.
3.7 MC graph generation for class 3: local +0.006–0.011, LB no visible change [755089, Toshiko Miyake]. GFN2-xTB stability is NOT a discriminator: median ΔE generated +1.7, registered 0.0, correct −2.7 kcal/mol (SD 19–24); generated structures ranked above the truth were less stable than truth only 55–56% of time; ΔE>20 removes 17.0% generated vs 15.1% registered. 250 held-out NPs, 5.5 h CPU for 3,689 structures. Hypothesis (untested): biosynthetic reachability is the filter.
3.8 Huge pool expansion (97M structures): +0.1129 local (t=8.25), +0.003 LB [752735, Pathik Patel].
3.9 Larger ranker with higher fusion weight: +0.0111 local (t=1.74), −0.011 LB [752735, Pathik Patel].
3.10 Popularity prior: +0.50 MRR on S1 (enveda-np-examples, all have public spectra) but only +0.075 on LB; answer #1 by popularity for 67% of S1 vs ~0% of S2 (enveda-180 no-public-spectra) [748524, Aryan Awasthi].
3.11 ICEBERG re-rank: +0.02 class 2 overall, ~0 on structures not in MassSpecGym [748524, Bull].
3.12 LambdaRank + fragmentation on structure-disjoint CV +0.14 MRR → LB +0.03–0.04 [749251, Aryan Awasthi].
3.13 Approved structure sources beyond PubChem add ~nothing: union of COCONUT/PubChemLite/ChEBI/LIPID MAPS adds 2/2,000 truths (0.1%) vs PubChem alone (coverage 90.55% vs 90.45%); LOTUS v11 +0.0435%, NP Atlas +0.0007% on train+visible ruler [748552, Marco Pereira]. ~11% of answers (his eval) not in PubChem.
3.14 E007-lineage tweaks stuck at 0.440: tautomer dedupe, 80-candidate fusion window, LambdaRank for engine-2 classifier (only 12% blend weight), simulator fallback, slot filling, fragment explanations with 300 s budget (161/400 left unscored) — no LB change [749251, Kino Lutor].
3.15 Leak cleanup (self-Tanimoto=1.0 via FAISS on train index; spec_bank contamination) dropped LB 0.133→0.094 [750491, Manuel lasarte León] — author speculates public test overlaps train structures (unverified; changes were confounded with multi-adduct support).
3.16 "Most of our small improvements on top of strong pipelines ended up slightly worse than the untouched version." [749908, Aryan Awasthi]
3.17 Appended valid ranks 2–25 lowered score 0.426→0.388–0.397 — resolved as the user's own bug (answers moved down / not append) [748029, Antriksh Arya / Aryan Awasthi]. Lesson: always assert old rank-1 unchanged.
3.18 Fingerprint representation not bottleneck: only 11.8% of in-window targets have a bit-identical Morgan-2048 decoy; median nearest-decoy Tanimoto 0.698 [752735, Pathik Patel].
3.19 "Class 3 scores CV LB reflection: 0.0043 class 3" [753363, Ace] — single-line, unclear meaning (probably class-3 MRR ≈ 0.004).

---------------------------------------------------------------------------------------------------
## 4. Data / test insights
---------------------------------------------------------------------------------------------------

4.1 Class mix estimates (public LB):
- Bull, fitted from LB scores of several submissions with class-simulated CV: Class 1 ~28%, Class 2 ~20%, Class 3 ~52% [748524, Bull]. Pool = COCONUT+train (no PubChem). Fit method (fixed per-class MRR vs joint) not stated.
- Aryan Awasthi's cosine-only estimate: class 1 ~16% (no adduct control) [748524].
- "almost half of it are novel architectures", ~132 public molecules [748029, Antriksh Arya]; "most of the hidden test seems to be novel molecules" [749251, Aryan Awasthi]. All derived, not host-confirmed.
- Marco Pereira's measurement: truth in PubChem formula bucket 89.85% of time on his eval (train-derived; not test) [748552].
- Implication for us (inference, not stated by anyone): if class 3 ≈ 50% of public and essentially scores ~0, ceiling for DB-retrieval pipelines ≈ 0.5 on public; 0.525 top suggests some class-3 hits or near-perfect classes 1/2.

4.2 Private-test meta speculation: class 3 may be concentrated in private (Enveda's business = novel NPs; 31:69 split non-round) — explicitly "idle speculation" [755039, k256.dev]. Host only said all three classes in both sets [748882].

4.3 LB granularity and noise:
- ~125 public molecules: rank 2→1 = 0.004; miss→rank 1 ≈ 0.008 [753525, Harshit Kumar; 748524, Bull; 752356 "one molecule at rank 1 is worth about +0.0076" ⇒ ~131 molecules].
- SE of mean MRR ≈ 0.04 on 125, 0.023 on 400 (modelled); with 85% agreement a zero-gain change looks +0.005 better ~40% of the time [753525, Harshit Kumar].
- Simulation: q=0.10 changed molecules → SE public 0.014, P(public ≥ +0.005 | no gain) 0.34; best-of-7 zero-gain variants shows +0.019 public, 0 private; a real +0.005 shows as loss 31% of the time on public, 27% on private; paired offline comparison on 600 held-out molecules SE ~0.0065 [753511, Akhil nath reddy]. Udam Liyanage reported ~0.016 SE (topic 743254, not in this half).
- LB shape 2026-10-28: 4,235 teams; 273 at exactly 0.472, 176 at 0.464, 619 within 0.466–0.4725, 16 above 0.48 [753525]. 258 tied at 0.472 [753511]. 4,639 ranked teams on 11-03; 0 competition GMs in top 100; first GM team at rank 198 [755373, Zhenyu Zhang]. A fork at .479 mentioned [755319, dauriel]; gold ≈ 0.471 around 10-24 [752356].
- Seed variance: changing only seed moved class-2 MRR ~0.02 in Bull's CV; single-draw class-sim ±0.01 [748524].

4.4 Adduct / mass facts:
- 10 adduct types appear in test [748524, Bull; 753724, Rishav Yadav "all 10 competition adduct mass offsets"].
- Electron-mass correction only in hidden test: subtract 0.000548 Da from positive-mode m/z in train Enveda-180 rows to match [748882, host].
- ~40k train rows with systematic adduct mislabeling due to adduct-standardisation error (claimed, details not given) [741359, Amirah Alimi]. Unverified.
- Hidden test molecule count differs from visible dummy 400 [749412, Antriksh Arya].
- collision_energy_ev semantics on timsTOF (ramped vs nominal; list = merged acquisitions?) asked, UNANSWERED [753419].

4.5 Validation construction findings:
- Bull's split: 1,250 held-out structures (250 enveda-np-examples, 600 NP-library structures in COCONUT not in MSG, 400 not in COCONUT); class-sim by removal (C1 remove truth spectra in drawn library; C2 remove all truth spectra; C3 remove spectra and candidates with Tanimoto ≥0.7 to truth); 5 draws per structure; spectra-per-molecule matched to test; bootstrap over structures; evaluate MSG-trained models only on non-MSG structures [748524, Bull]. Initial local estimate 0.16 higher than LB.
- Aryan: S1 = 250 enveda-np-examples, S2 = 490 enveda-180 structures with no public spectra (class-2-like); answer reachable only via PubChem (~5k–10k candidates); accept change only if it helps S2 [748524].
- Jake: class-sim by masking spectra (type 2) / masking molecule entirely (type 3) [751356].
- Pathik: honest-recall split (target only in window if external DB has it); failure ledger n=500: not in any DB 21.6%, in window but outside top 25 14.8%, ranked 2–25 39.4%, rank 1 23.8%; MRR 0.3448 overall, 0.4420 conditional on in-window; spectrum-blind control floor 0.074 (36-cand pool) / 0.035 (3,908-cand pool) [752735]. Verify blind controls have non-zero coverage.
- Marco Pereira: visible test rows ARE training rows; replaying own submission scored "0.99" on visible split vs 0.41 LB [752846] (post truncated in dump).

---------------------------------------------------------------------------------------------------
## 5. New public resources mentioned
---------------------------------------------------------------------------------------------------

| Resource | Where | Licence / eligibility |
|---|---|---|
| Harmonized GNPS + MassSpecGym MS/MS (top128), 443,905 spectra / 45,007 SMILES; Cappelletti | zenodo.org/records/20042904 (DOI 10.5281/zenodo.20042904, md5 e2b792e384a9c9f577b17daad6c4247d) | CC BY 4.0; open public libs — likely fine, but contains GNPS (incl. GNPS-NIST14-MATCHES allowed) [754574, Stefan Dinu] |
| CASMI26 PubChem Popularity Prior (doc counts, depositor-group flags, with build_*.py scripts, manifests) | kaggle.com/datasets/dmitriigluzdov/casmi26-pubchem-popularity-prior | build code published → meets intermediates rule per declarant [754574]; PubChem counts allowed [748882] |
| CASMI 2026 Candidate Database: ~18M structures (COCONUT 2.0 460k + PubChem 100–1200 Da, 8–75 heavy atoms), IK14-deduped; + 20M retrieval notebook | kaggle.com/datasets/rishavae/casmi-2026-candidate-database ; kaggle.com/code/rishavae/casmi-2026-20m-candidate-retrieval-baseline | PubChem/COCONUT allowed; build code not stated [753724, Rishav Yadav] |
| COCONUT 436k with Morgan-2048 + MACCS (no pickle) | kaggle.com/datasets/aryanawasthiteykik/casmi26-coconut-morgan-maccs-fingerprints | derived from prvsiyan COCONUT candidates [748540] |
| Spectrum→fingerprint MLP | kaggle.com/datasets/aryanawasthiteykik/casmi26-spectrum-to-fingerprint-mlp ; write-up kaggle.com/code/aryanawasthiteykik/casmi26-gpu-fingerprint-fragmentation-ranker | independent engine ~0.272 LB alone; training-code status unclear [748540, 749251] |
| MIST checkpoints (MIT; MassSpecGym; "aug" uses GLACIER-MSG sims) | Zenodo 23303289 (released Oct 20) | host: "yes allowed" [751373] |
| FRIGID (MIST encoder + diffusion decoder, formula-conditioned) | github.com/coleygroup/FRIGID; Zenodo 19685145 | CC BY-NC weights, allowed with reference to training code/data [746430]. NGBoost token-length predictor missing from release [750401, Zorojuro] |
| DiffMS (MIT, HMDB-pretrained decoder) | Zenodo 15122968; MIST encoder reproducibility issue GitHub #27 | allowed [750252]; reproducibility caveat [750444] |
| DualLGD (CC BY 4.0) | Zenodo 20281201 | allowed [750252] |
| MS-GPT mirror of MIST encoders | github.com/VIKI623/MS-GPT | only if reproducible [746430] |
| DreaMS SSL backbone | Zenodo 10997887 (ssl_model.ckpt) | allowed; do NOT use released fine-tuned heads (some NIST20) [748799, 749217] |
| ICEBERG PubChem atlas (91.4M predicted spectra) | iceberg-ms.mit.edu | usable as library; ship with retrieval code; training-on-it unanswered [745134] |
| MS2DeepScore 2.0, FIORA-OS | — | allowed category [751373] |
| PubChemLite | — | allowed [751373] |
| LOTUS v11, NP Atlas, HMDB, ChEBI, LIPID MAPS | — | allowed; marginal coverage over PubChem ≈ 0 [748552] |
| BMDMS-NP (2,739 plant NPs, ~289k spectra) | github.com/chalbori/bmdms-np ; doi 10.1016/j.phytochem.2020.112427 | code AGPL-3.0, data licence unstated; eligibility UNANSWERED [748882] |
| EnvedaDark (Enveda NPs absent from DBs) | — | eligibility UNANSWERED; poster prefers to avoid if test overlap [754732] |
| TabPFN v2 / 2.5+ | — | allowed with reference [748882] |
| Training-data explorer notebook | kaggle.com/code/norimasayamamoto/casmi26-training-molecule-explorer | train-only EDA [754140] |
| LB noise notebooks | kaggle.com/code/harshitsama/casmi-2026-leaderboard-noise-check [753525]; code in [753511] | — |
| Engine-2 rank-2 insert notebook | kaggle.com/code/antriksharya/casmi26-v7c-e2rank2-0-443 | [749412] |
| Reproduction guide of 0.465 | kaggle.com/code/cosmorin/casmi26-how-to-reproduce-a-0-465-public-score | [752498] |
| Shared assets with disputed provenance | megayak/casmi26-simulated-ranker-rows (CC0, no gen code for sim_rank_rows_nofp.npz); prvsiyan/casmi26-ranker-features (CC-BY-NC-SA; builder released Oct 31 partially); prvsiyan/casmi26-fp-models-v2 (training scripts released Oct 31, partial); ahmedberatozer/casmi26-fpnet-full1, -v4b-models, -v3-models, -v2-pool, -pubchem-tier, -iceberg, -glacier (training/build scripts NOT published per posters); dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets (byte-identical copies of the prvsiyan/megayak sets), dmitriigluzdov/casmi26-natural-product-knowledge-table (751 external MassBank/MoNA/GNPS spectra, harmonisation code requested) | fpnet-full1 + prvsiyan ranker-features explicitly "not eligible" without original training code [745072, Marie Killian 10-27] |

---------------------------------------------------------------------------------------------------
## 6. Experiment ideas for us (ranked by (gain × credibility) / effort)
---------------------------------------------------------------------------------------------------

Context: our best public 0.478 (#1 0.525). Pipeline = ahmedberatozer v4 engine: fpnet_full1 FPNet + LightGBM ranker + 710k pool + PubChem channel + popularity prior + ICEBERG/GLACIER + two-ranker engine 2 + RRF. Kaggle image now Py3.13.

### R0 (do first, not a score gain but a survival requirement): reproducibility audit of every asset in our two final selections
- What: list each weight/intermediate we load (fpnet_full1, v4b ranker weights, engine-2 rankers, prvsiyan ranker-features, megayak sim rows, pubchem-tier, v2-pool, ICEBERG/GLACIER packages). For each mark: training/generation code public? (host: fpnet-full1 and prvsiyan ranker-features "not eligible" without original training code [745072, 10-27]; removal from LB "regardless of ranking" [752541]).
- Then: retrain FPNet and the LightGBM/engine-2 rankers ourselves from train.parquet with our own published code ("retrain equivalent models with your own published code and permitted data, that would satisfy the rule" [745072]); rebuild pool/PubChem tier with our script + download date [751373]. ICEBERG/GLACIER MSG official checkpoints are fine with reference [748882, 749217].
- Expected effect: 0 to −0.01 public (retrained ≠ original), but avoids losing medal entirely. Keep one selection fully reproducible at minimum.
- Validate: held-out paired CV (retrained vs original FPNet) + one LB submission; target |Δ| ≤ 0.005.
- Risk: retrained FPNet slightly weaker; compute time. Note the 10-30 "pre-built datasets are fine" answer [753662] is ambiguous and may loosen this for frozen rows, but NOT for weights — don't rely on it.

### R1 Pin/verify environment on Py3.13 (cheap, credibility B)
- What: confirm our notebook scores identically pinned vs latest image; if not, pin (copy docker_image) or fix RDKit/LightGBM version drift (tautomer canonicaliser differences directly change the metric key).
- Expected: recover up to ~0.014 if drift exists (0.427 vs 0.441 case [749908]).
- Validate: diff submission.csv from pinned vs unpinned runs on visible 400; count changed rank-1.
- Risk: none; pinned images may be deprecated later.

### R2 Forward-model coverage: give ICEBERG/GLACIER scores to more candidates/molecules (credibility B, +0.008 per step in lineage)
- What: measure fraction of test molecules / top-K candidates lacking finite ICEBERG/GLACIER scores (budget/time-outs, adduct unsupported, candidate cap); extend coverage (more candidates per molecule, proxies for unsupported adducts, ICEBERG fallback where GLACIER missing [749251]); use 9 h budget.
- Expected: +0.005–0.015 public if coverage gaps exist (reported "+0.008 each" [752356]).
- Validate: coverage stats on visible 400; CV only on structures NOT in MassSpecGym (Bull: ICEBERG gain vanishes on non-MSG structures [748524]).
- Risk: runtime; memorisation-driven gains may not carry to private if private is more class 3.

### R3 Engine-2 top-1 at rank 2 / metric-exact rank-2 insert (credibility B, trivial effort)
- What: check whether our fusion already enforces it; if not, append cell: where engine-2 top-1 ≠ final #1, insert at rank 2 deduped by tautomer-IK14 [749412]. Generalise: for each engine whose top-1 is not in final top-3, insert at rank 2/3 — but engine-1 at rank 3 was neutral.
- Expected: +0.002 (≈ 0.5 molecule) — small but cannot lose rank-1 hits.
- Validate: offline the number of molecules where engine-2 top-1 = truth & final rank >2 on held-out set; assert rank-1 unchanged.
- Risk: noise-level; positions 2–25 shift by one.

### R4 Relative fragmentation features in our ranker (credibility B, medium effort)
- What: add candidate-level in-silico fragmentation explained intensity (1–2 bond cuts, ±2 H, 10 ppm / max(0.002 Da,10 ppm)), rarity-weighted variant, expressed as gap-to-best within molecule; retrain the ranker (needed anyway for R0) [749251, 748524, Aryan Awasthi]. Must train ranker on same feature generator used at inference (mismatch cost ~0.02 LB [749251]).
- Expected: Aryan's independent engine: S2 0.502→0.627, LB +0.03–0.04, but on a weaker base (~0.27); on our 0.478 base, which already has ICEBERG/GLACIER, expect much less (+0.003–0.01; my guess, unverified).
- Validate: Bull/Aryan-style class-simulated CV, judge on S2-like (no public spectra) split; bootstrap CI.
- Risk: runtime per candidate (use RDKit fragmenter with caps); overlaps with ICEBERG signal.

### R5 Build a class-weighted, structure-disjoint validation harness (enables everything else)
- What: hold out ~1,000+ structures by IK14 from all libraries and from FPNet/ranker training (requires our own retrain from R0); simulate C1/C2/C3 by removal [748524]; S2 split from enveda-180 no-public-spectra structures [748524 Aryan]; evaluate MSG-trained simulators only on non-MSG structures; weight by ~28/20/52; 5 draws; bootstrap paired diffs; add failure ledger (not in pool / outside 25 / rank 2–25 / rank 1) [752735]. Apply electron-mass correction to Enveda-180 positive-mode rows (−0.000548 Da) [748882].
- Expected: no direct gain; prevents winner's-curse picks (best-of-7 = +0.019 pure noise [753511]).
- Validate: harness-predicted vs actual LB for our last ~10 submissions.
- Risk: effort; class mix uncertain.

### R6 Test-set transduction (allowed [752297]) — cross-spectrum consistency
- What: cluster test spectra (cosine / DreaMS embedding); when a test molecule is confidently identified, boost candidates for spectrally-similar test molecules that are structural analogs (same scaffold, mass difference explained by common biotransformation), or seed analog generation from confident test IDs (helps class 3 — Enveda test NPs likely come in families from the same extracts; speculative).
- Expected: unknown; likely small (+0.000–0.010). Credibility low (no reported numbers).
- Validate: simulate by holding out related-structure clusters from train.
- Risk: noise; ensure no labels/external test info used.

### R7 Safe insertion of generated candidates (genfix pattern) for class 3
- What: if we generate candidates (engine-1 generator with more parents 12/20/30 [750241], MC rewiring [755089], biotransformation rules [753400]), insert only after freezing original scores (genfix: score minus δ, no re-scoring of originals) and only below original top-k [752356].
- Expected: +0.000–0.010 (all three reports: local +0.004–0.011, LB ~0). Low credibility of LB gain.
- Validate: "thin class-1" bench — count correct answers pushed off rank 1 (target 0) [752356]; class-3 sim with Tanimoto ≤0.7 cap.
- Risk: list-relative feature reshuffle (−0.010 ungated [752356]); runtime.

### R8 Re-tune popularity prior / PubChem promotion for class-2-like molecules
- What: popularity is extremely strong on S1 (+0.50) and nearly useless on S2 [748524]; check that our prior weight is not tuned on S1-like validation; consider a gate by evidence of public-spectra presence (e.g. library match score) so popularity counts more when a library match exists. PubChem promotion threshold rel > 150 reported in 0.446+ notebooks [749908].
- Expected: ±0.005; mostly a private-robustness hedge (private may be more class 2/3 [755039, speculation]).
- Validate: S2 split, class-weighted.
- Risk: public score may drop slightly while private improves — can't verify.

### R9 Final-selection strategy (zero effort, high importance)
- One selection = best public; other = fully reproducible and structurally different (e.g. our retrained pipeline), since forks at 0.472 move together on private and best-of-K public picks carry ~0 private gain [753511, 755319]. Don't select based on ≤0.005 differences [753525, 753511].

### Ideas considered low priority (from discussions)
- Bigger candidate pools (18M / 97M): +0.003 LB despite +0.11 local [752735]; approved sources add ~0 over PubChem [748552]. Skip unless harness shows recall gaps.
- xTB stability filter for generated isomers: not discriminative [755089]. Skip.
- LightGBM depth changes on engine 2: −0.008 [752356]. Skip.
- Training on ICEBERG atlas spectra: eligibility unanswered [745134]. Avoid for final.
- BMDMS-NP, EnvedaDark: eligibility unanswered; avoid for final selections unless answered.
