# Forum hints we have not used (scan of the local archive, 2026-12-13)

Read-only research. Nothing was run on Kaggle, no network was used.

**Bottom line: the forum holds no disclosed method with a measured leaderboard gain that our pipeline lacks.**
Every post that reports a gain of +0.003 or more with a described method is already inside the public 0.531 stack we
build on (section C). What is left is a short list of unmeasured ideas used by teams at 0.533-0.566. They are ranked
below by how cheaply they can be built and checked, not by proven effect.

## How the archive was read

- 286 topics, 963 messages. 933 messages come from per-topic JSON with `competitionRanking`
  (`work/research_1213/discussions`, `work/research_1212/discussions`, `work/research_1212b/discussions`,
  `external/disc1211`, `external/disc1212`, `external/disc1212b`, `external/discussions_20261201`); 30 come from the
  flat 12-08 scan, which has no rank. The newest copy of each message was kept.
- Rank = `competitionRanking` stored with the post (rank at scan time, 12-11 to 12-13), or the team rank in the
  12-12 leaderboard file `work/research_1212b/lb.csv` matched by user name. Both are given where they differ.
- 49 messages come from authors ranked 150 or better; about 10 of them say anything technical. 135 are from hosts or
  Kaggle staff. All of both groups were read in full, plus every technique thread and the disclosures of teams at
  0.533-0.546.
- "Stated" = written in the post. "Inference" = my reading. Scripts and the flattened file are in the session
  scratchpad (`hints/flatten2.py`, `hints/msgs.json`), not in the repo.

## A. Ranked hints

"Tried" cites our docs: P5 = `share/casmi26_brief_1213/PROGRESS.md` section 5, G6 = section 6 of
`docs/GPT_BRIEF_beat_0532.md`, FP2 = `docs/FINAL_PICKS_1212.md` section 2.

| # | Topic | Author (rank) | Hint | Measured effect | Tried by us | Build and validate in < 20 h (CPU / one T4, public licensed data) |
|---|---|---|---|---|---|---|
| 1 | 765782 "External Data & Pretrained Model Disclosure"; 765732 "…Disclosure — YUANHAO JIANG" | HongTaeYang (LB 270, 0.535; post rank 201); YUANHAO JIANG (LB 247, 0.535) | Both mount extra reference-spectrum sets that hold structures absent from train: `yehudaitkin/casmi-zenodo-top128-novel-spectra`, `arsen123/casmi26-fraghub-novel-refs`, `sergiomalv/casmi-open-msms-spectra`, `aryanawasthiteykik/casmi26-gnps-community-cc0`, `develuse/casmi26-own-extclean-primary`. Our rank-1 library overlay (APEX) reads only GNPS-full and MassBank. | None stated. | Partly. G6 "More libraries": MoNA NP sets and GNPS2 added almost no new structures. These five sets are not in any of our docs. G6 "APEX" shows the overlay itself is worth 0.007. | Build: yes, CPU only, the sets are public Kaggle datasets. Validate: only a structure count (new metric keys, natural-product-like, 157-1,159 Da) and a smoke run; the gain cannot be measured offline. Licence risk: Japan OpenData Lab (750330 comment, 12-07) lists FragHub as CeCILL-2.1 and excludes it, while the Kaggle copy is labelled CC BY 4.0. Use the Zenodo and MassBank/GNPS sets first. |
| 2 | 765296 "…Disclosure — abhishekgodara"; 758541 comment | Abhishek Godara (LB 269, 0.535; post rank 284); cosmorin (LB 625, 0.532) | Godara lists a last-stage "published-example exclusion". My reading (inference): candidates that are one of the 250 `enveda-np-examples` structures are removed or demoted, on the premise that the hidden test does not repeat published examples. | Godara: none. cosmorin: "measured exactly +0.0000 on ranks 2–25" on a train holdout, which cannot test this premise. | No. Not in P5 or G6. | Build: yes, 1-2 h CPU. Validate: no. The premise is about how the test was built and no host post confirms it. A wrong premise costs a rank-1 hit. A premise-free variant can be validated on our cohort (inference, not from the forum): demote a leader that has same-adduct timsTOF reference spectra in train when the query's cosine to them is low. |
| 3 | 765296; 750330 comment (12-07); 751689 comment | Abhishek Godara (0.535); Japan OpenData Lab (LB 253, 0.535; post rank 182); cosmorin (0.532) | "Source-genus consensus over LOTUS": use which plant genera the confident answers come from as a prior for the other lists. Japan OpenData Lab lists "chemotaxonomy tables" among its own artefacts. cosmorin names "source/genus consensus signals" as untested headroom. | None stated. | No. Our VT runner already contains an unused `TAX` option (taxonomic profile from confident molecules, `lotus_structure_genus.parquet`); it is off in XR5 (`VT_CFG` has no `TAX` key) and has no tracker row. This is from our code, not the forum. | Build: yes, CPU. The genus table is in `dmitriigluzdov/casmi26-natural-product-knowledge-table`, already mounted. The VT-only version also needs `vt_fam.npy`, `fam_bg.npy`, `fam_names.json`; I did not check that they exist. Validate: partly. Genus enrichment can be tested on the 250 np-examples / FP1 np panel in about 1 h; whether hidden molecules share source organisms is unknown. |
| 4 | 765732; 765883 "External data and pretrained models used (mikemordetsky)"; 765366; 765367 | YUANHAO JIANG (0.535); Mike Mordetsky (LB 394, 0.533); Kemal Çoban (LB 107, 0.540; post rank 1506); yuuuuuub (LB 119, 0.539) | Forward models adapted to this data: a timsTOF fine-tuned ICEBERG that is a public dataset (`hjyact/casmi26-timstof-iceberg`, MIT), a negative-mode forward model trained with ms-pred on train.parquet, 5-fold dual-polarity FIORA fine-tunes, GLACIER and "ICEBERG-PosNeg" fine-tunes. | None stated. | Partly. We use the MassSpecGym ICEBERG/GLACIER checkpoints unchanged and FIORA zero-shot (PROGRESS section 6, both polarities). No fine-tuned forward model; `hjyact/casmi26-timstof-iceberg` is in none of our docs. | Public timsTOF ICEBERG as one more voter: build yes (4-8 h); first check that it ships training code (host rule). Validate: weak, because the fine-tune saw train molecules, so cohort C is leaked for it. Own fine-tune of FIORA or GLACIER with cohort molecules held out: possible on one T4 but tight; I would not count on it inside 20 h. |
| 5 | 765830 "External Data & Pretrained Model Disclosure (all final candidates)"; 765883; 765832 | Bobber Cheng (LB 68, 0.543; post rank 78); Mike Mordetsky (0.533); Rohan Alex Bimal (LB 88, 0.541) | MIST (official MassSpecGym checkpoint, MIT, Zenodo 23303289) as an extra fingerprint vote. Bobber: "may also use"; Mordetsky: "used unchanged". A Kaggle package exists (`ahmedberatozer/casmi26-mist-msg-v1`). | None stated. | No. MIST is only listed in PROGRESS section 7. | Build: yes; the FIORA evaluation harness can be reused (6-10 h). Validate: same leak caveat as ICEBERG/GLACIER (MassSpecGym overlaps the train libraries). Ruling: `mist_msg_noaug` is allowed (757307); the question on `mist_msg_aug` (762228, 11-27) has no host reply. |
| 6 | 767602 "Your top-2 public scores may be the same bet twice"; 767364 and 755039 comments | Mohammed Hasan Abdullah (LB 2658, 0.514); Georgy Mamarin (not ranked); Samuel Ameh (LB 190, 0.536) | Do not select two near-identical notebooks. Take two method families, or the best public one plus a variant that carries more generated (Class 3) candidates. Ameh expects class shares to differ in private. | None (advice). | Partly. Our picks XR5 and XIW3 differ by one rule (rule i), so they are one bet (FINAL_PICKS_1212). | No build. Costs nothing but a decision. |
| 7 | 756912 "Repeated 'Notebook Threw Exception' on Hidden Reruns" | Shehab Alshehabi (rank 2 at post scan, LB 3, 0.578) | Stress-test the notebook with hidden-test extremes: a molecule near 1,159 Da, one with 16 spectra, one with all 10 adducts, one whose mass is in no database. | None (robustness). | Unknown; no such test in our docs. The fail-closed cells cover errors, not memory or time. | Yes, 1-2 h on Kaggle CPU with spliced train spectra. No public gain; protects the private score. |
| 8 | 765430 "External Data & Pretrained Models Disclosure — SpectraAI" | CZH Peter (rank 8, 0.566) | Their only non-public component named: a forward MS/MS fragmentation model pretrained on MassSpecGym, then fine-tuned on train.parquet. Everything else listed is the public stack. | None stated. Inference: this model is most of the +0.035 over the public 0.531. | No (known: FP2). | No. Pretraining plus fine-tuning plus a leak-free check does not fit 20 h on one T4. |
| 9 | 765678 "…Disclosure — Team CHU1PC"; 765883; 765655 "…Disclosure — Shipei Xing" | Christoffer Thimsen (LB 123, 0.539; post rank 96); Mike Mordetsky (0.533); Shipei Xing (LB 62, 0.543; post rank 70) | Class 3 sources: the 67M natural-product-like database (Tay et al. 2023, CC0), Rhea / MetaCyc reaction rules, the DualLGD generator, a public de novo model (`aideesis/casmi26-dn-model-v1`), msbuddy formula annotation, and scorers trained on GLACIER-synthetic spectra over public structures. | None stated. Elsewhere: Tra Crew (LB 364, 0.533) reports a Class 3 lever worth "+.003-.004" without the method (751300); blaise yonga (0.535) estimates +0.004 to +0.010 for rule-based products and does not use them (753400). | Partly. G6 "Class 3 generation": FRIGID flat, products at rank 2-3 gave −0.001 to −0.006. | No. A new candidate source needs a ranker that places it; ours lost points each time. |
| 10 | 761171 "+0.004 from a learned natural-product likeness prior" | Kydyrbek Kozykorpesh (LB 788, 0.532) | Open ideas on top of NPX: a family prior from `np_pathway` frequencies of the 250 examples; calibrate the NPX weight by cross-validation on them. | None for these ideas (NPX itself: 0.501 → 0.505). | NPX: yes (in base). The two extensions: no. | Build: yes, CPU, 2-3 h. Validate: only on the 250 examples. Small expected effect. |
| 11 | 749908; 760172; 749412 | Aryan Awasthi (LB 457, 0.532); Jacob Cascone (LB 3149); Antriksh Arya (LB 1742, 0.531) | Hygiene: pin the Docker image (an unpinned copy scored 0.427 against 0.441); forks can take a silent no-op path behind an `IS_RERUN` check; never hard-code 400 rows, since a failing assert makes Kaggle score the previous file. | 0.014 from the image pin (stated). | Presumably yes; worth one check of XR5 and XIW3 before final selection. | Yes, minutes. |

### Negative results worth not repeating (stated in posts)

- Rank-1 swap extended to positive-mode molecules, five settings: 0.531. ICEBERG/GLACIER added to the ranks 2-25 fusion: 0.531. Stricter majority swap: 0.532 (767339, Sumeet Kumar, 0.532).
- LLM reranker over isomer differences: better locally, clearly worse on the LB, weakest on glycosides (759873, You WeiLin, LB 343, 0.534). A fine-tuned Qwen also failed for him (760387).
- UltraMS fine-tune: dropped after local ablation (765366, Kemal Çoban, 0.540). Looped transformers: "0 effect" (762115, istinetz, LB 22).
- Two GLPN variants, a DreaMS swap, a canonicalisation fix: all exactly 0.531 (743254 and 748068 comments, cosmorin).
- Monte-Carlo isomer generation toward a predicted fingerprint: +0.006 to +0.011 locally, nothing on the LB (755089).
- ICEBERG/GLACIER after the evidence overlay on the 0.515 base scored lower (0.513); order matters (764460).
- A 300-molecule holdout disjoint from library and candidates scores 0.7353 with the 0.531 stack (758541 comment, cosmorin): levels do not transfer, only differences.

## B. Test-set composition facts

**Stated by hosts**

- The hidden test has "roughly similar size" to the visible file, which is 400 molecules and 1,213 spectra (David Healey, 756064, 11-11).
- The visible `test.parquet` is a sample of Enveda-180 spectra; the public score uses the public split of the hidden set (David Healey, 741404, 09-15).
- All three classes are in both the public and the private split; no other split detail is given (Marie Killian, 748882, 10-13).
- No class breakdown will be released. "our hope is that there are enough novel structures" (Marie Killian, 745758, 10-05; also 750684).
- Class 3 is absent from both PubChem and COCONUT (David Healey, 742274, 09-23). The classes are for analysis only and do not affect scoring (Marie Killian, 750684 and 761952).
- No CCS or 1/K0 values; the hidden file has the same columns as `test.parquet` (743368, 743569).
- The electron-mass correction was applied to the hidden test only. To match it, subtract 0.000548 Da from positive-mode m/z of Enveda-180 data (Marie Killian, 748882).
- `collision_energy_ev` is the nominal value; a list means several acquisitions merged into one spectrum (David Healey, 753419).
- No molecule-ID overlap between train and test, or between the dummy and the rerun test; "a relatively low-observation test set" (inversion, 745715, 10-07).
- The 816 Enveda-180 Zenodo structures missing from train "likely were filtered out" in preparation (Marie Killian, 745148); not said to be test molecules.
- The test contains "many molecules whose structures have not been previously described" (David Healey, 741359).
- The live scorer is first-match MRR, identical to the published metric v13; stereo is removed before canonicalisation; empty entries are dropped before ranks are assigned (742274, 744556, 748882).

**Stated by participants, citing the data page or their own measurements**

- Hidden test: neutral mass 157-1,159 Da (median 348), 1-16 spectra per molecule, 10 documented adducts; the visible file has 7 of them (starkhushi, 741423, citing the data page). Shehab Alshehabi (LB 3) repeats 1,159 Da, 16 spectra and "all 10 adducts" (756912).
- Visible file only: 100% timsTOF, 79% [M+H]+, 16% [M−H]−, no dimers, energies 20 / 40 / 60 and stepped (744011). About 3.03 spectra per molecule against 4.3-5.0 in train holdouts (742055 comment).
- Enveda's adduct labels are clean: 0 of 250 np-examples miss the truth under the labelled adduct (742087).
- No public library holds timsTOF spectra of natural products, so a Class 1 match is always cross-instrument, median entropy similarity about 0.90 (Yohann Roux, 756504).
- Public split: about 124-133 molecules (31%); private 69%.

**Community estimates of class shares (not confirmed; they disagree)**

| Source | Class 1 | Class 2 | Class 3 | Method |
|---|---|---|---|---|
| prvsiyan, quoted by haideptry (741597) | ~16% | ~45% | ~39% | library-only LB 0.151 divided by held-out Class 1 MRR 0.93; Class 2 from an analog step |
| Bull (748524) | ~28% | ~20% | ~52% | fitted to the LB scores of several submissions |
| haideptry (741745) | 10-15% | 45-55% | 30-40% | working guess |
| Aryan Awasthi (748524 comment) | ~16% | – | – | cosine-only runs |

- Speculation only: Class 3 may be concentrated in the private split (k256.dev, 755039; Samuel Ameh, 767364).

## C. Posts with a measured LB gain of +0.003 or more and a described method

All are already in our base or belong to much weaker bases.

| Topic | Author (LB rank) | Method | Gain | In our pipeline |
|---|---|---|---|---|
| 761171 | Kydyrbek Kozykorpesh (788) | NPX natural-product-likeness prior | 0.501 → 0.505 | yes (c22) |
| 764460 | Kydyrbek Kozykorpesh (788) | formula-consensus overlay + guarded ICEBERG/GLACIER isomer rerank | 0.517 → 0.520 | yes (c36) |
| 766558 / 766560 | cosmorin (625) | lineage table: neural rank-1 swap on ICE-blind lists | +0.004 (0.527 → 0.531) | yes (C2) |
| 752356 | Aryan Awasthi (457) | chain table: more molecules with ICEBERG/GLACIER evidence, +0.008 per step; PubChem promotion threshold, +0.006 once | old 0.44-0.46 bases | yes (lineage) |
| 751300 | Tra Crew (364) | "a class 3 lever", method not described | +0.003 to +0.004 | not usable |
| 752735 | Pathik Patel (946) | fingerprint ranker on a 0.28-0.30 retrieval baseline | +0.019 | not applicable |
| 748068 comment | Aryan Awasthi (457) | PubChem popularity prior on an early base | 0.146 → 0.221 | yes |
| 749908 | Aryan Awasthi (457) | pinned Docker image | 0.427 → 0.441 | check (row 11) |

## D. Host rulings (data and method eligibility)

**Allowed (stated by hosts)**

- PubChem structures, subsets and per-compound counts (CID-PMID, CID-Patent, CID-SID); PubChemLite; COCONUT; LOTUS; NPAtlas; HMDB; ChEBI; LIPID MAPS (741857, 748882, 749209, 745072, 751373).
- MassSpecGym and models trained on it: ICEBERG, GLACIER, MIST (742991, 744338, 757307, 761105). DreaMS official `ssl_model.ckpt` (745604, 754610, 760397). Official FRIGID checkpoints (746430). TabPFN v2 / 2.5 (748882).
- CFM-ID 4, and spectra generated with it from COCONUT structures (741912, 743774).
- ICEBERG PubChem atlas predicted spectra, as a library and as training data, if the retrieval code is shipped (745134).
- Models trained only on public libraries, and chemical language or graph models (751373, which asked about MS2DeepScore and FIORA). ChemBERTa (742011).
- Enveda-180 Zenodo release (743569, 745148). Newer GNPS / MassBank / MoNA releases, CC BY-SA included (745228). GNPS-NIST14-MATCHES for matching and training (745832, 763616). Historical CASMI records (760376).
- Open data with non-commercial licences such as CC BY-NC (750330, 10-17).
- Unsupervised processing across test spectra at inference (752297).
- A derivative table enumerated offline or at inference as a retrieval database for Class 3; no extra restriction on how Class 3 is found (761952, 11-28).
- LLMs for development, including sending competition data and code to them (760683).
- Models trained on train.parquet, alone or with permitted external data, may be open-sourced under MIT (743236, 762928).

**Not allowed (stated by hosts)**

- NIST in any form, NIST-trained weights, newly made NIST-derived sets; METLIN; vendor libraries (744470, 750330, 745832).
- SIRIUS / CSI:FingerID (751373).
- Open-weight LLMs inside the pipeline, or used to make training labels, unless traced back to permitted training data (760387).
- Third-party weights or intermediate tables without the original training or generation code and permitted data (748065, 750612, 753662, 756893, 764288).

**Reproducibility and review**

- Bit-identical reproduction is not required; a "reasonable delta" is enough (11-22 replies; 762314, 12-07).
- Hosts do not approve individual Kaggle-shared datasets or weights; the participant is responsible (764288 and 762314, 12-07; 763617, 12-10).
- One disqualified selected submission does not disqualify the other; the leaderboard reflects only eligible submissions (753502).
- Any submission can be reviewed and removed from the leaderboard, prize position or not (752541, 762314).
- Mounted files that the solution never reads need not be reproduced (761460). Fixed index lists need a written justification (758233). Give a version or download date for external data (751373).

**Open on 12-13 (no host reply in the archive)**

- `mist_msg_aug.ckpt` (762228, 11-27).
- `analog_ranker3.txt`, whose training data is inaccessible (765140, 765989). XR5 uses our own retrained analog ranker.
- ISDB-LOTUS v5 by name and TIMS-Bench (750330 comment, 12-04). The CFM-ID rulings above cover in-silico spectra in general.
- MARINA-DB (745134 comment, 12-03, by RangerSnow, LB 21).
- A re-asked question on MassSpecGym pretraining (765066, 12-04); four earlier rulings allow it.
- EnvedaDark: "it was not in fact published" (754732).
- No host post sets a 7 December disclosure deadline. The disclosure wave started from participants (765292; Shehab Alshehabi, LB 3: "nothing in the rules mentions them").
