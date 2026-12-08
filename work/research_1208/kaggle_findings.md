# CASMI26 Kaggle-side refresh, 2026-12-08

Base for comparison: sanpier 0.531, "Neural Rank-1 Swap" (external/nb_0531/sanpier531.ipynb, run 379153727), and jnliang e160 0.526 (external/nb_0526/jn_v2_378848992.ipynb).
Our best is 0.532 (X531 = sanpier531 + 6P fusion lams x2).
Everything here was read-only. Nothing was submitted, pushed or run on Kaggle.

## (a) What was scanned

- **Discussions:** 214 topics and 537 comments (the previous snapshot had 146 topics).
  - 50 topics are new since 2026-11-26; 34 of them are "External Data & Pretrained Model Disclosure" posts.
  - Raw output: work/research_1208/discussions/topics.json and all_discussions.md.
  - The first pass hit 429s. A slow refetch, logged in refetch.log, recovered every failed topic, with 0 remaining failures.
- **Kernels:** 1,616 public kernels listed, using sorts SCORE / DATE_CREATED / DATE_RUN / HOTNESS.
  - 1,210 have a score. 258 were updated since 12-05 and 91 since 12-07.
  - Raw list: work/research_1208/kernels_1208.csv, with full API rows in kernels_1208.csv.raw.json.
  - Version lists for every kernel scoring >= 0.525: work/research_1208/kernel_versions_1208.json.
  - Note: the old external/scan_20261207 CSVs lost slugs (ref = "owner/"), so they collapsed to about 230 rows.
- **Notebook sources:** 56 sources pulled into external/scan_20261208/nb/. They are untrusted and were never executed; I read them only with `python -I` diff scripts.
  - 25/25 of the 0.531 kernels.
  - 20 of the 0.527 kernels.
  - The key 0.526 kernels.
  - 7 "new idea" kernels.
  - Kaggle throttled the downloads, so about 11 kernels in the 0.526/0.525 range were skipped. Those are e160 forks.
- **Max public notebook score is 0.531.** No public notebook is above 0.531, so none beats our 0.532.
- **Public LB (12-08):** top scores are 0.578 (Shehab Alshehabi), 0.575, 0.574, then 0.563 and 0.562. The 20th score is about 0.546.
  - alexchilton's page (12-07) puts the gold line (24th) at about 0.541. 213 teams sat at 0.527, and 0.527 was rank 188/7034.
- **Per-version scores:** ListKernelVersions does not return them. For kernels with a single version, the listed version is the one that scored.

## (b) Kernels scoring >= 0.525 (62 total), grouped by what they change

All 0.531 kernels have the same code-cell count (40) as sanpier531. The diff is against sanpier531 unless noted otherwise.

| owner/slug | listed version (run id) | score | date | change vs sanpier531 |
|---|---|---|---|---|
| sanpier/casmi26-lb-0-531-neural-rank-1-swap | 379153727 (v1; v2 was cancelled) | 0.531 | 12-07 | **base** |
| mizeroluckygall/casmi26-six-model-fusion-neural-rank-1-swap | 379324317 | 0.531 | 12-07 | final proof cell only |
| ozertuu/casmi26-public-lb-0-531-neural-rank-1-swap-on | 379488804 | 0.531 | 12-07 | final proof cell only (same as mizero) |
| evgendvorkin/spectra-to-structures-deep-eda-molecular-clues | 379447779 (many versions) | 0.531 | 12-07 | about 60 EDA cells plus a reformatted copy of the sanpier pipeline (C2_ARM a, cap 15, same lams) |
| banany338/casmi26-0-522-explained-ice-gl-rank-1-lock | 379568584 (many versions) | 0.531 | 12-07 | C2 swap runs **arms a AND b** (ICE-blind plus ICE-covered with fused > 0), each capped at 15. The score is 0.531, flat. Not certain the listed version is the one that scored |
| banany338/casmi26-0-531-explained-small-experiments | v1 379554404 / v2 379772001 | 0.531 | 12-08 | v1: C2_CAP a 15 -> **20** scored 0.531, flat. v2: **C2_LIB_GUARD 0.825 -> 0.70**, score still "pending" in its own notes (the page score is v1's) |
| listenj/casmi26-s2cap30 | 379422387 | 0.531 | 12-07 | C2_CAP a 15 -> **30**: flat |
| xinghe0124/casmi26-v162-san531-cap30 | 379475423 | 0.531 | 12-07 | C2_CAP a -> 30: flat |
| listenj/casmi26-s2cap8 | 379459975 | 0.531 | 12-07 | C2_CAP a 15 -> **8**: flat |
| kchuang/casmi26-e367-nb16-on-531 | 379383356 | 0.531 | 12-07 | analog TOP_NEIGHBOURS 12 -> **16**: flat |
| gaozheng123/casmi26-531-full | 379567346 | 0.531 | 12-07 | forces KAGGLE_IS_COMPETITION_RERUN=1 in the commit (debug only) |
| gaozheng123/casmi26-531-mqs10 | 379575234 | 0.531 | 12-07 | the same plus an analog_core.py payload change (an "mqs10" min-score knob): flat |
| easonyanyan/casmi26-v75-san531, amanatar/casmi26-0531-public-match, jnliang/casmi-e167-verbatim-sanpier-0531-r1swap, ferchichiwassim/..., guiwuer/casmi26-kz550-s531, listenj/casmi26-fork531, haomingyang0629/..., omsingh59/lb-0-531, xhqm666/..., abhirupdas10/lb-0-531-score-notebook, xinghe0124/casmi26-v164-san531-fork, masumhuq/casmi26-531-fork-1207, wangmingye0829/v125-ey531 | various | 0.531 | 12-07..12-08 | byte-identical code cells (verbatim forks) |
| dennis6886/casmi26-candidate-rank-stability (plus zakebb, alexchilton 79-arms, sachchidanandadaki, kozykappa N12, swx7ppj, ghazaros an12, wangmingye yd527, mizero e160-nb12) | various | 0.527 | 12-06..12-07 | e160 plus analog TOP_NEIGHBOURS 8 -> **12**. This is already inside sanpier531 |
| zakebb/casmi26-v11-n16-offline, kchuang/casmi26-nb16-dose-527 | 379184365 / 379293461 | 0.527 | 12-07 | e160 plus NB **16**: same as NB12 |
| banany338/casmi26-v66ag-explained-public-inputs-only | 379301515 (many versions) | 0.527 | 12-07 | e160 + NB12 + **STRAT weak group gets a 6-scorer-fused (rank-1-locked) pre-overlay list** (submission_pre_overlay_6p.csv). Flat vs NB12 alone. **Not in our base** |
| coder057/exp488-a1b2-pure, adityaraj0612/exp485-a1b2-as355-fclc-sdr, shalukumari456/exp486, hanzalatafzeel23/exp487, youdian1s a1-b2 | 379332533 etc. | 0.527 | 12-07 | e160 + NB12 + **A1B2**: (A1) ICE/GL get all adducts and modes (`covered_only=False`, no positive-only gate; [M-H]-, [M+Cl]-, formate and dimers pass); ICE/GL lams 0.25 -> **0.35**; (B2) the **rank-1 lock removed** in the 6P fusion. Flat vs NB12. **Not in our base** |
| shalukumari456/exp475-oz526-as355-k1f-fclc-sdr, hanzalatafzeel23/exp478-...-h1n1-k1f-fclc-sdr, coder057/exp480-...-lt85, shalukumari456/exp482-...-dn-r3-tail | 3791xxxxx | 0.527 | 12-06..12-07 | e160 with the VT x analog agreement cell replaced by **FCLC** (forward-consensus leader correction: gap 0.02, rel 0.15, lib_max < 0.75, rank <= 3, needs engine-1 support), **NPX_LAM 0.35 -> 0.38**, and a dual-mode mass-sync / DN-r3 tail. +0.001 vs exp473 oz526-base (0.526), one flip |
| davutkursun/casmi26-v66ag-guarded-overlay-cell | 379287637 | 0.527 | 12-07 | a restructured weak-group helper plus a top-5 analog_cands.json analog rank-2 insert (older family) |
| dennis6886/casmi26-spectral-neighbour-reranking | 379273594 | 0.527 | 12-07 | the NB12 payload plus proof-cell changes only |
| jnliang e160 / e159, mizeroluckygall 6-scorer, the exp473-481 oz526 series, easonyanyan v74, mraz1006 v26, listenj fork526, hzz, wangxintong | various | 0.526 | 12-05..12-07 | e160 family: base and knob forks (fclc04, v11boost, dn-weak-r3). All 0.526 |
| yunlong/casmi26-v111-v524-nb12 | 378893253 | 0.525 | 12-06 | origin of NB12 (on the 0.524 base) |

Kernels below 0.525 with new ideas (all **lower** scores; these are negative evidence):
- **adityaraj0612/exp491-v531-dreams-stack (0.473), exp492-v531-a1b2-dreams (0.459), exp496-498 super-v531-dreams (0.42-0.44), rahulkrttty six-model-plus-dreams (0.473), guiwuer kz532 dreamsunion (0.458):**
  - What they do: a DreaMS embedding cosine RRF over the 25 candidates plus a union of DreaMS-window candidates (10 ppm, top 25), placed after the sanpier pipeline.
  - Result: **-0.06 to -0.10.** DreaMS as a late reranker is strongly harmful.
- **swx7ppj/casmi26-e1-multispectrum-adjudication-541 (0.456):**
  - What it does: a multi-spectrum group-vote adjudication (E1_MIN_GROUPS 2, win fraction 2/3) on sanpier, using the older analog payload.
  - Result: -0.075.
- **swx7ppj/neutral-loss-rrf-535 (0.453), guiwuer kz535-nlrrf (0.453):** neutral-loss RRF. Strongly harmful.
- **rishabhbafnaiiitd/casmi26-skip-weak-sims-guard-the-leader (page 0.524 = v10; v11 adds MergedLib, score unknown):** described in idea 4.

## (c) Ideas not in our base (X531)

Evidence scale: S = multi-base LB gain; M = one LB tie or gain plus a mechanism; W = untested, or negative on LB.

1. **A1 — feed ICE/GL every adduct and polarity (covered_only=False) and remove the positive-only gate.**
   - Source: youdian1s/casmi26-a1-b2-adduct-widen-and-rank1-unlock; coder057/exp488-a1b2-pure.
   - Mechanism: more lists become ICE/GL-scored, so the fusion acts on negative-mode lists and on [M+Cl]- and formate lists.
   - Interaction with our base: on sanpier this would shrink the ICE-blind set where the C2 swap (arm a) fires. It changes which lists the swap touches.
   - Evidence: **W/M.** A1+B2+lam0.35 on e160+NB12 = 0.527, which ties NB12 alone. Never tested cleanly on 0.531; the only 0.531 test was mixed with DreaMS and scored 0.459.
2. **B2 — remove the rank-1 lock (KEEP1) inside the 6P fusion.**
   - Source: the same notebooks as idea 1.
   - Mechanism: rank 1 competes on the fused score.
   - Evidence: **W.** It was a tie inside the A1B2 bundle. Earlier history shows the rank-1 lock helped (0.521 -> 0.522), and our FP1 panel said KEEP1 matters.
3. **Weak-group 6P fusion on the STRAT snapshot (V24).**
   - Source: banany338/casmi26-v66ag-explained-public-inputs-only, code in its E160 cell35 diff.
   - Mechanism: weak molecules are currently restored to the pre-overlay list. V24 still re-sorts ranks 2-25 of that list by the 6 scorers, with rank 1 locked.
   - Evidence: **W.** Tied at 0.527. Weak-group probes say ranks 2-25 hold about 0.001 of the score there, so the upside is tiny.
4. **MergedLib — collision-energy-matched merged library spectra for weak molecules.**
   - Source: rishabhbafnaiiitd/casmi26-skip-weak-sims-guard-the-leader, v11, section 7.
   - Mechanism: test spectra are multi-CE merges, so the cosine against single-CE library spectra stays low and the molecules fall into the weak group. MergedLib builds a per-candidate library spectrum merged over the query's CEs and scores it with fragment cosine plus neutral-loss cosine.
   - It self-calibrates on held-out enveda-np-examples: thresholds for >= 80% precision promote to rank 1, and >= 35% precision inserts at rank 2. It does nothing if no threshold is reliable.
   - Evidence: **W, but it is a new evidence layer** that targets the weak group, where rank 1 is the whole score. The v11 LB score is unknown.
5. **ICE/GL simulate only non-weak molecules.**
   - Source: the rishabh notebook.
   - Mechanism: STRAT throws away weak-group fusion output anyway. Skipping it cuts about 2/3 of the simulator load, which keeps the fusion inside its 1500 s and 8.75 h guards on the slower hidden rerun.
   - Evidence: **M as a private-LB robustness fix**, with zero expected public gain. It matters because the C2 swap and the fusion both have time guards (C2_START_MAX_H 8.80). A slower private rerun could silently drop stages: alexchilton saw a verbatim 0.515 notebook score 0.497 because of wall-clock stage skipping.
6. **FCLC + NPX_LAM 0.38.**
   - Source: the exp475/478/485 series.
   - Mechanism: within a formula, a rank 2-3 isomer that ICE and GL both prefer with a margin takes rank 1.
   - Evidence: **W/M.** +0.001 on oz526 (one flip). Our G3 (+FCLC on 0.524) was flat.
7. **C2 swap knobs are saturated.**
   - Cap 8 / 15 / 20 / 30, arms a+b, and NB16 all score 0.531.
   - Still untested publicly: **C2_LIB_GUARD 0.70** (banany v2, pending) and arm c.
   - Our lam x2 (0.532) remains the only public-family gain above 0.531.
8. **Tautomer-exact metric key for dedup.**
   - Source: discussion 762746 (Vaibhav Mahore).
   - Mechanism: train inchikey14 skips the tautomer canonicalisation. 1.8% of keys differ, and 0.9% have tautomer twins. If any stage dedups or groups by raw inchikey14 instead of the tautomer-canonical key, twins waste slots.
   - The C2 cell already uses the tautomer key; the earlier stages are worth an audit.
   - Evidence: **W**, but it is a cheap offline check.
9. **Leak-free local CV:** remove the validation molecules from every external library and prior, not only from train.
   - Source: 765703 and mohammedhasanabdulla's valkit. A leaky run gave MRR 0.887 locally vs 0.514 on the LB.
   - This is a process idea for choosing between our candidates without spending submissions.
10. **Negative results to avoid:** DreaMS late RRF/union (-0.06 to -0.10), neutral-loss RRF (-0.08), multispectrum adjudication (-0.075), and further NB increases (flat).
11. **Context:**
    - The top of the LB (0.578) is about 0.045 above every public notebook, so the leaders have private evidence layers.
    - Edwin (765533) argues for a separate class-2/class-3 de novo route.
    - Host ruling 761105: class-3 molecules must be found by de novo generation. In our stack, the analog channel and the VT tier are the only de novo-like routes.

## (d) Host rulings (Marie Killian, host) relevant to final selection and eligibility

- **12-07** (764288, 762314): "We do not provide individual approval of Kaggle-shared datasets or weights."
  - Participants must provide **original training/generation code and permissible data for all intermediate artifacts** (feature tables, candidate tables, checkpoints). The NIST prohibition extends to them.
  - Bit-identical reproduction is not required; a "reasonable delta" is fine.
  - Teams may rebuild or retrain artifacts themselves.
  - The host "reserve[s] the right to review any and all submissions for compliance ... regardless of prize eligibility."
- **11-22** (753502, 748882, 749217): one disqualified final submission does not disqualify the other. **"Leaderboard position will reflect only eligible submissions."** Kaggle may not auto-fill the 2nd slot, so **select both submissions explicitly.**
- **12-01** (763616): GNPS-NIST14-MATCHES is allowed for library matching and training.
- **11-23** (761105): MassSpecGym-trained ICEBERG and GLACIER checkpoints are allowed. Class 3 must be found by de novo generation.
- **11-21/11-23** (760376, 744470, 746430): CC-BY-NC data and weights are allowed with training code and data. Historical CASMI records and PubChem-available info (including the NIST depositor flag, 760328) are allowed.
- **11-22:** the official DreaMS ssl_model.ckpt is allowed.
- **Open, with no host answer yet:**
  - 765140 and 765989 (12-05 and 12-08) ask about **analog_ranker3.txt** (V66AG LightGBM analog ranker), whose training code sits in an inaccessible dataset. Our 0.532 base depends on it.
    - Under the 12-07 ruling, we need its training code and data or our own retrain. Memory note: the R4 own ranker exists (S3 = 0.520).
  - 765066: whether disclosure of ICEBERG/GLACIER MSG weights, CC-BY-NC data and Enveda-180 Zenodo data is needed.
- **The "Dec 7 23:59 UTC disclosure deadline":**
  - Started by community posts (765066, then about 34 copycat "disclosure" topics). A commenter (qiuqiu, 765292) claims organizers issued a statement and later modified it.
  - **No host post in the fetched discussions sets such a deadline.** If it comes from the rules page (the external-data clause), check it there. It is unverified here.
- **Rerun failure risk** (756912, still open): several teams get "Notebook Threw Exception" on the hidden rerun despite a clean commit. The host has not answered.
