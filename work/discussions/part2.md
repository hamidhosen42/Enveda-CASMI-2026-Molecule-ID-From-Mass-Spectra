

=== TOPIC 748068 | The public notebooks' 0.43+ LB has never been validated by CV | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748068 | by Bull (TOPIC) | votes 13 | posted 2026-10-10 | last 2026-10-11
# The public notebooks' 0.43+ LB has never been validated by CV

The public notebooks have climbed from 0.373 to 0.436 on the LB. But none of that gain has been confirmed by cross-validation (CV).

Ahmed Berat Özer's early versions do describe out-of-fold validation. The components added after them show no CV record: two-engine fusion, the popularity prior, PubChem candidate promotion, dropping ICEBERG, tail backfilling and more. Each of them was accepted or rejected on the public LB score alone. We read about ten of the main notebooks and found no exception.

## The public LB alone cannot tell improvement from chance

Without CV, the public LB is the only yardstick. Yet it scores only a part of the test set: about 130 molecules, by participants' estimates.

With only 130 molecules, one molecule moving from "outside the top 25" to "rank 1" raises the score by about 0.008. That is the typical size of a single step in the public notebooks. On the LB alone, "+0.008" cannot be told apart from "one more molecule happened to hit."

The training data, by contrast, supports far more validation data. In our CV, we hold out 425 structures from the training data for cross-validation, plus a separate set of 170 structures kept back for a final check. We draw spectra three times per structure, giving about 2,900 queries. These are simulated queries, under different conditions from the real test. Still, we have more than 3x the public LB's molecules by structure count, and more than 20x by query count.

|  | Public LB | Our CV |
|---|---|---|
| Molecules (structures) | ~130 (estimated) | 425 + 170 for a final check |
| Queries | ~130 | ~2,900 |
| Score change from one structure hit/miss | ~0.008 | ~0.002 |
| Which molecules changed rank | Unknown (only a total score) | Known (with confidence intervals) |

So the public lineage has picked its improvements by looking only at a 130-molecule LB, when this much data was available.

On top of that, many people submit slightly different versions, and whichever scores highest becomes the next starting point. Repeat this, and gains that came from luck pile up unchecked. Those gains will vanish on the private LB, which scores the remaining molecules.

## What is already happening

- The same component has been judged both ways. ICEBERG (a component that re-ranks candidates using predicted spectra) was adopted in an earlier version as "+0.013." A later version dropped it after a single comparison: "with ICEBERG 0.402, without 0.417." Nobody has checked which result is right.
- Thresholds have no stated basis. The only justification given for the `rel > 250` condition, which promotes a PubChem candidate to rank 1, is the comment `# Skomuro LB 0.403 Rule`.
- The pipeline cannot be validated as built. The fingerprint model `fpnet_full1` was trained on all of the training data. As a result, this pipeline as it stands cannot be validated on held-out training data.

## Conclusion

The public notebooks' 0.43+ is a number built up without CV support, relying only on a 130-molecule public LB. It may contain lucky upward swings.

Choosing this lineage as-is for a final submission risks a large drop in rank on the private LB.


--- comment by Aryan Awasthi (2026-10-11, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Agree, and here’s a concrete case. On my CV a PubChem popularity prior lifted class-2/3 MRR from 0.11 to 0.61 (+0.50); on the public LB the same prior, same model and candidates, is worth +0.075 (0.146 → 0.221). Real, but far smaller.

The cause is the validation molecules themselves. By popularity alone, the answer is #1 in its 10 ppm PubChem window for 67% of enveda-np-examples molecules, but for ~0% of enveda-180 molecules that have no public spectra (top 25: 99% vs 0.7%). Class-2 molecules have no public spectra by definition, so any CV built from library molecules will overrate priors like this.

Notebooks:
- Validation set: https://www.kaggle.com/code/aryanawasthiteykik/casmi26-validation-that-behaves-like-the-test
- Popularity trap: https://www.kaggle.com/code/aryanawasthiteykik/casmi26-the-popularity-prior-trap


=== TOPIC 745952 | Looking to merge: validation harness + own FPNet pipeline, 30 GPU h/week (public LB 0.413) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745952 | by YahiaZakaria20 (TOPIC) | votes None | posted 2026-10-05 | last 2026-10-11
Hi all, I'm looking to merge with a team before the Dec 7 deadline, ideally one in the 0.42+ range that wants more validation and compute behind its pipeline.

**Where I am:** public LB 0.413 with a fork of the public fusion pipeline (v4 engine + engine 2 + PubChem channel + ICEBERG/GLACIER). Everything below is built on top of it and runs offline as Kaggle kernels.

**What I bring**
- **Three-mask validation on the fusion pipeline.** Class-1 (other libraries' spectra stay), class-2 (all spectra of the structure purged), and a class-3 mode that also removes the held-out structures from the engine pool, the PubChem "already in pool" set and the PubChem gate window. Current numbers: 0.933 / 0.630 / 0.347.
- **Exact local replay of the fusion stage.** It runs from stage dumps on CPU and reproduces the kernel's validation score to the fourth decimal, so a 50-setting grid over the fusion and re-ranking knobs costs no GPU.
- **An FPNet training kernel in the v4 engine's checkpoint format.** It uses BCE plus hard negatives from the 10 ppm pool window, merge augmentation, and bit-prior initialisation. It holds out np-examples, so its checkpoints are leak-free on validation and drop straight into the engine bank.
- **30 GPU hours a week, and time to spend on this until the end.**

**Lessons I can save you a submission on**
- On the np-examples split, the v4 engine ranks the truth first for 236/250 molecules, yet the fused list keeps only 100. Locking the engine's confident picks lifts validation from 0.63 to 0.89, but the leaderboard went from 0.413 to 0.409. Those structures are well-documented training structures, so they do not behave like the test's class 2, which is in COCONUT or PubChem without spectra.
- A second FPNet trained with the public recipe lands close to bank A (0.548 vs 0.579 window MRR) and adds about 0.002 in the ensemble. More of the same model is not where the next points are.

**What I'm looking for:** a team with its own ideas for class 2 and class 3 (formula-first ranking, forward models, de novo generation, extra legal reference spectra) that would benefit from a validation harness and extra GPU budget. Reply here or DM me

--- comment by None (2026-10-11, votes {}):



=== TOPIC 742055 | Six variants, one plateau at 0.33–0.34: what am I missing?  | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742055 | by starkhushi (TOPIC) | votes 2 | posted 2026-09-19 | last 2026-10-11

Hi everyone. I've been working my way up the retrieval ladder and have now hit a wall I can't reason my way past. I'm hoping the more experienced people here (Grandmasters, Masters, and anyone with a real mass-spec background) can tell me which of my assumptions is wrong.

My modeling notebook, which covers the retrieval pipeline up to the gated library term, is here: **[CASMI 2026 Modeling Retrieval](https://www.kaggle.com/code/starkhushi/casmi-2026-modeling-retrieval)**.

## How I got here

With my own pipeline (candidate pool = train ∪ COCONUT, entropy library search, analog propagation, in-silico fragmentation):

| Step | Public LB |
|---|---|
| Spectral library search | 0.158 |
| + COCONUT candidates ranked by analog propagation | 0.223 |
| + newer COCONUT release | 0.243 |
| + gated library term | 0.250 |
| + in-silico fragmentation channel | 0.283 |

I then moved to the stronger public pipeline by @prvsiyan (four channels + fingerprint model + calibrated ranker). Huge credit to him: it's the best-documented work in this competition.

## Where I'm stuck

Every change I've tried since then lands inside a band the size of the noise:

| Variant | Public LB |
|---|---|
| A. Public pipeline as published | 0.335 |
| B. + the popular fork's settings (8.5 ppm, sim⁴, 100 analogs, W1 0.45, ChEBI/LIPID MAPS) | 0.335 |
| C. + two extra fingerprint models I trained (new seeds), 4-model ensemble | **0.337** |
| D. My two models *instead of* the originals | 0.330 |
| E. C + derivative candidates (±O, ±CH₂, ±hexose, +acetyl, ±2H applied to strong analogs) | 0.335 |
| F. Two-ranker engine (prvsiyan ranker 0.65 + @megayak's 7-library ranker 0.35), as published by @haideptry | 0.323 |

For scale: prvsiyan measured that resubmitting the *same* notebook moves the score by ~0.006 because of the ranker's random seed. So everything from 0.330 to 0.337 is effectively one number, while the top of the LB is at 0.36.

## The three things I don't understand

**1. My fingerprint models looked much better offline, then did nothing on the LB.**
I rebuilt the training data and trained two more spectrum→fingerprint models. On my held-out split (a random 2% of structures) they reached hard-negative top-1 of **0.694 and 0.640**. Swapping them in *alone* scored **lower** (0.330) than the originals. My guess is that a random structure split is far too easy: near-identical molecules leak across it. **How are you splitting validation for the fingerprint model — by scaffold, by source library, or by something else?**

**2. The domain gap.**
The test set is 100% timsTOF, and the public fingerprint models reportedly score ~0.80 on the public libraries they were trained on but ~0.49 on held-out timsTOF natural products. I'm now fine-tuning the existing models with half of every batch drawn from timsTOF spectra, validating on `enveda-np-examples`. But the only large timsTOF source is `enveda-180`, which is drug-like chemistry. **Is instrument matching worth more than chemistry matching here? Has anyone seen fine-tuning on `enveda-180` help or hurt?**

**3. Is ~0.34 a ceiling for retrieval?**
Derivative candidates fired on the hidden test and still didn't help (0.337 → 0.335). A bigger pool keeps hurting (PubChem is catastrophic, as prvsiyan measured). That makes me suspect a large share of the hidden test is **Class 3**, which retrieval can never reach. **For those above 0.35: is the gain coming from better ranking of the same pool, from a different pool, or from generating structures?**

## What I'd most like to hear

- A validation setup that actually **orders** configurations the way the LB does. The `enveda-np-examples` split doesn't, for me.
- Whether anyone has made a **de novo / generative** component add anything, given the "generation can hurt before it helps" argument in another thread.
- From anyone with MS/MS experience: is there a physics-based signal (isotope patterns, charge-carrier rules, collision-energy behaviour) that the four current channels ignore?

Thanks in advance. 


--- comment by DancingLumberjack (2026-09-19, votes {'totalVotes': 3, 'canUpvote': True, 'totalUpvotes': 3}):
Your third question — "is ~0.34 a retrieval ceiling, and are the top teams gaining from better ranking, a different pool, or generation?" — is answerable from CV, and our answer is **ranking, not the pool**. Numbers, then the method, because the method is the part that took us longest to get right.

We ran a per-query failure taxonomy on 250 held-out natural-product structures under the class-2 condition (every spectrum of the held-out structure removed from every library — see below). Of the queries not ranked first:

| bucket | queries | MRR headroom |
|---|---|---|
| truth **absent** from the candidate set (recall) | 4 (1.6 %) | +0.016 |
| truth present, ranked 2–25 | 100 (40 %) | +0.274 |
| truth present, ranked > 25 | 6 (2.4 %) | +0.024 |

Ranking beats recall about **17:1** in available MRR. Expanding the pool cannot buy what is not missing: of the 4 recall failures, 2 were formula mismatches, 1 fell outside a ±10 ppm window, 1 is absent from COCONUT.

Two details inside the ranking bucket that surprised us:
- The truth is usually **not** short of analog evidence — its mass-shifted analog score is already ~90 % of the best candidate's (median), and only 2 % of ranking failures are analog-poor. Stronger analog propagation is not what separates the truth from the isomer that beat it.
- The winner is usually **not** a close analogue of the truth — median Tanimoto between them is 0.48, only 20 % above 0.7. These are structurally different molecules of the same formula.

So the plateau looks like **isomer discrimination after analogs have spoken**, and the failures are concentrated: 36 of our 250 sit at rank 2 and 23 at rank 3.

**On fingerprint models that look better offline and do nothing on the leaderboard.** Two measurement traps cost us real submissions:

1. *A random 2 % split of structures is contaminated.* The 250 `enveda-np-examples` structures also have 55,599 spectra in riken / gnps / mona / massbank / pluskal_ms2 / msdial / drug_plus / masaryk. Holding out by `ingest_lib`, or by a random split that only removes some rows, leaves the structure in the library and a plain spectral search finds it. Hold out by **InChIKey14 across every library**, and check it: run your library search on the holdout and require **zero** exact InChIKey14 self-matches (we get best cosine 0.000). If it returns any, every number downstream is inflated.

2. *Your CV probably has more spectra per molecule than the test — and the fix has a trap in it.* The public test copy averages **3.03** spectra per molecule; our held-out sets average 4.34 and 4.99. Resampling CV molecules to the test's count distribution — rebuilding the fingerprint scores *and* any cross-spectrum aggregates from the same sample — gives the honest effect size at test-like counts, and that is the right instrument for ranking candidate features against each other. For one aggregation feature we measured **+0.019** at our own counts and **+0.0065 ± 0.0033** count-matched (5 draws).
   The trap: those two numbers are on different scales, so whatever you use to translate a CV delta into an expected leaderboard delta must be built from CV numbers measured the same way. We mixed them once — applied a translation fitted on full-count CV to a count-matched CV number — and under-predicted a submission by 4×. Measured consistently it was fine: full-count CV predicted +0.006 for that feature and the leaderboard moved +0.008, inside the resubmission noise you and prvsiyan measured.
   Two practical notes: a *single* resampled draw is worth ±0.011 on this metric, so one draw is not evidence — average five or more; and capping k at the spectra a molecule actually has drags the realised mean below your target (we landed at 2.5 aiming for 3.03 before compensating), so report the sampler's realised mean next to the test's.

**On the domain gap.** Worth checking what the instrument label selects in your pool before fine-tuning on it. In `train.parquet` there are 1,154,969 timsTOF rows and 1,153,785 of them are `enveda-180`; only 1,184 lie outside it, and those belong to the 250 np-examples structures. So "fine-tune on timsTOF" is in practice "fine-tune on enveda-180 chemistry" — it can teach the instrument's fragmentation style but not natural-product chemistry, and the 0.80-vs-0.49 gap you are seeing is at least partly a chemistry gap wearing an instrument label.

On the noise floor: your reading matches ours. Our last several submissions span 0.318–0.327 and only the ends of that range are distinguishable; we treat anything under ~0.006 as unmeasurable from one submission.

---   comment by starkhushi (2026-09-20, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
This is extremely helpful, especially the 17:1 ranking-vs-recall result. That changes how I’m thinking about the plateau — I was leaning toward missing candidates/Class 3, but your failure taxonomy suggests there’s much more to gain from isomer discrimination and ranking.

The InChIKey14 holdout point is also exactly the validation issue I suspected. I’ll rebuild my fingerprint validation around that and match the spectra-per-molecule distribution to the test before judging new features.

Really appreciate you sharing the actual numbers and methodology — this gives me a much more concrete direction to test.


---   comment by alex chilton (2026-09-21, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):

Our numbers match DancingLumberjack's almost exactly, from a separate pipeline, so the
diagnosis looks solid rather than like anyone's holdout artifact:

```
                                      DancingLumberjack        us
np-examples spectra in 8 other libs          55,599          55,599
spectra/molecule, holdout                 4.34 / 4.99          4.74
truth ranked >25                            6 (2.4%)        6 (2.4%)
truth at rank 2                                   36              42
median Tanimoto(truth, winner)                  0.48          0.4919
  fraction above 0.7                             20%             26%
```

The oracle version of their 17:1, on 249 held-out natural products under the same class-2
condition (every spectrum of the truth removed from every library, library route asserted
at exactly 0.0000):

```
shipped                                          MRR@25 0.7315
same-formula blockers removed                           0.9869
truth at rank 1 everywhere                              1.0000
```

So perfect same-formula separation is 95.1% of the total gap. Everything else combined,
including recall, is worth 0.013. Of about 83 candidates in a window, roughly 66 share the
truth's formula. In the rank-2 cases specifically, 40 of 42 blockers carry the truth's exact
formula and 69% have a different Murcko scaffold. Mass and composition cannot separate them
by construction.

Answering your question 3 directly: for us the gain is not in the pool. NPAtlas adds 1,113
structures our pool lacks (0.16% growth), 45 of them inside the test's 279-374 Da band, and
zero holdout truths. LOTUS: 97.5% already contained, zero truths added. That is consistent
with DancingLumberjack's recall bucket.

What I can contribute is negative results, since they are what cost us the most time. Seven
things aimed at same-formula separation, each measured marginally against the shipped ranker
with an out-of-fold control that must read exactly +0.0000:

```
fragment channel (MetFrag-lite)   +0.00367, and leave-one-out says the whole channel
                                  is +0.0025, i.e. free to delete
connectivity scoring              +0.0000 check-half, 0 of 10 splits positive
formula/sub-formula gate          +0.0000, the fit half chose weight 0.0 in all 10 splits
collision-energy depth            80.3% separation on isomers -> 4 molecules of 249 move
S-CNLF (base neutral loss)        truth reaches its own base loss 45.4% vs decoys 18.6%,
                                  but fails its own test 54.6% of the time
ICEBERG as a learned feature      +0.0015 in the >100-candidate stratum
ring-cut infeasibility            passes a paired test on the blocked pairs (18 of 24
                                  unrelated ones, 75.0%, p=0.023) and delivers
                                  -0.00178 marginally, 3 molecules of 247
```

The pattern is the same every time. A real separation on a selected cohort, then nothing
once it competes with the ranker's own probability. The coverage column explains it: these
features discriminate on a third to a half of pairs, and the ranker is already right on most
of those.

DreaMS was the strongest instrument we tried and it does not clear the bar either. It
separates same-molecule from same-formula spectrum pairs at AUC 0.88 in general, but on our
actual blocked pairs, using measured spectra on both sides, the truth is closer than the
blocker in only 20 of 42. Below chance. Split out, it is 51.9% on different-scaffold pairs
(n=27) and 40.0% on near-twins. A structure encoder trained against a frozen DreaMS teacher
can at best place a candidate where its own spectrum sits, so that number caps the whole
approach.

Two method notes that cost us submissions, in case they are useful:

An AUC against a selected subpopulation is not an MRR. We had a feature at 80.3%
truth-above-isomer that moved 4 molecules of 249. The selection is what makes it look large.

A decoy control has to differ in the one property under test and match everything else. We
tested a halogen isotope signal by scanning for peak pairs at the 37Cl spacing, controlled
it with half-integer mass offsets, and got a 100x separation. Then we validated against known
structures: 8.5% precision. Half-integer offsets fall in the gaps between peak clusters and
cannot fire whether the signal is real or not. The control could not fail.

So the question I would most like answered, same as yours but narrower: has anyone got
anything to work on two same-formula molecules with different scaffolds, measured marginally
against a ranker rather than as a standalone AUC? Seven attempts here say the shipped
channels have already extracted whatever those signals contain, and I would like to be wrong
about that.


---     comment by starkhushi (2026-09-22, votes {'canUpvote': True}):
No, nothing worked here either. Two data points in the same direction:

**Fragmentation, as a choice rather than an AUC.** On a leak-checked class-2 split, only the cases where the truth is in the top 3 but not first (n=72, SE 0.056), asking each variant to pick one of three. Random = 0.333:

    explain - chance coverage   0.292
    +-1 H / 0 H (strict)        0.250
    +-2 H, 0.01 Da (as used)    0.222
    fewer fragment masses       0.181

Nothing above chance — your "+0.0025, free to delete" from another angle. [Notebook](https://www.kaggle.com/code/starkhushi/casmi-2026-fragmentation-check)

**On your intrinsic-metric point.** Fine-tuned the public FPNet checkpoints on timsTOF: held-out np-examples hard-negative top-1 0.459 → 0.491 (merged), 0.433 → 0.464 (single); board 0.337 → 0.328. Same shape as your 26.5% for −0.135 MRR.


---     comment by alex chilton (2026-09-22, votes {'canUpvote': True}):
I am getting a little traction with Mist - its a component in the iceberg frigid_pretrained_checkpoints - not a lot but i have been playing around with it...have a play - would be interested if you find anything concrete - I am off hiking for 3 weeks so i guess all will be revealed and different when i return!

---   comment by Nebou Rocket (2026-10-11, votes {'canUpvote': True}):
Thank you for the detailed explanation. I have a question: why did you reduce the number of spectra per molecule to 3?

--- comment by Evsprakash (2026-09-19, votes {'totalVotes': -3, 'canUpvote': True}):
| Area | Criticality | Why |
| --- | --- | --- |
| **MS/MS interpretation** | 🔴 Very high | You must infer molecular structure from fragment ions rather than simply identify a known compound. |
| **Machine learning** | 🔴 Very high | The problem naturally supports supervised, unsupervised/self-supervised, and potentially reinforcement-learning approaches. |
| **Chemical knowledge** | 🔴 Very high | Fragmentation rules, neutral losses, adducts, formula constraints and substructures strongly affect predictions. |
| **Large-scale data processing** | 🔴 Very high | ~2.5 million spectra and ~275k structures require efficient preprocessing and indexing. |
| **Spectral similarity/search** | 🔴 Very high | Class-1 compounds can potentially be recovered through reference-spectrum matching. |
| **Structure retrieval** | 🔴 Very high | Class-2 molecules require connecting spectra to external chemical databases. |
| **De novo prediction** | 🔴🔴 Extreme | Class-3 compounds aren't in PubChem, so database lookup alone cannot solve them. |
| **Multi-spectrum aggregation** | 🔴 Very high | One molecule can have 1–16 spectra; you need one final ranked list per molecule. |
| **Model validation** | 🔴 Very high | Random spectrum-level splitting can produce misleadingly good results because the same molecule may occur in multiple spectra/libraries. |
| **Computational resources** | 🟠 High | 3 GB input is manageable, but training large neural models from scratch can become computationally expensive. |

--- comment by None (2026-10-11, votes {}):



=== TOPIC 741857 | External structure databases for Class 2 retrieval: is a formula-filtered PubChem subset prize-eligible? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741857 | by dead_signals_lab (TOPIC) | votes 2 | posted 2026-09-17 | last 2026-10-11
Question on external structure databases for candidate retrieval.

The data description defines Class 2 as structures "in PubChem or the natural-products database COCONUT, so it is reachable by database retrieval." COCONUT is CC0, so that side is clear.

For PubChem, NCBI's policy page notes that some records carry depositor copyright and that NCBI cannot grant third-party redistribution rights. Since inference runs with internet disabled, any use of PubChem in a submission requires packaging a subset (e.g. formula-filtered structures / InChIKeys) as a Kaggle Dataset, i.e. redistributing it.

Two questions for the hosts:

1. Is a formula-filtered PubChem subset, packaged as a public Kaggle Dataset for offline retrieval, acceptable for a prize-eligible solution under the winner-license requirements?
2. If not, should participants restrict candidate databases to CC0 / CC-BY sources such as COCONUT, ChEBI and LIPID MAPS?

A clear answer either way would help everyone build compliant pipelines early rather than discovering an issue in December. Thanks!

--- comment by David Healey (2026-10-11, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Yes, submitting subsets of PubChem is fine for prize-eligible solutions. 

--- comment by David Healey (2026-09-18, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Yes, thank you for asking. PubChem structures for retrieval are acceptable for prize-eligible solutions.  

---   comment by Mazzutti (2026-10-10, votes {'canUpvote': True}):
Follow-up on PubChem use, for a yes/no from the hosts.

You confirmed above that PubChem structures are acceptable for retrieval. Does the same hold for PubChem's literature links, used as a ranking feature?

Concretely: for each candidate structure we count the distinct PubMed IDs that PubChem links to it (the public CID-PMID file on the PubChem FTP site), and use that count as one term when ranking candidates. No text from the papers is used, only the count. The file is free, public, and equally available to all participants.

Is a solution that uses these counts prize-eligible? Several public notebooks use a similar popularity prior, so a clear answer would help many teams before final selection.

--- comment by ممدوح (2026-09-17, votes {'canUpvote': True}):
i think it is not just a complexity, learning from top can make better world progress 


=== TOPIC 741404 | A complete statistical tour of the data (EDA notebook) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741404 | by José Freitas (TOPIC) | votes 31 | posted 2026-09-15 | last 2026-10-10
I went through this dataset column by column and wrote the whole thing up in a public notebook. Sharing it here because three of the findings change how you should set up your validation, and it seems better if we all start from the same picture of the data.

https://www.kaggle.com/code/josefreitasalvesneto/casmi-2026-a-complete-statistical-tour

A few things you may want to know before you write any preprocessing code:

The public leaderboard is measuring the wrong thing. The data page says the test file is "comprised of examples from the training dataset" — it turns out to be enveda-180 rows, and the ones I checked are byte-for-byte identical to training spectra. That library is drug-like screening chemistry, not the natural products the prize is decided on. I would not read anything into a public score.
Test spectra only look 10x richer than training spectra. Median 230 raw peaks vs 27 — but 82% of the test peaks are below 1% relative intensity, and at a 1% floor the two land at 18 and 14. The apparent train/test shift is mostly noise floor.
A plain library search already scores MRR@25 = 0.907 on natural products that have reference spectra. Novelty Class 1 is close to solved without any learning, which means the entire score differential is in Classes 2 and 3.
The notebook also covers the 11 source libraries and how little they overlap, chemical space, adducts, collision energy, neutral losses, and where the labels wobble. Every number is computed in the notebook, so you can check any of it yourself.

Corrections very welcome — if something looks wrong, tell me and I will fix it. Good luck, everyone.

--- comment by David Healey (2026-09-15, votes {'totalVotes': 7, 'canUpvote': True, 'totalUpvotes': 7}):
Thanks for making this notebook, and welcome to CASMI 2026!

Just to clarify something about the public leaderboard and test.parquet: the public leaderboard score is calculated not on the contents of the test.parquet downloadable dummy file (which as you say just contains a sample of Enveda-180 spectra and is there to demonstrate the size and scope and structure of the test data), but rather on the public split of the Hidden test set provided to your submission notebook.

--- comment by Mahmoud saad Elgharib (2026-09-15, votes {'totalVotes': 3, 'canUpvote': True, 'totalUpvotes': 3}):

 Thank you for sharing this detailed analysis. @josefreitasalvesneto I’m still a beginner and learning step by step, but I’m very interested in the chemistry + data science side of this competition.

I’m currently trying to organize the main areas that could be useful for this type of problem, including:

1. Cheminformatics
Molecular structures, SMILES, fingerprints, molecular descriptors, similarity search.
Python: RDKit

 2. QSAR / QSPR
Predicting molecular or chemical properties using machine learning.
Python: RDKit + Scikit-learn

 3. Molecular Property Prediction
Predicting properties such as activity, toxicity, solubility, and other molecular characteristics.
Python: RDKit + Scikit-learn / PyTorch

 4. Molecular Representation Learning
Learning useful representations from SMILES, fingerprints, molecular graphs, and molecular features.
Python: RDKit + PyTorch / TensorFlow

 5. Graph Neural Networks for Chemistry
Representing atoms as nodes and chemical bonds as edges.
Python: PyTorch Geometric / DGL + RDKit

 6. AI for Drug Discovery
Virtual screening, molecular activity prediction, hit discovery, and lead optimization.
Python: RDKit + DeepChem

7. Molecular Generation / Generative Chemistry
Using generative models to create or modify molecules with desired properties.
Python: RDKit + PyTorch + Transformers / diffusion models

 8. Chemical Reaction Prediction
Reaction prediction, reaction classification, retrosynthesis, and reaction-condition prediction.
Python: RDKit + reaction datasets + Transformer models

 9. Molecular Optimization
Optimizing molecules toward specific chemical or biological objectives.
Python: RDKit + Bayesian Optimization / evolutionary optimization

10. Virtual Screening
Searching large chemical libraries and ranking compounds that may match a target.
Python: RDKit + similarity search + Mranking

 11. Computational Chemistry + Machine Learning
Combining computational chemistry, molecular simulations, and ML.
Python: RDKit + DeepChem + scientific Python tools

12. Chemometrics
Applying statistics and machine learning to chemical and experimental data.
Python: NumPy + Pandas + Scikit-learn + SciPy

13. Spectroscopy + Machine Learning
Working with NMR, IR, Raman, and mass-spectrometry data.
Python: NumPy + SciPy + Scikit-learn + PyTorch

 14. Materials Informatics
Using data science and ML to discover and predict properties of materials and compounds.
Python: pymatgen + Matminer + Scikit-learn / PyTorch

I’m also trying to collect books, research papers, courses, official documentation, GitHub repositories, Python libraries, datasets, and practical notebooks for each section, so I can understand both the theory and the implementation.

Your analysis of the validation setup, source-library overlap, noise floor, adducts, collision energy, and especially the Class 1 vs. Classes 2–3 difference is very helpful. I’ll definitely go through the notebook carefully before making assumptions about preprocessing or validation.

I’m still learning, so I may not understand everything correctly yet, but I’d really appreciate any corrections or recommendations from people with more experience in computational chemistry and mass spectrometry.

Thank you again for sharing your work and helping everyone start from a better understanding of the data. 🙏
Good luck with the competition!

--- comment by None (2026-10-10, votes {}):



=== TOPIC 740671 | How to get started + Competition's Official Discord | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/740671 | by Ashley Oldacre (ADMIN) | votes 7 | posted 2026-09-10 | last 2026-10-09
Welcome! 

### Information for newbies

**New to machine learning and data science?** No question is too basic or too simple. Feel free to start your own thread, or use this thread as a place to post any first-timer clarifying questions for the Kaggle community to help you with!

**New to Kaggle?** Take a look at a few videos to learn a bit more about [site etiquette](https://www.youtube.com/watch?v=aIus8si_Et0), [Kaggle lingo](https://www.youtube.com/watch?v=sEJHyuWKd-s), and [how to enter a competition using Kaggle Notebooks](https://www.youtube.com/watch?&v=GJBOMWpLpTQ). Publish and share your [models on Kaggle Models](https://www.kaggle.com/docs/models#publishing-a-model)!

**Participants under 18 years old:** If you are under 18 years old and want to participate in this competition, you need to submit a couple of forms:
- Form #1: [Parent/Guardian consent for minor's use of kaggle.com](https://www.kaggle.com/guardian-consent-minor-use). You only have to fill this out once, and it is valid for any competitions on Kaggle. If you already filled this out in the past, you can move on to the next form. 
- Form #2: [Parent/Guardian consent for minor's participation in Kaggle competition](https://www.kaggle.com/consent-minors-process). You have to fill out form #2 for this and any future competitions you want to join. 
Kids under 13 years of age are not allowed to participate on Kaggle. If you have any questions, please leave a comment and we'll follow up with you!

**Looking for a team?** Express your interest in joining a team through our [Team Up](https://www.kaggle.com/discussions/product-feedback/341195) feature.

**Remember**: Kaggle is for everyone. Whether you're teaming up or sharing tips in the competition forum, we expect everyone to follow our Kaggle community guidelines.

### Competition's Official Discord
In addition to this competition forum, you can continue the discussion in our official Kaggle Discord Server here:
# [discord.gg/kaggle](http://discord.gg/kaggle)
 
The Discord is a great place to ask getting started questions, chat about the nuances of this competition, and connect with potential team mates. Learn more about Discord at our [announcement here](https://www.kaggle.com/discussions/general/429933). Here are a few things to keep in mind though:

**1. Discord Competition Channels are 'Public' - Don't Share Private Information**

Discord channels for specific competitions are considered 'public' spaces where you are allowed to talk about competition details. Please remember that private sharing of competition code or data outside of your team is, as always, not permitted. Code sharing must always be done publicly through the Kaggle forums/notebooks.

**2. Discord Competition Channels are Not Monitored by Staff - Keep Important Information on the Kaggle Forums**

Kaggle Staff and Hosts running competitions will not monitor Discord or be available to answer questions in Discord. This is intended to be a more casual space to discuss competitions and help each other. Please keep important questions, insights, writeups, and other valuable conversation on the Kaggle forums. 

Happy modeling! 

--- comment by kenneth uchegbu (2026-10-09, votes {'canUpvote': True}):
please who can help me with the reson why code has been saying submission error for like 4 submissions now? Thank you very much

--- comment by Amirah Alimi (2026-10-03, votes {'canUpvote': True}):
Looking to form or join a team for CASMI 2026 - need two more people.

Where I'm at: I've completed a thorough EDA pass on the training data molecule-level train/validation splitting (to avoid spectra from the same structure leaking across both sets), rebalancing the heavy spectra-per-molecule skew, checking precursor mass and adduct coverage against the test set's documented ranges, and isolating a systematic adduct-mislabeling bug that was corrupting ~40k rows (traced to an adduct-standardization error, fixed rather than discarded). Background: final-year Biochemistry student, currently a Machine Learning Engineering intern, comfortable in Python and ML fundamentals, with real domain chemistry knowledge to bring to structure elucidation. Worth noting this is my first Kaggle competition specifically, though not my first serious ML project.

What I need: two teammates who'll engage seriously and contribute real work I'm not filtering by experience level, just looking for genuine commitment. Complementary skills that would help a lot: cheminformatics/RDKit experience, deep learning or generative modeling (spectrum-to-structure especially), or bandwidth to help split up retrieval-baseline and modeling work.

Comment or DM if you're interested, or if you've got a team with a spot open.

— Amirah

---   comment by kenneth uchegbu (2026-10-03, votes {'canUpvote': True}):
Hey Amirah. I am very much interested. You can hit me up on Linkedin with Kenneth Uchegbu or Whatsapp 08100168681

---     comment by kenneth uchegbu (2026-10-03, votes {'canUpvote': True}):
I have been into machine learning for 5 months now and i am very much eager to learn any difficult thing and win the price

--- comment by kenneth uchegbu (2026-10-01, votes {'canUpvote': True}):
please what is the route to Concatenate key spectral metadata as tabular features: precursor_mz, ionization_mode, adduct (one-hot encoded), collision_energy_ev, and instrument_type.

---   comment by Naseem Akhtar (2026-10-01, votes {'canUpvote': True}):
Can we team up?

--- comment by Naseem Akhtar (2026-09-30, votes {'canUpvote': True}):
Is there anyone to team up with me to                                  do this competition together?

---   comment by PC Jimmmy (2026-09-30, votes {'canUpvote': True}):
I suggest you fill out more of your profile- improves the chances that someone from your school/country/etc will want to join up with you.  Blank profiles are poor advertising.   

---     comment by Naseem Akhtar (2026-09-30, votes {'canUpvote': True}):
But what should I write when I don't know anything?

---     comment by PC Jimmmy (2026-09-30, votes {'canUpvote': True}):
Male here - sorry dude :)

Your profile - fill out your schooling etc.  For example on my profile

Mineral Engineer - Colorado School of Mines
Captain - US Army Corps of Engineers
PPG Industries - Quality Engineer, Quality Manager
PGW LLC - Manufacturing Technology Coordinator
Retired - Consultant Automotive Glass Fabrication

You can immediatly tell I might be old but am a graduate engineer, etc.

Consultant at Retired
Pittsburgh, Pennsylvania, United States
Joined 9 years ago · last seen in the past day


You can also see that I am from Pittsburgh - GO Steelers.

When posting to seek a team I also share my key strengths.

Work local on 4 Dual GPU machines with i9 Intel on Ubuntu

A new strength might be how many LLM's you have subscribed to

I have subscriptions to claude, chatgpt and gemmi pro.


Team mates are a huge risk for folks.  If you been here for a while like I have you would have had some great team mates and some who ghosted you.   So the more folks can learn from your profile the lower the risk of teaming up with you.


---     comment by Naseem Akhtar (2026-09-30, votes {'canUpvote': True}):
Can you help me get connected to some female mentor??

---     comment by Naseem Akhtar (2026-09-30, votes {'canUpvote': True}):
Please can you do so???

---     comment by PC Jimmmy (2026-10-01, votes {'canUpvote': True}):
Sorry - don't know any on that level.

--- comment by Naseem Akhtar (2026-09-30, votes {'canUpvote': True}):
I am just a newbie here starting to learn python. I need female buddies to start my coding journey with. I am very interested in this competition and ready to give full time to it. Just need the whole roadmap and guidance. Anyone please guide me.

---   comment by kenneth uchegbu (2026-10-01, votes {'canUpvote': True}):
Have you built any machine learning project before?


---     comment by Naseem Akhtar (2026-10-01, votes {'canUpvote': True}):
No, I haven't built any project.

---     comment by kenneth uchegbu (2026-10-03, votes {'canUpvote': True}):
ohhh. it is going to be a difficult one then. cause even me that has built some projects is finding it difficult

---     comment by Naseem Akhtar (2026-10-03, votes {'canUpvote': True}):
But I am just ready to give my full time to it by leaving everything else.


=== TOPIC 745715 | Visible test.parquet molecule_ids appear to leak class-1 answers | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745715 | by Zihao Ou (TOPIC) | votes 22 | posted 2026-10-03 | last 2026-10-09
A public notebook (imranarif536/casmi26-v44-pairtail-locked-top1, V3, 0.417) hard-codes the 400 visible molecule_id → SMILES pairs (the structures of the train spectra copied into the dummy test file) and forces them to rank 1 for every row, unguarded; its previous version scored 0.402. That is only possible if (a) the hidden rerun reuses the visible molecule_ids and (b) for a substantial share of ids the dummy row's structure equals the hidden truth. Forks are spreading (two dozen teams at 0.416–0.418). Could you confirm whether molecule_ids are shared between the visible file and the hidden set, and shuffle/remap them before the final rerun? We are not using this and would prefer a level field.

--- comment by inversion (2026-10-07, votes {'totalVotes': 4, 'canUpvote': True, 'totalUpvotes': 4}):
There is no overlap in IDs between train and test, or between dummy test and rerun test. It's a relatively low-observation test set, so participants should be careful that they don't interpret noise with causation.

--- comment by Patrick Chan (2026-10-03, votes {'totalVotes': 3, 'canUpvote': True, 'totalUpvotes': 3}):
Can the admin confirm if the shuffle/remap will be done? Above is accurate according to my test.

--- comment by Ranger789 (2026-10-06, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
+1 from our team. We don't use the visible molecule_id to structure pairs in any form, neither in submissions nor for diagnostics, and we'd welcome a remap or shuffle of the molecule_ids before the final rerun (ideally with the visible placeholder built from structures outside the hidden set), so the final leaderboard reflects identification from the spectra alone. Thanks for raising this.

---   comment by MarvinTMB (2026-10-09, votes {'canUpvote': True}):
A remap before the end would be great 

--- comment by Amin (2026-10-04, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
+1 from our team. We do not use the visible molecule_id → structure pairs in any way (ids only join rows in our pipeline), and we would welcome a shuffle/remap of the ids before the final rerun so the final leaderboard reflects spectrum-based identification only. Could the hosts also confirm whether the hidden rerun currently reuses the visible ids?

--- comment by kenneth uchegbu (2026-10-05, votes {'totalVotes': -2, 'canUpvote': True}):
are you in need of a team member?


--- comment by kenneth uchegbu (2026-10-05, votes {'totalVotes': -2, 'canUpvote': True}):
please can anyone give a guide on how to use neural networks alongside the morgan, maccs fingerprints on how to retrieve structures and also how to go about the ranking.

--- comment by MY (2026-10-06, votes {'canUpvote': True}):
Anyone from hosts gonna answer?? 

--- comment by Raagav Anand (2026-10-05, votes {'canUpvote': True}):
My tests re-confirm this. Can something be done about this? 
People who use the visible molecule ID will get a huge advantage, atleast in the open test cases

I'm optimistic that those types of predictions will fail in the hidden test cases, but it's fairly easy to just a run a check beforehand and operate differently on hidden test cases, so I wouldn't back this too much

Ty in advance 

--- comment by Pratham (2026-10-04, votes {'canUpvote': True}):
Good finding. Hosts should clarify this.

--- comment by Bharath Varma (2026-10-04, votes {'canUpvote': True}):
+1: please remap the test molecule_ids (or confirm they are not shared) before the final rerun

Thanks @NicholasOOO for raising this. Our team doesn't use the visible molecule_id → structure pairs either, and we'd also prefer a level field.

As described above, the visible test.parquet is a placeholder built from training spectra, so each visible molecule_id can be joined back to a known structure. If the hidden rerun reuses the same IDs, and the placeholder structure matches the hidden truth for some of them, ranking those structures first raises the score without any spectrum-based identification.

Two small requests to the hosts:

Could you confirm whether the hidden rerun currently uses the same molecule_id values as the visible file?
If it does, please remap or shuffle the IDs (and ideally build the visible placeholder from structures that aren't in the hidden set) before the final private rerun.

Thanks for looking into this. It would be great for the final leaderboard to reflect identification from the spectra alone.


=== TOPIC 746302 | What Do You Think the Maximum Achievable Score Will Be? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746302 | by Zorojuro (TOPIC) | votes 2 | posted 2026-10-06 | last 2026-10-09
Hey guys i hope ur doing well , What do you think the **maximum achievable score**will be in this competition?
I’m curious what people think the practical ceiling for the leaderboard might be

--- comment by MarvinTMB (2026-10-09, votes {'totalVotes': 4, 'canUpvote': True, 'totalUpvotes': 4}):
My analytical estimate is around 0.76,with a more realistic maximum probably around 0.55

---   comment by Shehab Alshehabi (2026-10-09, votes {'canUpvote': True}):
Congratulations on topping the leaderboard! Can I ask how you came up with your analytical estimate? Did you break it down by class?

---     comment by MarvinTMB (2026-10-09, votes {'canUpvote': True}):
Thank you. I broke it down by class and did some extrapolations from my model's accuracies.

--- comment by Mohit (2026-10-06, votes {'totalVotes': -4, 'canUpvote': True}):
Probably 9.5 almost

--- comment by Mintu Kumar (2026-10-06, votes {'canUpvote': True}):
I'd be interested in a breakdown of candidate coverage versus ranking accuracy. On a held-out set, how often is the correct structure in the candidate list, and how often does it get ranked first? That seems like a useful starting point for estimating the ceiling. Has anyone checked those two numbers for their retrieval baseline?


=== TOPIC 746954 | FYI: Rerun test dataset has been updated | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746954 | by inversion (ADMIN) | votes 8 | posted 2026-10-07 | last 2026-10-07
The rerun test data has been updated to  fix a tiny (mass of an electron) error in some of peak masses. A rerun of all submissions will begin shortly, and published tomorrow. (No action needed from competitors.)


=== TOPIC 746878 | Metric Update (RemoveStereochemistry) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746878 | by inversion (ADMIN) | votes 5 | posted 2026-10-07 | last 2026-10-07
The metric has been updated to `RemoveStereochemistry`. This will be applied retroactively within the next 12 hours, as well as to all future submissions. 


=== TOPIC 746478 | Telling agents about the competition seems to harm their effort/performance/focus. | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746478 | by Luck^2 (TOPIC) | votes None | posted 2026-10-07 | last 2026-10-07
I notice that when I compile info for my agents on a competition they very quickly find the public notebooks and try to proceed form that, rather than build on the approaches I ask em to start out with, breaking continuity & dare I anthropomorphise: breaks morale for them.

how do you handle this issue

This is more a general kaggle experience rather than something particular to this competition.


=== TOPIC 744446 | Exact duplicate MS/MS spectra with conflicting structure labels in train.parquet | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744446 | by Benedek Brandschott (TOPIC) | votes None | posted 2026-09-29 | last 2026-10-07
I found 22 pairs of rows in train.parquet where the complete ms2_mzs and ms2_normalized_intensities arrays are exactly identical, but the inchikey14 labels differ. The 44 rows involve six pairs of distinct constitutional isomers. Within each pair, the precursor, adduct, instrument and collision-energy fields also match; one row comes from msdial and the other from riken.
For example, zero-based row positions 1573990 (msdial, Bergapten, BGEBZHIAGXMEMV) and 2371049 (riken, Xanthotoxin, QXKHYNVANLEOEG) share the same 13-peak spectrum at 19.5 eV. Rows 1573996 and 2371042 show the same label conflict at 6.5 eV. Another pair, 1607879 and 2194008, shares a 21-peak spectrum at 40.0 eV despite different structure labels.
The data description mentions removal of exact duplicate spectra. Were duplicates with different structure labels intentionally retained? Could you check the original library accessions or provenance for these records and advise whether either label should be corrected, or whether these rows should be excluded from training?
These are zero-based row positions in my train.parquet file (SHA-256: 9423f90ec08b941a9646b535bf0606183e86ff0c5a297978f5a70693d41bcd98).

--- comment by Yanamii (2026-10-07, votes {'canUpvote': True}):
@davidhealeyenveda A related validation question: could a mapping from spectrum_id to the original library accession or acquisition group be made available? For a Class-1 validation set, the same structure needs to remain in the reference library, but copies of one measurement distributed through different libraries should stay in the same split. An acquisition-level identifier would help distinguish those cases, including spectra with slightly different rounding or filtering. If that provenance is unavailable, is there a recommended way to form an independently acquired query/reference split from the released data?


=== TOPIC 746155 | Where do you start? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746155 | by Alberto Liardo (TOPIC) | votes None | posted 2026-10-06 | last 2026-10-06
Hi everyone, nice to meet you. I'm Alberto; I've just joined the competition. Could you perhaps recommend where to start? Thanks a lot for your help.


=== TOPIC 744893 | DreaMS : structure from spectrum retrival demo | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744893 | by hengck23 (TOPIC) | votes 14 | posted 2026-10-01 | last 2026-10-05
Three test datasets =  three different problems, three different solutions:  
1 — known structure, known public spectra libraries : retrival  
2 — known structure, no public spectra : prediction  (think of it as "interpolating train data" in closeset)  
3 — novel structure : de novo generation  

"DreaMS : structure from spectrum retrival demo" is for problem one .  
demo notebook: https://www.kaggle.com/code/hengck23/dreams-structure-from-spectrum-retrival-demo  
1) input precursor_mz + spectra   
2) use NN to make embeddings  
3) search KNN matches in a database using cosine distance ( in the demo, we use "MassSpecGym_DreaMS_embeddings")     
 

original repo and credits:  https://github.com/pluskal-lab/DreaMS 
![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2F14b5b86c63b476214cd65c7fae616c5c%2FSelection_5036.png?generation=1790847546928153&alt=media)

in the results above:
- input : Precursor mz, spectrum (blue)  
- output (top1 match) : Ref molecule,name,ID, spectrum (red)   





--- comment by hengck23 (2026-10-02, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2F63e71b9a8cde367bdb2c9e2058afc1ef%2FSelection_5063.png?generation=1790959377530179&alt=media)

i can use dreams basically as a fast probe without training: how much coverage is the hidden PUBLIC test set with the reference dataset?  
version 1: reference = MassSpecGym    
version2: reference = kaggle enveda-180    
version3: reference = kaggle non enveda-180    



---   comment by None (2026-10-05, votes {}):


--- comment by None (2026-10-01, votes {}):



=== TOPIC 745148 | Enveda-180 Zenodo release (21346580) — 816 structures absent from train.parquet: hidden test, or filtered out? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745148 | by Zihao Ou (TOPIC) | votes 3 | posted 2026-10-02 | last 2026-10-05
Following thread 743569 (the Zenodo release may be used), we compared record 21346580 with train.parquet. 816 InChIKey14 with standard-adduct spectra (3,193 spectra; 408 with [M+H]+) are absent from train under the competition's stereo-stripped tautomer canonicalisation; about 2,900 further structures appear only with in-source-fragment adducts ([M−H2O+H]+ etc.). Before using the release as external data we would like to know: are any of these 816 structures part of the hidden test set, or were they excluded from the competition data for another reason (QC, adduct filter, snapshot date)? We ask so as not to profit from an unintended overlap.

--- comment by Marie Killian (2026-10-05, votes {'canUpvote': True}):
They likely were filtered out in the train.parquet preparation. Data in the Zenodo release of Enveda-180 are fine to use.


=== TOPIC 745228 | Newer public releases of GNPS / MassBank / MoNA: allowed as external data if we keep only CC0 / CC BY records? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745228 | by Amin (TOPIC) | votes 2 | posted 2026-10-02 | last 2026-10-05
Hi David / Enveda team,

train.parquet includes snapshots of the GNPS, MassBank and MoNA libraries. The current public releases of these libraries contain some spectra and structures that are not in train.parquet. Examples are the per-library downloads at external.gnps2.org, MassBank release 2026.03 (GitHub / Zenodo) and the MoNA download exports.

Each record in these libraries carries its own licence:

. most records are CC0 or CC BY;
. some are CC BY-NC, CC BY-NC-SA or CC BY-NC-ND;
. a few libraries are NIST-derived (for example GNPS-NIST14-MATCHES) or HMDB-derived.
For a prize-eligible solution:

1. May we use the current public releases as external data, both for training and as a reference library at inference? We would keep only records whose own licence allows commercial use and redistribution (CC0, CC BY), and drop every non-commercial or no-derivatives record and every NIST- or HMDB-derived library.

2. Are CC BY-SA records acceptable too, or should we drop them as well?

3. If neither is acceptable, should external spectra be limited to what is already in train.parquet?

Thank you.

--- comment by Marie Killian (2026-10-05, votes {'canUpvote': True}):
Thanks for clarifying! Newer releases of public datasets are fine to use and CC BY-SA records are acceptable.


=== TOPIC 745758 | A question about the test set's composition rather than the metric: the assumption every class-3 estimate is linear in | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745758 | by Anh-Vu Mai-Nguyen (TOPIC) | votes 1 | posted 2026-10-04 | last 2026-10-05
Hi, 

Community discussion has estimated the split of test molecules between 
- (a) present in common structure databases, 
- (b) present in the training spectra, 
- and (c) absent from both, but I cannot find an official figure. 

Are you able to say roughly what fraction of the test molecules are not present in public structure databases? Even an order of magnitude would help us decide whether a de novo generation stage is worth building. 

Thanks.

--- comment by Marie Killian (2026-10-05, votes {'canUpvote': True}):
We will not provide the breakdown of the test set, but our hope is that there are enough novel structures to make it worth working on them. 


=== TOPIC 745866 | Request for hidden rerun traceback (Version 12) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745866 | by Lake Tafere (TOPIC) | votes None | posted 2026-10-05 | last 2026-10-05
Hello CASMI organizers,

Could you share the traceback or failing stage for my notebook submission, CASMI 2026 v6_light submission, Version 12? Kaggle marks its private hidden-data rerun as “Notebook Threw Exception,” but provides no traceback or score.

The corresponding committed notebook run succeeds in 317.3 seconds. It reads the competition Parquets, writes /kaggle/working/submission.csv, and validates 400 unique molecule IDs, 25 nonempty candidates per molecule, and sample_submission order. Its JSONL debug log reports 809 events, 400 molecule starts and completions, and no fallback, exception, or error events.

Version 12 also uses sample_submission order only when its IDs match the runtime test IDs; otherwise it keeps test.parquet order. The visible run reports matching IDs, so the hidden-rerun failure remains unexplained.

Could you provide the private rerun traceback or identify the failing stage? Also, does the hidden evaluation replace test.parquet while leaving sample_submission.csv unchanged, or are both files replaced?

Thank you.

--- comment by PC Jimmmy (2026-10-05, votes {'canUpvote': True}):
Close to 0.000 percent chance that a private rerun trace back will ever be provided - nicely word try though.  Other than a couple of different error messages - there is never log or trace data on submission runs.

test and sample submission are both replaced. 

Exception errors often shape/memory related.  The fake test is big enough that those errors should have occurred when you saved/run the notebook.  so .....

If you can't work it out - make the notebook public and share a link here - likely someone can help spot the issue.




=== TOPIC 745604 | Question on open-weight models: DreaMS | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745604 | by Truthseeking (TOPIC) | votes None | posted 2026-10-03 | last 2026-10-05
Question on open-weight models: DreaMS

Hi David, a quick licence check on the DreaMS model (Bushuiev et al., Nat. Biotechnol. 2025). Its weights are published under CC BY 4.0 (Zenodo 10997887). It was pretrained on public GNPS spectra (GeMS) and fine-tuned on about 25k MoNA spectra. The paper states that no NIST20 spectra were used for training, but NIST20 was used to evaluate the fine-tuned embedding model.

Is a model whose weights never trained on NIST, but whose checkpoint was evaluated on NIST20, acceptable under the NIST rule?
Is DreaMS acceptable for final submissions given its MoNA fine-tuning data?
Thanks!

--- comment by Marie Killian (2026-10-05, votes {'canUpvote': True}):
Thanks for clarifying! Yes, DreaMS weights are allowed.

--- comment by None (2026-10-05, votes {}):



=== TOPIC 745070 | Claude COT gives you a clue on how to get the solution | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745070 | by hengck23 (TOPIC) | votes 15 | posted 2026-10-02 | last 2026-10-04
I am impressed (even chatgpt says it is impressive)
![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2F217ff622e03e1ae8ec312d2a3abd88cc%2FSelection_5058.png?generation=1790909752181266&alt=media)

![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2Fd4a95719875020930e79b01664f1613b%2FSelection_5059.png?generation=1790909768058098&alt=media)



--- comment by hengck23 (2026-10-04, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2F4c795010d9d0aba26340466763412458%2FSelection_5081.png?generation=1791128930268151&alt=media)

in summary:
[(mz,intensity) ... ] --> [(mz,intensity, fragment formula) ...] --> smiles 

hints:
 fragment formula must obey mz is mass/charge value     

---   comment by hengck23 (2026-10-04, votes {'canUpvote': True}):
![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2F33312b31deb161e7c51278927aec38d4%2FSelection_5082.png?generation=1791129354655095&alt=media)

- iterative refinement (precursor --> fragment --> precursor --> fragment ... ), high resolution, make use of different energy
- another advantage is that this method can use sythetic data (chemically generated fragementation)

---     comment by hengck23 (2026-10-04, votes {'canUpvote': True}):
my idea is hard SIRUS to netural SIRUS:

![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2Faab3053c926fed58ec6839e22e4fd876%2FSelection_5087.png?generation=1791130566593101&alt=media)

---     comment by hengck23 (2026-10-04, votes {'canUpvote': True}):
![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2F4a897c8dac30f92c58daa915845a4703%2FSelection_5088.png?generation=1791131472221870&alt=media)

anology:
- MSA = retrieved spectrum from precursor weight   
- coevolution = chemical fragmentation   

--- comment by hengck23 (2026-10-02, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
i hope to do something like peak --> fragment loss, then fragment --> assemble to molecule; instead of just directly ms/ms --> molecule

---   comment by 耶✌ (2026-10-02, votes {'canUpvote': True, 'totalUpvotes': 1}):
Yes, I'm thinking along the same lines. The end-to-end task of predicting SMILES is just too difficult. Instead, based on the fragment losses and the observed m/z values, we can predict the combinations of lost molecular formulas. Moreover, for classic substructures like benzene rings, the abundance at m/z 91 almost always indicates the presence of a benzene ring in the molecule. We can compile these kinds of prior knowledge into statistics and let the model learn from them.

--- comment by hengck23 (2026-10-02, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2F08561c20345f381a7d930d514b61c085%2FSelection_5060.png?generation=1790909800456784&alt=media)
![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2F4c92a37c0f7c537dda9fa885cfa6d824%2FSelection_5061.png?generation=1790909827179043&alt=media)

answer is correct!


=== TOPIC 745468 | Problem is in Isomer identification + Off-the-shelf LLM's are really bad at this task | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745468 | by Adarsh (TOPIC) | votes 7 | posted 2026-10-03 | last 2026-10-03
In more than 95% of my validation examples, my model is able to predict the correct molecular formula, but fails to differentiate between the isomers.
![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F14670471%2F70aea5d06df7310b11d1e5cca5a1f7d4%2FScreenshot%202026-10-03%20110326.png?generation=1791005641482359&alt=media)

When I asked Claude Opus 5.5 High, these were its guesses:-

![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F14670471%2Ffc7346aae7049860b4f00c2dea8283fd%2FScreenshot%202026-10-03%20110550.png?generation=1791005776569661&alt=media)

Funnily, the correct answer was ranked last among the di-hydroxy anthraquinones :)

Goes to show off-shelf LLM's aren't very good at this

But once you can determine the molecular formulas for majority of the cases, you can try measuring the molecular formulas of the fragments itself and judge the plausibility of producing those fragments given the original formula of the whole molecule, collision energy, population prior of the fragments over libraries, etc...

Trying this next.


--- comment by Pratham (2026-10-03, votes {'canUpvote': True}):
Thank you!


=== TOPIC 745645 | Getting started | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745645 | by Naseem Akhtar (TOPIC) | votes None | posted 2026-10-03 | last 2026-10-03
Anybody, please tell me which is the best AI application for learning Data Science??? Or I should learn from KAGGLE COURSES???

--- comment by Naseem Akhtar (2026-10-03, votes {'canUpvote': True}):
And also the best application to learn cheminformatics??


=== TOPIC 745029 | Understanding the actual task  | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745029 | by hengck23 (TOPIC) | votes 23 | posted 2026-10-01 | last 2026-10-02
In the commercial world, this is called “understanding your customer.” ChatGPT is quite good at doing market research.  

I looked more closely at the competition description and focused on the phrase “natural product structures” from mass spectra. I then asked ChatGPT to investigate what Enveda is really interested in.  

does this look familiar to our 3 class of test set??  

![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2F67079ccfbf9f08b6f78c88c1313876be%2FSelection_5051.png?generation=1790887376636859&alt=media)
Here are some Enveda papers/resources you should not miss:  
1. Butler et al., “MS2Mol: A transformer model for illuminating dark chemical space from mass spectra.”
   Their goal is de novo prediction of natural metabolites that are not present in existing databases.  
   They also introduced EnvedaDark, a benchmark of 226 natural products that were absent from major databases.  

2. MS2Prop: A machine learning model that directly predicts chemical properties from mass spectrometry data for novel compounds.  

3. PRISM, Enveda’s current foundation model: 
   https://enveda.com/news/pr-enveda-biosciences-announces-microsoft-collaboration-and-reveals-foundation-model-to-read-and-translate-chemistry/  

4. https://www.bruker.com/en/landingpages/bdal/customer-insight-enveda.html  
  
5. https://pubs.acs.org/jnprdf/article/89/9/2436/5428694/Chemotaxonomic-Map-of-Labdane-Diterpenoids-in  
example of dark chemical prior  
"timsTOF is the combination of high-resolution MS + fast MS/MS + ion mobility, which fits complex natural-product profiling very well."

There is much more information available. It may be worth asking your AI agent to research Enveda’s papers, platform, and view of natural-product chemical space.  

Some useful natural-product structure databases to investigate are COCONUT, LOTUS, and NPAtlas.
The key point is that “natural product structures” may be a very important clue about the target distribution of this competition.  


just my guess. take with a pinch of large grains of salt ...

![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2F2f7d0d57a2a48702b886062bd9cd3f0a%2FSelection_5052.png?generation=1790888290521514&alt=media)

![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F113660%2F5c9232ea1ba5e0d2e282d48b166c2cd0%2FSelection_5053.png?generation=1790888305059654&alt=media)

--- comment by Patrick Chan (2026-10-01, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Hi hengck23, Thanks for the interesting share! As usual, very good insights. Usually in specialized domains, customized transformers perform way better than large generalized model.

--- comment by Raagav Anand (2026-10-02, votes {'canUpvote': True}):
some of this i had but the articles were really interesting and helpful! thanks a lot

--- comment by Naseem Akhtar (2026-10-02, votes {'canUpvote': True}):
Should we team up here . I am a data scientist and ML Engineer. 


=== TOPIC 745056 | Gemini learning  | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745056 | by Naseem Akhtar (TOPIC) | votes None | posted 2026-10-02 | last 2026-10-02
What if I learn every concept from Gemini to go through this competition??

--- comment by nofreewill42 (2026-10-02, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
then you will probably have a better chance as if you didn't do this.
you might wanna use chatgpt and claude as well.

---   comment by Naseem Akhtar (2026-10-02, votes {'canUpvote': True}):
Is Gemini not good enough?

---     comment by Naseem Akhtar (2026-10-02, votes {'canUpvote': True}):
And from where did you learn everything about Data Science and Machine Learning?

---     comment by nofreewill42 (2026-10-02, votes {'canUpvote': True}):
I would use either Codex or Claude Code if I were you.
I "learned" some things from my jobs mainly plus having random side-projects.


=== TOPIC 745103 | Question on leaderboard hidden data | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745103 | by OrDant (TOPIC) | votes None | posted 2026-10-02 | last 2026-10-02
Is the public/private leaderboard split balanced by molecule type? Does the hidden test hold about 1,500 or about 2,500 spectra?


=== TOPIC 744343 | trick: train a smiles to MS/MS predictor too! | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744343 | by hengck23 (TOPIC) | votes 18 | posted 2026-09-29 | last 2026-10-01
Old experienced kaggler will know what this is for! Maybe ChatGPT and Claude know too.  

required for competition:  
backward : generator(MS/MS, adduct) = smiles (de novo)

useful:  
forward:  predictor(smiles, adduct)= MS/MS   
(especially open-source predictor)   

--- comment by Barno Barno (2026-09-29, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
i remember a comment from a past competition that their winners generated 1TB or more training data

--- comment by hengck23 (2026-10-01, votes {'canUpvote': True}):
Enveda’s GrAFF-MS model
Efficiently predicting high resolution mass spectra with graph neural networks
https://proceedings.mlr.press/v202/murphy23a/murphy23a.pdf

note: "We train our model on the NIST-20 tandem MS library"
https://github.com/murphy17/graff-ms

---   comment by hengck23 (2026-10-01, votes {'canUpvote': True}):
my orginal idea is some RSI harness  + forward/backward spectrum to molecule modelling.
But it seems this idea has been partially explored   
https://github.com/ChrisTho23/dMSdMol   

QOUTE: "Since models for both the forward (e.g., CFM-ID and GrAFF-MS) and backward problem (e.g., MS2Mol) have already been developed, we found this two-way approach to be very promising. We pursued a cycle contrastive GAN architecture, which allows us to create mappings between mass spectra and molecular structures, learning directly from the data in both directions."


=== TOPIC 743974 | All you need is a good ranker | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743974 | by Adarsh (TOPIC) | votes 25 | posted 2026-09-28 | last 2026-10-01
When I started this competition, I thought the hardest issue would be finding the right molecule. Turns out, the bottleneck is the ranker. (of course, excluding Regime C)

For instance, my CV scores MRR @ 25 : 0.584 in Regime B and 0.846 in Regime A

Among them, number of molecules not in my top 25 are very low:- (below are CV MRR scores)

![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F14670471%2Fd5565a12f427366fe9ebf38df9f39830%2Fchem_1.png?generation=1790571377708222&alt=media)

![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F14670471%2Fd376ba0c0eb05965f3dcf9fbe6fd45af%2Fchem_2.png?generation=1790571397404676&alt=media)

On an unrelated note, it's so sad to see instances where the true structure isnt part of my guesses, but the guesses my pipeline makes is so close

![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F14670471%2Fc8e2546e18cd91729f489a9e1faccda3%2Fchem_3.png?generation=1790571760546211&alt=media)

Also, feel free to use my ranker if it helps anyone : https://claude.ai/artifact/VAQDJb8q7hLFyhv66hWMNL
(It is still at Phase-0 and very unstable, so if anyone is using it, please share some feedback)

It is very useful to visualize and see where you went wrong and its very fun to visualize these molecules

![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F14670471%2F8f6f3a79824a2247919cce1d4d12a998%2Fchem_4.png?generation=1790572004548905&alt=media)

![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F14670471%2F0a676cf8615e687c89a55ef090a511f1%2Fchem_5.png?generation=1790572021148293&alt=media)

--- comment by Zejun_ (2026-09-28, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Your dashboard is amazing! Simple but informative, did you use AI to make it? Could you open source the UI or prompt?

---   comment by Adarsh (2026-09-30, votes {'canUpvote': True}):
Thank you !

Yes, the app was made by Claude code. I'm still building it, it's not very user-friendly right now ;-;

--- comment by kenneth uchegbu (2026-10-01, votes {'canUpvote': True}):
please what is the path to Concatenate key spectral metadata as tabular features: precursor_mz, ionization_mode, adduct (one-hot encoded), collision_energy_ev, and instrument_type.


=== TOPIC 744612 | Team making  | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744612 | by Naseem Akhtar (TOPIC) | votes -4 | posted 2026-09-30 | last 2026-10-01
Is there anyone to team up here??

--- comment by kenneth uchegbu (2026-10-01, votes {'canUpvote': True}):
just drop your Linkedin handle

--- comment by kenneth uchegbu (2026-10-01, votes {'canUpvote': True}):
yes boss. I am very much ready.

--- comment by Mohit (2026-09-30, votes {'canUpvote': True}):
Yepp we can do it


=== TOPIC 744556 | Are solution SMILES stereo-stripped like train normalized_smiles? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744556 | by Yohann Roux (TOPIC) | votes 1 | posted 2026-09-30 | last 2026-09-30
Hi, a quick question for the organizers: are the reference SMILES in the hidden test set written without stereochemistry, like normalized_smiles in train.parquet?

I ask because the metric's key (InChIKey14 after RDKit tautomer canonicalization) can differ for the same molecule depending on whether stereochemistry is written or not. Minimal example with RDKit 2026.03.3:

```python
from rdkit import Chem
from rdkit.Chem.MolStandardize import rdMolStandardize

te = rdMolStandardize.TautomerEnumerator()
key = lambda s: Chem.MolToInchiKey(te.Canonicalize(Chem.MolFromSmiles(s)))[:14]

with_stereo = "C=C1C[C@@H](OC(=O)[C@@]2(C)O[C@H]2C)[C@H]2C(=C)C(=O)O[C@@H]2[C@H]2C(C)=CC(=O)[C@@H]12"
without     = "C=C1CC(OC(=O)C2(C)OC2C)C2C(=C)C(=O)OC2C2C(C)=CC(=O)C12"
print(key(with_stereo), key(without))  # KOJSSZPTECJRNW SRMRLHNLDDQJLJ
```

Both SMILES share the same standard InChIKey first block (DBYQNZJJUBKANY), but get different metric keys. So a correct structure could be scored as wrong depending on how it is written. Could you confirm how the solution SMILES are normalized, or whether several spellings are accepted in such cases?

Thanks!


--- comment by David Healey (2026-09-30, votes {'canUpvote': True}):
Great point!  Yes, solutions are stereo-stripped before canonicalization.


=== TOPIC 744338 | Are the publicly released GLACIER weights trained on MassSpecGym eligible for a prize-eligible solution? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744338 | by Zero (TOPIC) | votes None | posted 2026-09-29 | last 2026-09-30
The weights are publicly released by the official coleygroup/ms-pred repository as open-source MassSpecGym-trained GLACIER weights, and are separate from the NIST-trained checkpoints that require a NIST license.
Repository: https://github.com/coleygroup/ms-pred
Could the organizers confirm that these MassSpecGym-trained GLACIER weights are compatible with the competition’s commercial-use / redistribution requirements?

--- comment by Barno Barno (2026-09-29, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Based on the hosts previous answer , i dont   see why not. MassSpecGym is allowed so is any model derived from that. https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742991#3527946

--- comment by David Healey (2026-09-29, votes {'canUpvote': True}):
Yes, MassSpecGym is allowed, so is GLACIER

---   comment by Zero (2026-09-30, votes {'canUpvote': True}):
ok thank you


=== TOPIC 741641 | 230 peaks, 18 that matter: a guide to reading CASMI spectra | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741641 | by starkhushi (TOPIC) | votes 9 | posted 2026-09-16 | last 2026-09-30
A lot of us joined this competition as ML people, not chemists. The data looks like two arrays of numbers per row, and it's hard to know which of those numbers matter. Here's the short version I wish I'd had on day one, with real numbers from this competition's files.

## 1. What the instrument actually does

Think of it as **weighing the pieces of a smashed object** to work out what the object was.

1. **Ionise.** The molecule picks up (or loses) a small charged group so the instrument can steer it.
2. **Select.** The instrument isolates ions of one mass. This is the **precursor**.
3. **Smash.** The precursor is collided with gas and breaks into fragments.
4. **Weigh.** It records the mass-to-charge ratio (**m/z**) and abundance (**intensity**) of every fragment.

A row in `train.parquet` / `test.parquet` is one run of that experiment: `precursor_mz` from step 2, and the aligned arrays `ms2_mzs` + `ms2_normalized_intensities` from step 4.

## 2. The precursor is not the molecule's mass — undo the adduct first

The instrument weighs the **ion**, not the molecule. The `adduct` column tells you what was attached. Subtract it to get the **neutral mass**, the number you can compare against a candidate structure.

| Adduct | Meaning | Neutral mass M = |
|---|---|---|
| `[M+H]+` | gained a proton | precursor − 1.00728 |
| `[M+Na]+` | gained sodium | precursor − 22.98922 |
| `[M-H]-` | lost a proton | precursor + 1.00728 |
| `[M+CH2O2-H]-` | gained formic acid, lost a proton | precursor − 44.99820 |

**Worked example from `test.parquet`:** a spectrum with precursor **375.0709** and adduct `[M+H]+` gives M = 375.0709 − 1.00728 = **374.0636** Da.

Why it matters: a molecule measured as `[M+Na]+` in one library and `[M+H]+` in another has **different precursor m/z values but the same neutral mass**. Compare on neutral mass and the two meet; compare on precursor m/z and they never will.

How precise is this? Very. In the visible test file, molecules measured with more than one adduct agree on the neutral mass to a **median of 1.3 ppm**, which is about 0.0005 Da at 350 Da. So a ±10 ppm window around the neutral mass is plenty.

## 3. Peaks: most of what you see is noise

Intensities are normalised so the tallest peak (the **base peak**) equals 1.0. The test spectra look rich: a median of **230 peaks**. But **93% of those peaks are below 1%** of the base peak. After dropping everything under 1%, the median spectrum has just **18 peaks**.

So the first preprocessing step, a relative-intensity floor, changes your input more than any model choice will.

## 4. Fragments and neutral losses: two views of the same break

When a molecule breaks, one piece keeps the charge (you see it as a **fragment peak**) and the other flies off uncharged (invisible, but you can infer its mass):

$$\text{neutral loss} = \text{precursor m/z} - \text{fragment m/z}$$

Losses are often more informative than fragments, because they name the chemical group that fell off:

| Loss (Da) | What fell off | Tells you |
|---|---|---|
| 18.0106 | H₂O | a hydroxyl group |
| 17.0265 | NH₃ | an amine |
| 43.9898 | CO₂ | a carboxylic acid |
| 46.0055 | HCOOH | formic acid / carboxyl |
| 162.0528 | C₆H₁₀O₅ (hexose) | **a sugar attached**: very common in natural products |

A neat consequence: a molecule and the same molecule with an extra –OH have **different fragment m/z values but many identical losses**. That's why feature sets that include a neutral-loss channel find structural relatives much better.

## 5. Collision energy: how hard you hit it

Higher energy means more breakage and smaller fragments. You can see it directly in the test file. The intensity-weighted average fragment m/z, as a fraction of the precursor (positive mode, median):

| Energy | Avg fragment / precursor |
|---|---|
| 20 eV | 0.64 |
| 40 eV | 0.44 |
| 60 eV | 0.36 |

So low-energy spectra show big pieces (close to the whole molecule) and high-energy spectra show small building blocks. They're complementary, not redundant.

## 6. One molecule, many spectra

Scoring is **per `molecule_id`**, and a molecule usually has several rows: different energies (20, 40, 60 eV and a merged spectrum), different adducts, sometimes **both polarities**. In the visible test, 97 of 400 molecules have positive *and* negative spectra. Treat each row as another camera angle on the same object and combine the evidence, rather than predicting from one row.

## 7. Three gotchas that catch ML people

- **The collision-energy sign flips in negative mode.** `collision_energy_orig` stores negative-mode energies as negative numbers (`-40`), while `collision_energy_ev` is positive (`[40.0]`). Use `collision_energy_ev`.
- **The precursor peak is often missing.** Only **56%** of test spectra contain a peak at the precursor m/z. Treat `precursor_mz` as metadata, not as a peak you can count on.
- **Stereochemistry is free.** The metric compares the first block of the InChIKey (connectivity only) after tautomer canonicalisation. Two SMILES differing only in `@`/`@@` count as the same answer, and as the same wasted slot if you submit both.

## Where to go from here

- **[EDA notebook](https://www.kaggle.com/code/starkhushi/casmi-2026-eda-library-search):** charts for all of the above across the 11 source libraries (noise floors, adducts, energies, neutral losses).
- **[Modeling notebook](https://www.kaggle.com/code/starkhushi/casmi-2026-modeling-retrieval):** turns these ideas into a working pipeline: neutral-mass candidate retrieval, spectral library search, and ranking structures that have never been measured.

What confused you most when you first opened the data? I'm happy to add a section for it.


--- comment by nafspf (2026-09-30, votes {'canUpvote': True}):
Thanks for sharing the info, I don't have a good chemistry background and have a few questions for the training.parquet

1. I checked unique adduct, and found one being [Cat]2+, how does it relate to M if I would like to compute neutral mass?

2.
If I look at 57th row, adduct is [M+Na]+, precursor is 303.2319. When I use normalized_smiles to calculate mass with codes below,
```
smiles = casmi_all_df['normalized_smiles'].iloc[57]
mol = Chem.MolFromSmiles(smiles)
Descriptors.ExactMolWt(mol)
```
the returned mass is 302.2245802, from what you wrote, the neutral mass should be 303.2319 − 22.98922 > 302.2245802. It seems the adduct is maybe [M+H]+ or do I just misunderstand your guide?

In fact, it seems that the training.parquet has many errors like this if I check in this way. There are some cases the precusor_mz is about twice than the normalized smiles while adduct and adduct_orig indicates M instead of 2M. Is it normal for this to happen in chemistry data collection; I guess adduct is manually given during the collection process?

3.
Probably 2 has resulted from your statement that 
>The precursor peak is often missing. Only 56% of test spectra contain a peak at the precursor m/z. Treat precursor_mz as metadata, not as a peak you can count on

In that sense, does it mean the Mass Spectra data in general (or the hidden test data) do not have reliable precursor_mz and adduct as a mean to compute neutral mass? I suppose checking mass is an important way to see if a guessed SMILES is valid/reasonable.




=== TOPIC 743254 |  Lessons from ~30 submissions: where the MRR actually goes | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743254 | by Udam Liyanage (TOPIC) | votes 13 | posted 2026-09-25 | last 2026-09-29
We've spent a lot of submissions learning what does and doesn't move the score in this competition. No code or solution here, just measurements and pitfalls that might save others some time.

1. Don't analyse the visible test file. As the data page says, test.parquet is a placeholder drawn from train.parquet, and submissions are re-run on a hidden file. Statistics or outputs computed on the visible file tell you nothing about the score. We lost two submissions to this before re-reading the data page.

2. Evaluate exactly like the metric. Matching is on InChIKey14 after RDKit tautomer canonicalisation. Deduplicate your candidate list with the metric's key, not raw InChIKeys, or you waste slots on tautomers of the same structure. On our holdout, about 8% of molecules had a tautomer copy of the truth under a different PubChem key.

3. Most database-route errors are isomer errors. When the true structure is in our candidate list but not ranked first, the wrong winner has the same molecular formula about 98% of the time. Formula scoring and mass windows aren't the lever; separating constitutional isomers is. A small "same-formula isomer panel" (truth plus its best-scoring isomers) made a much more sensitive development metric than overall MRR.

4. Mass window width barely matters on timsTOF. On instrument-matched timsTOF spectra, 99% of precursor masses were within about 5 ppm. Going from 8.5 to 10 ppm left candidate counts essentially unchanged: the window is full of exact-mass isomers anyway.

5. Curated NP databases didn't add coverage beyond PubChem ∪ COCONUT for us. For public-library molecules missing from PubChem ∪ COCONUT, ChEBI, LIPID MAPS and NPAtlas contained none of them. Membership flags in curated databases also looked great on public holdouts and hurt on the leaderboard (holdout molecules are over-represented in curated DBs).

6. Be careful with "novel molecule" simulations. Deleting the true structure from the database and asking whether a derivative generator recovers it overstated reach about 3× for us, compared with molecules that are genuinely absent from the databases. Validate novelty work on real absent molecules. In our hands, adding generated candidates to the final list has not yet paid off on the leaderboard, even when only inserted for molecules predicted to be novel.

7. Know your noise floor. One test molecule is worth about 0.0025 MRR. Retraining the same GBDT ranker with a different random seed moved our holdout MRR by up to ±0.007. Compare averages over several seeds, and don't chase differences below about 0.005.

8. Your two best proxies can disagree. We track a public-library class-2-style holdout and a small timsTOF natural-product panel. For one change the public holdout predicted the leaderboard gain while timsTOF was flat. For another, the reverse. When a change targets natural-product chemistry specifically, the timsTOF panel was the better predictor for us. Watch both.

9. For database candidates, the remaining errors are about connectivity. Once the formula is right, similarity signals that don't "see" how atoms connect plateau quickly. Evidence that depends on the structure itself (in-silico fragmentation and similar) is where we found gains.

Good luck everyone, and happy to discuss.

--- comment by NeckBeard (2026-09-29, votes {'canUpvote': True}):
Thank you for this — the isomer-panel point in particular changed what we work on. Three questions, and some measurements of our own in return.

**1. How do you construct the same-formula isomer panel?**

You describe it as "truth plus its best-scoring isomers". We currently use *all* same-formula candidates from our pool (median 46 per molecule, 90th percentile 168). Do you cap it to a small top-N, and scored by which channel? We are unsure whether a small panel is more sensitive because it removes easy decoys, or whether it risks selecting for whatever channel was used to pick the isomers.

**2. Did your in-silico fragmentation gains show up on the leaderboard, or only offline?**

We improved our fragmentation scorer and measured +0.065 MRR (0.324 to 0.388, paired t = 4.6, n = 241) on our isomer panel. Given a leaderboard noise band of roughly ±0.02, a single submission cannot tell us whether that transferred — ours moved 0.341 to 0.336, i.e. nothing. Did an offline fragmentation gain of comparable size move your leaderboard score, and by roughly how much?

**3. Is PubChem net-positive in your candidate pool?**

You mention "PubChem ∪ COCONUT". Our pool is training structures ∪ COCONUT only, so Class-2 molecules present in PubChem but not COCONUT are unreachable for us. A public measurement here reports full-PubChem expansion (top-50 isomers by a fingerprint model) dropping LB from 0.335 to 0.205. Do you find PubChem net-positive, and if so what keeps the extra decoys from eating the recall gain — a curated subset, a formula constraint, or ranking changes?

---

**What we measured, in exchange.** Isomer panel, 241 enveda-np-examples molecules, all same-formula candidates, paired t-tests. Baseline is the common MetFrag-lite formulation: all cleavages equal, sqrt intensity, 0.01 Da tolerance, H shifts -2..+2.

What helped:

| change | dMRR | t |
|---|---|---|
| down-weight 2-bond cleavages (x0.6 vs 1-bond) | +0.030 | +2.6 |
| linear intensity instead of sqrt | +0.017 | +2.0 |
| tolerance 0.005 Da instead of 0.01 | +0.005 | +1.0 |
| H shifts -2..+3 instead of -2..+2 | +0.010 | +1.2 |
| **all four combined** | **+0.065** | **+4.6** |

What did not help:

| change | dMRR | t |
|---|---|---|
| bond-cleavage propensity weights | -0.002 | -0.1 |
| allowing 3-bond cleavages | -0.031 | -2.1 |
| penalising fragments reachable many ways | -0.015 | -2.3 |
| subtracting a chance-match baseline | ~0 | - |

The propensity weights were hand-written from ordinary fragmentation chemistry: aromatic bonds nearly unbreakable, heteroatom-adjacent bonds favoured, benzylic and carbonyl-alpha positions favoured, ring bonds discounted. They did nothing, and they diluted the parsimony effect when combined with it. The pattern we read is that parsimony helps and hand-written cleavage chemistry does not — the useful signal is "how few cleavages does this candidate need", not "which bond should break".

**On isotopes.** The MS2 peak lists retain the precursor and its M+1 / M+2, since peaks up to precursor + 2 Da are kept. Restricted to spectra where the precursor is above 30% of the base peak and the collision energy is low, log(observed M+1/M0) = 0.998 * log(theoretical) - 0.083 with residual sd 0.251 — essentially unbiased, so carbon count is recoverable to about +-25%. But it is usable for only ~41% of molecules and adds only +0.011 MRR on top of precursor mass alone, so we dropped it. M+2 is suppressed about 9x and is unusable.


---   comment by Udam Liyanage (2026-09-29, votes {'canUpvote': True}):
Thanks for sharing this, and especially for publishing the ablation with t-values. Answers below as far as I can.

1. Panel construction. Ours is the truth plus its best-scoring wrong same-formula candidates, capped at a few dozen and ordered by our first-stage ranking. Yes, the small panel is more sensitive: it drops the easy decoys that dilute differences between scorers. You're right about the risk, though. Whatever channel picks the rivals biases the panel toward that channel's blind spots. We deal with it by never trusting one panel: the same change has to hold on panels built from different datasets, and on the full candidate lists, before we believe it.

2. Offline vs leaderboard. Fragmentation gains did reach the leaderboard for us, but only the large ones, confirmed on held-out molecules the scorer never saw. Our rule of thumb: offline gains below about 0.03 were invisible on the public leaderboard, and several panel gains shrank a lot once combined with our other features. So your 0.341 → 0.336 doesn't surprise me. With about 130 public molecules, one submission can't separate +0.02 from zero. We rely on held-out molecules much more than on the leaderboard.

3. Candidate pool. Net positive for us, but only together with a ranking step that can handle same-formula decoys. A bigger pool raises recall and makes the isomer problem harder at the same time, so how much it helps depends mostly on how well you rank within a formula. Adding many decoys without that step can easily cost more than it gains, which fits the number you quote.

Your parsimony finding matches ours: "how few cleavages does this candidate need" carried more signal than hand-written bond-propensity rules. Thanks also for the isotope analysis. It's a neat result, even if the payoff turned out small.

---     comment by NeckBeard (2026-09-29, votes {'canUpvote': True}):
Thank you — this was more useful than I expected, and one sentence of it made us go back and re-measure.

**Your "held-out molecules the scorer never saw" caught a real mistake of ours.** We had tuned four fragmentation hyperparameters (cleavage-count weight, intensity exponent, mass tolerance, H-shift range) by grid search *on the same 241-molecule panel we then reported the t-value from*. So our +0.065 was a selected maximum, not an out-of-sample gain.

We rebuilt panels from four other query sets, kept the configuration frozen, and re-ran:

| panel | baseline MRR | ours | dMRR | t | n |
|---|---|---|---|---|---|
| enveda-np-examples (tuning set) | 0.324 | 0.388 | +0.065 | 4.60 | 241 |
| gnps | 0.576 | 0.607 | +0.031 | 1.99 | 250 |
| riken | 0.406 | 0.427 | +0.020 | 1.66 | 250 |
| mona + msdial | 0.385 | 0.424 | +0.039 | 2.82 | 250 |
| massbank | 0.474 | 0.481 | +0.008 | 0.64 | 250 |
| **pooled, held out** | | | **+0.023 ± 0.007** | **3.45** | 1000 |

So tuning on the evaluation panel inflated the effect by about **2.8x**. The direction holds on all four held-out panels, so the improvement is real, but it is +0.023, not +0.065.

That lands right under your threshold — and it predicts our leaderboard result exactly. We submitted the change and went 0.341 to 0.336, i.e. nothing. Your rule of thumb ("below about 0.03 was invisible") and our honest held-out number agree, which is the most reassuring thing we've measured in this competition so far.

One follow-up, if you don't mind: **is your ~0.03 threshold measured on the isomer panel scale, or on full candidate lists / a predicted-LB scale?** Panel MRR and full-list MRR differ by a lot in our setup (0.32 vs 0.37 for the same scorer, and panel size varies 10x between query sets), so we're not sure we're comparing against the same yardstick.

**On the candidate pool.** Your point that a bigger pool only pays off "together with a ranking step that can handle same-formula decoys" is something we had set ourselves up to miss: we deliberately submitted the pool change and the fragmentation change as separate single-variable experiments, which by your account should show nothing for either. We have just added PubChemLite CC0 (+385,760 structures not already in COCONUT, pool 712k -> 1,074k) and will test it both alone and combined with the fragmentation scorer. Will report both numbers here.

Thanks also for the panel-construction detail. We will add a capped, first-stage-ranked variant alongside the all-candidates one, and adopt your rule of requiring a change to hold on several panels before believing it. That rule alone would have saved us a submission.


---     comment by Udam Liyanage (2026-09-29, votes {'canUpvote': True}):
Great follow-up, and an honest re-measurement. The drop from +0.065 to +0.023 once the tuning panel is excluded is exactly the kind of thing that's easy to miss.

On the yardstick: our ~0.03 is on the leaderboard's scale, meaning full candidate lists scored end to end, not panel MRR. It mostly reflects the public leaderboard's noise. With roughly 130 molecules, the standard error of the difference between two submissions is around 0.016, so anything much below two of those can't be told apart from zero.

A panel gain shrinks twice before it reaches that scale:
1. Dilution. Only the molecules whose outcome is actually decided among same-formula isomers can move. In our setup that's roughly a third, so a +0.03 panel gain is worth on the order of +0.01 overall.
2. Overlap. Part of a new scorer's signal is usually already carried by the rest of the pipeline, so the combined gain is smaller than the gain alone.

Your +0.023 held-out panel gain landing on 0.341 → 0.336 is therefore what we'd expect. As a rough conversion, multiply a panel gain by the share of your molecules that are isomer-limited, then discount for overlap.

Good luck with the PubChemLite test. Testing it together with the fragmentation change is the right call.


=== TOPIC 743395 | Possible one-electron offset in positive-mode m/z | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743395 | by Bryce Hedelius (TOPIC) | votes 3 | posted 2026-09-25 | last 2026-09-29
In the Enveda-180 processing code, the positive-mode m/z calibrants are sodium formate clusters built as `SOME_POLYMER_UNIT_MZ * num + SODIUM_MAYBE_MZ` ([calibration.py, line 45](https://github.com/enveda/enveda-180/blob/2fb7a301470d3ead68769e07bdf736749f67182f/data_processing/ms_prepper/calibration.py#L45)), with `SODIUM_MAYBE_MZ = 22.989769` ([line 14](https://github.com/enveda/enveda-180/blob/2fb7a301470d3ead68769e07bdf736749f67182f/data_processing/ms_prepper/calibration.py#L14)).

That is the mass of the neutral Na atom ([NIST](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=Na)). Subtracting one electron (0.55 mDa, [CODATA](https://physics.nist.gov/cgi-bin/cuu/Value?meu)) gives Na⁺ = 22.989221 Da, so every positive cluster reference is 0.55 mDa too heavy. The negative-mode clusters use HCOO⁻ = 44.998203 Da, which correctly includes the electron.

The released data is consistent with this. Fragment masses read 0.49 mDa higher in [M+H]⁺ spectra than in [M−H]⁻ spectra, and the gap is roughly the same at every m/z.

If your peak matching tolerance is 0.01 Da or more, this won't affect you. It matters more for tight fragment-formula matching. Subtracting ~0.5 mDa from positive-mode MS2 m/z values corrects it.

Could the organizers confirm whether the hidden test spectra went through the same calibration?

--- comment by David Healey (2026-09-29, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
Thank you for your patience on this.  Tracking down which test spectra were processed with this version. 


=== TOPIC 744417 | What we've learned so far: the answer usually isn't in the library | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744417 | by Truthseeking (TOPIC) | votes None | posted 2026-09-29 | last 2026-09-29
We've written up our progress so far and would really value feedback. In short: library matching scores zero once whole structures are held out; PubChem contains the answer for about 96% of our held-out spectra, but leaves around 10,000 candidates each; and simple single-bond fragmentation gives a real but modest ranking signal (16.7% top-25 against 8.9% for a mismatched-spectrum control).

The notebook has the summary, figures and four open questions: https://www.kaggle.com/code/truthseeking/casmi-2026-progress-report
The full 377-page record is here: https://www.kaggle.com/datasets/truthseeking/casmi-2026-experiment-compendium

We'd especially like to hear how others handle fragment rarity, matching tolerance and isomer separation.


=== TOPIC 742171 | What architecture is working best here? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742171 | by Rishav Yadav (TOPIC) | votes 3 | posted 2026-09-20 | last 2026-09-29
Hey everyone,Just started looking into this problem. What model architectures are you guys finding the most success with?Are simple baselines doing the trick, or is it worth jumping straight into more advanced models? Would love to know what's working for you so far.Thanks!

--- comment by Riya Dahal (2026-09-29, votes {'canUpvote': True}):
Not sure of the model architectures yet, but random forest as an algorithm seemed to perform much better for us than others. 


=== TOPIC 744011 | Test is 100% timsTOF, train is 46%: a train/test shift checklist before you build a reference library | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744011 | by Md Kishor Morol (TOPIC) | votes 5 | posted 2026-09-28 | last 2026-09-28
I compared the metadata of the current `train.parquet` with the visible `test.parquet`. The spectra arrays aren't needed for any of this. A few differences matter for anyone building a retrieval library or training on train:

| | train (2.54M spectra, 276k molecules) | visible test (1,213 spectra, 400 molecules) |
|---|---|---|
| Instrument | 46% timsTOF, 30% Orbitrap, the rest QTOF / ion trap / QqQ | **100% timsTOF** |
| Adducts | 52% [M+H]+, 18% [M-H]-, **13% dimers** ([2M+Na]+, [2M+H]+, [2M-H]-) | 79% [M+H]+, 16% [M-H]-, **no dimers** |
| Precursor m/z | median 350, but min 2 and max ~2.4 million | 245–460, median 329 |
| Collision energy | same energies written as `60`, `60.0` and `[60.0]` | clean `20` / `40` / `60` and stepped `20,40,60` (plus negatives) |

What I'd do with it:

1. **Weight or filter by instrument.** Fragmentation differs between Orbitrap (HCD) and timsTOF (CID), so a timsTOF-only (or timsTOF-weighted) reference set is probably a better match for test. Instrument names come in ~15 spellings (`QTOF`, `qTof`, `qtof`, `LC-ESI-QTOF`, ...), so normalise them first.
2. **Drop dimer adducts** from the library, or at least from the candidate ranking. None of them appear in test.
3. **Drop impossible precursors.** Anything outside roughly 50–2,000 m/z is a unit or parsing error.
4. **Parse collision energy into numbers** before using it as a feature. Otherwise `60`, `60.0` and `[60.0]` look like three different settings.
5. **Build CV from the same slice:** positive and negative mode in about the test's 80/20 ratio, [M+H]+ / [M-H]- dominant, with precursors 240–470. And split by `inchikey14`, never by spectrum, or the same molecule ends up on both sides.

One caveat: this is the *visible* test file. The hidden test used at scoring may be larger, but a code competition's visible test is usually drawn the same way.

Numbers come from a metadata-only script (no spectra loaded). Happy to share it if useful, and if you've seen the timsTOF-only subset help or hurt your CV, I'd like to hear it.


=== TOPIC 744172 | A sharper trap hiding inside "don't analyze the visible test file | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744172 | by interface kotian (TOPIC) | votes None | posted 2026-09-28 | last 2026-09-28
 Building on Udam's lessons-learned post above (the "don't analyze the visible test.parquet" warning), we hit a nastier variant of the same trap that cost us a full submission, and it's specific enough that it's easy to miss even if you already know the general warning.

  The trap: if you build any candidate source as an offline static artifact that's filtered/keyed to the masses or
  formulas found in the visible test.parquet, that artifact is dead weight at grading time. The hidden file substituted in at scoring is a completely different set of molecules, so a mass-filtered static lookup keyed to the placeholder's masses matches essentially nothing. Your pipeline doesn't crash and doesn't error; it just silently falls back to whatever your baseline does when that data source is empty, and you get your baseline score back with the "new feature" looking like it did nothing at all.

  We only caught it because a fixed configuration scored identical to three decimal places against the exact baseline it should have clearly beaten a coincidence too precise to explain any other way. The fix: any data-source construction that depends on target masses/formulas has to happen live, inside the scored run, computed from whatever test file is actually present when the code executes, never precomputed from the visible placeholder file, even indirectly through a "prefetch" or cached lookup step.

  If your score plateaus exactly at your no-extra-data baseline after adding some mass/formula-keyed external source, this might be why it's worth checking before concluding the data source itself doesn't help.

  Also happy to compare notes with anyone working the candidate-generation-expansion angle, or team up if it makes sense, feel free to reply or DM.



=== TOPIC 743569 | Is Enveda's public Enveda-180 Zenodo release allowed as external data? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743569 | by michael duong (TOPIC) | votes None | posted 2026-09-26 | last 2026-09-28
Hi David / Enveda team,

A short question on external data. Enveda's Enveda-180 spectral library is public on Zenodo (record 21346580, CC BY 4.0). Is it allowed as external data in a prize-eligible solution, both for training models and as a reference library at inference?

Related to 743368: will the hidden evaluation spectra include precursor ion mobility (1/K0 or CCS), or keep the same columns as the provided test.parquet?

Thank you.

--- comment by David Healey (2026-09-27, votes {'canUpvote': True}):
Yes you can use the Zenodo release

---   comment by michael duong (2026-09-28, votes {'canUpvote': True}):
Thanks David, that answers the first part. Could you also confirm the second question: will the hidden evaluation spectra include precursor ion mobility (1/K0 or CCS), or keep exactly the same columns as the provided test.parquet? Thank you.

---     comment by Marie Killian (2026-09-28, votes {'canUpvote': True}):
No, the test set does not include 1/K0 or CCS. It has the same columns as provided in test.parquet.

--- comment by PC Jimmmy (2026-09-27, votes {'canUpvote': True}):
I was under the impression that the enveda-180 library is part of the train data now.  Have you found differences?  


From the data page

*enveda-180	1,153,785	182,941	Enveda's published dataset, acquired on the same Bruker timsTOF as the test set. Consistent and instrument-matched, but the chemistry is synthetic drug-like screening compounds, a different region of chemical space from the test molecules.*


=== TOPIC 743774 | CFM-ID 4 pretrained models (trained on METLIN) — eligible for prize-winning solutions? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743774 | by gennexuslabsDDM (TOPIC) | votes 2 | posted 2026-09-27 | last 2026-09-27
Hi David, a follow-up to threads 741912 (CFM-ID spectra generated from COCONUT structures are compliant) and 742193 / 742991 (weights derived from proprietary libraries such as NIST or METLIN are not eligible).

The ESI models shipped with CFM-ID 4 (cfm-pretrained-models/cfmid4 in the Bitbucket repo, and the Docker image) were trained on METLIN. The CFM-ID 4.0 paper states: "We used experimental ESI-MS/MS data obtained from the Scripps Research Institute's Metlin MS database to train CFM-ID 4.0" (Wang et al., Anal. Chem. 2021). The same stock models produced the public ISDB in-silico spectral libraries (CC BY 4.0) that some participants may be using.

Could you clarify which reading is right for a prize-eligible solution?
(a) CFM-ID 4 as shipped, and spectra predicted with its stock models (including ISDB), are fine because the tool itself is LGPL and publicly available; or
(b) the stock models count as METLIN-derived weights and are not eligible, so CFM-ID could only be used after retraining (cfm-train) on open data such as train.parquet or MassSpecGym.

Thanks — better to know now than at solution review.

--- comment by David Healey (2026-09-27, votes {'canUpvote': True}):
Thanks for this question. CFM ID 4 is fine.  It's published by a major lab in a major journal, so we'll proceed with the assumption that the authors had permission to distribute the weights.


=== TOPIC 743368 | Are ion-mobility / CCS fields available for the evaluation spectra? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743368 | by Vedrin Jeliazkov (TOPIC) | votes None | posted 2026-09-25 | last 2026-09-27
@davidhealeyenveda (sorry to ping — question for the organizers)

Hi! Thank you for the quick clarifications this week, they've been very helpful.

A data-schema question: the frames list TimsTOF-style instrument_type values, and Enveda's own public releases (e.g. the enveda-180 dataset) carry a precursor ion-mobility field — but the train.parquet / test.parquet frames we receive contain no IM / 1/K0 / CCS columns. Could you confirm whether the source spectra behind the evaluation (hidden) set carry precursor ion-mobility or CCS values at all, and whether such a field is intended to be exposed (or was deliberately excluded from the task inputs)?

We ask because collision cross-section looks like a natural tie-breaker for isomer pairs in this task, and we'd like to know whether exploring that direction is meaningful for the final scoring set before investing in it. If it's deliberately excluded, that's a perfectly good answer — we just want to build against the right assumptions.

Thanks a lot for your time and for running the competition!

--- comment by David Healey (2026-09-27, votes {'canUpvote': True}):
Its deliberately excluded; the test set has no CCS values.


=== TOPIC 742789 | My submission is showing scoring... for last 3hrs is this normal? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742789 | by Pratham (TOPIC) | votes None | posted 2026-09-23 | last 2026-09-27
submission.csv is running from last 3 hours.

--- comment by Moran Zavdi (2026-09-27, votes {'canUpvote': True}):
ok, my is running 1 hour

--- comment by Victor Sung (2026-09-27, votes {'canUpvote': True}):
My submissions also takes a few hours for this competition.

--- comment by sarathchi (2026-09-23, votes {'canUpvote': True}):
Is your notebook running a big transformer job? 


=== TOPIC 741912 | Clarification on External Data Usage & Licensing (COCONUT / CFM-ID) for CASMI 2026 | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741912 | by Endark Wang (TOPIC) | votes 1 | posted 2026-09-18 | last 2026-09-26
Hi everyone,  
I’m preparing to participate in Enveda CASMI 2026 – Molecule ID From Mass Spectra and I’d appreciate clarification on two compliance-related points regarding external resources:
﻿
1) External data generated with COCONUT / CFM-ID  
The competition rules allow “External Data” if it is publicly available and equally accessible (or meets the “Reasonableness” standard). If a participant generates in-silico spectra features/representations locally using COCONUT and CFM-ID (both publicly obtainable), would that be considered compliant under the External Data policy—especially if the participant does not redistribute the generated spectra files, but instead runs the pipeline locally?
﻿
2) Licensing implications for a winning submission (MIT requirement)  
If someone’s winning solution must be released under MIT, how should we handle dependencies with licenses such as LGPL (if applicable to the specific CFM-ID/COCONUT implementation/version)? Concretely:
- Is it acceptable to rely on an LGPL-licensed tool/model *only at runtime* (end-users can install it themselves), without including that tool’s code in the submission repository?
- Are there any specific obligations we should expect if we publish a repository that calls external tools/models?
﻿
Thanks in advance for any guidance—happy to provide more details about the exact pipeline and versions I plan to use.

--- comment by David Healey (2026-09-19, votes {'canUpvote': True}):
1.) Spectra generated from COCONUT structures with CFM-ID is fine; compliant with the external data policy.

2.) LGPL-licensed runtime dependency is fine also. 

Specific obligations: none that I can think of other than what is in the rules, particularly to make sure all versions are documented to be reproducible. But if you have any specific other possibilities you're wondering about, we're happy to address them. 

(guidance for solution eligibility not legal advice)

--- comment by None (2026-09-26, votes {}):



=== TOPIC 742991 | Do MassSpecGym-trained open weights satisfy the training-data licence rule? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742991 | by Marc Silveira (TOPIC) | votes 2 | posted 2026-09-24 | last 2026-09-25
Hi David / Enveda team,

A clarification request on the open-weights rule from discussion 742193 ("open-weight models are acceptable only if distributed in compliance with the licence for the data they were trained on"), because it decides whether several publicly available models can be used in a prize-eligible solution.

The case: MassSpecGym (Bushuiev et al., NeurIPS 2024) is released by its authors under MIT on Hugging Face and GitHub, and its datasheet states no third-party restrictions. Several open models are trained on it and released with permissive code licences — e.g. ICEBERG 2.1's MassSpecGym checkpoints (coleygroup/ms-pred, MIT; the README labels them "open-source" and separately gates the NIST-trained weights behind proof of a NIST licence), and the MIST encoders released with FRIGID.

The ambiguity: MassSpecGym was assembled from MoNA, MassBank and GNPS. MassBank licenses per record and includes CC BY-NC / SA entries; the GNPS library exports it draws on include third-party imports such as HMDB (non-commercial terms). The aggregate dataset's declared licence is MIT; some of its constituent records carry stricter terms.

The question: for rule 742193, is compliance judged against the declared licence of the training dataset as released by its authors (MIT here), or against the record-level licences of the dataset's upstream sources? Concretely: are ICEBERG 2.1 / MIST weights trained on MassSpecGym acceptable in a solution released under MIT?

A general principle would help everyone plan, since this affects any model trained on the public spectral libraries, including ones several teams are already using. Thanks — and thanks for the fast answers so far.

--- comment by David Healey (2026-09-25, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Thank you for asking.  For the purposes of solution eligibility, we consider MassSpecGym and models trained on it and released with permissive licenses as fair game.

For the aforementioned rule, what we had in mind to avoid are datasets like NIST, whose licenses aggressively restrict distribution of model weights  (or proprietary commercial datasets like  METLIN, or those distributed by the mass spectrometer companies). I am not aware of prominent open-sourced pretrained models that are trained on those datasets; most of them are not even downloadable.  But if they do exist they would not be eligible.  I hope this helps with calibrating the level of data restrictiveness we are thinking of.  I will add this distinction to the other thread.  Happy to continue answering for specific cases like these.

--- comment by علي الخليفاوي (2026-09-25, votes {'canUpvote': True}):
وضعت قانون في صفحتي يبين نوع العنصر او الجسيم من خلال اطياف المادة وكان التطابق 99بالمئة 


=== TOPIC 743236 | Delivering models trained on the Competition Data | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743236 | by Asir Can Aslan (TOPIC) | votes None | posted 2026-09-25 | last 2026-09-25
Hi, two questions about the winner's obligations.

1. Model weights: our neural networks, LightGBM rankers and a reference spectral library are trained on or derived from the Competition Data (CC BY-NC 4.0). Rule 2.5.a says that for input data with an incompatible licence we do not need to grant an open-source licence. Should we deliver these weights to the Sponsor under MIT together with the code, or under that clause (code under MIT; weights and derived data delivered only to the Sponsor, not published)?

2. Private datasets: our notebook uses private Kaggle datasets that we build in advance (a PubChem mass index, a COCONUT table, a reference library built from train.parquet, and the model weights). For the winner package, is it acceptable to share these datasets privately with the Sponsor, together with the scripts that rebuild them from the public sources? PubChem Extras files are updated continuously, so a rebuild would use a newer snapshot.

Thank you!

--- comment by David Healey (2026-09-25, votes {'canUpvote': True}):
1.  The Competition Data in train.parquet is a compilation of open-source databases, and so models trained on it can be open-sourced.   Sorry for the licensing confusion on that; the **test** data when it is released will be restricted to noncommercial use. 

2.  I'm not sure I fully understand the question, but the winning solutions should be open-sourced.  And the artifacts you describe seem acceptable open-source-derived solutions.


=== TOPIC 743234 | Using COCONUT as a candidate database | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743234 | by Asir Can Aslan (TOPIC) | votes None | posted 2026-09-25 | last 2026-09-25
Hi, and thank you for hosting this competition.

You confirmed in the thread "External structure databases for Class 2 retrieval" that PubChem structures for retrieval are acceptable for prize-eligible solutions. Could you confirm the same for COCONUT?

We use the public COCONUT 2.0 download, which COCONUT releases under CC BY 4.0 (its download page says CC0), for candidate structures and natural-product features. COCONUT's documentation also says that the rights to the original data remain with the source collections, and some collections have their own terms (for example, FooDB is listed as CC BY-NC 4.0).

Is COCONUT's own licence sufficient, or should structures that come only from collections with non-commercial terms be excluded?

Thank you!

--- comment by David Healey (2026-09-25, votes {'canUpvote': True}):
Yes, COCONUT's own license is sufficient.  


=== TOPIC 742193 | Rules on Open weights? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742193 | by Barno Barno (TOPIC) | votes 1 | posted 2026-09-20 | last 2026-09-25
Are all open weights models fair game or does one have to check & make sure if their training corpus/training data source is openly available ?

--- comment by David Healey (2026-09-25, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
I will add here some clarification about what we have in mind.  Many datasets (MassSpecGym perhaps) are functionally open source and many prominent open source models train on them.  These are fine for solutions, as are any models trained on this competitions train.parquet, which is compiled from open-source data.  (enveda-np-examples we neglected to assign a specific license to but should also be considered open source)

The most illustrative example of a dataset that would be restricted is NIST.  NIST is not freely available (must be purchased), and its license heavily restricts any kind of redistribution of itself or derivatives including trained model weights.  There are also fully commercial datasets like METLIN and those distributed by the mass spec companies (Thermo, Bruker, SciEx).  Also to avoid.  

--- comment by David Healey (2026-09-20, votes {'canUpvote': True}):
Good question. We can’t blanket approve all open weights models. It should be fine as long as the open weight model is distributed in compliance with the license for the data it was trained on. 

For example there are proprietary commercial mass spec data sets that restrict redistribution of themselves or derivatives like model weights. Publishing such model weights under an open source license would still be in violation.


=== TOPIC 742042 | train.parquet appears to genuinely exclude molecule_id / spectrum_id - can you confirm this is intentional? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742042 | by Abhishek Jain (TOPIC) | votes 3 | posted 2026-09-19 | last 2026-09-24
Hi David / team,

Quick schema clarification on train.parquet vs. the Data page description.

The Data page states:
1. **test.parquet** has 12 columns (explicitly listing molecule_id and spectrum_id among them)
2. **train.parquet** has 18 columns, described as "the test columns above, plus" normalized_smiles, inchikey / inchikey14, molecular_formula, ingest_lib, adduct_orig, precursor_error_ppm, num_peaks

That "plus" list is 8 distinct columns once inchikey and inchikey14 are counted separately (they are separate columns in the actual file). So:

1.  12 (test) + 8 (train-only) = 20, which doesn't match the stated 18
2. 12 − 2 (molecule_id, spectrum_id) + 8 = 18, which matches exactly

And this second calculation is exactly what I see in the real downloaded train.parquet: df.dtypes shows 18 columns, and neither molecule_id nor spectrum_id is among them (both are present in test.parquet as expected).

Could you confirm that **molecule_id/spectrum_id** are intentionally excluded from train.parquet, and the "plus" wording in the Data page just wasn't updated to say so explicitly? Just want to make sure this isn't a corrupted download on my end before building further pipeline logic around it.

Thanks!

--- comment by Tim (2026-09-24, votes {'canUpvote': True}):
I should say up front that I came to this competition without a mass spectrometry
background, so treat the framing here as a question rather than a finding. The
numbers are from my own run, and I am reasonably confident in those. What they mean
in practice is where I would appreciate a correction.

Frenio's explanation of the missing IDs matches what I ran into. The part I got
stuck on is what you use in their place, since training spectra also come in groups,
the same molecule appearing at several collision energies and under different
adducts. The obvious grouping key is inchikey14. What I did not expect is that it is
not the key the scorer compares against.

Scoring passes both your SMILES and the answer through RDKit tautomer
canonicalization before reducing to the InChIKey14, and the inchikey14 column shipped
in train.parquet is not canonicalized. I canonicalized the 66,490 distinct structures
across the natural product libraries, and 2,904 of them, about 4.4%, came back with a
different key. Those 66,490 shipped-distinct structures also collapse to 63,449
canonically distinct ones, so roughly one structure in 22 has a twin the scorer would
treat as identical.

If I am reading that correctly, it cuts two ways. Deduplicating 25 candidates on the
shipped column would spend slots on molecules the scorer already counted, and
matching retrieved structures against it could miss a correct answer sitting in the
library under a different tautomer. I have switched to computing the canonical key
for everything, which is slow but only has to happen once.

My actual question: is this something people working with spectral libraries already
treat as standard, or is the shipped column usually close enough in practice that it
does not matter? I may be solving a problem that experienced people here already
route around without thinking about it.

To your point about the description, train.parquet does have 18 columns with
neither identifier among them: ingest_lib, normalized_smiles, inchikey, inchikey14,
molecular_formula, ionization_mode, instrument_type, adduct, adduct_orig,
precursor_mz, precursor_error_ppm, ms2_mzs, ms2_normalized_intensities, num_peaks,
base_peak_intensity, collision_energy_ev, collision_energy_orig,
collision_energy_orig_units.

--- comment by kenneth uchegbu (2026-09-20, votes {'canUpvote': True}):
please how do i about creating a team?

---   comment by Tim (2026-09-24, votes {'canUpvote': True}):
I think you are technically on a team just based on the "rules" of this competition, which mention that everyone is a team even if it is a team of one. To make updates and add members to your team: go to the Team tab at the top of the competition page, just after Rules. 

From there, you can rename your team, flip the toggle under "Let others know you're looking for
teammates" so your status shows on the leaderboard, and send invitations by searching
a username or team name. The person/people you invite also must be participants, so they have to have joined the competition already, I believe.

---     comment by kenneth uchegbu (2026-09-24, votes {'canUpvote': True}):
Thank you very much. I really appreciate

---     comment by Tim (2026-09-24, votes {'canUpvote': True}):
My pleasure :D

--- comment by Frenio Redeker (2026-09-20, votes {'canUpvote': True}):
The way I understand it `molecule_id` is given so you can pool your SMILES predictions for different spectra belonging to the same molecular structure, because `sumission.csv`s will be rejected if they contain more than one row for each unique molecule (see quote below). Both `molecule_id` and `spectrum_id` are just identifiers for the test spectra and there is no need for them in the train set. According to the  dataset description each test spectrum should have a unique `spectrum_id` and multiple spectra can have the same `molecule_id`. The number of unique `molecule_id`s should be 400.

Quote from competition overview: "Fewer than 25 guesses is allowed but there is no penalty for a wrong guess beyond the rank it occupies. A submission is rejected if it is missing the molecule_id or smiles column, is empty, contains nulls in either column, repeats a molecule_id, or gives more than 25 semicolon-separated guesses for any molecule."

---   comment by Abhishek Jain (2026-09-21, votes {'canUpvote': True}):
Thanks for clarifying on as Competition Description was confusing to say Train dataset will have additional 6 columns... Anyways thanks a lot for responding


=== TOPIC 743064 | I am Kenneth by name and i am a graduate of chemistry that has been into machine for over 4 months. i am looking for people that want to join my team so we can put heads together to secure the bag. Thank you. now | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743064 | by kenneth uchegbu (TOPIC) | votes -2 | posted 2026-09-24 | last 2026-09-24
Please try to respond


=== TOPIC 742186 | Looking for teammates/ Chemistry & ML Background. I am a graduate of Pure and Industrial Chemistry that has 5 months of ML experience. I seek people who are very good at feature engineering, data analysis and chemistry. | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742186 | by kenneth uchegbu (TOPIC) | votes 1 | posted 2026-09-20 | last 2026-09-24
Please who has a good idea of what the competition entails?

--- comment by Zach Chn (2026-09-24, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
I work in bio/protein ML and would like to collab: https://www.linkedin.com/in/zachary-cohen-220a96343/

---   comment by Kwabena Ntiamoah Larbi (2026-09-24, votes {'canUpvote': True}):
Check out Ntiamoah Kwabena Larbi’s profile on LinkedIn https://gh.linkedin.com/in/kwabena-larbi

--- comment by Kwabena Ntiamoah Larbi (2026-09-22, votes {'canUpvote': True}):
I'm doing my Bsc Mining Engineering and have done some Machine learning projects from Thrive Africa. you can see one of them in the link https://github.com/kwabenantiamoahlarbi-art/smart-crop-advisor. I'd like to join your group.

--- comment by DAVID ANOKEHI (2026-09-22, votes {'canUpvote': True}):
I would like to join your team. I’m David, bsc in soil and environmental management, Msc in Computer Engineering, Msc in Soil science. I’m a research Data scientist. Currently working on a lot of ML model. Hit me up if needed. 

---   comment by kenneth uchegbu (2026-09-22, votes {'canUpvote': True}):
this is nice. Kindly Drop your Linkedin handle so we can talk better.

--- comment by Belaid moudni (2026-09-21, votes {'canUpvote': True}):
i would like to join you****

---   comment by kenneth uchegbu (2026-09-22, votes {'canUpvote': True}):
drop your linkedin handle for more conversation

---     comment by Belaid moudni (2026-09-22, votes {'canUpvote': True}):
www.linkedin.com/in/belaid-moudni-558965ab

--- comment by RISHAV KUMAR (2026-09-20, votes {'canUpvote': True}):
hi @kennethuchegbu I have done my btech in material science and I am working as a data scientist currently. I am looking for people who want to win this competetion. Would u like to join me ?


---   comment by kenneth uchegbu (2026-09-20, votes {'canUpvote': True}):
i would like to join you. I think Adenaya too that just replied to me will like to join too

---   comment by Evsprakash (2026-09-23, votes {'canUpvote': True}):
hi.  can  you share your details.

---     comment by kenneth uchegbu (2026-09-24, votes {'canUpvote': True}):
i am kenneth uchegbu on Linkedin

--- comment by Adenaya Tobiloba (2026-09-20, votes {'canUpvote': True}):
Hi Kenneth.


---   comment by kenneth uchegbu (2026-09-20, votes {'canUpvote': True}):
Good evening my chief. U down right?

---     comment by Adenaya Tobiloba (2026-09-20, votes {'canUpvote': True}):
Yeah I am, boss.

---     comment by kenneth uchegbu (2026-09-21, votes {'canUpvote': True}):
ok my chief. A guy also replied to this my post so i guess we are three now. If you see this now, you can respond or you can respond later in the day.

---     comment by Adenaya Tobiloba (2026-09-21, votes {'canUpvote': True}):
Alright boss. I am tobiloba_is_coded on Discord.

---     comment by kenneth uchegbu (2026-09-22, votes {'canUpvote': True}):
what of on your Linkedin handle?. I will also advise to study all the requirements of the competition first. That is what i am currently doing now.

---     comment by Adenaya Tobiloba (2026-09-22, votes {'canUpvote': True}):
I had done that.
I am a Biochemistry Undergrad with some experience in Cheminformatics and some months well into DS. 
Other details can be discussed in a private team chatroom. 

---     comment by kenneth uchegbu (2026-09-22, votes {'canUpvote': True}):
ok now. please do you have a Linkedin account where we can continue this conversation. 

---     comment by Kwabena Ntiamoah Larbi (2026-09-24, votes {'canUpvote': True}):
I've done the work last 2 or 3 days ago. But I couldn't run all the codes because it consumed my all my CPU power and RAM and still demanded more. 

---     comment by Tra Crew (2026-09-24, votes {'canUpvote': True}):
setup a cloud pipeline with kaggle notebooks, you can use them for more than just submitting, just got to watch your monthly limits. This is how I get around RAM/GPU requirements for my ML models if they need more power.


=== TOPIC 742087 | Adduct labels: Enveda's are clean, the library's are not (numbers) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742087 | by DancingLumberjack (TOPIC) | votes 1 | posted 2026-09-19 | last 2026-09-24
We measured whether "wrong adduct label" is a recall problem worth handling in candidate generation. Library-wide it looks like one: 6.9 % of NP-library rows in train.parquet (174,977 of 2,532,125) have a labelled-adduct neutral mass more than 10 ppm from the true structure, and on a 40,000-row random sample of those an alternative adduct hypothesis lands within 10 ppm for 40.1 %. But 12,043 of the 16,037 rescues are `[M+CH2O2-H]-` (formate) mislabels — a GNPS/MassBank curation artefact, not an acquisition effect.

Per molecule on the Enveda-curated `enveda-np-examples` structures (the set that shares the hidden test's provenance): **0 of 250 miss the truth under their labelled adduct**. On a GNPS-heavy held-out set: 8 of 350 miss, 7 rescuable.

Two takeaways: (1) do not spend effort in candidate generation on adduct re-hypothesis for the test — Enveda label their own adducts correctly; (2) if you *train* on the library, the formate mislabels are worth cleaning or down-weighting.

--- comment by Frenio Redeker (2026-09-24, votes {'canUpvote': True}):
Thank you, that's helpful. Two questions:

1. How many of the 174,977 rows whose neutral mass is more than 10 ppm off can be explained with low mass accuracy measurements, e.g. they were acquired on a triple quadrupole instrument?

2. Does the majority of the formate mislabels have a uniformly wrong label or are they all over the place?

Thanks again!


=== TOPIC 742463 | All submissions since Sep 16 fail or score 0 - hidden test rerun issue | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742463 | by woldy (TOPIC) | votes None | posted 2026-09-22 | last 2026-09-23
My full-pipeline notebooks have failed every submission since Sept 16 evening (previously scored fine, best 0.233), while the same kernel versions run cleanly interactively. Minimal kernels (passthrough, byte-exact train lookup, offline wheel installs + model loading) all score fine, so the rerun channel and attached datasets are healthy - only the full pipeline fails, now wrapped in fallbacks so it scores 0.000 instead of throwing. Since interactive runs on pinned inputs succeed, the difference is the hidden test itself. Could the hosts check the server-side rerun logs for my submissions (woldywei/casmi26-evidence-v12..v17)? Thanks!

--- comment by inversion (2026-09-23, votes {'canUpvote': True}):
We are unable to provide individual support for unsuccessful runs. This is a list of things that might help.

https://www.kaggle.com/code-competition-debugging


=== TOPIC 742275 | External data rules: free pretrained checkpoints trained on NIST-derived spectra | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742275 | by Ghaisan (TOPIC) | votes None | posted 2026-09-21 | last 2026-09-23
Hi, a question about Rule 2.6.a, which says external data must be "publicly available and equally accessible ... at no cost".

Several published MS/MS models release their pretrained checkpoints for free under permissive licences (MIT or Apache), but their training spectra came partly from NIST-derived collections (for example NPLIB1), which are not free to obtain.

Are such checkpoints acceptable for use in a winning submission, given that the checkpoint itself is free and publicly available but part of the data it was trained on is not?

Thank you!

--- comment by Frenio Redeker (2026-09-23, votes {'canUpvote': True}):
My sense is that pretrained models published under MIT or Apache licenses are fine if their public release wasn't in itself in violation of the licenses of their underlying training data.

Edit: Just pasting an exchange from a [different thread ](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742193) below since it seems relevant.

---

Rules on Open weights?

Barno Barno:

"Are all open weights models fair game or does one have to check & make sure if their training corpus/training data source is openly available ?"

David Healey (Competition Host):

"Good question. We can’t blanket approve all open weights models. It should be fine as long as the open weight model is distributed in compliance with the license for the data it was trained on.

For example there are proprietary commercial mass spec data sets that restrict redistribution of themselves or derivatives like model weights. Publishing such model weights under an open source license would still be in violation."


=== TOPIC 742274 | Clarification on scoring edge cases and novelty-class definitions | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742274 | by Ghaisan (TOPIC) | votes None | posted 2026-09-21 | last 2026-09-23
Hi, thanks for hosting this competition. A few clarification questions so that local validation can match the official evaluation exactly:

1. Empty entries in the prediction list. How does the evaluator treat an empty entry inside the semicolon-separated list, for example `A;;B`? Is `B` counted at rank 2 or rank 3? And does a trailing `;` count as a guess, or could such a row be rejected?

2. Reference implementation of the metric. Would you be able to share the evaluation code, or a reference implementation, including the exact RDKit 2026.03.3 tautomer canonicalisation settings used before taking the InChIKey first block? That would let everyone reproduce the scoring precisely.

3. Novelty classes and COCONUT. The data page defines class 2 as structures in PubChem or COCONUT, and class 3 as structures not in PubChem at all. Can a class 3 molecule be present in COCONUT (in COCONUT but not in PubChem), or is class 3 absent from both databases?

Thank you!

--- comment by David Healey (2026-09-23, votes {'canUpvote': True}):
Hi, and thank you for participating!

1. Empty entries are discarded before ranks are assigned. A;;B is read as two guesses, so B is at rank 2, not rank 3. A trailing ; is not a guess and does not affect your score;

2. The evaluation code is linked in the Overview section.  It is here: https://www.kaggle.com/code/metric/casmi-mean-reciprocal-rank. 

3. Class 3 is absent from both PubChem and COCONUT.  


=== TOPIC 742082 | GPU quota (30 H/week) is not enough | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742082 | by ممدوح (TOPIC) | votes None | posted 2026-09-19 | last 2026-09-22
GPU quota (30 H/week) is not enough 
our competition is complicated
I need to try a lot to improve my score
please if u can   

--- comment by Frenio Redeker (2026-09-22, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
I think 30 h/week is very generous and I'm super grateful for Kaggle providing the compute for free. You can get an additional 20 h/week of TPU time if you use an accelerator agnostic framework.

--- comment by Truthseeking (2026-09-19, votes {'totalVotes': -1, 'canUpvote': True}):
16 hr days may do it.  Keep going.  

--- comment by Barno Barno (2026-09-20, votes {'canUpvote': True}):
buy google colab , u get 15hr extra in kaggle on the 10$ plan. 

---   comment by Truthseeking (2026-09-20, votes {'canUpvote': True}):
Will try that, because Claude and codex £20 plan don’t cut it.  Have cline plan too.  We are restricted so much.  


=== TOPIC 742278 | Test spectra appear verbatim in train.parquet (all 400 molecules). | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742278 | by Odim David Emeka (TOPIC) | votes -5 | posted 2026-09-21 | last 2026-09-21


---

Hi Enveda team,

While building a spectral library baseline I found that the test spectra are present unchanged inside `train.parquet`, which makes the labels recoverable. Flagging it early so it can be corrected rather than sat on.

**What I found**

Every one of the 1,213 rows in `test.parquet` has a byte-identical counterpart in `train.parquet`: the `ms2_mzs` and `ms2_normalized_intensities` arrays match exactly, not approximately. Those matches cover **400 of 400** test molecules, and all of them come from the `enveda-180` ingest library. 399 of the 400 map to a single `inchikey14`; one (`m_6ebcf9`) matches two different structures.

**How to reproduce**

Hash the raw peak arrays on both sides and intersect:

```python
import hashlib, numpy as np, pandas as pd, pyarrow.parquet as pq

def sig(mzs, ins):
    h = hashlib.blake2b(digest_size=16)
    h.update(np.asarray(mzs, dtype=np.float64).tobytes())
    h.update(np.asarray(ins, dtype=np.float64).tobytes())
    return h.hexdigest()

test = pd.read_parquet("test.parquet")
test_sigs = {sig(m, i) for m, i in
             zip(test.ms2_mzs, test.ms2_normalized_intensities)}

pf = pq.ParquetFile("train.parquet")
cols = ["inchikey14", "ms2_mzs", "ms2_normalized_intensities", "ingest_lib"]
hits = 0
for rg in range(pf.metadata.num_row_groups):
    df = pf.read_row_group(rg, columns=cols).to_pandas()
    hits += sum(sig(r.ms2_mzs, r.ms2_normalized_intensities) in test_sigs
                for r in df.itertuples())
print(hits)   # 1215 rows matching 1213 test spectra
```
>**
A quicker smell test: run any binned-cosine library search of test against train. Every test molecule returns a best match of exactly 1.000. For comparison, the same code on a held-out split of train (query spectra removed from the library) gives a median around 0.94 — so 1.000 across the board is the tell.

**Why it matters**

As it stands, a lookup table scores close to the 1.0 ceiling on MRR@25 without doing any structure elucidation, which isn't the task you set. I haven't submitted a solution built on this, and I'm not posting the recovered structures.

Happy to share more detail privately if useful.

---



--- comment by PC Jimmmy (2026-09-21, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
*test.parquet — the spectra to identify. One row per spectrum; the structure is not given. Note: the file you see is comprised of examples from the training dataset; it will be replaced by the hidden test set during re-run, and will be approximately the same size.*

Is this the reason for your finding?

Also - sharing more detail privately sounds a bit like a violation of the rules.  Hopefully you just meant you would be happy to discuss in more detail in this post if folks have questions.


=== TOPIC 741756 | Data leak: every test spectrum appears verbatim in train.parquet | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741756 | by Nipon Sriwasut (TOPIC) | votes -6 | posted 2026-09-17 | last 2026-09-20
Hi organizers, and thanks for putting this competition together — reviving CASMI is a great thing to do.

I want to flag a leak I ran into while profiling the data, before it distorts the leaderboard. All 1,213 spectra in test.parquet are present in train.parquet as bitwise-identical rows, and those train rows carry normalized_smiles, inchikey14 and molecular_formula. That makes all 400 test molecules resolvable by exact lookup, with no modeling involved.

I'm reporting this rather than using it, and I haven't submitted anything based on it.

What I found
1,213 / 1,213 test spectra have an exact match in train.parquet.
Matches are bitwise identical — same num_peaks, and ms2_mzs / ms2_normalized_intensities compare equal under np.array_equal, not merely within a tolerance.
All 1,213 matches come from a single source library: enveda-180, instrument_type == 'timsTOF'.
400 / 400 test molecules are resolved, each to exactly one inchikey14 — the molecule_id → inchikey14 mapping is 1:1, with no conflicts across the multiple spectra belonging to a molecule.
The adduct field agrees between the test row and its matched train row in 100% of cases.

How to reproduce
Prefilter on peak count and precursor m/z, then compare the raw arrays:
`import numpy as np, pandas as pd, pyarrow.parquet as pq

test = pd.read_parquet("test.parquet")
test["n"] = test.ms2_mzs.apply(len)
by_n = {}
for pos, n in enumerate(test.n.values):
    by_n.setdefault(int(n), []).append(pos)

cols = ["num_peaks", "precursor_mz", "inchikey14", "normalized_smiles", "ms2_mzs",
        "ms2_normalized_intensities"]
pf = pq.ParquetFile("train.parquet")
hits = {}
for rg in range(pf.metadata.num_row_groups):
    df = pf.read_row_group(rg, columns=cols).to_pandas()
    for row in df.itertuples(index=False):
        for pos in by_n.get(int(row.num_peaks), ()):
            if pos in hits or abs(row.precursor_mz - test.precursor_mz.values[pos]) > 1e-4:
                continue
            if np.array_equal(np.asarray(row.ms2_mzs),
                              np.asarray(test.ms2_mzs.values[pos])):
                hits[pos] = row.inchikey14          # <- the answer
    if len(hits) == len(test):
        print("all matched at row group", rg + 1)   # -> 9
        break
print(len(hits), "/", len(test))                    # -> 1213 / 1213`

Runs in a few minutes — it stops at row group 9 of 21, because by then every test spectrum has already been matched.

Worked examples
molecule_id	spectrum_id	adduct	precursor m/z	peaks	formula recovered from train
m_005e53	s_4d19d522	[M+H]+	375.0709	183	C18H19BrN2O2
m_006153	s_3c74e9fe	[M+H]+	342.1569	219	C17H19N5O3
m_00b5aa	s_04dffc2a	[M+H]+	307.2023	244	C17H26N2O3
I'm deliberately not posting the recovered structures or the full mapping.


Why it matters
A plain spectral-library lookup against enveda-180 scores close to MRR@25 = 1.0 without learning anything about structure elucidation, which is the opposite of what the competition is trying to measure. Anyone who runs a routine nearest-neighbour baseline will stumble into this by accident, so the leaderboard will stop being informative fairly quickly.

Suggested fix
Remove the test molecules from train.parquet by inchikey14 — not just the identical spectra, since other replicate spectra of the same compounds are also in enveda-180 and would still allow near-exact retrieval. It would also be worth confirming that the intended held-out set really is disjoint from the public library at the structure level (ideally scaffold-level too), since the interesting part of CASMI is performance on molecules that are not in any reference library.

Happy to share my verification script or re-run the check against a re-released dataset if that's useful.

--- comment by c-number (2026-09-17, votes {'totalVotes': 5, 'canUpvote': True, 'totalUpvotes': 5}):
> test.parquet — the spectra to identify. One row per spectrum; the structure is not given. Note: the file you see is comprised of examples from the training dataset; it will be replaced by the hidden test set during re-run, and will be approximately the same size.

https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/data

--- comment by Shair Khan (2026-09-20, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 5}):
Huge thanks for responsibly flagging this before the leaderboard got totally ruined! Finding that $100\%$ bitwise match with the enveda-180 library is a massive save for everyone trying to build actual $de$ $novo$ models.Really hope the organizers update train.parquet soon so we can get back to proper evaluation!

--- comment by None (2026-09-17, votes {}):



=== TOPIC 741984 | Why no one is using encoder-decoder models ? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741984 | by RISHAV KUMAR (TOPIC) | votes 1 | posted 2026-09-18 | last 2026-09-20
Hi was going through the code and all the shared code is around some ranker model. 
Why no one is training a encoder decoder based model?

--- comment by Whisper Last (2026-09-20, votes {'canUpvote': True}):
Do you you mean a spectrum2SMILES model? Generated SMILES might not be valid, while ranker models always choose valid ones.

---   comment by kiro (2026-09-20, votes {'canUpvote': True}):
how can ranker models rank novel structures tho? if the inchikey14 is not present in available datasets?

---     comment by RISHAV KUMAR (2026-09-20, votes {'canUpvote': True}):
yes same doubt
 @whisperlast 

---   comment by RISHAV KUMAR (2026-09-20, votes {'canUpvote': True}):
yes, spectrum 2 smiles. the shared code by the organizers have an encoder decoder architecture

---   comment by RISHAV KUMAR (2026-09-20, votes {'canUpvote': True}):
also can we generate the output through the model and then validate that compound is valid and then only give our top candidates something like this.

--- comment by Kamran Heydarov (2026-09-18, votes {'canUpvote': True}):
it takes long time

---   comment by RISHAV KUMAR (2026-09-20, votes {'canUpvote': True}):
long time to compte or like long time to build it ? 


=== TOPIC 741876 | Clarification on private external compute | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741876 | by Alaa Mostafa (TOPIC) | votes 3 | posted 2026-09-17 | last 2026-09-19
Hello,

Could the organisers please clarify whether an individual participant may process the competition data in a secure private third-party cloud-computing environment solely for model training or inference?

The environment would be accessible only to the participant. The competition data would not be published or shared with anyone outside the participant’s official Kaggle team.

Would this comply with the competition’s Data Access and Data Security rules?

Thank you.
Alaa

--- comment by Navneet (2026-09-18, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Thank you for the Clarification on private external compute @onlineopp 

---   comment by Alaa Mostafa (2026-09-18, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Thank you. To avoid any misunderstanding, could one of the competition hosts please provide a direct yes-or-no confirmation:

Am I permitted to upload the competition training files to a private Hugging Face repository, train the model using Hugging Face cloud compute, and bring the resulting model weights back into Kaggle for submission inference?

--- comment by David Healey (2026-09-18, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
You are referring to the competition training data?  Yes, my understanding is that can be processed and trained on on a cloud environment.  

---   comment by Alaa Mostafa (2026-09-18, votes {'canUpvote': True}):
Hi David. Yes, I am referring to the competition training data.

Could you please confirm specifically whether I am allowed to upload the competition training data to my private Hugging Face storage, process it and train models in the Hugging Face cloud environment, then use the resulting model weights or training outputs in my Kaggle submission notebook?


---     comment by David Healey (2026-09-19, votes {'canUpvote': True}):
Yes, you can do that. 

--- comment by Jessie Grubaugh (2026-09-18, votes {'totalVotes': -2, 'canUpvote': True}):
3n+1=1+3*n
*N=10
P√np=n*p*p=0
A+b=c=a=-(-c+b



=== TOPIC 742088 | Dissecting the 0.32-0.34 plateau: what four probe submissions measured | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742088 | by Victor alexandre  (TOPIC) | votes None | posted 2026-09-19 | last 2026-09-19
Hi everyone —

Like many of you, I plateaued around 0.32-0.34 with the analog-propagation + HistGBR ranker family. Instead of guessing what to improve, I spent four submissions as measurement probes (each a legal submission containing only real candidate SMILES, never filler). Sharing the numbers because they bound what any reranking trick can achieve.

Setup. Fork of the public analog-propagation baseline (pool = train structures + COCONUT + ChEBI/LIPID MAPS, ~712k, ±8.5 ppm window, 31-feature ranker). Visible test = 400 molecules. MRR@25 metric.

The probes:

Probe	Submission content	Score	What it measures
A2	only the library twin at rank 1 (1 guess)	0.275	twin correct in 110/400 rows (27.5%)
B2	only the ranker's #2 candidate at rank 1 (1 guess)	0.055	ranker-#2 correct in 22/400
C	only the original ranks 3-25, promoted (23 guesses)	0.059	~24 answers live in ranks 3-25
full	normal top-25	0.324	baseline
What falls out:

The perfect-rerank ceiling of this pipeline's top-25 is ≈ 0.40 on the visible test (~160/400 answers present somewhere in the 25). We extract 0.324 = 81% of it; public-LB leaders at 0.36x are extracting ~90%. So either their ordering is near-perfect, or their pool contains more answers (higher ceiling). Either way:

Any experiment that only reorders the existing top-25 fights over at most +0.076. Pool quality is the bigger lever — consistent with the pool-size analysis in the analog-propagation notebook (bigger windows and blind PubChem expansion measurably hurt).

Filler guesses poison a row (measured 0.000, twice). Padding a row with junk SMILES to reach 25 candidates scored the whole submission 0.000 — invalid entries appear to be counted as ranked guesses at the grader. Single-real-guess rows are safe (probes A2/B2 scored exactly as expected). If your submission scores a suspicious hard zero, check for unparseable or filler strings.

Structural proximity ≠ learned probability, and they capture different answers. Reordering ranks 2-25 by Tanimoto-to-twin instead of ranker probability scored 0.324 again — an exact tie — yet the selected tail sets differed in ~90% of rows. Two different answer sets, same total. This is an argument for blending the signals rather than choosing one.

Ranker seed noise is ±0.006. HistGBR with random_state=None gave 0.292 vs 0.298 on identical submissions (this is also noted in the analog-propagation notebook). Pin seeds and average; differences under ~0.01 on the LB are noise, not signal.

Open question for the community: has anyone measured the "answer present in top-25" rate for an expanded pool? I'm trying to estimate how much of the missing ~60% is pool-limited (class 2 reachable by better retrieval) vs genuinely class 3.

Good luck everyone — see you on the private LB.

--- comment by DancingLumberjack (2026-09-19, votes {'canUpvote': True}):
Your ceiling agrees with ours from the other direction. Taking the forum's class shares (16 / 45 / 39), a retrieval-only solution cannot exceed 0.16 + 0.45 = 0.61 even with a perfect pool and perfect ranking, and with our measured class-2 ranking we land near 0.44 — so your ~0.40 top-25 ceiling and that arithmetic are describing the same wall from opposite sides.

One thing worth separating in your conclusion. We ran the same decomposition on held-out natural products under a class-2 condition (structure removed from every library, InChIKey14-wide): rank-1 0.580, rank-2 only 0.070, ranks 3–25 only 0.051, and the truth is in the top 25 for 96 % of queries — we extract 73 % of that ceiling. Our recall failures are 1.6 %. That looks like it contradicts you, and it does not: our held-out structures are 99.6 % COCONUT-covered by construction, so our CV literally cannot measure database coverage. Your 0.40 says the visible test's truths reach the list for ~40 % of molecules while ~61 % are retrievable in principle — the missing ~21 points are either not in the pool or never ranked into it, and a CV built from covered structures will never show it.

On expanding the pool: we measured PubChem two ways. As a full candidate source it moved the leaderboard +0.002; restricted to the tail slots (16–25, leaving ranks 1–15 untouched) it moved +0.001. Both inside the resubmission noise. So at least for the 150–1,200 Da PubChem slice, "more candidates" did not convert into score for us — the extra structures are either outside that slice or beyond what our scorer can rank at ~6,000 candidates per query, where it reaches MRR 0.27 on its own.

Which leaves the split you are asking about: of the mass your probes show missing, how much is class 3 (in no database, so no pool fixes it) versus class 2 that a better pool would reach. We do not know either, and it decides whether the next work is retrieval or generation.


=== TOPIC 741423 | 10 things the CASMI 2026 data told me (EDA notebook) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741423 | by starkhushi (TOPIC) | votes 1 | posted 2026-09-15 | last 2026-09-19
I went through the training library and the visible test file in detail and wrote it up as a notebook with charts for everything below: **[CASMI 2026 EDA + Library Search](https://www.kaggle.com/code/starkhushi/casmi-2026-eda-library-search)**. Here are the findings I found most useful. Train numbers come from the notebook run and the data page; test numbers come from the visible `test.parquet`.

### The training library

**1. It is eleven datasets, not one.** 2,539,575 spectra of 275,810 structures, but each `ingest_lib` has its own instruments, collision-energy convention, m/z precision and noise floor. Spectra per structure vary widely between libraries, so a row-level split puts the same compound on both sides. Split on `inchikey14`.

**2. `enveda-180` dominates, and it is a chemical island.** It holds about 45% of spectra and 66% of structures, and it is the only large library on the test instrument (timsTOF). But the data page describes it as drug-like screening chemistry, a different region of chemical space from the natural-product test molecules, and the notebook's Jaccard heatmap shows how little it shares with the other libraries. You can have instrument match or chemistry match, but not both. `enveda-np-examples` (1,151 spectra, 250 structures) is the one small bridge.

**3. A formula is not an answer.** The training set has 51,291 unique molecular formulas for 275,810 structures, about 5.4 structures per formula on average, and the distribution is long-tailed (see the notebook). Exact mass narrows the search, but ranking within the mass window is where the work is.

### The test spectra

**4. Test spectra look rich, but it is mostly noise floor.** The median test spectrum has **230 peaks**, yet **93% of all test peaks are below 1%** of the base peak (77% below 0.1%). After a 1% floor the median is **18 peaks**, and after a 0.1% floor it is 52. Your intensity threshold changes the input far more than anything else in preprocessing.

**5. The precursor peak is often missing.** A peak within 0.01 Da of `precursor_mz` appears in only **56%** of test spectra. Treat `precursor_mz` as metadata, not as a peak you can rely on. About 3% of peaks sit slightly above the precursor, within the documented +2 Da isotope allowance.

**6. Different adducts of one molecule agree on the neutral mass extremely well.** 108 of the 400 visible molecules were measured with more than one adduct. Their neutral masses (precursor − adduct offset) agree to a **median of 1.3 ppm (90th percentile 3.1 ppm)**. That makes the multi-adduct consensus mass a very reliable anchor, and it also sanity-checks your adduct table.

**7. Many molecules are measured in both polarities.** Of the 400 visible molecules, 276 have only positive-mode spectra, 27 only negative, and **97 both**. Positive and negative spectra of the same molecule carry complementary fragments, and the metric scores per molecule, so this evidence can be combined.

### Collision energy

**8. Collision energy behaves exactly like physics says.** Intensity-weighted mean fragment m/z divided by precursor m/z (visible test, positive mode, median): **0.64 at 20 eV, 0.44 at 40 eV, 0.36 at 60 eV**. The merged `20,40,60` spectrum sits at **0.57**, much closer to the low-energy end than to an average of the three.

**9. Watch the sign in negative mode.** In negative mode, `collision_energy_orig` is stored as **negative** values (`-20`, `-60,-40,-20`), while `collision_energy_ev` is positive (`[20.0]`, `[20.0, 40.0, 60.0]`). If you parse the original column you will feed negative energies to your model. Use `collision_energy_ev`.

**10. The full energy ladder is not guaranteed.** Visible test spectra use 20/40/60 eV plus a merged spectrum, but only **24%** of molecules have the complete positive-mode set (20, 40 and 60 eV plus the merged spectrum). Most have a subset, so pooling logic should not assume a fixed ladder. Per the data page, the hidden test can have 1–16 spectra per molecule.

### One caution about the visible test file

The visible `test.parquet` is made of training examples (per the data page), and it doesn't look like the hidden test. Its neutral masses span **246–439 Da** (median 327), while the hidden test is described as **157–1,159 Da** (median 348). Its adducts are mostly `[M+H]+` (959) and `[M-H]-` (193), and it contains only 7 of the 10 documented adducts. Anything mass- or adduct-dependent that you calibrate on the visible file may not hold for the hidden set.

---

The notebook also covers adduct coverage in train versus test, the collision-energy unit mix per library, peak-count and precursor-error distributions per library, the most frequent neutral losses in natural-product spectra (water, CO₂, formic acid, hexose …), and how many structures fall inside a 10 ppm window. Corrections welcome if anything looks off.


--- comment by None (2026-09-19, votes {}):



=== TOPIC 742011 | chemberta is allowed | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742011 | by ممدوح (TOPIC) | votes None | posted 2026-09-18 | last 2026-09-19
is chemberta  allowed to be used in my notebook

--- comment by Navneet (2026-09-19, votes {'canUpvote': True}):
Is it? @mamdouhbarkat 

--- comment by David Healey (2026-09-19, votes {'canUpvote': True}):
Yes, chemberta is open source


=== TOPIC 741791 | Can I use Java + Vulkan for the training, or do I explicitly have to use PyTorch and similar | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741791 | by Xelvant (TOPIC) | votes None | posted 2026-09-17 | last 2026-09-19
I had a question regarding the competition's submission environment

I am considering to use Java and Vulkan using LWJGL's bindings as the backend for the compute and training, rather than CUDA/PyTorch directly, as I want to participate using a programming language I am best suited around

Would a competition submission be allowed to:

1. Install/use a JDK available in the notebook environment, or otherwise execute a Java application from the notebook?
2. Load LWJGL's native libraries?
3. Initialize the NVIDIA Vulkan driver and create a Vulkan compute device/queue?
4. Use the assigned competition GPU through Vulkan for arbitrary compute workloads?
5. Include the required native Vulkan/LWJGL binaries with the submission if they are redistributable and compatible with the competition's licensing requirements?

I would still use the Kaggle Notebook as the submission entry point and produce the required "submission.csv", the actual tensor/ML computation would be performed by my Java/Vulkan backend.

Is this technically supported in the competition's GPU submission environment, or are GPU submissions restricted to the CUDA/Python ecosystem?

I'm mainly trying to determine whether Vulkan GPU compute is viable before building the model around it. Thanks!

--- comment by inversion (2026-09-19, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
The short answer is, I don't know that anyone's done it. It *might* be possible? But you'd have to experiment. 

---   comment by Xelvant (2026-09-19, votes {'canUpvote': True}):
Fair enough, thanks for the clarification. I already have a Java + Vulkan backend ready, and I wanted to test on how well it performs in a real benchmark


=== TOPIC 741851 | Scoring implementation clarification | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741851 | by Burhan Çalık (TOPIC) | votes 1 | posted 2026-09-17 | last 2026-09-19
Two questions about how submissions are scored, so that local validation lines up with the leaderboard.

1) Is the scoring code, or the exact RDKit call sequence and settings, documented anywhere? Locally I count a guess as correct when the first 14 InChIKey characters match after: Chem.MolFromSmiles(smiles), then rdMolStandardize.TautomerEnumerator().Canonicalize(mol), then Chem.MolToInchiKey(mol)[:14], using RDKit 2026.03.3 with the default CleanupParameters (maxTautomers=1000, maxTransforms=1000, tautomerRemoveSp3Stereo=True). If the official pipeline differs anywhere, for example an extra standardization or sanitization step before canonicalization, different enumerator parameters, or a different key length, local scores would drift from the leaderboard.

2) Do guesses that RDKit cannot parse, or guesses that reduce to a key already used earlier in the same row, still take up their rank position? I drop unparseable SMILES and deduplicate by the canonical key before writing, so I do not rely on either behaviour, but it affects how I read my own submissions.

Thanks!

--- comment by inversion (2026-09-19, votes {'canUpvote': True}):
I added a link to the scoring notebook in the Evaluation section of the Overview page.


=== TOPIC 741844 | Pretrained Models with Commercially Restricted Data | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741844 | by Azam Hussain (TOPIC) | votes None | posted 2026-09-17 | last 2026-09-18
Are pretrained models released under a commercially permissive license (e.g. MIT) eligible if some of the data used by the original authors to train the publicly released checkpoint has non-commercial restrictions, assuming competitors do not themselves use or redistribute that restricted dataset?

--- comment by David Healey (2026-09-18, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Thank you for bringing up this question. The main question with model weights is whether the license for the data in question allows redistribution (even noncommercial redistribution) of derivatives like model weights.  If so, then you should be fine to use it. 

---   comment by Azam Hussain (2026-09-18, votes {'canUpvote': True}):
Thank you!

---     comment by ممدوح (2026-09-18, votes {'canUpvote': True}):
to host:
can u  be  clearer
u can define allowed datasets&models


=== TOPIC 741745 |  [0.339 Top 1 Solution] 4-Channel Mass-Shifted Analog Propagation & Neural Bayes Reranking | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741745 | by haideptry (TOPIC) | votes 21 | posted 2026-09-17 | last 2026-09-17
#  [0.339 Top 1] 4-Channel Mass-Shifted Analog Propagation & Neural Bayes Reranking

Hi everyone!

I wanted to share a post-mortem of my current approach for CASMI 2026 and some of the ideas that helped me move from:

**0.149 → 0.193 → 0.205 → 0.239→ 0.339**

At the moment, this places **me at Rank 1 on the Public Leaderboard**.

For anyone interested in the full implementation, I also published the main notebook here:

👉 **[0.339 Top 1: 4-Channel Transformer Analog Ensemble](https://www.kaggle.com/code/haideptry/0-339-top-1-4-channel-transformer-analog-ensemble)**

And a companion analysis / review:

👉 **[SOTA 0.339 Review & Methodology](https://www.kaggle.com/code/haideptry/sota-0-339-casmi26-review-and-methodology)**

---

## 1. My Current View: The Spectrum Retrieval Problem Has Multiple Tiers

One of the main observations from my experiments is that the 400 test molecules do not appear to behave like a single homogeneous retrieval problem.

My current working hypothesis is that they can roughly be divided into three groups:

| Cohort                       | Rough Share | Description                                                                                 | Useful Strategy                                  |
| ---------------------------- | ----------: | ------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| **Tier 1 — Library Match**   |     ~10–15% | Spectrum / precursor can be matched directly in available reference libraries               | Exact spectral matching                          |
| **Tier 2 — Database Known**  |     ~45–55% | The exact spectrum is new, but related structures can be found in natural-product databases | Analog propagation + neural reranking            |
| **Tier 3 — Novel / De Novo** |     ~30–40% | Structural isomer or scaffold is difficult to recover from existing databases               | Substructure reasoning + in-silico fragmentation |

This was important for me because a pipeline relying only on `train.parquet` quickly reached a plateau around the ~0.15 region.

That led me to focus much more heavily on **candidate retrieval outside the training set**, followed by multi-stage reranking.

The percentages above are only my current estimates, not ground truth, so I would be very interested to hear whether others are seeing a different distribution.

---

## 2. The 4 Channels in My Pipeline

My current pipeline combines four different sources of evidence:

```text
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
```

### Channel 1 — Exact Library Matching

The first stage is still conventional spectral retrieval:

* precursor mass filtering
* spectral entropy similarity
* cosine similarity
* reference peak matching

When the correct compound is already represented in a reference library, this channel is extremely strong.

---

### Channel 2 — Mass-Shifted Analog Propagation

This was one of the biggest improvements for me.

Instead of asking only:

> “Do I have the exact spectrum?”

I also ask:

> “Do I have related molecules whose spectra can provide structural evidence?”

For Tier 2 candidates, I observed many cases where related natural products differ by relatively interpretable transformations such as:

* ±CH₂
* ±OH
* ±Hexose
* other common modifications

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

* `q` = query spectrum
* `a` = analogous reference spectrum
* `Sim(q, a)` = spectral similarity between the query and the analog
* `f_c` = molecular fingerprint of candidate `c`
* `f_a` = molecular fingerprint of analog `a`
* `Tanimoto(f_c, f_a)` = fingerprint similarity between the candidate and the analog

The intuition is that **good spectral analogs should provide useful structural priors even when the exact molecule is absent**.

---

## 3. Channel 3 — Chemical Heuristics / MetFrag-Lite

I also added several explainable chemical checks to remove candidates that look good from a purely statistical perspective but are chemically implausible.

The current version includes:

* approximate bond dissociation reasoning
* neutral-loss matching
* substructure consistency
* simple in-silico fragmentation rules

This channel is not intended to completely solve structure elucidation.

Instead, it mainly acts as a **candidate filter / prior** before the final ranking stage.

---

## 4. Channel 4 — Spectrum-to-Fingerprint Transformer

This turned out to be one of the most interesting additions in my pipeline.

I trained a small 6-layer Transformer, which I call `FPNet`, to predict logits:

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

---

## 5. Why the Neural Score Can Be Extremely Fast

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

In practice, this makes it cheap to evaluate **tens of thousands of candidates** after retrieval.

---

## 6. Final Ranking

I combine the different signals into a ranking matrix with **31 features**, including information from:

* exact spectral similarity
* analog relationships
* precursor mass differences
* molecular similarity
* chemical heuristics
* Transformer fingerprint scores
* other retrieval statistics

I then use a HistGradientBoosting ensemble with:

* **4 seeds:** `(0, 1, 2, 3)`
* **2 calibrated prior settings**

followed by a confidence-based gating stage.

The final system produces the ranked **Top-25 candidate SMILES** used for submission.

---

## 7. What Did NOT Work

A few approaches looked promising initially but ended up making the ranking worse.

### Blind PubChem isomer expansion

Expanding the candidate space too aggressively introduced a large number of synthetic / irrelevant decoys.

In my experiments, this hurt the ranking of the more difficult classes.

Curated natural-product databases such as **COCONUT 2.0, ChEBI and LipidMaps** were much more useful for my particular pipeline.

### Overly Wide Mass Windows

I also experimented with wider precursor mass tolerances.

My current results suggest that a very wide window adds too many decoys, while a tighter window around **±8.5 ppm** provided a better precision/recall trade-off for the data I was using.

Again, this is an empirical observation from my experiments rather than a universal rule.

---

## 8. What I Am Still Trying to Figure Out

Even at 0.339, I don't think the problem is solved.

The biggest open question for me is **Tier 3**:

> How can I recover truly novel structures when neither the exact molecule nor a useful close analog exists in the reference databases?

Some directions I am currently interested in include:

* better in-silico fragmentation
* substructure assembly
* graph-based candidate generation
* stronger spectrum-to-structure models
* contrastive learning between spectra and molecular fingerprints
* better uncertainty estimation for dynamic channel weighting
* retrieval models specifically trained for structural analogs

---

## 9. Feedback & Ideas Are Very Welcome

This is still very much an experimental pipeline, so I would love to hear what other competitors think.

If you spot:

* a flaw in my current reasoning
* a feature that may be leaking information
* a better retrieval strategy
* a database I should consider
* a different ensemble / reranking approach
* or simply an experiment you think would be interesting

please leave a comment.

I'm also happy to try **new ideas suggested by the community** and report the results back in this discussion.

It would be great to turn this into a collaborative experiment log rather than just a post about my current score.

Thanks for reading, and good luck everyone! 🚀



=== TOPIC 741471 | Please re-download training data | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741471 | by inversion (ADMIN) | votes 9 | posted 2026-09-15 | last 2026-09-17
There has been a small update to the training data, adding water loss adducts to some of the samples. It is recommended that you re-download the file.

--- comment by Abiram Bharathi S.A (2026-09-17, votes {'canUpvote': True}):
I cant able to add The input file in kaggle notebook




=== TOPIC 741874 | [Dataset + Notebook] 139K harmonized MassBank spectra + fingerprints —  ready-to-use reference library for retrieval baselines | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741874 | by Samar Talwar (TOPIC) | votes 4 | posted 2026-09-17 | last 2026-09-17
Packaged 139,744 MS/MS spectra (20,204 unique structures) from public MassBank
records into one clean reference library for this competition — precursor m/z,
adduct, ion mode, full peak lists, plus precomputed Morgan + MACCS fingerprints
per structure. Includes 648 spectra from the actual CASMI 2012/2016 challenge
subsets.

Useful if you're building spectral-matching or retrieval-based baselines and
don't want to write a MassBank parser from scratch.

Dataset:  [](https://www.kaggle.com/datasets/samartalwar/casmi-2026-spectral-library-massbankharmonized)
Notebook (spectral-matching retrieval baseline + EDA): [](https://www.kaggle.com/code/samartalwar/notebook28db8539b3)

The notebook's baseline correctly retrieves the true structure at rank #1 on
a held-out example — happy to extend with CCS/RT data if that'd be useful,
let me know.


=== TOPIC 741607 | COCONUT Dataset | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741607 | by Priyanshu Sinha (TOPIC) | votes 3 | posted 2026-09-16 | last 2026-09-17
I found this datasource https://coconut.naturalproducts.net/download which might be helpful. I created a kaggle dataset so that it can be attached to notebook. Feel free to explore and use it.

https://www.kaggle.com/datasets/pri2si17/coconut-natural-products-2026-09/data

--- comment by Abiram Bharathi S.A (2026-09-17, votes {'canUpvote': True}):
This Dataset is conneted with this competiton or not


=== TOPIC 741815 | Question on test set: known vs novel molecules | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741815 | by Tyree Jones393 (TOPIC) | votes 1 | posted 2026-09-17 | last 2026-09-17
Hi — competing as tyreejones393. Quick question on the brief: "both known and novel molecules" — am I reading right that part of the test set is structures absent from public libraries? If so, that sets the ceiling for pure retrieval approaches, which is useful to know going in. Appreciate you all putting this one on. Natural products is the right fight.

Best,
Tyree

--- comment by Rishav Yadav (2026-09-17, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
Yeah exactly, you got it right! Some of the test molecules are completely novel and not in any public database (not even in PubChem). So pure library search will definitely hit a ceiling at some point, and we'll need some de novo / generative approach to catch the rest. Best of luck!

---   comment by Tyree Jones393 (2026-09-17, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Appreciate the straight answer — that's exactly what I needed going in. Confirms the build: retrieval where the library reaches, chemistry-first ranking where it doesn't. Good luck to you too.


=== TOPIC 741666 | My Learning Roadmap for the Enveda CASMI 2026 Kaggle Competition | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741666 | by Mahmoud saad Elgharib (TOPIC) | votes 26 | posted 2026-09-16 | last 2026-09-16
I’m still a beginner and learning step by step, and I’m not participating in this competition at the moment. However, I found the chemistry + data science side of this problem very interesting, so I decided to organize the topics and resources that I think could be useful for understanding this type of challenge.

I may misunderstand some parts, so corrections and recommendations from people working in computational chemistry, metabolomics, mass spectrometry, and machine learning are very welcome.

My goal here is not to present a solution, but to build a learning roadmap.

---

1️⃣ Cheminformatics

Understanding molecules computationally:

- SMILES
- Molecular structures
- Molecular fingerprints
- Molecular descriptors
- Molecular similarity

🐍 Main tool: RDKit

📚 Resources:

- RDKit Documentation: https://www.rdkit.org/docs/
- RDKit Book: https://www.rdkit.org/docs/RDKit_Book.html
- RDKit Python Getting Started: https://www.rdkit.org/docs/GettingStartedInPython.html

RDKit provides functionality for fingerprints, molecular similarity, descriptors, chemical features, and many other cheminformatics tasks.

---

2️⃣ QSAR / QSPR & Molecular Property Prediction

Using molecular representations and machine learning to predict chemical properties.

Useful topics:

- Molecular descriptors
- Fingerprints
- Regression / classification
- Molecular property prediction
- Dataset splitting
- Cross-validation

🐍 Tools:
RDKit + Scikit-learn + DeepChem

📚 Resource:

- DeepChem Tutorials: https://deepchem.io/tutorials/
- DeepChem Book: https://deepchem.io/

DeepChem includes tutorials covering molecular fingerprints, molecular featurization, graph convolutions, dataset splitting, and molecular machine learning.

📄 Research:

- Analyzing Learned Molecular Representations for Property Prediction: https://arxiv.org/abs/1904.01561

---

3️⃣ Molecular Representation Learning

A molecule can be represented in many ways:

SMILES → sequence
Fingerprint → vector
Molecule → graph
Chemical descriptors → numerical features

The interesting question is: which representation captures the information needed by the model?

📚 Useful resources:

- DeepChem Molecular ML tutorials: https://deepchem.io/tutorials/
- RDKit Book: https://www.rdkit.org/docs/RDKit_Book.html

📄 Research:

- Analyzing Learned Molecular Representations for Property Prediction: https://arxiv.org/abs/1904.01561

---

4️⃣ Graph Neural Networks for Chemistry

Representing:

Atoms → Nodes
Bonds → Edges

Then using message passing to learn molecular representations.

🐍 Tools:

- PyTorch Geometric: https://pytorch-geometric.readthedocs.io/
- DGL: https://www.dgl.ai/
- RDKit: https://www.rdkit.org/

📄 Research:

- Graph Neural Networks for Molecules: https://arxiv.org/abs/2209.05582
- Geometric Deep Learning: https://arxiv.org/abs/2104.13478

PyTorch Geometric provides a framework for GNNs and geometric deep learning, while research on molecular GNNs covers property prediction, molecular optimization, generation, and related tasks.

---

5️⃣ Mass Spectrometry / MS/MS ⭐

For this competition, this is one of the areas I would study most carefully.

Important concepts include:

- MS1 / MS2
- Precursor ions
- Fragment ions
- m/z
- Peak intensity
- Adducts
- Ionization modes
- Collision energy
- Mass tolerance
- Spectral similarity
- Spectral libraries

🐍 Python tools:

matchms
https://matchms.readthedocs.io/

GitHub:
https://github.com/matchms/matchms

matchms is designed for importing, processing, cleaning, and comparing tandem mass spectra.

---

6️⃣ Spectral Similarity & Spectral Embeddings

Instead of treating a spectrum as just a list of peaks, machine learning can learn relationships between fragments.

One interesting approach is Spec2Vec, inspired by Word2Vec.

GitHub:
https://github.com/iomega/spec2vec

Tutorial / practical notebooks:
https://github.com/iomega/spec2vec_gnps_data_analysis

The repository includes practical notebooks for processing MS/MS data, calculating spectral similarities, and building molecular networks.

📄 Research:
Spec2Vec: Improved mass spectral similarity scoring through learning of structural relationships

https://doi.org/10.1371/journal.pcbi.1008724

---

7️⃣ Molecular Identification From MS/MS

This is especially relevant to the competition.

The general problem can be viewed as:

Mass spectrum → possible molecular candidates → rank candidates

Important concepts:

- Molecular formula prediction
- Structure identification
- Candidate generation
- Candidate ranking
- Spectral matching
- Fragmentation patterns

One important ecosystem to study is SIRIUS + CSI:FingerID.

GitHub:
https://github.com/sirius-ms/sirius

SIRIUS documentation:
https://v6.docs.sirius-ms.io/

SIRIUS can use isotope and fragmentation information for molecular-formula identification and integrate tools such as CSI:FingerID for structure identification.

---

8️⃣ Spectral Libraries & External Chemical Data

Potentially useful sources for understanding and experimenting with MS/MS data include:

🧪 GNPS
https://gnpsdocs.readthedocs.io/

GNPS provides spectral-library search, molecular networking, public MS/MS datasets, and tools for MS/MS identification and analysis.

🧪 MassBank of North America (MoNA)
https://mona.fiehnlab.ucdavis.edu/

MoNA provides downloadable mass-spectral collections, including experimental and LC-MS/MS spectra.

🧪 NIST Chemistry WebBook
https://webbook.nist.gov/chemistry/

NIST provides mass spectra for more than 33,000 compounds along with other chemical and physical data.

---

9️⃣ Machine Learning for MS/MS

This is where chemistry and ML become particularly interesting.

Possible approaches include:

- Classical spectral similarity
- Fingerprint-based retrieval
- Neural networks
- Contrastive learning
- Spectral embeddings
- Transformer-based models
- Candidate retrieval + reranking

One interesting open-source example is MIST, which works with MS/MS spectra and molecular candidates.

GitHub:
https://github.com/samgoldman97/mist

The repository includes examples for candidate ranking and embedding mass spectra into a continuous representation space.

---

🔟 Molecular Networking

Another useful concept is molecular networking.

Instead of analyzing every spectrum independently:

Spectrum → Spectrum similarity → Network → Molecular families

GNPS documentation:
https://gnpsdocs.readthedocs.io/en/latest/networking/

This represents spectra as nodes and spectral similarities as connections, allowing related molecules to form molecular families.

---

1️⃣1️⃣ Computational Chemistry + Machine Learning

For deeper study:

- Molecular simulation
- Quantum chemistry
- Molecular descriptors
- 3D molecular representations
- ML approximation of expensive calculations

📄 Useful research:

- Molecular Property Prediction: A Multilevel Quantum Interactions Modeling Perspective
  https://arxiv.org/abs/1906.11081

This is probably a deeper direction rather than the first thing I would study for understanding the competition.

---

1️⃣2️⃣ Chemometrics

The statistical side of chemical data:

- PCA
- PLS
- Feature selection
- Dimensionality reduction
- Regression
- Classification
- Experimental variation

🐍 Tools:

NumPy + Pandas + SciPy + Scikit-learn

This area is useful because chemical datasets are not only an ML problem; understanding measurement variability and experimental structure is also important.

---

1️⃣3️⃣ Spectroscopy + Machine Learning

A broader area worth exploring:

- Mass spectrometry
- NMR
- IR
- Raman
- UV/Vis

The ML pipeline can often look like:

Raw/processed spectrum → preprocessing → representation → model → identification/prediction

For this competition, however, I would focus primarily on MS/MS rather than trying to study every spectroscopy field at once.

---

📚 A few resources I would prioritize

If I had to organize the learning path, I would start with:

1. RDKit
https://www.rdkit.org/docs/

2. DeepChem
https://deepchem.io/

3. matchms
https://matchms.readthedocs.io/

4. GNPS
https://gnpsdocs.readthedocs.io/

5. Spec2Vec
https://github.com/iomega/spec2vec

6. SIRIUS
https://github.com/sirius-ms/sirius

7. MoNA
https://mona.fiehnlab.ucdavis.edu/

8. NIST Chemistry WebBook
https://webbook.nist.gov/chemistry/

9. MIST
https://github.com/samgoldman97/mist

10. DeepChem Book
https://deepchem.io/

---

🧠 What I am trying to understand

After reading more about this competition, I think the interesting part is not simply:

«"Train a neural network on spectra."»

There are several layers:

Chemical structure
↓
Ionization / adduct
↓
Precursor ion
↓
Fragmentation
↓
MS/MS spectrum
↓
Spectral representation
↓
Candidate retrieval
↓
Candidate ranking
↓
Molecular identification

And this makes the problem interesting from both the chemistry and machine learning perspectives.

I also want to understand the validation strategy carefully before making assumptions about preprocessing or modeling. Things such as source-library overlap, adducts, collision energy, noise, and differences between chemical classes can potentially affect how well a model generalizes.

I’m still learning, so I may have some things wrong. If you have experience with mass spectrometry, metabolomics, cheminformatics, computational chemistry, or ML for chemistry, I would really appreciate corrections, resources, or recommendations.

I’m sharing this mainly as a learning roadmap, not as a competition solution.

Thank you for reading, and good luck to everyone participating in the competition!  


=== TOPIC 741597 | Using 250 enveda-np-examples structures as CV doesn't seem very helpful (CV-LB thread) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741597 | by Adarsh (TOPIC) | votes 7 | posted 2026-09-16 | last 2026-09-16
![](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F14670471%2F323e9bbc726cd9ec15be348d1ff02259%2FScreenshot%202026-09-16%20085103.png?generation=1789528893788369&alt=media)




Using this dataset doesnt seem to have a good correlation with LB. Anyone else have any suggestions on a good candidate dataset to use as CV which correlated well with LB they would like to share?



--- comment by haideptry (2026-09-16, votes {'totalVotes': 3, 'canUpvote': True, 'totalUpvotes': 3}):
The correlation breaks mainly because `enveda-np-examples` is leaking across other libraries, and because the actual test set is dominated by Class 2 and Class 3 rather than Class 1.

1. Holding out `enveda-np-examples` by library name does not actually hold out its structures

If the CV pipeline simply filters out rows where `ingest_lib == 'enveda-np-examples'` and uses them as validation queries, the holdout is still heavily contaminated. In fact, all 250 of those natural product structures are already present in other libraries such as `riken`, `gnps`, `mona`, `massbank`, and `pluskal_ms2`.

Because of that, a direct spectral library search can immediately find the same structures from those other sources, giving an inflated CV score of around 0.33–0.37. A simple sanity check is to run the spectral library search on the holdout set. If it returns any exact matches, then the holdout is contaminated.

2. The test set is mostly Class 2 and Class 3, not Class 1

The test set is roughly composed of:

* Class 1 (~16%): Compounds that already have reference MS/MS spectra in public libraries. Spectral entropy can reach around 0.93 MRR on this group, but this class only contributes roughly 0.151 to the LB.
* Class 2 (~45%): Known natural products found in databases such as COCONUT or PubChem, but with no reference spectrum in the training data.
* Class 3 (~39%): Novel natural products.

So when you evaluate mainly on `enveda-np-examples`, where library hits are available, you are effectively testing a Class 1 benchmark. That explains why the CV can reach 0.35+ while the Public LB stays around 0.15–0.16.

It also explains why making the model more aggressive about library matching can actually hurt the leaderboard. The model gets better at Class 1, but that improvement does not help much on the much larger Class 2 portion, and can even make candidate ranking worse there. That is likely what happened when the LB dropped from 0.152 to 0.145.


---   comment by Adarsh (2026-09-16, votes {'canUpvote': True}):
Thanks a lot,

>The test set is roughly composed of:Class 1 (~16%): Compounds that already have reference MS/MS spectra in public libraries. Spectral entropy can reach around 0.93 MRR on this group, but this class only contributes roughly 0.151 to the LB.
Class 2 (~45%): Known natural products found in databases such as COCONUT or PubChem, but with no reference spectrum in the training data.
Class 3 (~39%): Novel natural products.

How do we know this? Is this given somewhere?

---     comment by haideptry (2026-09-16, votes {'totalVotes': 3, 'canUpvote': True, 'totalUpvotes': 3}):
The hosts (Enveda) did **not** explicitly give the exact percentages in the competition description. They only described the setup qualitatively in the Overview:
 * The ~400 scored molecules are partitioned into three regimes: (1) has reference spectra in public libraries, (2) known structures in PubChem/COCONUT without reference spectra, and (3) novel natural products.
 
 The exact numbers (**~16% Class 1, ~45% Class 2, ~39% Class 3**) were analyzed and shared by **@prvsiyan** in their public notebook (*[Analog Propagation - CASMI 2026 baseline](https://www.kaggle.com/code/prvsiyan/analog-propagation-casmi-2026-baseline)*):
 
 ### 1. Deriving Class 1 share (~16%)
 * If you submit a **pure spectral library search** (only predicting matches from `train.parquet` with zero database fallback), the public leaderboard score lands at **0.151**.
 * On a rigorously held-out simulation of Class 1 (molecules that *are* in the library, tested across different instruments/libraries), modern spectral entropy similarity achieves an **MRR@25 of ~0.92 – 0.93**.
 * Because Class 2 and Class 3 contribute exactly **0.00** to a library-only submission, the expected score is simply:
   $$\text{Score} = f_1 \times \text{MRR}_1$$
   $$0.151 \approx f_1 \times 0.93 \implies \mathbf{f_1 \approx 16.2\%}$$
 
### 2. Deriving Class 2 share (~45%)

1. Adding COCONUT retrieval and mass-shifted analog propagation increases the LB from 0.151 → 0.245.
2. On a held-out Class 2 simulation, analog propagation achieves ~0.521 MRR@25, while COCONUT 2.0 covers ~99.6% of the in-domain plant natural products in `enveda-np-examples`.
3. Using the estimated Class 2 contribution:

   `0.094 ≈ f2 × 0.996 × 0.521`

   gives `f2 ≈ 18%`, so the ~45% estimate depends on the broader calibration/assumptions in @prvsiyan’s analysis rather than this equation alone.

### 3. Class 3 (~39%)

The remaining ~39% is attributed to genuinely novel compounds that are absent from standard natural-product databases and therefore require approaches such as de novo generation or structural assembly.



---     comment by Adarsh (2026-09-16, votes {'canUpvote': True}):
Oh, okay, this is public LB-probed. Got it, thanks. Might be a long-shot that this would be hold in the pvt. test set but nevertheless, thanks. This helps


=== TOPIC 741659 | Possible incentive gap in MRR@25: generation can hurt before it helps | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741659 | by Mahou Lettuce (TOPIC) | votes 1 | posted 2026-09-16 | last 2026-09-16
I noticed a potentially important issue when looking at the strongest public retrieval baselines.

At first glance, Class 3 naturally suggests adding a de novo generator: generate novel structures, merge them with database candidates, and let a ranker choose among all of them. But under the current MRR@25 metric, this is not necessarily a free improvement. In fact, unless both the generator and the cross-source ranker are already quite strong, adding novel candidates can reduce the expected score.

The reason is simply the shape of MRR:

$$\mathrm{score}(r)=\frac1r.$$

Moving a correct candidate from rank 1 to rank 2 costs 0.5. Moving it from rank 2 to rank 3 costs another 0.167. By contrast, successfully recovering a previously unsolved Class-3 molecule only at rank 5 gains 0.2. So one generated false positive that pushes a confident rank-1 database hit to rank 2 can wipe out the benefit of multiple successful but lower-ranked de novo discoveries.

This matters because the public retrieval baselines are already quite strong on cases where the truth is in the candidate pool. One public notebook (https://www.kaggle.com/code/octaviograu/enveda-molecule-evidence-ranking) reports roughly 0.94 MRR / 0.99 Recall@25 in its Class-1-like validation, and about 0.55 MRR / 0.92 Recall@25 for its learned Class-2-like ranker. When the true structure is removed from the pool, its Class-3-like score is exactly zero—yet this retrieval-only system still obtains a very competitive public leaderboard score.

There is also direct evidence of candidate dilution. Another public baseline (https://www.kaggle.com/code/prvsiyan/analog-propagation-casmi-2026-baseline) reports that expanding its candidate pool with PubChem isomers reduced Class-2 MRR from about 0.52 to 0.35, even though the larger pool should improve raw candidate coverage. The extra near-duplicate decoys hurt ranking more than the additional recall helped. A neural generator would create a similar problem, potentially with an even harder and distribution-shifted set of decoys.

So there seems to be a metric-induced incentive gap: unless a system can reliably detect when retrieval has failed and can calibrate generated candidates against database candidates well enough to avoid disturbing already-correct top ranks, the MRR-optimal strategy may be to protect retrieval performance and effectively give up on much of Class 3, and possibly on the hardest part of Class 2.

This does not mean de novo generation is useless. It suggests that the important problem is not just generation, but safe candidate augmentation: confidence gating, calibrated fusion, or only allowing generated candidates to enter high ranks when there is strong evidence that the database pool is insufficient.

For participants, I think this is worth keeping in mind before simply merging generated structures into an existing candidate pool.

For the organizers, if strong Class-3 performance is a central scientific objective of the challenge, it may also be worth considering whether overall MRR alone fully aligns the leaderboard incentives with that objective. Reporting class-stratified MRR, a macro-average across the three classes, or an additional Class-3 metric could make genuine de novo structure elucidation more directly rewarded.


=== TOPIC 741548 | CASMI 2026 · Interactive Data Explorer | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741548 | by zyvren (TOPIC) | votes 6 | posted 2026-09-15 | last 2026-09-15
Made a data explorer [notebook](https://www.kaggle.com/code/sharif485/casmi-interactive-data-explorer) for getting a feel for the data before modelling. 
- It shows an interactive page with 48 molecules from the training set, where you can click through each structure and compare its spectra across collision energies, adducts and source libraries. 
- You can also change the peak filters and watch the similarity score change, or try a little ranking game that uses the same 1/rank scoring as the competition metric.   

If you're new to this competition(like me) or to mass spectrometry data in general, it's an easy way to see what the data actually looks like before writing any code. It only uses training data with known labels, so it's for exploring, not for predictions. Feedback welcome.
