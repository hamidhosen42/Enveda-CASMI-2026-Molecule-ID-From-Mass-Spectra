# তিনটি top public notebook-এর বিশ্লেষণ (2026-11-06)

| Notebook | Public LB | Version / last run |
|---|---|---|
| [heliosli/casmi26-0-482](https://www.kaggle.com/code/heliosli/casmi26-0-482) | **0.482** | v365506241, 2026-11-04 |
| [romanrozen/0-482-casmi-from-peaks-to-structures](https://www.kaggle.com/code/romanrozen/0-482-casmi-from-peaks-to-structures) | **0.481** | v366030021, 2026-11-05 |
| [zz3t3rn41/casmi26-peaks-to-structures-v2](https://www.kaggle.com/code/zz3t3rn41/casmi26-peaks-to-structures-v2) | **0.481** | v365991840, 2026-11-05 |

তুলনার ভিত্তি:
- আমাদের **0.478** (`experiment/BEST_0.478_closing_the_evidence_gap.ipynb`)।
- team-এর সেরা **0.480** (2026-11-03-এর submission)।

---

## 1. সংক্ষেপে

1. **তিনটার ভিত্তিই আমাদের মতো।** Frozen 0.465 pipeline (SHA `d1e757c2b71b…`) এবং sanpier-এর neural scorer, তার ওপর leader-safe consensus।
   - roman আর zz3-এর frozen pipeline হুবহু আমাদের সাথে মেলে।
   - heliosli-রটা (`aa1a43cd050f`) আলাদা কেবল দুটো environment assert-এ: Python 3.12 আর T4 GPU।
   - তাই নতুন যা কিছু, সব ওপরের overlay-তে।
2. **ব্যবধানটা noise-এর মধ্যে।**
   - 0.480-এ ২৫টার বেশি public notebook বসে আছে।
   - এই তিনটা তার চেয়ে মাত্র **+0.001 থেকে +0.002** বেশি।
   - একটা molecule rank 1-এ উঠলে লাভ ≈ 0.008 (public অংশ ~125–133 molecule)। Public LB-র SE ≈ 0.036।
   - মানে 0.480 থেকে 0.482 হলো একটা molecule-এর rank কয়েক ধাপ সরা। এটা প্রমাণিত উন্নতি নয়।
3. **একমাত্র বড়, মাপা উন্নতি হলো heliosli-র rr3।** এটা একটা learned same-formula isomer reranker। heliosli-র নিজের দুটো notebook তুলনা করলে:
   - "0.468 notebook + rr3" = **0.480** (`happy-to-make-the-dataset-public-if-it-helps`), অর্থাৎ **+0.012**।
   - এর সাথে xl (newer library overlay) যোগ করলে **0.482**, অর্থাৎ মাত্র +0.002।
   - এটা discussion-এর সিদ্ধান্তের সাথে মেলে: ব্যবধানের ~৯৫% আসে same-formula isomer ranking থেকে।
4. **Eligibility-র ঝুঁকি তিনটারই আছে, আমাদেরও আছে।**
   - সবাই `dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets` ব্যবহার করে। এতে আছে fpnet_full1, v4b ranker আর v3 weights। host [745072]-এ এগুলোকে নাম ধরে "not eligible" বলেছে।
   - এর ওপর আরও আছে: heliosli-র ২টা **private** dataset, roman-এর একটা **deleted kernel** source, আর zz3-এর **licence-unknown** bgunshui weights, যেগুলোর training code পাওয়া যায় না।
   - host নিয়ম প্রয়োগ করলে private LB-তে উপরের ক্রম অনেকটা ভেঙে যেতে পারে।
5. **আমাদের নতুন যাচাই (নিচে §5):** roman-এর timsTOF mass prior-এর centre −1.5 ppm মাপা হয়েছিল electron-mass সংশোধন ছাড়া data-তে।
   - সংশোধনের পর দুই mode-এর centre মিলে যায় ≈ **−0.4 ppm**-এ।
   - hidden test-এ সংশোধন করা আছে। তাই −1.5 centre সম্ভবত ~১ ppm সরে আছে।

---

## 2. বংশধারা (lineage)

```
ahmedberatozer v4 engine + prvsiyan/megayak engine-2 + ICEBERG/GLACIER + popularity + RRF
        └─► frozen 0.465 pipeline (SHA d1e757c2b71b…)
              └─► + sanpier neural scorer (casmi-spectrum-model-v1)        → 0.466–0.468
                    ├─► আমাদের 0.478 (consensus + Variant M + doc prior + outsiders)
                    ├─► heliosli: V2 variant + rr3 → 0.480, + xl → 0.482
                    └─► dual/tri neural ensemble (bgunshui weights)         → 0.480 plateau (২৫+ notebook)
                          └─► zz3 "Gold Apex" V22 (NP/SPEC/POP prior + LOTUS)  → 0.480
                                ├─► zz3 v30 Tri-Force (+ bgunshui v4)        → 0.481
                                └─► roman v9 (+ mass prior + RR8)            → 0.481
```

---

## 3. প্রতিটা notebook আলাদা করে

### 3.1 heliosli — 0.482

**Base:**
- "0.468 notebook"।
- `VARIANT='V2'`, CUSTOM `w_top=0.25`, `w_mid=0.50`।
- Pipeline subprocess-এ চলে। subprocess-এর export করা `frozen_candidate_evidence.parquet` থেকে `library_max` পড়া হয়।

**Overlay rr3 (cell 25): same-formula isomer reranker।**
- Model:
  - প্রতিটা candidate-এর 1–2 bond-cut fragment-এর সাথে peak মেলানো হয়।
  - তারপর **graph network + transformer** score দেয়।
  - Private dataset-এ আছে `rr3_config.json` (mode/alpha/delta), encoder, ckpt, `rr_deploy.py` আর `rr_v3.py`।
- **FREEZE rail (মূল কৌশল):**
  - Reranker training-set structure-কে একই list-এর অন্যদের চেয়ে গড়ে **0.34 SD কম** score দেয়। এটা train/test bias।
  - তাই train.parquet-এ থাকা প্রতিটা candidate নিজের slot-এ আটকে থাকে। কেবল বাকিগুলো আবার সাজানো হয়।
- **Library gate:** `lib_max ≥ 0.9` হলে list-এ হাত দেওয়া হয় না।
- **Self-test:** তিনটা bench molecule-এ offline score-এর সাথে correlation ≥ 0.999 হতে হবে। না হলে overlay বাদ।
- **Budget:** 2,400 s। যেকোনো error হলে submission অপরিবর্তিত থাকে।
- **মাপা প্রভাব:** **+0.012** (0.468 থেকে 0.480)।

**Overlay xl (cell 26): newer public library।**
- Dataset `heliosli/casmi26-extlib-v1` (private)।
- এতে আছে MSnLib 2026-07, GNPS 2026-10 আর MassBank 2026.03-এর spectra, কেবল সেই structure-গুলোর যা **train.parquet-এ নেই**।
- Match-এর শর্ত:
  - একই ion mode।
  - Precursor 10 ppm + 0.002 Da-র মধ্যে।
  - sqrt-intensity cosine ≥ TAU (0.01 Da, greedy one-to-one)।
  - কমপক্ষে K-টা matched peak।
  - TAU আর K pinned, Enveda timsTOF train molecule-এর false hit দেখে আগে থেকে বাছা।
- Hit হলে সেই structure rank 1-এ যায়: list-এ থাকলে উপরে ওঠে, না থাকলে ঢুকিয়ে 25-এ কাটা হয়।
- `lib_max ≥ 0.9` হলে বাদ। Reference file-এর SHA-256 আর self-test দুটোই মিলতে হয়।
- **মাপা প্রভাব:** +0.002। Class-1-এর মতো কয়েকটা molecule-কে বাঁচায়।
- **Host এই ধারণা অনুমোদন করেছে** (newer GNPS/MassBank/MoNA release, [750684])। আমরা নিজেরা বানাতে পারি।

**Data source:** ২টা private (rr3 package, extlib) এবং attributed-v4g assets।

### 3.2 romanrozen — 0.481 (v9)

**Base:** zz3-এর "Gold Apex" Version 22।
- Dual neural ensemble: `0.5·z(sanpier public) + 0.5·z(ours)`।
- `NP_W=0.12`, `SPEC_W=0.10`, `POP_W=0.10`, `LIB_HIT_GATE=0.78`।
- LOTUS tail backfill (150k NP, CC0)।
- K14 dedup।
- "ours" model আসে **`kernel:deleted/142141665`** থেকে। এটা একটা মুছে ফেলা kernel-এর output, তাই reproduce করা যাবে না।

**`V8='BOTH'` overlay-এর দুটো অংশ:**

1. **timsTOF mass prior** (rule-based, কোনো weight নেই)।
   - Neutral mass = test precursor m/z − adduct constant। Constant electron-corrected, যেমন `[M+H]+` 1.007276।
   - প্রতিটা candidate-এর ppm = (ExactMolWt − nm)/nm।
   - **Rank 2–25:** `|ppm − (−1.5)| > 3` হলে score থেকে বিয়োগ হয় সর্বোচ্চ `0.15`। পুরো penalty লাগে 8 ppm-এ।
   - **Rank-1 rule:** leader centre থেকে 5 ppm-এর বেশি দূরে থাকলে, rank 2–3-এর যে candidate 3 ppm-এর মধ্যে আছে সে rank 1-এ ওঠে। শর্ত `lib < 0.9`।
   - Isomer-দের mass একই। তাই কেবল অন্য formula-র candidate নড়ে।
2. **RR8 (learned isomer reranker)।**
   - LightGBM lambdarank, ১০২টা feature:
     - 0/1/2-bond cleavage দিয়ে ব্যাখ্যা হওয়া intensity।
     - Cleavage cost আর mass error।
     - Top peak।
     - Sugar/acid/methoxy neutral loss।
     - MetFrag-lite score।
   - Scaffold-grouped OOF-এ **MRR 0.7283**, তুলনায় MetFrag-lite 0.6905। পুরো list-এ 0.595 বনাম 0.5686।
   - heliosli-র rails ব্যবহার করে: `lib < 0.9`, কেবল leader-এর formula group, train structure নিজের slot-এ থাকে। Score = `z(−log pos) + 1.0·z(score)`।
   - Model notebook-এর ভেতরে zlib+base64 করে রাখা (`_RR8_MODEL_Z`, SHA pinned)। Feature আর overlay code-ও embedded। **Training code নেই।**

**মাপা প্রভাব:** base 0.480 থেকে 0.481, অর্থাৎ ~0। Mass prior আর RR8 আলাদা করে মাপা নেই।

**Roman-এর নিজের negative-result table** (দামি তথ্য, যাতে আমাদের পুনরায় পরীক্ষা করতে না হয়):

| পরীক্ষা | LB |
|---|---|
| নিজের ৭টা FPNet swap | 0.418–0.443, সবগুলোই খারাপ |
| Rank-1-এ neural weight 0.5 | 0.448 |
| Rank-1-এ neural weight 1.0 | 0.359 |
| `w_mid` | 0.75 সেরা |
| Rescue চালু | −0.006 |
| `GL_LAM` 1.5 | 0.447 |

শিক্ষা: **rank 1 neural model-এর হাতে দিলে score পড়ে যায়। Neural কাজে লাগে কেবল rank 2–25-এ।**

### 3.3 zz3t3rn41 — 0.481 (v30 "Tri-Force")

- **Neural ensemble:** `0.5·z(sanpier v1, 16 ep/192w) + 0.25·z(bgunshui v2, 52 ep/192w, MRR 0.660) + 0.25·z(bgunshui v4, 109 ep/256w, MRR 0.724)`।
- Outsider candidate-ও একই তিন model দিয়ে score হয়।
- **bgunshui v2/v4:**
  - Licence **Unknown**।
  - Dataset-এ কেবল `final_model.pt`, `config_used.json`, `training_result.json` আর README। **Training code নেই।**
  - Training kernel `bgunshui/casmi26-scorer-train-public` আমাদের কাছে **HTTP 403** দেয়।
  - তাই [745072] অনুযায়ী এটা ঝুঁকিপূর্ণ।
- **CUSTOM:** `w_top 0.25`, `w_mid 0.75`, PHYSICAL fragment check on V2 (`FRAG_ON_V2`), K14 dedup, `NP_PROMO_MARGIN 0.055`, LOTUS 150k।
- **মাপা প্রভাব:** dual থেকে tri-ensemble-এ 0.480 থেকে 0.481, অর্থাৎ ~0।
- আমাদের team-এর এই notebook-এর fork দুবার submit হয়েছে: 0.469 (11-04) আর 0.477 (11-05)। Version-এ পার্থক্য আছে, কিন্তু 0.481 আমাদের হাতে reproduce হয়নি।

---

## 4. Component-ভিত্তিক eligibility

| Component | কে ব্যবহার করে | Training code public? | Licence | রায় |
|---|---|---|---|---|
| attributed-v4g assets (fpnet_full1, v4b ranker, v3) | সবাই, আমরাও | না | – | **Not eligible** [745072] |
| sanpier casmi-spectrum-model-v1 | সবাই | **হ্যাঁ** (`train.py`, `prepare.py`, split manifest) | Apache-2.0 | Eligible |
| bgunshui scorer v2/v4 | zz3, roman(?) | না (kernel 403) | Unknown | ঝুঁকিপূর্ণ |
| roman "ours" model | roman | না (deleted kernel) | – | Reproduce করা যায় না |
| roman RR8 LightGBM (embedded) | roman | না | notebook | Third-party weight, ঝুঁকিপূর্ণ |
| heliosli rr3 | heliosli | না (private) | private | আমাদের জন্য ব্যবহারযোগ্য নয় |
| heliosli extlib | heliosli | না (private) | private | আমাদের জন্য ব্যবহারযোগ্য নয়। **ধারণাটা eligible** |
| LOTUS candidates (qwertykeypadapple) | zz3, roman | build steps README-তে | CC0-1.0 | Eligible |
| Mass prior (rule) | roman | rule-ই code | – | Eligible |

উপসংহার:
- তিনটা notebook-এর কোনোটাই পুরোপুরি eligible নয়।
- আমাদের eligible পথ (EXP-1: fold-safe FPNet → নিজের ranker → নিজের pool) এখনো জরুরি।

---

## 5. আমাদের নিজের যাচাই: timsTOF mass centre

`data/train.parquet` থেকে প্রতিটা molecule-এর true structure-এর ppm error মাপা হয়েছে। পদ্ধতি roman-এর মতোই: একই adduct constant, molecule-এর spectra-র median।

| Data | Mode | Raw median | −0.000548 Da সংশোধনের পর | নিজের centre-এর ±3 ppm-এ থাকে |
|---|---|---|---|---|
| enveda-180 | positive | **−2.22** | **−0.53** | 99.1% |
| enveda-180 | negative | −0.73 | −0.73 (সংশোধন লাগে না) | 99.5% |
| enveda-np-examples | positive | **−1.89** | **−0.37** | 90–93% |
| enveda-np-examples | negative | −0.31 | −0.31 | 92.6% |

**ব্যাখ্যা:**
- Raw data-তে positive mode-এর centre negative-এর চেয়ে ~১.৫ ppm বেশি negative। Electron-mass সংশোধনের পর দুই mode মিলে যায় −0.3 থেকে −0.7 ppm-এ।
- এর অর্থ: roman-এর −1.5 ppm হলো সংশোধনহীন positive আর negative data-র মিশ্রণ।
- Host বলেছে hidden test-এ সংশোধন করা আছে [748882, 746954]। তবে সেটা কেবল "some of peak masses"। Precursor m/z-ও সংশোধিত কি না নিশ্চিত নয়।
- Precursor সংশোধিত হলে hidden test-এর আসল centre ≈ −0.4 ppm। সেক্ষেত্রে np-examples-এ (test-এর মতো set) roman-এর নিয়ম কী করে:
  - সঠিক উত্তরের **~১২%-কে penalise করে**, যেখানে সঠিক centre হলে হতো ~৭%।
  - ~৩.৪% সঠিক উত্তর 5 ppm-এর বাইরে পড়ে, ফলে rank-1 demotion-এর ঝুঁকি।
- **np-examples-এর বিস্তার enveda-180-এর চেয়ে অনেক চওড়া** (৯০–৯৩% বনাম ৯৯%)। Test NP-গুলো np-examples-এর মতো হওয়ার সম্ভাবনা বেশি। তাই 3 ppm-এর free band কিছুটা আঁটসাঁট।

---

## 6. আমরা কী করব (eligible, নিজের code)

| # | Experiment | কী | Eligibility | প্রত্যাশা | খরচ |
|---|---|---|---|---|---|
| **E-A** | **নিজের same-formula reranker + FREEZE rails** | train.parquet-এ scaffold-grouped OOF-সহ LightGBM lambdarank। Feature-এর ধারণা roman/heliosli থেকে: fragment-explained intensity, cleavage cost, neutral loss, MetFrag-lite, sanpier neural। Training code-সহ public dataset হিসেবে প্রকাশ। Rails: `lib<0.9`, কেবল leader-এর formula group, train candidate নিজের slot-এ, top-1 বদলাতে margin লাগবে | **Eligible** (train.parquet + নিজের code) | heliosli-র প্রমাণ অনুযায়ী **+0.005 থেকে +0.012** | ২–৩ দিন |
| **E-B** | Mass prior, ranks 2–25 only | আমাদের 0.478/0.480 base-এ দুটো variant: (i) roman হুবহু (−1.5/3/8/0.15), (ii) সংশোধিত centre −0.5, free 3.5, full 8, W 0.10। **Rank-1 rule বন্ধ** (np-examples-এ ৩% সঠিক উত্তরের ঝুঁকি) | **Eligible** (rule) | −0.003 থেকে +0.005 | কয়েক ঘণ্টা, ২টা submission |
| **E-C** | নিজের newer-library overlay (xl-এর মতো) | MSnLib 2026-07, GNPS 2026-10, MassBank 2026.03, MoNA-র নতুন release download করা। কেবল train.parquet-এ নেই এমন IK14 রাখা। sqrt-cosine ≥ TAU, ≥ K peak, `lib_max<0.9` হলে rank 1। TAU/K ঠিক করা enveda-180-এ false hit দেখে, LB-র আগে | **Eligible** [750684] | +0.000 থেকে +0.004 | ১ দিন |
| E-D | LOTUS tail backfill | কেবল ফাঁকা slot ভরানো (CC0) | Eligible | ~0 | কম |
| – | Neural model rank 1-এ | roman-এর table অনুযায়ী ক্ষতিকর | – | **করব না** | – |
| – | bgunshui/roman weight ধার করা | ঝুঁকিপূর্ণ, এবং মাত্র +0.001 | – | **করব না** | – |

**অগ্রাধিকার:**
1. **E-B আগে।** দ্রুত, আর Kaggle-এ একটা GPU run লাগে।
2. **E-A মূল কাজ।** এটাই একমাত্র ধারণা যা LB-তে noise-এর বাইরে মাপা লাভ দেখিয়েছে।
3. **E-C সময় থাকলে।**

E-A আর E-C, দুটোই EXP-1-এর eligible pipeline-এর ওপরেও বসবে।

**E-A-র নকশার মূল কথা:**
- **Train-structure bias।** Train-এ থাকা structure-এর ওপর reranker পক্ষপাতদুষ্ট (heliosli মেপেছে −0.34 SD)। FREEZE ছাড়া চালালে ক্ষতি হবে।
- **Validation।** Hold-out হবে IK14 দিয়ে, সব library জুড়ে। np-examples (S1) আর enveda-180-এর public spectra-হীন অংশ (S2) আলাদা করে মাপতে হবে। Self-match শূন্য কি না assert করতে হবে [742055]।
- **কোথায় প্রয়োগ।** কেবল `lib_max < 0.9` list-এ আর leader-এর formula group-এ। Top-1 বদলাতে একটা স্পষ্ট margin লাগবে। Roman-এর অভিজ্ঞতা বলছে rank 1 সাবধানে ধরতে হয়।

---

## 7. চলমান অবস্থা

- **EXP-1a** (0.478 base, engine FP bank = fold-safe FPNet ×5): ref 58048976, score **0.441** (−0.037)।
  - roman-এর table-এর সাথে মেলে: নিজের FPNet swap দিয়ে 0.418–0.443।
  - কারণ: v4b ranker-গুলো fpnet_full1-এর feature distribution-এ train করা। শুধু FPNet বদলালে ranker-এর calibration ভেঙে যায়।
  - Eligible পথে তাই EXP-1b লাগবে: fold-safe FPNet থেকে OOF rows বানিয়ে ranker নতুন করে train করা।
- **E-B চালু (2026-11-06 14:05 BST):**
  - Base: team 0.480 (`hosen42/enveda-casmi-2026-0-480`)। "ours" model-এর জন্য deleted kernel source-এর বদলে `bgunshui/casmi26-scorer-v2-model` দেওয়া হয়েছে। `final_model.pt`-এর SHA একই (`c08d2101…`), notebook-এ assert করা আছে।
  - [EB1_0480_massprior_c15.ipynb](EB1_0480_massprior_c15.ipynb): centre −1.5 ppm (roman)।
  - [EB2_0480_massprior_c04.ipynb](EB2_0480_massprior_c04.ipynb): centre −0.4 ppm (electron-corrected)।
  - দুটোতেই free 3, full 8, W 0.15, কেবল rank 2–25। Builder: `work/eb/build_eb.py`।
  - Log: `experiment/runs/eb1.log`, `eb2.log`।
  - **ফল:** EB1 = **0.481**, EB2 = **0.481** (base 0.480)। +0.001, অর্থাৎ noise-এর মধ্যে। Public অংশে centre −1.5 আর −0.4-এর মধ্যে কোনো পার্থক্য ধরা পড়েনি।
- Team-এর সেরা: **0.480** (2026-11-03)। hosen42-এর 0.478।
- Final selection-এর কৌশল আগের মতোই:
  - একটা সেরা public submission।
  - একটা eligible submission (EXP-1 লাইন, তার ওপর E-A/E-B/E-C)।
