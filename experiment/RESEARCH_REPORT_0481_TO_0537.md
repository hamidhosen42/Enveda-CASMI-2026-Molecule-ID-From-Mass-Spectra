# CASMI26: 0.481 থেকে 0.537-এর দিকে — gap analysis, experiment ledger, পরিকল্পনা (2026-11-06)

- Team-এর সেরা: **0.481** (EB1/EB2, 11-06)।
- Leaderboard #1: **0.537** (Shehab Alshehabi)। এরপর 0.525, 0.519, 0.512, 0.504।
- Public split ≈ 125 molecule। একটা molecule rank 1-এ উঠলে ≈ +0.008, আর SE ≈ 0.036।

---

## 1. Gap analysis

**0.537 − 0.481 = 0.056 ≈ public-এ ৭টা molecule rank 1-এ ওঠার সমান।** এটা আসতে পারে কয়েকভাবে:
- কয়েকটা molecule সরাসরি rank 1-এ ওঠা।
- অনেকগুলো molecule rank 4–8 থেকে 2–3-এ ওঠা। এক-একটায় +0.1 থেকে +0.3 করে।

কোথায় পয়েন্ট হারাচ্ছি (আগের discussion analysis আর এখনকার মাপ থেকে):

| উৎস | প্রমাণ | কত ক্ষতি |
|---|---|---|
| **Same-formula isomer-এর ক্রম** (rank 2–25, rank 1-ও) | Discussion: ব্যবধানের ~৯৫% isomer ranking থেকে। heliosli-র rr3 একা +0.012 (0.468 → 0.480)। আমাদের panel-এ পরিমাপ: sanpier neural isomer-এ MetFrag-lite-এর চেয়ে **দুর্বল** (0.369 বনাম 0.426) | সবচেয়ে বড় |
| Candidate recall (truth list-এ নেই) | heliosli-র toy model: recall ~78%। Pool বড় করলে LB-তে ~0 | আছে, তবে সস্তায় ঠিক করা যায় না |
| Class 1 cross-instrument library match | Majyles [756504]: timsTOF বনাম অন্য instrument-এর entropy similarity median 0.90, অথচ public library-গুলোর মধ্যে 0.99। নতুন library (xl) দিয়ে +0.002 | ছোট |
| Mass accuracy | E-B: +0.001 | প্রায় শূন্য |

**সিদ্ধান্ত:** সবচেয়ে বেশি জেতার সম্ভাবনা same-formula isomer ranking-এ, অর্থাৎ learned spectrum ↔ structure fusion-এ। এখানেই কাজ কেন্দ্রীভূত।

---

## 2. Research findings (Kaggle, GitHub, paper)

| উৎস | কী পাওয়া গেল | কীভাবে কাজে লাগানো হলো |
|---|---|---|
| heliosli 0.482 (rr3 + xl) | GNN আর transformer দিয়ে fragment-matched peak score। FREEZE: train structure-কে model 0.34 SD কম score দেয়, তাই এরা নিজের slot-এ থাকে | E-A-তে FREEZE, library gate আর `z(−log pos) + α·z(score)` |
| romanrozen v9 | LightGBM lambdarank-এ 102টা feature, OOF 0.728 বনাম MetFrag 0.69, কিন্তু LB-তে ~0। আর rank 1 neural model-এর হাতে দিলে 0.359 | E-A rank 1-এ হাত দেয় না। আমাদের model-এ neural z-score আছে, যা roman-এর model-এ নেই |
| Majyles pipeline [756504] | Class 1 simulate করতে হবে পুরো instrument family লুকিয়ে। Lambdarank ranker লাভ দেয় মূলত Class 2-তে | Validation design-এ নেওয়া হয়েছে |
| scigantic S3 mirror [755965] | GNPS community (CC0, 581k), MassBank 2026.03 open, COCONUT 10-2026, LOTUS | E-C (newer library overlay)-এর উৎস |
| k256 [755039] | Private split-এ Class 3 বেশি থাকতে পারে (অনুমান) | Rank 1-এ ঝুঁকি কম রাখা, robustness বেশি |
| MassSpecGym (Bushuiev 2024, [arXiv 2410.23326](https://arxiv.org/abs/2410.23326)) | Retrieval benchmark, MCES-disjoint split। MSG-trained model allowed | ICEBERG আর GLACIER pipeline-এ আছে। ICE cosine E-A-র পরের feature |
| MIST / MIST-CF (Goldman), ICEBERG, FraGNNet | Fragment-aware model isomer আলাদা করতে সবচেয়ে ভালো (forward simulation বা fragment annotation) | rr3 এই ধারারই। আমাদের পরের ধাপ (E-A3) |

একটা সতর্কতা: web search-এ 2025–26-এর MassSpecGym retrieval-এর নতুন SOTA সংখ্যা পাওয়া যায়নি। তাই রায় দেওয়া হয়েছে কেবল নিজেদের panel-এর মাপ দিয়ে।

---

## 3. Data audit (আগের কাজ আর এখনকার যাচাই)

- **Visible test.parquet একটা decoy।** এতে আছে train-এর 1,213টা enveda-180 row। Hidden test-এ ~400টা NP, timsTOF, 10টা adduct। Rerun-এর ID কখনো dummy ID-র সাথে মেলে না।
- **Leakage।**
  - 250টা np-example structure-এর 55,599টা spectrum অন্য ৮টা library-তে আছে। তাই hold-out করতে হবে IK14 দিয়ে, সব library জুড়ে।
  - fpnet_full1 আর sanpier final_model সব data-য় train করা। তাই panel-এ neural মাপা হয়েছে কেবল `best_validation_model` দিয়ে, sanpier-এর validation key-তে (P-VAL)।
- **Electron-mass।** Positive mode-এ train-এর m/z 0.000548 Da বেশি। সংশোধনের পর সব adduct-এর centre −0.6 থেকে +0.6 ppm-এর মধ্যে আসে (E-B)।
- **Adduct mislabel।** Library row-এর 6.9%-এর neutral mass >10 ppm দূরে, বেশিরভাগ formate। np-examples-এ 0/250। তাই test-এ adduct নতুন করে অনুমান করা হয়নি।
- **Panel-এ ধরন ফাঁস হওয়া রোধ।** সব candidate (truth-সহ) COCONUT থেকে নেওয়া, একই SMILES writer দিয়ে লেখা। তাই "library বা train compound কি না" বা SMILES-এর লেখার ধরন দেখে উত্তর বোঝা যায় না।
- **Split।** `GroupKFold` হয়েছে **formula ধরে**, যাতে একই formula-র isomer train আর test দুই দিকে না পড়ে।

---

## 4. Experiment ledger

| # | Experiment | Validation | LB | রায় |
|---|---|---|---|---|
| E1 | (mode, adduct) aggregation on V4M | – | 0.377 বনাম 0.378 | বাতিল |
| – | Gated PubChem channel | – | 0.339 বনাম 0.341 | বাতিল |
| – | V44 decoy top-1 lock ablation | – | 0.420 বনাম 0.417 | Lock-এর কোনো ভূমিকা নেই |
| EXP-1a | fold-safe FPNet ×5, ranker না বদলে | – | **0.441** বনাম 0.478 | বাতিল। Ranker fpnet_full1-এর জন্য calibrated, তাই EXP-1b-তে ranker retrain লাগবে |
| EB1 | 0.480 + mass prior, centre −1.5 | train/np-examples ppm বিশ্লেষণ | **0.481** | গ্রহণ (+0.001, noise) |
| EB2 | 0.480 + mass prior, centre −0.4 (electron-corrected) | একই | **0.481** | গ্রহণ। Private-এর জন্য তাত্ত্বিকভাবে ভালো |
| EA-panel | Same-formula isomer panel (নিচে) | OOF বনাম MetFrag +0.085, CI [+0.071, +0.099] | – | গ্রহণ, deploy করা হয়েছে |
| **EA1** | EB2 + E-A reranker, α 1.0 | panel | **0.477** (ref 58063457) | বাতিল (−0.004)। α বাড়ালে ক্ষতি বাড়ে (α 2 → 0.475), তাই random-COCONUT panel আর pipeline list-এর মধ্যে distribution shift আছে |
| **EA2** | EB2 + E-A reranker, α 2.0 | panel | **0.475** (ref 58063260) | বাতিল (−0.006)। Offline লাভ LB-তে আসেনি |

### E-A panel-এর পূর্ণ ফলাফল (MRR@25)

Panel-এর গঠন:
- **P-NP:** 238টা timsTOF NP।
- **P-VAL:** sanpier-এর held-out অংশের 1,921টা molecule।
- প্রতিটা query-তে গড়ে 33টা same-formula COCONUT candidate।

| Scorer | P-NP | P-VAL |
|---|---|---|
| random | ~0.12 | ~0.12 |
| descriptor একা (DS) | 0.216 | 0.208 |
| sanpier neural একা | (leak) | 0.369 |
| MetFrag-lite default | 0.412 | 0.423 |
| MetFrag-lite mz-weighted (`fr_mz1`) | 0.415 | 0.431 |
| LightGBM: FR | 0.446 | 0.452 |
| LightGBM: FR + DS | **0.466** | 0.468 |
| LightGBM: FR + NN | – | 0.496 |
| LightGBM: **FR + DS + NN** | – | **0.507** |

Deploy-এর মতো ছোট group-এ (3–15টা candidate, গড়ে 8.6):

| Group | LightGBM | MetFrag | neural | random |
|---|---|---|---|---|
| VAL | **0.707** | 0.638 | 0.586 | 0.359 |
| NP (FR + DS, শুধু VAL-এ train) | **0.677** | 0.620 | – | 0.386 |

**সবচেয়ে বেশি gain দেওয়া feature:** `z_fr_mz1`, `z_nn_sanpier`, `z_fr_l1`, `z_fr_sqrt5`, `z_fr_nfrag`। মানে fragment explanation আর neural একে অপরের পরিপূরক। কোনোটা একা যথেষ্ট নয়, তবে একসাথে শক্তিশালী।

**এই ফলের সাথে LB-র সম্পর্ক:** আমাদের 0.481 pipeline rank 2–25 সাজায় 0.75 weight-এর neural RRF দিয়ে। Panel বলছে isomer-এর মধ্যে neural একা সবচেয়ে দুর্বল scorer। এখানেই E-A লাভ তুলবে।

---

## 5. Code: কী বানানো হয়েছে আর কীভাবে চালাতে হয়

```
work/ea/
  frag_rescore.py     MetFrag-lite (0.480 notebook থেকে, SHA eeacdcf0afb1)
  build_panel.py      P-NP / P-VAL isomer panel  -> out/panel.parquet, out/spectra.parquet
  features.py         fr_* / ds_* / nn_* features   -> out/features.parquet   (11 core-এ ~10 মিনিট, CPU)
  rank_eval.py        single scorer বনাম LightGBM, formula-grouped CV, paired bootstrap -> out/results.json
  train_deploy.py     deploy-size subgroup-এ train -> out/ea_model.txt + ea_model.json
  ea_overlay.py       deploy overlay (training-এর সাথে feature parity: max diff 0)
  build_ea_nb.py      EB2 notebook + overlay cell -> experiment/EA{1,2}_*.ipynb
work/eb/build_eb.py   mass-prior notebook (EB1/EB2)
```

চালানোর ক্রম:

```bash
N_VAL=4000 .venv/bin/python work/ea/build_panel.py
.venv/bin/python work/ea/features.py 11
.venv/bin/python work/ea/rank_eval.py          # ablation table
.venv/bin/python work/ea/train_deploy.py       # deploy model
.venv/bin/python work/ea/build_ea_nb.py        # notebooks
.venv/bin/python -I work/tools/push_when_free.py experiment/EA1_eb2_isomer_rr_a10.ipynb hosen42/casmi26-ea1-isomer-rr-a10 "casmi26 ea1 isomer rr a10" experiment/sources_eb.json
REQUIRE_LOG='E-A REPORT \{"status": "on"' .venv/bin/python -I work/tools/run_validate_submit.py hosen42 casmi26-ea1-isomer-rr-a10 1 "<desc>" experiment/runs/ea1
```

**Eligibility:**
- E-A model আমাদের নিজের code দিয়ে train করা, data train.parquet আর COCONUT (CC0)। Feature হিসেবে sanpier আছে (Apache-2.0, `train.py`-সহ)।
- তাই overlay নিজে eligible। Base pipeline-এর ঝুঁকি আগের মতোই থাকে।

---

## 6. পরের ধাপ (জেতার সম্ভাবনা অনুযায়ী সাজানো)

1. **EA1/EA2-এর ফল পড়া।**
   - α-র যে মান ভালো, সেটাই রাখা।
   - LB 0.481-এর নিচে নামলে α 0.5 চেষ্টা করা।
2. **E-A2: আরও শক্ত feature।** সব feature deploy-এর সময় candidate-দের জন্য পাওয়া যায়:
   - **ICEBERG cosine:** `frozen_candidate_evidence`-এর `ice`, `gl` column। Forward simulation isomer আলাদা করার ক্লাসিক signal। Panel-এ এটা মাপতে Kaggle GPU-তে ICEBERG চালাতে হবে, P-VAL-এর ~65k candidate-এ।
   - **bgunshui v2 neural z:** `neural_ours.parquet`। তবে training-এ leak যাচাই না করে ব্যবহার করা যাবে না।
   - **Popularity / NP flag / PubChem rank:** pipeline-এর `pubchem_rank`, `main_rank`। এগুলো panel-এ নেই, তাই প্রথমে position দিয়ে প্রতিনিধিত্ব করা হয়েছে।
3. **E-A3: rank-1 সিদ্ধান্ত।** Leader-এর formula group-এ model-এর margin অনেক বড় হলে (যেমন z > 1.5) এবং `lib < 0.9` হলে leader বদলানো। LB-তে A/B করতে হবে, কারণ roman-এর অভিজ্ঞতা বলছে rank 1-এ ঝুঁকি বেশি।
4. **E-A4: isomer-hard-negative contrastive fine-tune** (metric learning)।
   - sanpier-এর `train.py`-তে hard negative হবে same-formula COCONUT isomer।
   - Kaggle GPU-তে ~৫ ঘণ্টা।
   - লক্ষ্য: isomer-এ neural signal 0.369 থেকে 0.45+।
5. **E-C: newer library overlay।** GNPS community (CC0) আর MassBank 2026.03 (open), train-এ নেই এমন IK14। Cross-instrument TAU ঠিক করা হবে enveda-180-এর 2,077টা GNPS [M+H]+ overlap দিয়ে। প্রত্যাশা +0.002–0.004।
6. **EXP-1b: eligible line।** fold-safe FPNet থেকে OOF rows বানিয়ে v4b ranker retrain করা।

**যা করব না, আর কেন:**
- **Pseudo-labeling:** hidden test-এ মাত্র ~400টা molecule, label নেই, আর ভুল rank 1-এর দাম বেশি।
- **Class 3 generation আর বড় pool:** discussion-এর প্রমাণে LB-তে ~0।
- **Neural model দিয়ে rank 1:** roman-এর মাপে 0.359।
- **Tabular TabNet বা MLP:** feature সংখ্যা কম, লাভ নেই। এই ধরনের data-য় LightGBM lambdarank-ই উপযুক্ত।

---

## 7. Ensemble আর final selection

- **Ensemble কাঠামো:**
  - Rank 1 আসে pipeline থেকে (library, Variant M, ICEBERG)।
  - Rank 2–25 সাজানো হয় formula group অনুযায়ী, E-A learned fusion দিয়ে (MetFrag-lite, descriptor আর neural ensemble)।
  - শেষ ধাপে আছে mass prior।
  - এটাই "heterogeneous model ensemble": physics-based, learned ranker আর contrastive neural, প্রত্যেকটা নিজের শক্তির জায়গায়।
- **Final submission দুটো:**
  1. সেরা public: EA1/EA2-এর ফল অনুযায়ী, না হলে EB2।
  2. Eligible line: EXP-1b, তার ওপর E-A।

---

## 8. 2026-11-07: E-C (নতুন library) আর tri-force

- **নতুন dataset `hosen42/casmi26-newlib-refs` (private):**
  - MassBank 2026.03-এর open records আর GNPS community library (CC0)।
  - শুধু train-এ নেই এমন structure: 1,238টা structure, 4,940টা spectrum।
  - Code: `work/ec/build_refs.py`, `match.py`, `calibrate.py`।
- **Calibration** (enveda-np-examples, timsTOF):
  - পুরো library (547k spectra) ব্যবহার করলে, truth library-তে না থাকা অবস্থায় ভুল hit-এর হার খুব বেশি। TAU 0.85 আর K 5-এ 17.6%, কারণ NP-দের কাছাকাছি analog থাকে।
  - শুধু নতুন structure রাখলে ভুল hit 0/250 (TAU ≥ 0.8)। Truth library-তে থাকলে precision ~0.90।
  - নিয়ম: TAU 0.80, K 5, `lib_max < 0.9`।
- **Submission:**

| # | কী | Score |
|---|---|---|
| EB3 | EB2 + tri-force neural (0.50 sanpier + 0.25 bgunshui v2 + 0.25 v4) | **0.475** (−0.006, বাতিল) |
| EC1 | EB2 + নতুন library overlay | **0.481** (EB2-এর সমান; public অংশে overlay কোনো list বদলায়নি, ক্ষতিহীন) |
| EC3 | EB3 + নতুন library overlay | 0.475 (EB3-এর সমান) |

## 9. Pipeline replay validation (RP1, 2026-11-07)

E-A ব্যর্থ হওয়ার কারণ ছিল offline panel-এর candidate pipeline-এর আসল list-এর মতো নয়। RP1 পুরো EB2 pipeline-টা (৪০০ molecule) একটা
labelled panel-এ চালায় (commit run, কোনো submission নয়)।

- Panel: `work/rp/build_replay.py`। MassBank 2026.03 (open) + GNPS (CC0)-এর raw spectrum, এমন structure যা train-এ **নেই**,
  তাই pipeline-এর কোনো model, library বা prior এদের দেখেনি (class 2/3-এর সৎ simulation)। Adduct-গুলো ৭টা test adduct-এ map করা,
  precursor ±10 ppm, CE সংখ্যায় (NCE→eV, অজানা হলে 30 eV)। ১৬১টা main pool-এ, ১৭৮টা COCONUT-এ আছে।
- Kaggle dataset: `hosen42/casmi26-replay-panel` (private, শুধু spectrum; structure নেই)। Truth local-এ:
  `work/rp/out/truth.parquet`।
- Notebook: `experiment/RP1_eb2_replay_newlib.ipynb` (`work/rp/build_rp_nb.py`)। Frozen cell 30-এ smoke switch-এর মতো
  `COMP` replay folder-এ বসানো হয়; `CASMI_REPLAY_DIR` থাকলে `IS_RERUN` হয় True।
- Evaluation: `work/rp/eval_rp.py experiment/runs/rp1`।

## 10. 2026-11-08: replay বন্ধ, single-knob probe, neural NP holdout

- **Replay (RP2–RP4):** সব panel leaked। RP3 (pool ≤600 Da) MRR 0.75, RP4 (np-examples, train row বাদ দিয়ে) MRR 0.93, অথচ LB 0.48।
  জানা ৫টা LB জোড়ার সাথে concordance দুটোতেই 1/5। Replay দিয়ে tuning বন্ধ (`work/rp/concord_rp.py`)।
- **LB probe (EB2-এর ওপর, একটা করে পরিবর্তন):**

| # | পরিবর্তন | LB |
|---|---|---|
| ED1 | RP3-tuned (W_NEUR 0.5, OFFSET 6, MASS_W 0, CUSTOM leader) | 0.469 |
| ED2 | W_NEUR 0.75 → 1.0 | 0.478 |
| ED3 | NP_W 0.02 → 0.12 | 0.481 |
| ED4 | SPEC_W 0.05 → 0.10 | 0.481 |
| ED5 | LIB_HIT_GATE 0.87 → 0.78 | 0.481 |
| ED6 | POP_W 0.10 → 0.05 | 0.480 |

  Final layer শেষ: কোনো knob noise-এর বাইরে যায় না।
- **NN1 (চলছে):** sanpier v1 মাত্র 16 epoch train হয়েছিল, আর তখনও উন্নতি হচ্ছিল। কিন্তু busyaprime-এর e1 → e3-এ long-trained model random holdout-এ ভালো হলেও (0.484 → 0.718) LB-তে খারাপ হয়েছে (0.472 → 0.453)। NN1 একই recipe-তে np-examples (250 timsTOF NP) সম্পূর্ণ বাদ রেখে train করে, আর প্রতি epoch-এ random holdout আর NP holdout মাপে। NP curve আগে peak করলে LB-র সাথে মিলবে, তখন এটা neural model-এর জন্য leak-মুক্ত, test-এর মতো validation হবে (`work/nn/build_nn1.py`)।

## 11. 2026-11-09: neural public half-এ নিজের model — পথ বন্ধ

- **NN1/NN2 (np-examples বাদ রেখে train):** NP curve-এ আগে peak হয়নি। দুই holdout-ই epoch আর width-এর সাথে বেড়েছে।
  নিচের সংখ্যা `work/nn/eval_np.py` থেকে: 250টা identity, প্রতিটার সাথে 255টা decoy।

| model | NP holdout MRR |
|---|---|
| sanpier v1 (16 ep) | 0.223 |
| NN1 ep80 | 0.373 |
| NN2a w192 ep160 / ep144 | 0.439 / 0.457 |
| NN2b w256 ep120 / ep112 | 0.453 / 0.453 |
| NN2a ep160 + NN2b ep120 (z-blend) | 0.468 |

  - Width 192 আর 256-এর model মেশালে সেরা একক model-এর চেয়ে +0.02–0.03 বাড়ে। NN1-এর সাথে, বা একই run-এর দুই epoch মেশালে বাড়ে না।

- **LB:** প্রতিটা submission-এ শুধু EB2-এর `PUB_BUNDLE` (neural ensemble-এর public অর্ধেক) বদলানো হয়েছে।
  Notebook বানায় `work/nn/build_ed7.py` আর `build_ed8.py`।

| # | public half | NP holdout | LB |
|---|---|---|---|
| EB2 | sanpier v1 16 ep | 0.223 | **0.481** |
| ED7 | NN1 ep80 | 0.373 | 0.470 |
| ED8 | NN2a ep160 + NN2b ep120 | 0.468 | 0.451 |

- **উপসংহার:** NP holdout আর LB-র সম্পর্ক উল্টো, তিনটা বিন্দুতেই একই ধারা। busyaprime-এর e1 → e3-ও (0.472 → 0.453) একই দিকে।
  - এই অর্ধেকে শক্তিশালী model বসানোর পথ বন্ধ।
  - শুধু np-examples না দেখা দিয়ে এটা ব্যাখ্যা হয় না, কারণ ED7 আর ED8 দুটোই সেগুলো দেখেনি, তবু ED8 আরও খারাপ। এজন্য NN3 (সব data দিয়ে refit) আর চালানো হয়নি। সেই run 10:48-এ বাইরে থেকে cancel হয়েছিল।
  - সম্ভাব্য কারণ (যাচাই করা হয়নি): পরের ধাপগুলো (consensus, mass prior, Variant M) sanpier v1-এর score-এর বণ্টন ধরে tune করা।
- **Commit run-এর submission.csv** fast-commit placeholder, তাই visible test-এ ED7/ED8-এর list EB2-এর সাথে offline তুলনা করা যায় না।
- 11-09 থেকে ব্যবহারকারীর নির্দেশ: আপাতত নতুন submission নয়।
