# CASMI 2026 — Discussion বিশ্লেষণ ও Experiment পরিকল্পনা

**তারিখ:** ৬ নভেম্বর ২০২৬
**উৎস:** Kaggle Discussion-এর ১৪৬টা topic আর ৩৮৯টা comment (১৪ সেপ্টেম্বর থেকে ৩ নভেম্বর), সঙ্গে আমাদের নিজেদের নোটবুক audit।
**কাঁচা নোট:** `work/discussions/notes_part1.md` (সাম্প্রতিক অর্ধেক) আর `work/discussions/notes_part2.md` (পুরোনো অর্ধেক)। প্রতিটা দাবির পাশে topic id দেওয়া আছে।

---

## ০. এক নজরে

| বিষয় | অবস্থা |
|---|---|
| আমাদের সেরা পাবলিক স্কোর | **০.৪৭৮** (`casmi26-closing-the-evidence-gap`, ১ নভেম্বর), র‍্যাংক ৬৮৫ / ৪,৬৫২ |
| পাবলিক #১ | ০.৫২৫ |
| ফাইনাল ডেডলাইন | ১৪ ডিসেম্বর (merge আর entry ৭ ডিসেম্বর) |
| **সবচেয়ে বড় ঝুঁকি** | আমাদের ০.৪৭৮ এমন সব weight ব্যবহার করে, যেগুলোকে host স্পষ্ট ভাষায় **"not eligible"** বলেছে। Reproducible না হলে submission leaderboard থেকে **সরিয়ে দেওয়া হতে পারে, র‍্যাংক যা-ই হোক** |
| সবচেয়ে বড় সুযোগ | ০.৪৬০-এর উপরের ১৩৩টা পাবলিক নোটবুকের ১২২টার ঠিক একই ঝুঁকি আছে। একটা **পুরোপুরি eligible** pipeline থাকলে প্রাইভেট বোর্ডে বড় লাফ দেওয়া সম্ভব |
| পাবলিক বোর্ডের noise | ~১২৫–১৩২টা অণু। একটা অণু rank ১-এ এলে স্কোর বাড়ে ~০.০০৮। দুটো submission-এর তুলনায় SE ~০.০১৬। ৭টা একই-মানের variant থেকে সেরাটা বাছলে শুধু noise থেকেই +০.০১৯ দেখা যায় |

**মূল সিদ্ধান্ত:** পাবলিক নোটবুক fork করে ০.০০x বাড়ানোর আর মানে নেই। বাকি সময় যাবে দুটো কাজে:
- **(ক)** একটা reproducible ও eligible pipeline বানানো।
- **(খ)** নির্ভরযোগ্য validation দিয়ে same-formula ranking-এর উন্নতি।

---

## ১. Host-এর নিয়ম ও স্পষ্টীকরণ (হুবহু উদ্ধৃতি)

### ১.১ Weight-এর eligibility: আমাদের জন্য সবচেয়ে জরুরি
- **Marie Killian (host), ২৭ অক্টোবর, [745072](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745072):** `ahmedberatozer/casmi26-fpnet-full1` আর `prvsiyan/casmi26-ranker-features` নিয়ে:
  > "Without the original training code, these components are not eligible. But if you retrain equivalent models with your own published code and permitted data, that would satisfy the rule."
- একই topic-এ v3 weight নিয়ে: *"The winner's package would need to include the training script that reproduces the v3 weights."*
- **[750612](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750612):** নিয়মটা সব weight-এর জন্য প্রযোজ্য, এমনকি অন্য প্রতিযোগীর `train.parquet`-এ train করা weight-এর জন্যও।
- **শাস্তি, David Healey, [752541](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752541); Marie Killian, [748882](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748882):**
  > "We reserve the right to remove submissions that are not reproducible from the leaderboard, regardless of ranking, which would affect the final leaderboard and medal eligibility."

  সাথে নিশ্চিত করেছেন: *"Yes, the leaderboard would be updated accordingly."*
- **Intermediates, [751373](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751373):** তৈরির কোড লাগবে। হুবহু bit-for-bit মিল জরুরি না, তবে version বা download-এর তারিখ দিতে হবে।
- **একটা অস্পষ্টতা, [753662](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753662), ৩০ অক্টোবর:** *"pre-built datasets are fine to use as long as they are free and openly accessible…"*। এটা weight-এর ক্ষেত্রেও খাটে কিনা, সেই প্রশ্নের উত্তর এখনো আসেনি। **weight-এর বেলায় এর উপর ভরসা করা যাবে না।**
- পরে লেখক training code প্রকাশ করলে সেই weight বৈধ হবে, যদি সেটা প্রতিযোগিতা শেষের আগে হয় ([748882](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748882))।

### ১.২ যা স্পষ্টভাবে অনুমোদিত
| উৎস | Host-এর উত্তর |
|---|---|
| PubChem (subset সহ) retrieval-এর জন্য | "fine for prize-eligible solutions" ([741857](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741857)) |
| PubChem CID-PMID/SID/Patent count, ranking feature হিসেবে | অনুমোদিত ([748882](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748882)) |
| COCONUT, তার নিজস্ব licence-এ | অনুমোদিত |
| MassSpecGym আর তাতে train করা ICEBERG/GLACIER/MIST | "fair game" ([742991](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742991), [744338](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744338)) |
| DreaMS-এর SSL backbone | অনুমোদিত ([745604](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745604))। তবে third-party fine-tune চলবে না |
| `train.parquet`-এ train করা নিজস্ব মডেল | অনুমোদিত ([743236](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743236)) |
| Enveda-180-এর Zenodo release (train-এ নেই এমন ৮১৬টা structure সহ) | অনুমোদিত ([743569](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743569), [745148](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745148)) |
| GNPS/MassBank/MoNA-এর নতুন release, CC BY-SA সহ | অনুমোদিত ([745228](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745228)) |
| CFM-ID 4, TabPFN, FRIGID, PubChemLite, NPAtlas, HMDB | অনুমোদিত |
| **NIST** ও তা থেকে বানানো সব কিছু (weight সহ), METLIN, vendor ডেটা | **নিষিদ্ধ** |
| Kaggle-এর বাইরে (cloud বা HF) train করে weight আনা | অনুমোদিত ([741876](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741876)) |
| Inference-এর সময় label ছাড়া test spectra একসাথে প্রক্রিয়া করা (transduction) | অনুমোদিত ([752297](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752297)) |

### ১.৩ Metric আর পরিবেশ নিয়ে তথ্য
- **Scorer v13:** প্রথম মিল থেকে MRR গোনে। rank ১ না বদলে পরে আলাদা আলাদা অনুমান যোগ করলে স্কোর **কখনো কমে না**। স্কোর করার আগে stereo সরিয়ে দেওয়া হয় ([746878](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746878))।
- **Hidden test-এ electron-mass সংশোধন করা হয়েছে, train-এ না।** train-এর Enveda-180 positive-mode m/z থেকে **০.০০০৫৪৮ Da বাদ দিলে** দুটো মিলবে ([748882](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748882), [746954](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746954))।
- **Dummy test আর rerun test-এর molecule ID-তে কোনো মিল নেই** ([745715](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745715))। তাই ০.৪১৭-এর "decoy-lock" cell rerun-এ KeyError দিয়ে crash করেছিল।
- **শেষ cell fail করলে Kaggle চুপচাপ আগের `submission.csv` স্কোর করে।** hidden test-এর সারিসংখ্যা ৪০০ না, তাই সংখ্যাটা hard-code করা যাবে না ([749412](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749412))। আমাদের lock ablation (০.৪১৭ বনাম ০.৪২০) ঠিক এই কারণেই ব্যাখ্যা হয়।
- **Python 3.13 image:** একই ০.৪৪১ নোটবুক image pin না করে চালালে ০.৪২৭ এসেছে ([749908](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749908))। ICEBERG/GLACIER-এর জন্য `rdkit 2025.3.6 cp313` লাগে (আমাদের নিজস্ব fix আছে)।
- Class 3-এর structure **PubChem বা COCONUT, কোথাও নেই**। তিনটা class-ই পাবলিক আর প্রাইভেট দুই ভাগে আছে। class-এর অনুপাত host জানাবে না।

---

## ২. আমাদের ০.৪৭৮-এর eligibility audit

০.৪৭৮ নোটবুকের ভেতরে base64 হিসেবে লুকানো pipeline-টাও decode করে দেখেছি কোন কোন file আসলে load হয়।

| উপাদান | load হয়? | training code প্রকাশিত? | মূল্যায়ন |
|---|---|---|---|
| `fpnet_full1.pt` (engine-এর FPNet) | হ্যাঁ, glob দিয়ে, attributed-v4g bundle থেকে | **না** | ❌ host নিজে নাম ধরে "not eligible" বলেছেন |
| `casmi26-v4b-models`: ৪টা LightGBM ranker, `fe_A/B/D` | হ্যাঁ | **না**, শুধু inference code আছে | ❌ |
| `casmi26-v3-models`: PubChem channel-এর FPNet A+B | হ্যাঁ | **না** | ❌ "v3 weights" নাম ধরেই বলা |
| prvsiyan-এর `rank_train.npz`, megayak-এর `sim_rank_rows` (engine 2) | হ্যাঁ | আংশিক (৩১ অক্টোবর prvsiyan builder প্রকাশ করেছেন; যথেষ্ট কিনা host এখনো বলেননি) | ⚠️/❌ |
| `fpnet_fold0.pt` (dmitriigluzdov fold-safe) | হ্যাঁ | **হ্যাঁ** (`train_fpnet.py`, `train_fivefold.py`) | ✅ |
| `sanpier final_model.pt` (neural scorer) | হ্যাঁ | **হ্যাঁ** (`train.py`) | ✅ |
| ICEBERG/GLACIER (`msg_all`, MassSpecGym checkpoint) | হ্যাঁ | official, ms-pred থেকে | ✅ সূত্র উল্লেখ করলেই চলবে |
| PubChem popularity prior (dmitriigluzdov) | হ্যাঁ | **হ্যাঁ** (`build_*.py`) | ✅ |
| Pool / PubChem tier (`ahmedberatozer v2-pool`, `pubchem-tier`) | হ্যাঁ | build script প্রকাশিত হয়নি | ⚠️ নিজেদের script দিয়ে আবার বানাতে হবে |

**ফলাফল:** ০.৪৭৮ (আর পুরো ০.৪৬–০.৪৮২ lineage) প্রাইভেট বোর্ডে ঝুঁকিতে আছে। কোড সার্চে পাওয়া ০.৪৭৯–০.৪৮২-এর সব পাবলিক নোটবুকও একই attributed-v4g asset ব্যবহার করে।

---

## ৩. Discussion থেকে পাওয়া কৌশল: কী কাজ করেছে, কী করেনি

### ৩.১ যা কাজ করেছে (বিশ্বাসযোগ্যতা: H = যাচাই করা CV, M = আংশিক, L = শুধু পাবলিক বোর্ড)
| কৌশল | প্রভাব | বিশ্বাসযোগ্যতা | আমাদের ০.৪৭৮-এ আছে? |
|---|---|---|---|
| PubChem popularity prior | পাবলিক বোর্ড ০.১৪৬ → ০.২২১ (+০.০৭৫); library-ভিত্তিক CV এটাকে ~৭ গুণ বাড়িয়ে দেখায় | M | ✅ |
| ICEBERG/GLACIER-কে আরও বেশি অণুতে চালানো | lineage-এ প্রতি ধাপে +০.০০৮ | M/L | ✅ (৫,৪০০ s / ৪,০০০ s) |
| Engine-2-এর top-1-কে rank ২-এ বসানো | +০.০০২, দুটো ভিন্ন ভিত্তিতে | M | ✅ (`RANK2_OVERLAY`) |
| MetFrag-lite-এ "parsimony" টিউনিং (2-bond ×০.৬, linear intensity, ০.০০৫ Da, H −২..+৩) | held-out panel-এ +০.০২৩ ± ০.০০৭ (n=১০০০); পাবলিক বোর্ডে প্রায় ০ | H (panel) | অজানা |
| Fragmentation-কে আপেক্ষিক feature হিসেবে (সেরার সাথে gap) | দুর্বল ভিত্তিতে পাবলিক বোর্ডে +০.০৩–০.০৪ | M | আংশিক |
| Multi-spectrum aggregation feature | CV +০.০০৬, পাবলিক বোর্ড +০.০০৮ | M–H | অজানা |

### ৩.২ যা কাজ করেনি
- **Class 3 generation** (biotransformation, MC isomer, xTB stability): লোকালি +০.০০৪–০.০১১, পাবলিক বোর্ডে ০। gate ছাড়া generation করলে −০.০১০ ([753400](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753400), [755089](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755089), [752356](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752356))।
- **বড় candidate pool** (১.৮ কোটি / ৯.৭ কোটি): লোকালি +০.১১, পাবলিক বোর্ডে +০.০০৩। LOTUS, NPAtlas, ChEBI PubChem-এর বাইরে প্রায় কিছুই যোগ করে না ([748552](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748552), [752735](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752735))।
- **Same-formula isomer-এর জন্য ৭টা নির্দিষ্ট feature** (connectivity, formula gate, CE depth, neutral loss, ring-cut, ICEBERG-as-feature, DreaMS): প্রত্যেকটার আলাদা অবদান প্রায় ০।
- **FPNet-কে timsTOF-এ fine-tune:** ০.৩৩৭ → ০.৩২৮। Engine-এর lock: CV বেড়েছে, পাবলিক বোর্ড কমেছে। ppm window চওড়া করা: কোনো লাভ নেই।
- **Engine-2-এ `max_depth` ৬ → ৭:** −০.০০৮।

### ৩.৩ স্কোর কোথায় হারায় (দুটো স্বাধীন CV একমত)
- সমস্যাটা **ranking-এ, recall-এ না।** ranking আর recall-এর headroom-এর অনুপাত ~১৭:১।
- **Same-formula "blocker" সরিয়ে দিলে** MRR ০.৭৩১৫ থেকে ০.৯৮৬৯ হয়। মানে বাকি ঘাটতির ৯৫%-ই এখানে ([742055](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742055))।
- ৪২টা rank-২ blocker-এর ৪০টারই formula সঠিক উত্তরের সাথে হুবহু এক। ৬৯%-এর scaffold আলাদা।
- **Class-এর অনুপাতের অনুমান** (শুধু পাবলিক বোর্ড থেকে, দুর্বল): Class 1 ~১৬–২৮%, Class 2 ~২০%, Class 3 ~৪০–৫২%। Class 3 যদি সত্যিই ~৫০% হয়, তাহলে DB-retrieval pipeline-এর সর্বোচ্চ সম্ভাব্য স্কোর ~০.৫।

---

## ৪. Experiment পরিকল্পনা (অগ্রাধিকার = লাভ × বিশ্বাসযোগ্যতা ÷ পরিশ্রম)

### EXP-1. Eligible pipeline: সবচেয়ে জরুরি, টিকে থাকার শর্ত
**লক্ষ্য:** ০.৪৭৮ pipeline-এর ❌ চিহ্নিত উপাদানগুলো নিজেদের প্রকাশিত কোড দিয়ে বানানো উপাদানে বদলানো।

| ধাপ | কাজ | কোড বা ডেটা কোথা থেকে |
|---|---|---|
| ১ | `fpnet_full1`-এর বদলে **dmitriigluzdov fold-safe FPNet** (৫টা fold মডেল বা সব ডেটায় train করা একটা) | `train_fpnet.py` প্রকাশিত আছে, তাই সরাসরি eligible |
| ২ | **v4b ranker নতুন করে train:** fold-safe FPNet দিয়ে OOF simulation row বানাব। fold k-র অণুর row হবে fold k বাদ দিয়ে train করা মডেল দিয়ে, তাই leakage থাকবে না। তারপর LightGBM | `Engine.run(exclude=…)` simulation সমর্থন করে, `ranker.py`-তে `RankerBag` আছে, generator আমরা নিজেরা লিখব |
| ৩ | PubChem channel-এর FPNet A+B-এর বদলে fold-safe ensemble | — |
| ৪ | `fe_A/B/D` family: হয় fold-safe দিয়ে আবার বানাব, নয়তো বাদ দিয়ে ranker train করব | — |
| ৫ | Engine 2: prvsiyan-এর প্রকাশিত builder দিয়ে row আবার বানাব, অথবা নিজেদের harness থেকে | — |
| ৬ | Pool আর PubChem tier নিজেদের script দিয়ে আবার বানাব (download-এর তারিখ সহ) | COCONUT, PubChem, train |
| ৭ | ICEBERG/GLACIER (MSG), popularity prior, sanpier মডেল আগের মতোই থাকবে | ✅ |

- **প্রত্যাশিত ফল:** পাবলিক বোর্ডে ০ থেকে −০.০২। তবে প্রাইভেট বোর্ডে অযোগ্য দলগুলো বাদ পড়লে বড় লাভ।
- **যাচাই:** fold-safe দিয়ে identity-disjoint CV (dmitriigluzdov-এর fold ব্যবহার করে), সাথে আমাদের `work/validation/` suite। লক্ষ্য: পুরোনো version-এর তুলনায় পার্থক্য ≤ ০.০১।
- **সময়:** ~৫–৭ দিন (row বানানো CPU-তে, FPNet-এর জন্য GPU)।
- **শুরুর দ্রুত পরীক্ষা (EXP-1a, ১ দিন):** শুধু ধাপ ১ বদলে Kaggle-এ রান করব, দেখার জন্য FPNet বদলালে কত খরচ হয়।

### EXP-2. নির্ভরযোগ্য validation harness (সব সিদ্ধান্তের ভিত্তি)
- আমাদের `work/validation/`-এ আগে থেকে আছে: ৫-fold, Class-2 proxy (১,৫০০), same-formula panel (১,০৬৩), NP panel (২৫০)। এর সাথে যোগ করব:
  - **Bull-এর তিন-mask simulation** (C1/C2/C3), প্রতি অণুর spectra-র সংখ্যা test-এর সাথে মিলিয়ে, ৫টা draw-সহ ([748524](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748524))।
  - **MSG-trained simulator** (ICEBERG/GLACIER) মাপব শুধু MassSpecGym-এ **নেই** এমন structure-এ। না হলে memorization-এর প্রভাব ধরা পড়বে না।
  - **Enveda-180 positive-mode** row-গুলোতে −০.০০০৫৪৮ Da সংশোধন।
  - Same-formula panel আলাদা আলাদা library থেকে নিয়ে মাপা।
- **গ্রহণের শর্ত:** paired bootstrap-এ গড় লাভ > +০.০০৫, বেশিরভাগ fold-এ উন্নতি, আর NP panel-এ অবনতি না হওয়া।

### EXP-3. Same-formula ranking: যেখানে আসল headroom
- **৩a.** MetFrag-lite parsimony টিউনিং। held-out প্রভাব +০.০২৩ (H), পুরো pipeline-এ সম্ভবত < +০.০০৮।
- **৩b.** Fragmentation-কে আপেক্ষিক feature (gap-to-best) হিসেবে নতুন ranker-এ (EXP-1-এর ধাপ ২-এর সাথেই)।
- **৩c.** Tanimoto-to-twin আর ranker probability মিশিয়ে rank ২–২৫ সাজানো ([742088](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742088))।
- **যাচাই:** same-formula panel-এ MRR, Top-1।

### EXP-4. Transduction (অনুমোদিত, এখনো কেউ ফল প্রকাশ করেনি)
- একই extract-এর NP প্রায়ই এক family-র হয়। একটা test অণু আত্মবিশ্বাসের সাথে চিহ্নিত হলে, spectrally কাছাকাছি অন্য test অণুর analog candidate-দের boost দেব।
- **প্রত্যাশা:** অনিশ্চিত (০ থেকে +০.০১)। সম্পর্কিত structure-এর cluster held-out রেখে simulation করে যাচাই করব।

### EXP-5. সস্তা পরিবেশগত পরীক্ষা
- train-এর Enveda-180 positive-mode-এ −০.০০০৫৪৮ Da সংশোধন। library match কম হলেও কিছুটা উন্নত হতে পারে।
- নোটবুকে কোনো hard-coded `400` বা decoy-ID লজিক আছে কিনা audit।

### যা করব না
পাবলিক fork-এর মধ্যে সেরাটা বাছাই, LB দেখে POP_LAM/REL_TH টিউন করা, gate ছাড়া Class 3 generation, বড় DB যোগ করা, NIST বা যার eligibility নিয়ে প্রশ্নের উত্তর আসেনি এমন ডেটা (EnvedaDark, BMDMS-NP)।

---

## ৫. ফাইনাল দুটো সাবমিশন বাছাইয়ের কৌশল
1. **রক্ষণশীল:** ০.৪৭৮ lineage-এর সেরাটা। পাবলিক বোর্ডে ভালো, কিন্তু eligibility ঝুঁকি আছে।
2. **নিরাপদ:** EXP-1-এর eligible pipeline। পাবলিক স্কোর একটু কম হলেও অযোগ্য দলগুলো সরলে প্রাইভেট বোর্ডে রক্ষাকবচ।
- ≤ ০.০০৫ পাবলিক পার্থক্য দিয়ে বাছাই করা যাবে না ([753511](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753511), [753525](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753525))।
- Host এখনো বলেননি দুটো selection-এর একটা reproducible হলে কী হবে। তাই **দুটোই eligible রাখা সবচেয়ে নিরাপদ।**

## ৬. সময়রেখা (৩৮ দিন বাকি)
| সময় | কাজ |
|---|---|
| ৭–৯ নভেম্বর | EXP-1a (FPNet বদলের খরচ মাপা), EXP-2-এর harness সম্পূর্ণ করা |
| ১০–২০ নভেম্বর | EXP-1-এর ধাপ ২–৬ (ranker আর engine-2 retrain, pool rebuild) |
| ২১–৩০ নভেম্বর | EXP-3 (same-formula), EXP-4; প্রতিটা harness দিয়ে যাচাই, পাস করলে তবেই সাবমিট |
| ১–৭ ডিসেম্বর | reproducibility package (training code, data version, README); টিম merge-এর সিদ্ধান্ত |
| ৮–১৪ ডিসেম্বর | ফাইনাল দুটো বাছাই |

## ৭. Discussion-এ উল্লেখ করা কাজের resource
- **dmitriigluzdov/casmi26-fold-safe-fpnet:** ৫টা fold মডেল, training code সহ (eligible)
- **dmitriigluzdov/casmi26-identity-disjoint-validation-folds**, **natural-product-panel-benchmark:** validation-এর জন্য
- **MIST checkpoint:** Zenodo 23303289 (MIT, MSG; host অনুমোদিত)
- **DreaMS SSL:** Zenodo 10997887
- **Harmonized GNPS + MSG:** Zenodo 20042904, CC BY 4.0
- **Enveda-180 Zenodo:** 21346580 (train-এ নেই এমন ৮১৬টা structure)
- **Engine-2 rank-2 insert-এর নোটবুক:** `antriksharya/casmi26-v7c-e2rank2-0-443`
- **৩টা mask দিয়ে validation harness:** YahiaZakaria20 ([745952](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745952))। টিম merge করতেও আগ্রহী, সাথে সপ্তাহে ৩০ GPU ঘণ্টা।
