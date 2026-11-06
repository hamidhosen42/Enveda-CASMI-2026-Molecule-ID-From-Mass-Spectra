# CASMI26 forum notes — part2 (older half: 2026-09-15 … 2026-10-11)

Source: `work/discussions/part2.md` (≈46 topics, 2,919 lines), read in full.
Citation format: `[topic id / author]`. "Host" = David Healey, Marie Killian (Enveda), inversion / Ashley Oldacre (Kaggle ADMIN).
Everything not said by a host is a participant claim; numbers are as reported, not verified by us unless stated.
Note: nothing in part2 mentions the Python 3.13 image change; environment items below are pre-change.

---

## 1. Official / host statements and rule clarifications

### 1.1 External data and model weights (eligibility)

| Topic | Who | Statement (quoted) | Implication for us |
|---|---|---|---|
| 741857 | David Healey (2026-09-18) | "Yes, thank you for asking. PubChem structures for retrieval are acceptable for prize-eligible solutions." | PubChem channel OK. |
| 741857 | David Healey (2026-10-11) | "Yes, submitting subsets of PubChem is fine for prize-eligible solutions." | Packaging a formula/mass-filtered PubChem subset as a Kaggle Dataset is OK. |
| 741857 | Mazzutti (2026-10-10, question) | Asks whether PubChem CID→PMID literature counts used as a ranking term ("popularity prior") are prize-eligible. | **No host answer in part2.** Check part1 / later. Our popularity prior is in the same family. |
| 743234 | David Healey | "Yes, COCONUT's own license is sufficient." (re COCONUT 2.0, incl. sub-collections with NC terms such as FooDB) | No need to filter COCONUT by sub-collection. |
| 741912 | David Healey | "Spectra generated from COCONUT structures with CFM-ID is fine; compliant with the external data policy." / "LGPL-licensed runtime dependency is fine also." / obligations: "make sure all versions are documented to be reproducible." "(guidance for solution eligibility not legal advice)" | In-silico libraries OK; document versions. |
| 743774 | David Healey | "CFM ID 4 is fine. It's published by a major lab in a major journal, so we'll proceed with the assumption that the authors had permission to distribute the weights." (stock CFM-ID 4 ESI models are METLIN-trained) | CFM-ID 4 stock models and CFM-ID-based ISDB (CC BY 4.0) usable. |
| 742991 | David Healey | "For the purposes of solution eligibility, we consider MassSpecGym and models trained on it and released with permissive licenses as fair game." To avoid: "datasets like NIST, whose licenses aggressively restrict distribution of model weights (or proprietary commercial datasets like METLIN, or those distributed by the mass spectrometer companies)". | ICEBERG 2.1 MassSpecGym checkpoints, MIST/FRIGID encoders OK. (Note the tension with 743774: METLIN-trained CFM-ID 4 was accepted anyway.) |
| 744338 | David Healey | "Yes, MassSpecGym is allowed, so is GLACIER" (MassSpecGym-trained GLACIER weights from coleygroup/ms-pred) | Our GLACIER use is eligible (if MassSpecGym checkpoint, not NIST one). |
| 742193 | David Healey | "We can't blanket approve all open weights models. It should be fine as long as the open weight model is distributed in compliance with the license for the data it was trained on." Later: MassSpecGym-type data fine, "as are any models trained on this competitions train.parquet … (enveda-np-examples we neglected to assign a specific license to but should also be considered open source)". NIST, METLIN, Thermo/Bruker/SciEx data "to avoid". | FPNet/LGBM trained on train.parquet OK. |
| 741844 | David Healey | "The main question with model weights is whether the license for the data in question allows redistribution (even noncommercial redistribution) of derivatives like model weights. If so, then you should be fine to use it." | |
| 745604 | Marie Killian | "Yes, DreaMS weights are allowed." (CC BY 4.0, Zenodo 10997887; GeMS pretraining + MoNA fine-tune; NIST20 used only for evaluation) | DreaMS usable. |
| 742011 | David Healey | "Yes, chemberta is open source" | |
| 743569 | David Healey | "Yes you can use the Zenodo release" (Enveda-180, Zenodo record 21346580, CC BY 4.0) for training and as reference library. | |
| 745148 | Marie Killian | 816 InChIKey14 in the Zenodo release absent from train (3,193 spectra; 408 [M+H]+), plus ~2,900 structures only with in-source-fragment adducts: "They likely were filtered out in the train.parquet preparation. Data in the Zenodo release of Enveda-180 are fine to use." | Extra timsTOF reference/training data legally available (drug-like chemistry though). |
| 745228 | Marie Killian | "Newer releases of public datasets are fine to use and CC BY-SA records are acceptable." (GNPS external.gnps2.org, MassBank 2026.03, MoNA exports; asker proposed dropping NC/ND and NIST/HMDB-derived records) | Newer GNPS/MassBank/MoNA allowed; safest to keep CC0/CC BY/CC BY-SA records only (asker's own filter; host did not say NC records are OK). |
| 743236 | David Healey | "The Competition Data in train.parquet is a compilation of open-source databases, and so models trained on it can be open-sourced. … the **test** data when it is released will be restricted to noncommercial use." "the winning solutions should be open-sourced. And the artifacts you describe seem acceptable open-source-derived solutions." (PubChem mass index, COCONUT table, train-derived reference library, weights as private datasets + rebuild scripts) | Our private-dataset packaging is acceptable; must be open-sourced if winning. |
| 741876 | David Healey | Training on competition data in a private Hugging Face / cloud environment and bringing weights back: "Yes, you can do that." | Off-Kaggle training is allowed. |

### 1.2 Metric and submission format

| Topic | Who | Statement |
|---|---|---|
| 742274 | David Healey | "Empty entries are discarded before ranks are assigned. A;;B is read as two guesses, so B is at rank 2, not rank 3. A trailing ; is not a guess and does not affect your score" |
| 742274 | David Healey | Metric code: https://www.kaggle.com/code/metric/casmi-mean-reciprocal-rank |
| 742274 | David Healey | "Class 3 is absent from both PubChem and COCONUT." |
| 741851 | inversion | "I added a link to the scoring notebook in the Evaluation section of the Overview page." (Question also asked whether unparseable / duplicate-key guesses consume a rank — not answered explicitly; see 742088 for empirical evidence.) |
| 744556 | David Healey | "Yes, solutions are stereo-stripped before canonicalization." (Asker showed stereo vs no-stereo SMILES can give different tautomer-canonical InChIKey14 with RDKit 2026.03.3.) |
| 746878 | inversion (ADMIN, 2026-10-07) | "The metric has been updated to `RemoveStereochemistry`. This will be applied retroactively within the next 12 hours, as well as to all future submissions." → our submitted SMILES are now stereo-stripped by the metric too; stereo spellings no longer split keys. |
| 742042 | Frenio Redeker (participant, quoting Overview) | "A submission is rejected if it is missing the molecule_id or smiles column, is empty, contains nulls in either column, repeats a molecule_id, or gives more than 25 semicolon-separated guesses for any molecule." |

### 1.3 Test set / LB facts

| Topic | Who | Statement |
|---|---|---|
| 741404 | David Healey | "the public leaderboard score is calculated not on the contents of the test.parquet downloadable dummy file (which … just contains a sample of Enveda-180 spectra …), but rather on the public split of the Hidden test set provided to your submission notebook." |
| 745715 | inversion (2026-10-07) | "There is no overlap in IDs between train and test, or between dummy test and rerun test. It's a relatively low-observation test set, so participants should be careful that they don't interpret noise with causation." → the public notebook `imranarif536/casmi26-v44-pairtail-locked-top1` (hard-codes the 400 visible id→SMILES to rank 1; 0.402→0.417) cannot be exploiting an id leak; that +0.015 is noise or a side effect of other changes. |
| 746954 | inversion (ADMIN, 2026-10-07) | "The rerun test data has been updated to fix a tiny (mass of an electron) error in some of peak masses. A rerun of all submissions will begin shortly, and published tomorrow." (Follows 743395 below; David Healey there: "Tracking down which test spectra were processed with this version.") |
| 743368 / 743569 | David Healey / Marie Killian | CCS/ion mobility: "Its deliberately excluded; the test set has no CCS values." / "No, the test set does not include 1/K0 or CCS. It has the same columns as provided in test.parquet." |
| 745758 | Marie Killian | "We will not provide the breakdown of the test set, but our hope is that there are enough novel structures to make it worth working on them." → Class-3 share is non-trivial but undisclosed. |
| 741471 | inversion (ADMIN, 2026-09-15) | "There has been a small update to the training data, adding water loss adducts to some of the samples. It is recommended that you re-download the file." |
| 745866 | PC Jimmmy (participant, not host) | "test and sample submission are both replaced." Rerun tracebacks are never provided. |
| 742463 | inversion | "We are unable to provide individual support for unsuccessful runs." → https://www.kaggle.com/code-competition-debugging |
| 741756 / 742278 | data page quoted by c-number, PC Jimmmy | "the file you see is comprised of examples from the training dataset; it will be replaced by the hidden test set during re-run, and will be approximately the same size." |
| 741423 | starkhushi (citing data page) | Hidden test described as neutral mass 157–1,159 Da (median 348), 1–16 spectra per molecule, 10 documented adducts; visible file only 246–439 Da and 7 of 10 adducts. |
| 740671 | Ashley Oldacre (ADMIN) | Discord is public and unmonitored; "private sharing of competition code or data outside of your team is, as always, not permitted." |
| 741791 | inversion | Java/Vulkan GPU backend: "I don't know that anyone's done it. It *might* be possible?" |

### 1.4 Unanswered host questions (as of part2)
- Popularity prior from PubChem CID-PMID counts eligibility [741857 / Mazzutti].
- Whether duplicate spectra with conflicting labels (22 msdial/riken pairs) should be corrected [744446 / Benedek Brandschott]; acquisition-level provenance id [744446 / Yanamii].
- Public/private split balanced by class? hidden test ~1,500 vs ~2,500 spectra? [745103 / OrDant].

---

## 2. Techniques reported as helping (with numbers, baseline, credibility)

Credibility key: **H** = validated on leak-checked CV with n≥~250 and/or multiple panels; **M** = CV but single panel / tuned on eval set, or LB with large delta; **L** = single public-LB delta (≈130 molecules, noise SE ≈0.016 between submissions per 743254).

### 2.1 Pipeline-level / pool
- **COCONUT candidates + analog propagation** [742055 / starkhushi]: library search 0.158 → +COCONUT ranked by analog propagation 0.223 → +newer COCONUT release 0.243 → +gated library term 0.250 → +in-silico fragmentation channel 0.283 (own pipeline, public LB). Credibility L–M (large steps, LB only). Already in our lineage.
- **Mass-shifted analog score** `Σ_a Sim(q,a)^4 · Tanimoto(f_c,f_a)`, ±CH2/±OH/±hexose shifts; FPNet 6-layer transformer → 6,930 bits, score = f_c·z; 31-feature HistGBM, 4 seeds × 2 prior settings + confidence gating; ±8.5 ppm [741745 / haideptry]. LB path 0.149→0.193→0.205→0.239→0.339. Credibility L (LB only), historical — this is the ancestor of our v4 engine.
- **PubChem popularity prior** [748068 / Aryan Awasthi]: same model and candidates, public LB 0.146 → 0.221 (+0.075) on a class-2/3-type setup; on his CV it was +0.50 (0.11→0.61). Credibility M (large LB delta, ≈9 molecules' worth). Key point: CV built on library molecules overrates popularity by ~7×.
- **PubChem as full candidate source**: +0.002 LB; restricted to tail slots 16–25: +0.001 LB [742088 comment / DancingLumberjack]. Credibility L, i.e. ≈0. Udam says PubChem ∪ COCONUT pool "net positive … but only together with a ranking step that can handle same-formula decoys" [743254 / Udam Liyanage], no number.
- **Locking/engine-confidence** — see negatives (CV up, LB down).
- **Multi-spectrum aggregation feature** [742055 comment / DancingLumberjack]: CV +0.019 at own spectra counts, +0.0065 ± 0.0033 count-matched (5 draws); full-count CV predicted +0.006 and LB moved +0.008. Credibility M–H (CV-predicted and LB-confirmed, within noise). Feature itself not disclosed.

### 2.2 Fragmentation scorer (MetFrag-lite) tweaks [743254 / NeckBeard]
Baseline: MetFrag-lite, all cleavages equal, sqrt intensity, 0.01 Da, H shifts −2..+2. Isomer panel = all same-formula candidates, 241 enveda-np-examples molecules (median 46 candidates, p90 168).

| change | ΔMRR (panel) | t |
|---|---|---|
| down-weight 2-bond cleavages ×0.6 vs 1-bond | +0.030 | +2.6 |
| linear intensity instead of sqrt | +0.017 | +2.0 |
| tolerance 0.005 Da instead of 0.01 | +0.005 | +1.0 |
| H shifts −2..+3 instead of −2..+2 | +0.010 | +1.2 |
| all four combined (tuned on this panel) | +0.065 | +4.6 |

Held-out re-measurement with frozen config (panel MRR baseline → new, n):
gnps 0.576→0.607 (+0.031, t1.99, 250); riken 0.406→0.427 (+0.020, t1.66, 250); mona+msdial 0.385→0.424 (+0.039, t2.82, 250); massbank 0.474→0.481 (+0.008, t0.64, 250); **pooled held-out +0.023 ± 0.007, t3.45, n=1000**. Tuning-on-eval inflation ≈2.8×. LB 0.341 → 0.336 (no visible change). Credibility H for the panel effect, but expected full-pipeline effect ≈ +0.023 × ~1/3 (isomer-limited share) minus overlap → < +0.008 [Udam's conversion rule, 743254]. Contradicting evidence: alex chilton found the whole MetFrag-lite channel worth +0.0025 by leave-one-out [742055]; starkhushi's top-3 choice test showed no fragmentation variant above chance (0.181–0.292 vs 0.333 random, n=72, SE 0.056) [742055].
- Principle reported by both NeckBeard and Udam: "how few cleavages does this candidate need" (parsimony) carries the signal; hand-written bond propensity rules do not.

### 2.3 Isotope / physics
- **M+1/M0 isotope ratio → carbon count** [743254 / NeckBeard]: on spectra with precursor >30% of base peak and low CE, log(obs)=0.998·log(theory)−0.083, residual sd 0.251 → C count ±~25%; usable for ~41% of molecules; +0.011 MRR on top of precursor mass alone (their setup, within-formula? — likely formula ranking). Dropped by them. M+2 suppressed ~9×, unusable. Credibility M. Note for us: formula is already right >95% of the time [745468 / Adarsh], so likely ~0 marginal.
- **Collision-energy depth** for isomers: 80.3% separation on a selected cohort but moves 4/249 molecules [742055 / alex chilton] → negligible.

### 2.4 Other modelling
- **Second FPNet trained with public recipe** (BCE + 10 ppm window hard negatives, merge augmentation, bit-prior init): window MRR 0.548 vs bank A 0.579; adds ~0.002 in ensemble [745952 / YahiaZakaria20]. Credibility M.
- **Extra FPNet seeds (4-model ensemble)**: 0.335 → 0.337 LB [742055 / starkhushi] (noise).
- **Blending Tanimoto-to-twin with ranker probability**: reordering ranks 2–25 by Tanimoto-to-library-twin gave the exact same LB (0.324) as ranker probability, but the tail sets differed in ~90% of rows → suggests blending [742088 / Victor alexandre]. Untested; L.
- **MIST** (encoder in ICEBERG `frigid_pretrained_checkpoints`): "a little traction … not a lot" for same-formula separation [742055 / alex chilton]. No numbers; L.
- **Same-formula isomer panel as dev metric** (truth + best-scoring wrong same-formula candidates, capped at a few dozen, ordered by first stage) — more sensitive than overall MRR; require effect to hold on panels from several source libraries [743254 / Udam Liyanage]. Methodology, credibility H.

### 2.5 Reported CV levels (for calibration of our own CV)
- Three-mask validation on fork of public fusion pipeline (LB 0.413): class-1 0.933 / class-2 0.630 / class-3-mode 0.347 [745952 / YahiaZakaria20]. "class-3 mode" here = held-out structures also removed from engine pool, PubChem "already in pool" set and PubChem gate window.
- v4 engine on np-examples split: truth #1 for 236/250, fused list keeps only 100 at #1 [745952 / YahiaZakaria20].
- Class-2 CV decomposition (250 NP structures, all spectra purged): rank-1 0.580, rank-2-only 0.070, ranks 3–25 only 0.051, truth in top-25 96%, recall failures 1.6% [742088 comment / DancingLumberjack].
- Oracle on 249 held-out NPs (class-2 condition): shipped 0.7315; same-formula blockers removed 0.9869; truth rank-1 everywhere 1.0 → same-formula separation is 95.1% of gap [742055 / alex chilton].
- Regime B 0.584, Regime A 0.846 MRR@25 [743974 / Adarsh].
- octaviograu notebook: ~0.94 MRR / 0.99 R@25 class-1-like; ~0.55 / 0.92 class-2-like [741659 / Mahou Lettuce citing].
- Plain library search on NPs that have reference spectra: MRR@25 0.907 [741404 / José Freitas]; ~0.92–0.93 [741597 / haideptry citing prvsiyan].

---

## 3. Negative results (did NOT help)

| What | Numbers | Source | Notes |
|---|---|---|---|
| Locking v4 engine's confident picks into fused list | val 0.63 → 0.89, LB 0.413 → 0.409 | 745952 / YahiaZakaria20 | np-examples are well-documented structures; unlike test class 2. |
| ICEBERG in fusion | adopted as "+0.013" in one version, later dropped "with ICEBERG 0.402, without 0.417" — never CV-checked | 748068 / Bull | Contradictory LB evidence; treat as unknown. |
| ICEBERG as learned ranker feature | +0.0015 in >100-candidate stratum | 742055 / alex chilton | ≈0. |
| `rel > 250` PubChem promote-to-rank-1 rule | only justification `# Skomuro LB 0.403 Rule` | 748068 / Bull | Threshold has no CV basis — candidate for re-tuning on CV. |
| Fine-tuning FPNet on timsTOF (half-batch enveda-180) | held-out np hard-neg top-1 0.459→0.491 (merged), 0.433→0.464 (single); LB 0.337 → 0.328 | 742055 / starkhushi | timsTOF in train = 99.9% enveda-180 (1,153,785 of 1,154,969 rows) → it is a chemistry shift [742055 / DancingLumberjack]. |
| Own FPNets replacing originals | offline hard-neg top-1 0.694 / 0.640 on random 2% split; LB 0.330 vs 0.335 | 742055 / starkhushi | Random structure split leaks. |
| "Popular fork" settings (8.5 ppm, sim⁴, 100 analogs, W1 0.45, ChEBI/LIPID MAPS) | 0.335 → 0.335 | 742055 / starkhushi | |
| Derivative candidates (±O, ±CH2, ±hexose, +acetyl, ±2H on strong analogs) | 0.337 → 0.335 | 742055 / starkhushi | Fired on hidden test, no gain. |
| Two-ranker engine (prvsiyan 0.65 + megayak 7-library 0.35) | 0.323 vs 0.335 | 742055 / starkhushi | In his fork; our lineage uses a two-ranker second engine — gain in our pipeline came via RRF fusion. |
| Generated candidates added to final list (even only for predicted-novel molecules) | "has not yet paid off on the leaderboard" | 743254 / Udam Liyanage | Novelty simulation by deleting truth overstated reach ~3×. |
| Blind PubChem isomer expansion | LB 0.335 → 0.205 (top-50 isomers by FP model) | 743254 / NeckBeard citing public measurement | Class-2 MRR 0.52 → 0.35 in prvsiyan notebook [741659 / Mahou Lettuce]. |
| Wider ppm windows | 8.5 → 10 ppm: candidate counts essentially unchanged (99% timsTOF precursors within ~5 ppm) | 743254 / Udam; 741745 / haideptry | Window not a lever. |
| Curated-DB membership flags (ChEBI, LIPID MAPS, NPAtlas) | "looked great on public holdouts and hurt on the leaderboard"; contained none of the missing molecules | 743254 / Udam | Holdout molecules over-represented in curated DBs. |
| NPAtlas / LOTUS as pool extension | NPAtlas +1,113 structures (0.16%), 45 in 279–374 Da band, 0 holdout truths; LOTUS 97.5% already contained, 0 truths | 742055 / alex chilton | |
| Connectivity scoring | +0.0000, 0/10 splits positive | 742055 / alex chilton | |
| Formula/sub-formula gate | +0.0000; fit chose weight 0.0 in 10/10 splits | 742055 / alex chilton | |
| S-CNLF (base neutral loss) | truth hits own base loss 45.4% vs decoys 18.6%, fails 54.6% | 742055 / alex chilton | |
| Ring-cut infeasibility | paired test p=0.023 on blocked pairs; marginal −0.00178 (3/247 molecules) | 742055 / alex chilton | |
| DreaMS embeddings for blocked same-formula pairs | AUC 0.88 general same-mol vs same-formula, but truth closer than blocker in 20/42 (below chance); 51.9% diff-scaffold (n=27), 40.0% near-twins | 742055 / alex chilton | Caps any DreaMS-teacher structure encoder. |
| Halogen (37Cl) isotope signal | 8.5% precision vs known structures (decoy control was invalid) | 742055 / alex chilton | |
| Fragmentation: bond-propensity weights / 3-bond cleavages / penalising many-path fragments / chance baseline | −0.002 / −0.031 / −0.015 / ~0 (panel) | 743254 / NeckBeard | |
| Filler junk SMILES to pad to 25 | whole submission scored 0.000 (twice) | 742088 / Victor alexandre | Contradicts nothing official, but host said empty entries are discarded — junk (unparseable) strings are not empty. Never pad. |
| Isotope M+1 carbon count | +0.011 on top of precursor mass; dropped | 743254 / NeckBeard | |
| Hard-coding visible molecule_id → SMILES at rank 1 | 0.402 → 0.417 reported, but host: no id overlap | 745715 / Zihao Ou; inversion | Any gain is noise. |

---

## 4. Data / test insights

### 4.1 Class mix estimates (all participant estimates; host refuses breakdown [745758])
- **16% / 45% / 39%** (class 1/2/3) from prvsiyan's analog-propagation notebook, LB-probed [741597 / haideptry]. Derivation: library-only submission LB 0.151 ÷ class-1 MRR ≈0.93 → f1 ≈16.2%. Class 2: haideptry's own equation (0.094 ≈ f2 × 0.996 × 0.521) gives f2 ≈ **18%**, not 45% — he admits 45% "depends on broader calibration/assumptions". **So 45/39 is weakly supported.** Treat class 3 share as uncertain (≈30–60%).
- haideptry's own tiers: ~10–15% library match, ~45–55% DB-known, ~30–40% novel [741745].
- Retrieval-only ceiling under 16/45/39 = 0.61; DancingLumberjack's measured class-2 ranking puts realistic retrieval at ~0.44 [742088 comment].
- MarvinTMB (public #1 on 2026-10-09): "analytical estimate is around 0.76, with a more realistic maximum probably around 0.55" (by class, from his model accuracies) [746302]. Current public #1 = 0.525 ≈ his realistic max.
- Probe submissions (on the public split, ~130 molecules — the poster wrongly frames it as "/400 rows") [742088 / Victor alexandre]: library twin only at rank 1 → 0.275; ranker #2 only → 0.055; ranks 3–25 only → 0.059; full top-25 0.324. Top-25 perfect-rerank ceiling ≈0.40 for that pipeline. Implies ~27.5% of public molecules have a correct library twin (higher than the 16% class-1 estimate — note this was with pool = train+COCONUT+ChEBI/LIPID MAPS, so "twin" = analog-route rank-1 hits too).
- Class 2 validation trap [748068 / Aryan Awasthi]: by PubChem popularity alone, the answer is #1 in its 10 ppm window for 67% of enveda-np-examples molecules but ~0% for enveda-180 molecules without public spectra (top-25: 99% vs 0.7%). Class-2 test molecules have no public spectra by definition → library-molecule CV overstates priors.
- Udam: novelty simulations (delete truth, see if derivative generator recovers it) overstate reach ~3× vs genuinely absent molecules [743254].

### 4.2 LB noise
- Public LB ≈130 molecules (participant estimate) → one molecule moving from >25 to rank 1 ≈ +0.008 [748068 / Bull]; SE of difference between two submissions ≈0.016; offline gains <~0.03 invisible on LB [743254 / Udam].
- Resubmission noise from ranker seed ≈0.006 [742055 / starkhushi citing prvsiyan]; HistGBR random_state=None: 0.292 vs 0.298 [742088 / Victor alexandre]; GBDT retrain seed moved holdout up to ±0.007 [743254 / Udam]; DancingLumberjack treats <~0.006 as unmeasurable; their recent subs spanned 0.318–0.327 [742055].
- Host: "relatively low-observation test set … don't interpret noise with causation" [745715 / inversion].
- Our gap 0.478 vs 0.525 = 0.047 ≈ 3 SE: real, but ~6 molecules at rank 1.
- Private LB = the remaining ~270 molecules (≈2× public) — lineage selected on public LB will regress [748068 / Bull].

### 4.3 Validation construction facts
- The 250 enveda-np-examples structures have **55,599** spectra in 8 other libraries (riken/gnps/mona/massbank/pluskal_ms2/msdial/drug_plus/masaryk); hold out by InChIKey14 across every library and assert zero self-match (best cosine 0.000) [742055 / DancingLumberjack; confirmed by alex chilton]. Holding out by ingest_lib gives inflated CV 0.33–0.37 [741597 / haideptry].
- Spectra per molecule: public test copy averages **3.03**; holdouts 4.34 / 4.99 / 4.74 → resample CV to test counts; single draw ±0.011, average ≥5 draws; capping drags realised mean (2.5 vs target 3.03) [742055 / DancingLumberjack, alex chilton]. (Caveat: 3.03 is from the *visible* file, which is enveda-180 drawn; hidden is "approximately the same size" — 1,213 spectra / 400 = 3.03.)
- Don't mix count-matched and full-count CV deltas when translating to LB (mis-predicted a submission by 4×) [742055 / DancingLumberjack].
- Proxy disagreement: public-library class-2 holdout vs small timsTOF NP panel each predicted LB for different changes; timsTOF panel better for NP-specific changes [743254 / Udam].
- `fpnet_full1` was trained on all training data → the v4 pipeline as built cannot be validated on held-out train; need a holdout-trained FPNet [748068 / Bull]. YahiaZakaria20 has an FPNet training kernel that holds out np-examples in v4 checkpoint format [745952].
- Bull's CV: 425 held-out structures + 170 final-check structures, 3 draws each ≈2,900 queries, one structure ≈0.002 [748068].
- Aryan Awasthi's "validation that behaves like the test" uses enveda-180-style molecules with no public spectra [748068].

### 4.4 Failure anatomy (ranking, not recall)
- Class-2 CV, 250 NPs: truth absent 1.6% (+0.016 headroom), truth at 2–25 40% (+0.274), >25 2.4% (+0.024) → ranking : recall ≈ 17:1. Recall failures: 2 formula mismatch, 1 outside ±10 ppm, 1 not in COCONUT [742055 / DancingLumberjack]. Caveat: holdout 99.6% COCONUT-covered by construction, so CV can't measure DB coverage [742088 comment].
- 36/250 at rank 2, 23 at rank 3; truth's analog score median ~90% of winner's; only 2% of ranking failures analog-poor; median Tanimoto(truth, winner) 0.48, only 20% >0.7 [742055 / DancingLumberjack]. alex chilton: 42 at rank 2, median Tanimoto 0.4919, 26% >0.7; ~83 candidates per window of which ~66 share the truth's formula; 40/42 rank-2 blockers have the exact formula, 69% different Murcko scaffold.
- Wrong winner same formula ~98% [743254 / Udam]; formula correct >95% [745468 / Adarsh].
- Truthseeking: library matching scores zero once whole structures held out; PubChem contains answer ~96% of held-out spectra but ~10,000 candidates each; single-bond fragmentation 16.7% top-25 vs 8.9% mismatched-spectrum control [744417].

### 4.5 Spectra / mass / adduct facts
- Test spectra: median 230 raw peaks, 93% of peaks <1% rel. intensity (77% <0.1%); median 18 peaks at 1% floor, 52 at 0.1% [741641, 741423 / starkhushi]; José Freitas: 82% below 1%, at 1% floor test 18 vs train 14 [741404].
- Precursor peak present (±0.01 Da) in only 56% of test spectra; ~3% of peaks above precursor (+2 Da isotope allowance) [741423]. MS2 lists retain precursor and M+1/M+2 [743254 / NeckBeard].
- Multi-adduct neutral-mass agreement: median 1.3 ppm, p90 3.1 ppm (108/400 visible molecules with >1 adduct) [741423]. 99% timsTOF precursors within ~5 ppm [743254].
- Polarity: 276 positive-only, 27 negative-only, 97 both (visible) [741423]. Only 24% have full positive ladder (20/40/60 + merged) [741423]. Merged `20,40,60` spectrum's mean fragment/precursor 0.57 vs 0.64/0.44/0.36 at 20/40/60 eV [741423].
- `collision_energy_orig` negative in negative mode; use `collision_energy_ev` [741641].
- Visible test: 79% [M+H]+, 16% [M−H]−, no dimers; train 13% dimers; train precursor min 2, max ~2.4M (parse errors); CE strings `60`,`60.0`,`[60.0]`; instrument ~15 spellings [744011 / Md Kishor Morol]. (Visible-file stats are enveda-180, not hidden test.)
- **Calibration offset**: enveda-180 positive-mode calibrants used neutral Na mass (22.989769) instead of Na+ (22.989221) → positive references 0.55 mDa too heavy; observed fragments read 0.49 mDa higher in [M+H]+ than [M−H]− at all m/z; fix: subtract ~0.5 mDa from positive-mode MS2 m/z [743395 / Bryce Hedelius]. Host then fixed "a tiny (mass of an electron) error in some of peak masses" in the **rerun test** [746954]. Implication: hidden test positive spectra are (now) corrected, but training enveda-180 (and presumably the Zenodo release) positive spectra may still carry +0.5 mDa → small train/test m/z shift; matters only for tolerances ≤~5 mDa.
- Adduct labels: 6.9% of library rows (174,977/2,532,125) have labelled-adduct neutral mass >10 ppm off; on a 40k sample 40.1% rescued by an alternative adduct, 12,043/16,037 rescues are `[M+CH2O2-H]-` formate mislabels (GNPS/MassBank artefact). enveda-np-examples: 0/250 miss under labelled adduct → don't re-hypothesise adducts on test; clean formate mislabels for training [742087 / DancingLumberjack]. Separate claim: an adduct-standardisation bug corrupting ~40k rows [740671 / Amirah Alimi], unverified.
- 22 pairs of byte-identical spectra with different InChIKey14 (6 isomer pairs; msdial vs riken, e.g. bergapten vs xanthotoxin) [744446 / Benedek Brandschott].
- Shipped `inchikey14` is not tautomer-canonical: of 66,490 NP-library structures, 2,904 (4.4%) change key; they collapse to 63,449 distinct [742042 / Tim]. ~8% of holdout molecules had a tautomer copy of truth under a different PubChem key [743254 / Udam] → dedupe 25 slots with the metric key.
- Train: 2,539,575 spectra, 275,810 structures, 51,291 formulas (~5.4 structures/formula); enveda-180 ≈45% spectra, 66% structures; enveda-np-examples 1,151 spectra / 250 structures [741423]. enveda-180: 1,153,785 spectra / 182,941 structures (data page, quoted 743569).
- Static-artifact trap: any mass/formula-keyed lookup precomputed from the visible test.parquet matches nothing on the hidden rerun and silently falls back to baseline (identical score to 3 decimals is the tell) [744172 / interface kotian]. Relevant if our PubChem subset was filtered by visible-test masses — must be filtered by the full hidden-test mass range (157–1,159 Da) or built live.

---

## 5. New public resources mentioned

| Resource | URL / id | Licence / eligibility | Source |
|---|---|---|---|
| Enveda-180 Zenodo release (816 extra structures w/ standard adducts, ~2,900 with in-source-fragment adducts only) | Zenodo record 21346580 | CC BY 4.0; host: allowed | 743569, 745148 |
| Newer GNPS / MassBank 2026.03 / MoNA exports | external.gnps2.org; MassBank GitHub/Zenodo; MoNA downloads | Host: newer releases OK, CC BY-SA OK; drop NC/ND/NIST/HMDB-derived to be safe | 745228 |
| PubChemLite (CC0) | — (NeckBeard: +385,760 structures not in COCONUT; pool 712k→1,074k) | CC0; PubChem subsets allowed | 743254 |
| PubChem CID-PMID file (literature counts) | PubChem FTP | Eligibility **unanswered** | 741857 / Mazzutti |
| DreaMS weights | Zenodo 10997887; github.com/pluskal-lab/DreaMS; demo kaggle.com/code/hengck23/dreams-structure-from-spectrum-retrival-demo (MassSpecGym_DreaMS_embeddings) | CC BY 4.0; host: allowed | 745604, 744893 |
| GLACIER / ICEBERG 2.1 MassSpecGym checkpoints; MIST encoders (FRIGID) | github.com/coleygroup/ms-pred; github.com/samgoldman97/mist | MIT; host: allowed (NIST-trained ones not) | 744338, 742991, 742055 |
| CFM-ID 4 stock models; ISDB in-silico libraries | Bitbucket cfm-pretrained-models/cfmid4 | LGPL tool; ISDB CC BY 4.0; host: "CFM ID 4 is fine" | 743774, 741912 |
| MassSpecGym | Hugging Face / GitHub | MIT; host: allowed | 742991 |
| GrAFF-MS (Enveda forward model) | github.com/murphy17/graff-ms | Trained on NIST-20 → likely **ineligible** weights (would need retraining on open data) | 744343 / hengck23 |
| dMSdMol (cycle-contrastive GAN spectrum↔molecule) | github.com/ChrisTho23/dMSdMol | not stated | 744343 |
| MS2Mol, EnvedaDark (226 NPs absent from DBs), MS2Prop, PRISM (Enveda papers/announcements) | enveda.com news link in post | papers only | 745029 / hengck23 |
| NPAtlas, LOTUS | — | adds ~nothing to pool (see §3) | 742055, 745029 |
| MassBank harmonized: 139,744 spectra / 20,204 structures, Morgan+MACCS, incl. 648 CASMI 2012/2016 spectra | kaggle.com/datasets/samartalwar/casmi-2026-spectral-library-massbankharmonized | licence not stated (MassBank per-record) — check record licences | 741874 |
| COCONUT 2026-09 Kaggle dataset | kaggle.com/datasets/pri2si17/coconut-natural-products-2026-09 | COCONUT licence sufficient (host) | 741607 |
| Truthseeking experiment compendium (377 pages) + progress report | kaggle.com/datasets/truthseeking/casmi-2026-experiment-compendium; kaggle.com/code/truthseeking/casmi-2026-progress-report | — | 744417 |
| Validation notebooks | kaggle.com/code/aryanawasthiteykik/casmi26-validation-that-behaves-like-the-test ; …/casmi26-the-popularity-prior-trap | — | 748068 |
| starkhushi notebooks: modeling retrieval, EDA+library search, fragmentation check | kaggle.com/code/starkhushi/casmi-2026-modeling-retrieval ; …/casmi-2026-eda-library-search ; …/casmi-2026-fragmentation-check | — | 742055, 741641 |
| EDA (José Freitas) | kaggle.com/code/josefreitasalvesneto/casmi-2026-a-complete-statistical-tour | — | 741404 |
| haideptry 0.339 notebook + review | kaggle.com/code/haideptry/0-339-top-1-4-channel-transformer-analog-ensemble ; …/sota-0-339-casmi26-review-and-methodology | — | 741745 |
| prvsiyan analog propagation baseline (source of 16/45/39) | kaggle.com/code/prvsiyan/analog-propagation-casmi-2026-baseline | — | 741597 |
| octaviograu evidence ranking | kaggle.com/code/octaviograu/enveda-molecule-evidence-ranking | — | 741659 |
| Metric notebook | kaggle.com/code/metric/casmi-mean-reciprocal-rank | official | 742274 |
| Interactive data explorer | kaggle.com/code/sharif485/casmi-interactive-data-explorer | — | 741548 |
| ChemBERTa | — | host: allowed | 742011 |
| Team-up offers with validation harness: YahiaZakaria20 (LB 0.413, three-mask CV, exact local fusion replay, holdout-trained FPNet kernel, 30 GPU h/wk) | 745952 | — | merge option |

---

## 6. Experiment ideas for us (ranked by (gain × credibility) / effort)

Assumed baseline: our v4-family fusion at 0.478 public. Expected effects are guesses grounded in the cited numbers; most single items will be invisible on public LB (<0.016 SE), so validation must be CV-first.

**1. Hygiene audit of the submission (effort: 1 h; gain: protects private LB; credibility H).**
- Change: (a) grep our notebook for any hard-coded visible `molecule_id`→SMILES "locked top1"/pairtail logic inherited from public forks [745715] and remove it; (b) ensure no padding/unparseable SMILES [742088]; (c) dedupe the 25 slots by the metric key (RemoveStereochemistry → TautomerEnumerator.Canonicalize → InChIKey[:14]) [743254, 742042, 746878]; (d) confirm any mass-keyed artifact (PubChem subset, COCONUT window index) covers the hidden range 157–1,159 Da and isn't keyed to visible-test masses [744172, 741423].
- Expected: 0 to +0.01 (tautomer duplicates free slots; ~8% of molecules had tautomer twins in Udam's holdout).
- Validate: run the official metric notebook locally on a CV split; count duplicate keys per row before/after.
- Risk: none.

**2. Leak-free, test-like CV harness with holdout-trained FPNet (effort: 2–4 days incl. one GPU FPNet retrain; gain: enables all below and final-selection decisions; credibility H).**
- Change: hold out ~400–600 NP structures by InChIKey14 across *all* libraries (assert library self-match = 0) [742055]; masks for class 1 (other-library spectra kept), class 2 (all spectra purged), class 3 (also removed from pool + PubChem window) [745952]; resample spectra to ~3 per molecule, ≥5 draws [742055]; retrain fpnet without the holdout (fpnet_full1 sees everything [748068]); add an enveda-180-style "no public spectra" panel for popularity calibration [748068 / Aryan]; add same-formula isomer panels from ≥3 source libraries [743254].
- Expected: no direct LB gain; lets us re-tune `rel > 250`, RRF weights, popularity weight, ICEBERG/GLACIER weights with SE ≈0.002–0.005 instead of 0.016.
- Validate: check harness predicts sign of 3–4 known past LB deltas of ours (e.g. ICEBERG in/out, PubChem channel in/out).
- Risk: the CV/LB mismatch reported repeatedly (np-examples overrate class-1 and popularity); mitigate by weighting panels by assumed class mix (16/45/39 ± wide).
- Shortcut: merge/cooperate with YahiaZakaria20, who reports exactly this harness on the same fusion pipeline plus local fusion replay [745952].

**3. Re-tune popularity prior strength and the PubChem `rel > 250` promotion on a no-public-spectra panel (effort: 0.5–1 day after #2; gain: +0.00–0.02; credibility M).**
- Rationale: prior is real on LB (+0.075 in Aryan's setup) but CV on library molecules overstates it 7× [748068]; the rank-1 promotion threshold has no basis beyond "Skomuro LB 0.403 Rule" [748068 / Bull].
- Change: grid the prior weight / promotion threshold on Aryan-style panel + class-2 panel jointly.
- Validate: CV MRR on both panels; submit only if consistent gain ≥0.01 CV.
- Risk: overfitting to an assumed class mix; eligibility of PMID-count prior unanswered [741857] — if our prior uses PMID counts, keep a fallback variant without it for the second final submission.

**4. Seed-bagging the LightGBM rankers (effort: 2–4 h; gain: variance reduction ≈ ±0.006 → smaller; credibility H).**
- Change: train each ranker with 5 seeds (and/or bagging_fraction) and average scores [742088, 743254, 741745 uses 4 seeds].
- Expected: mean effect ~0, but reduces private-LB variance and stabilises comparisons.
- Validate: CV variance across seeds.
- Risk: runtime (small for LGBM).

**5. Fragmentation scorer parsimony variant (effort: 0.5–1 day; gain: ≤ +0.008; credibility M).**
- Change: in whatever MetFrag-lite/fragment channel we carry (or as a new LGBM feature): 2-bond cleavages ×0.6, linear intensity, 0.005 Da tolerance, H shifts −2..+3; no bond-propensity rules, no 3-bond cleavages [743254 / NeckBeard].
- Expected: held-out panel +0.023 → full pipeline < +0.008 after dilution/overlap [743254 / Udam]; alex chilton says the whole channel is ~+0.0025 [742055]. Low but cheap if the code exists.
- Validate: isomer panels from ≥3 libraries, frozen config; full-list CV.
- Risk: invisible on LB; with 0.005 Da tolerance the positive-mode +0.5 mDa train offset matters (see #8).

**6. Extra legal reference spectra / pool: Enveda-180 Zenodo extras + newer GNPS/MassBank/MoNA (effort: 1–2 days; gain: unknown, plausibly +0.00–0.02 via converting class 2→class 1 hits; credibility L–M).**
- Change: add CC0/CC BY/CC BY-SA records of newer library releases not already in train (by InChIKey14), and the 816 + ~2,900 Zenodo structures, into the library-search channel and optionally FPNet training [745228, 745148].
- Expected: library search is 0.91–0.93 MRR when a reference exists [741404, 741597]; each newly covered test molecule ≈+0.0025 overall (1/400). Zenodo extras are drug-like (enveda-180) so few NP test hits expected; newer GNPS is the better bet.
- Validate: count how many CV-class-2 molecules gain a reference spectrum (should be ~0 by construction) — real validation impossible; rely on "does no harm" in CV + LB.
- Risk: dataset size/runtime; licence filtering bookkeeping; must not include records derived from NIST/HMDB.

**7. Blend structural proximity with ranker probability for the tail (effort: 2–4 h; gain: +0.00–0.01; credibility L).**
- Rationale: Tanimoto-to-library-twin ordering of ranks 2–25 tied ranker ordering (0.324 both) yet chose different answers in ~90% of rows [742088]. Our RRF fusion may already capture this; check whether Tanimoto-to-top-analog is an RRF input.
- Validate: CV on class-2 panel ranks 2–25.
- Risk: low.

**8. Positive-mode m/z correction for training-side enveda-180 (effort: 1–2 h; gain: ≈0 unless tolerances ≤5 mDa; credibility M).**
- Change: subtract 0.00055 Da from positive-mode m/z of enveda-180 (and Zenodo) training/reference spectra, since the hidden test was corrected [743395, 746954]. Only matters for fine-tolerance fragment/formula matching and binned FPNet input at ≤0.005 Da bins.
- Validate: check median [M+H]+ vs [M−H]− fragment offset in train before/after (should go 0.49 mDa → ~0).
- Risk: if not all enveda-180 rows were affected, over-correction; check per-row via common fragments. Don't retrain FPNet just for this.

**9. Training-data cleaning for FPNet (effort: 0.5 day + retrain; gain: small; credibility M).**
- Change: drop/relabel formate `[M+CH2O2-H]-` mislabels (12k+ rows) [742087], 44 rows in conflicting identical-spectrum pairs [744446], impossible precursors (<50 or >2,000 m/z) and optionally dimers [744011]; use tautomer-canonical keys for grouping [742042].
- Expected: small; only worth bundling with the holdout-FPNet retrain of #2.
- Risk: none beyond retrain cost.

**10. Same-formula, different-scaffold discrimination: try MIST encoder (FRIGID checkpoint) as an extra ranker feature (effort: 2–3 days; gain: high if it works, prior low; credibility L).**
- Rationale: ~95% of the class-2 gap is same-formula blockers, 69% of rank-2 blockers have a different Murcko scaffold [742055 / alex chilton]; seven channels failed; MIST showed "a little traction" (no number). DreaMS is below chance on blocked pairs → skip DreaMS for this purpose [742055].
- Validate: marginal ΔMRR on isomer panels against the full ranker, with an OOF control that reads +0.0000; report coverage (how many molecules move), not AUC [742055 methodology].
- Risk: runtime on 9 h budget; Python 3.13 compatibility of ms-pred/MIST code (part2 says nothing; must test).

**11. Things not to spend time on (from §3):** fine-tuning FPNet on timsTOF/enveda-180; locking engine confident picks; wider ppm windows; NPAtlas/LOTUS/ChEBI membership flags; adduct re-hypothesis on test; isotope carbon counting; blind PubChem isomer expansion; more FPNets with the same recipe (+0.002); generated/derivative candidates without a calibrated novelty gate (MRR penalty asymmetry [741659 / Mahou Lettuce]).

**12. Final-submission selection policy (effort: none; credibility H).**
- With SE ≈0.016 between public submissions and private ≈2× public, pick (a) the best CV-validated configuration and (b) a diversified one (e.g. without the PMID-count prior / with different fusion weights), rather than the two highest public scores [748068, 743254, 745715 host note].

---

## 7. Quick reference numbers
- 1 test molecule ≈ 0.0025 overall MRR (400) / ≈0.0077 public (130) [743254, 748068].
- Seed/resubmission noise ≈ ±0.006; SE(diff) ≈ 0.016 public [742055, 743254].
- Class-1 library MRR ≈ 0.91–0.93; class-2 CV MRR ≈ 0.55–0.73 depending on pipeline; class-3 0 for retrieval.
- Spectra per molecule (visible): 3.03; same-formula candidates per window: median 46, p90 168 (NeckBeard) / ~66 of ~83 (alex chilton).
