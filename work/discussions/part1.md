

=== TOPIC 755319 | So tired of fork.. | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755319 | by อธิคม หวังเจริญวงศ์ (TOPIC) | votes 5 | posted 2026-11-03 | last 2026-11-03
If a "forked" notebook can reach a score that lands close in the gold medal zone, what’s the point of even aiming for silver or bronze? I’ve been competing for a year—about 10 competitions so far—and I’ve noticed a strange shift. The number of participants used to range from 1,000 to 2,500; now, it consistently exceeds 4,000. And, frankly, these "forked" notebooks are achieving incredibly high scores. To be blunt: I’m just a university student. I’m here to earn an entry-level medal and gain some valuable experience—not to compete against a swarm of "forks." What do you all think about this? Does anyone else feel the same way I do?

--- comment by dauriel (2026-11-03, votes {'canUpvote': True, 'totalUpvotes': 1}):
I get the frustration, but I'd push back a little on "what's the point." A fork's public score isn't a medal yet, and in this
    competition the gap between the two is bigger than usual.

Two things people forking at .479 may not have checked:

1. The rules on external assets are strict here. The host has said pretrained weights are only allowed when the original training code and the training data are both permitted, and that NIST-derived content is banned outright. Several of the popular forks chain together checkpoints and spectral libraries whose provenance nobody downstream has verified. If one of those pieces fails the host's check, every team that forked it is exposed to the same disqualification, not just the original author.

2. Forks rise and fall together on the private board. A few hundred teams sit on the exact same public score because they are    the same submission. Whatever the private split does to that notebook, it does to all of them at once. The public     leaderboard makes it look like a wall of medals; the private one will treat them as a single entry with a few hundred copies.


--- comment by อธิคม หวังเจริญวงศ์ (2026-11-03, votes {'canUpvote': True}):
I’m fine with sharing, and I even use it myself from time to time. However, at this point, I think there should be some limits—for instance, regarding forks that are blended to artificially inflate scores, or the practice of using the comments section on a fork to recruit people into groups for the purpose of sharing work. I really wish Kaggle would do something about this.


=== TOPIC 755373 | Some concerns about low GM participation and enforcement of the NIST restriction | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755373 | by Zhenyu Zhang (TOPIC) | votes 2 | posted 2026-11-03 | last 2026-11-03
I would like to share a few observations and a concern about this competition.

Established competition GMs seem less visible near the top of the leaderboard than I expected. This made me wonder whether some experienced competitors have reservations about the competition and have chosen not to enter, or not to commit much time to it. I do not know their reasons, but I would be interested to hear their perspectives.

For context, I let codex compare public leaderboard snapshots from CASMI and Google’s Verifiable Quantum Circuit Compilation competition, taken on **November 3 **:

| Observation | CASMI | Google Quantum AI |
|---|---:|---:|
| Ranked teams | 4,639 | 2,129 |
| Teams with a competition GM in the top 20 | 0 | 2 |
| Teams with a competition GM in the top 100 | 0 | 4 |
| Teams with a competition Master or GM in the top 100 | 7 | 14 |
| First publicly visible competition-GM team | Rank 198 | Rank 1 |
| Confirmed competition-GM teams across the field | 30, approximately 0.65% | 15, approximately 0.70% |
| Teams whose members all registered within the past 90 days, top 10 | 3/10 | 0/10 |
| Teams whose members all registered within the past 90 days, top 100 | 13/100 | 16/100 |

These counts use competition-specific tiers, with hidden progression treated as unknown. Both competitions use the same 90-day account-age cutoff.

The difference is mainly where established competitors appear in the rankings. New accounts are not unique to CASMI, and the broader top-100 comparison does not show a higher proportion here.

My other concern is the practical enforceability of the NIST restriction. The [host’s clarification](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330) prohibits NIST and its derivatives, including trained model weights.

Kaggle has previously described its reviews as combining automated checks with manual oversight. I do not know how those checks are distributed across leaderboard positions. But **if some entries outside the prize positions receive less detailed scrutiny of their training-data provenance, could using NIST or a NIST-trained model make it easier to obtain a silver or bronze medal without that prohibited source being identified?**

This is a hypothetical concern; I have not established that NIST would produce a medal-level result or that anyone has used it here.

For a practice challenge without medals, I would be less concerned about the consequences. Here, however, medals and Kaggle progression are at stake. I think that makes the possibility worth discussing, and I wonder whether similar concerns may have influenced some experienced competitors’ willingness to commit to this competition.


=== TOPIC 755039 | A meta-level reading of the private test set | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755039 | by k256.dev (TOPIC) | votes 4 | posted 2026-11-02 | last 2026-11-02
Since Enveda is a company that discovers new natural products in plant extracts and develops them into drugs, it may well be that class 3 molecules are concentrated in the private test set. This is only a guess, and I have no data that confirms it, but it seems like the natural way to read the setup. The fact that the public/private split is 31:69 rather than a round number is one more thing that makes me suspect this.

(The organizers have said both sets contain members of all three classes, so my guess is only about the proportions, not about any class being absent from either set.)

The organizers are 99% unlikely to answer this, either during the competition or after it ends, so please don't ask them about it. Just take it as idle speculation. But if this is actually the case, the leaderboard is going to get seriously shaken up.

If anyone knows of past competitions where the public and private distributions seem to have been made different on purpose, I'd love to hear about them.




=== TOPIC 755089 | Class 3 graph generation: MC isomers are different from Natural Product not because they are unstable (GFN2-xTB) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/755089 | by Toshiko Miyake (TOPIC) | votes None | posted 2026-11-02 | last 2026-11-02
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


| ΔE threshold (kcal/mol) | Generated removed | Registered removed |
|---|---|---|
| > 20 | 17.0% | 15.1% |
| > 50 | 5.3% | 3.9% |


Takeaway. The generated isomers are not particularly unstable, and the correct structure is not the most stable isomer either (around the lower 40% of registered isomers). So (1) does not explain the failure. My guess, not yet tested, is that (2) biosynthetic reachability is what matters.

Cost: about 5.5 h on a Kaggle CPU for 3,689 structures. Caveats: single conformer, gas phase, one validation split.


=== TOPIC 753662 | Question on reproducibility: are public notebooks that rely on datasets without generation code eligible? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753662 | by blaise yonga (TOPIC) | votes -1 | posted 2026-10-28 | last 2026-11-02
hanks for the clarifications on reproducibility. I would like to check one case so teams can plan their final submissions.

Several high-scoring public notebooks attach datasets whose generating code is not published, for example megayak/casmi26-simulated-ranker-rows, prvsiyan/casmi26-ranker-features and dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets.

If a submission uses such a dataset as an input (frozen data, not trained weights), is it eligible for prizes and for the private leaderboard?
Would it be enough to provide, for the winning solution, the training code for the models and the code that generates each dataset, or is a pre-built dataset without its generating code not acceptable at all?
Is the answer the same for datasets derived from simulators (for example ICEBERG or GLACIER outputs) when the simulator weights were trained on MassSpecGym only?
A short reply would help many of us choose between a reproducible pipeline and a public one. Thanks!

--- comment by ONO RYOSUKE (2026-11-02, votes {'totalVotes': -1, 'canUpvote': True}):
Thank you for the clarification on Oct 30. We would like to confirm how it relates to the Oct 27 answer in 745072, because the two seem to point in different directions for some widely reused assets.

1. Weight-only datasets. Does the Oct 30 rule ("pre-built datasets are fine if free, openly accessible, and not built from proprietary data") also cover model weights published by other participants without their training code (for example prvsiyan/casmi26-fp-models-v2 or ahmedberatozer/casmi26-fpnet-full1)? Or does the Oct 27 answer still apply, i.e. such weights are only eligible if the original training code is available?

2. Partially released generation code. On Oct 31, prvsiyan released the original training scripts for fp-models-v2 and the builder for casmi26-ranker-features, while noting that some original input versions and paths no longer exist. In 748882 (Oct 27) you said that if the original author publishes the training/generation code, the same weights can be used without retraining. Is a partial release like this sufficient, or should teams retrain the weights / rebuild the tables themselves with the released code?

3. Pre-built ranker rows. Are prvsiyan/casmi26-ranker-features and megayak/casmi26-simulated-ranker-rows (built from train.parquet and public data, but without complete generation code) eligible under the Oct 30 rule?

A short yes/no per item would help many teams decide what they can safely select as final submissions. Thank you!


--- comment by Marco Pereira (2026-11-02, votes {'canUpvote': True, 'totalUpvotes': 1}):
Thanks David — this answer unblocks a lot, and I want to make sure I read its **scope**
correctly before I rely on it, because I think it distinguishes two things that look similar.

You wrote (msg 3547273, 30 Oct): *"pre-built datasets are fine to use as long as they are
free and openly accessible and they were not trained on or built from proprietary data.
If its found that the models that generate those intermediates were using impermissible
data, then the solutions can be disqualified."*

My reading: **frozen data is fine, subject to the provenance of whatever generated it.**

**The question is whether that covers a dataset whose contents are MODEL WEIGHTS.**

Concretely, two public datasets in the competition's own data listing:

- `prvsiyan/casmi26-fp-models-v2` — contains `fp_*.pt` checkpoint files.
- `ahmedberatozer/casmi26-fpnet-full1` — contains `fpnet_*.pt` checkpoint files.

A team could load one of these, run it forward, and use its outputs as features — the
dataset is public, free, and openly accessible, and the *intermediate features it
produces* are then just data. But the artifact in the dataset is not data: it is
**weights**. And §18(a) plus your own clarification (that a third-party derivative must
have *"the original training code and access to the permitted training data"*) suggests
weights are treated differently from frozen rows.

**So, one question, in one sentence:**

> **Does the "pre-built datasets are fine" answer of 30 Oct extend to a dataset whose
> payload is model weights — where the weights' training code is not included in that
> dataset — or is a weights-only dataset treated as a third-party derivative and
> therefore subject to the training-code requirement?**

A yes/no is genuinely enough, and either answer is useful:

- **If yes** — then a team may use published checkpoints as a component, and the
  question becomes only whether the checkpoint's own training data was permissible.
- **If no** — then a weights-only dataset is a derivative whose recipe must be available,
  and teams should expect to retrain from the permitted `train.parquet` instead.

I am not asking you to bless any particular pipeline — only where the line is, because
§9.b leaves room for remediation "within one week" and knowing the line now is the
difference between remediating and disappearing.

Thanks.

--- comment by David Healey (2026-10-30, votes {'canUpvote': True}):
As any external data, pre-built datasets are fine to use as long as they are free and openly accessible and they were not trained on or built from proprietary data.  If its found that the models that generate those intermediates were using impermissible data, then the solutions can be disqualified.

---   comment by Shishir Adhikari (2026-10-31, votes {'canUpvote': True}):
David, thanks one clarification so teams can plan final selections. Does your  answer also cover datasets that contain model weights (e.g. ahmedberatozer/casmi26-fpnet-full1, prvsiyan/casmi26-fp-models-v2, dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets), or does the 2026-10-16 / 2026-10-26 rule still apply to those, i.e. the original training code and permitted training data must be deliverable? And if a third party has published their training code and data, so the weights can be retrained (not necessarily bit-identically), is a solution that loads those weights compliant?


=== TOPIC 748882 | Consolidated open questions before final selection: reproducibility of official checkpoints, TabPFN / FRIGID, PubChem counts, scorer behaviour (yes/no is enough) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748882 | by WEI ZIHE12 (TOPIC) | votes 4 | posted 2026-10-13 | last 2026-11-02
Hello hosts,

Thank you for the detailed answers so far (748065, 745841, 742991). Below is a consolidated list of points that are still open across several threads, ordered by how much they affect solution design. A short yes/no on each is enough.

**A. Reproducibility and compliance**

1. Officially released checkpoints. You confirmed that the MassSpecGym-trained GLACIER/ICEBERG checkpoints (coleygroup/ms-pred) and DreaMS are fine. For these, is it sufficient for a winning team to deliver the exact released checkpoint, a pointer to the authors' public training code and data, and our own complete fine-tuning and inference code? Or must the team also re-run the pretraining itself? For DreaMS, does the approval refer to the self-supervised backbone (ssl_model.ckpt)?

2. Retraining a shared architecture. Following 748065 (1): if a team retrains a participant-shared model architecture itself on allowed data, with code it delivers, and its two selected submissions use only those retrained weights, is that sufficient? And can you confirm that the compliance review covers only the two selected submissions?

**B. Specific models and data**

3. TabPFN. Is TabPFN v2 (Prior Labs License: Apache 2.0 with an attribution requirement; pretrained on synthetic tabular tasks only) eligible as a ranking component? Separately, are TabPFN 2.5 and later eligible, given that their weights carry a non-commercial license?

4. FRIGID (746430, still open). Can the official FRIGID checkpoints on Zenodo (record 19685145, CC BY-NC 4.0; diffusion decoder plus MIST encoders) be used as released, or must they be retrained with the Apache-2.0 code on allowed data?

5. PubChem-derived counts and natural-product databases. Does the PubChem approval (741857) also cover public CID-PMID, CID-Patent and CID-SID counts used as ranking priors, not only structure subsets? Are LOTUS and NPAtlas fine as structure sources under their own open licenses, without separate approval by name?

**C. Data and scoring**

6. Scorer behaviour (748029, still open). Under first-match MRR, appending valid, distinct guesses after an unchanged rank-1 guess should never lower a row's score. Is that guaranteed in the live scorer, or are there row-level timeouts, limits or validation steps that could make a longer list score lower?

7. Electron-mass correction (746954). Was the correction applied to the hidden test also applied to train.parquet and to the public Enveda-180 Zenodo release, or only to the rerun test? Which ion modes and fields were affected, so that teams do not apply it twice?

8. Public/private split. Without disclosing class proportions: is the 31% / 69% public/private split stratified in any way, for example by novelty class?

Thank you!

--- comment by LeeDongHyuk (2026-10-24, votes {'canUpvote': True}):
Hi @mariekillian, adding to the question above, since it affects how many teams prepare their final selections (most top public notebooks load the same participant-shared FPNet / ranker artifacts). A yes/no per item is enough:

1. If a team's two selected submissions contain third-party weights or intermediates whose original training/generation code is not available at the end of the competition, does that cost only prize eligibility, or can the team also lose its final leaderboard position and medal?
2. Is it sufficient that the original author has published the training/generation code (for example as a public Kaggle notebook), even if the team did not re-run it and re-trained weights would not be bit-identical (seeds / GPU nondeterminism)?
3. Does the "code that generates the intermediates" requirement (751373) also cover candidate tables built from approved sources (e.g. COCONUT / PubChem candidate pools shipped as public datasets)?
4. If teams are removed after the final compliance check, will the final private leaderboard be re-ranked, so that the remaining teams move up and medals are recomputed accordingly?

Thank you!

---   comment by Marie Killian (2026-10-27, votes {'canUpvote': True}):
1. We reserve the right to remove submissions that are not reproducible from the leaderboard, regardless of ranking, which would affect the final leaderboard and medal eligibility.
2. Yes, that is sufficient.
3. If the candidate tables are modified in any way from the original download, you should provide code to document the steps taken.
4. Yes, the leaderboard would be updated accordingly.

--- comment by Jusamonix (2026-10-14, votes {'canUpvote': True}):
Hi Marie or David,

Thank you for the clarifications in 748065, 748882 and 745615. Four short follow-ups for teams that are NOT claiming a prize (leaderboard and medals only). A yes/no per item is enough.

1. Reproducibility and medals. 748065 (1) and 748882 (A-2) say a winning solution must be reproducible, so third-party weights need the original training code and permitted training data. For a team that does not claim a prize, will its final leaderboard position or medal be affected if a selected submission uses third-party weights whose training code is not public?

2. Scope of the final check. Does the compliance check cover only the two selected submissions (as you indicated in 748065 (3)), or all submissions? If only the selected ones, can non-selected submissions affect a team's standing?

3. Fine-tuned DreaMS. Is a model fine-tuned on train.parquet from the self-supervised DreaMS backbone (ssl_model.ckpt, pretrained on GeMS/MassIVE only) covered by the approval in 748882 (A-1), even if the participant who shared it has not published the fine-tuning code?

4. Code inside Datasets. Does Foundational Rule 6.b (public code sharing) also apply to code files inside a public Kaggle Dataset whose licence field says "Other"?

Thank you!

---   comment by Marie Killian (2026-10-14, votes {'canUpvote': True}):
Hi @jusaburohtohyama ! Thank you for asking for clarification.

1. Third party weights that cannot be reproduced with the original training code and permitted training data are not allowed. All solutions must be reproducible to ensure fairness. We reserve the right to check all submissions and potentially remove from the competition those that do not abide by this rule.
2. We reserve the right to check any and all submissions. 
3. No, a team cannot use the fine-tuned weights unless they can provide the original training code and access to the permitted data needed to reproduce them. 
4. Use of public competition datasets and code shared by other competitors (including code files inside public Kaggle Datasets) is allowed, provided they come from permissible sources and comply with applicable licensing requirements. For pretrained model weights, the original training code and access to the permitted training data needed to reproduce them must also be available.

---     comment by Jusamonix (2026-10-17, votes {'canUpvote': True}):
Hi @mariekillian,

Thank you for the clear answers. Three short follow-ups on how this will be applied at the end of the competition:

1. If both of a team's two selected final submissions are reproducible, can the team's earlier, non-selected submissions that used non-reproducible weights still lead to the team being removed?

2. If one selected submission is reproducible and the other is not, would only the non-compliant submission be disregarded, or would the whole team be removed?

3. If the author of shared weights later publishes the original training code (trained only on permitted data), would those weights then be allowed?

Thank you!

---     comment by Marie Killian (2026-10-21, votes {'canUpvote': True}):
Hi @jusaburohtohyama! Hope these answers help:
1, 2. At this point in the competition, prior submissions that are not fully reproducible will not be eligible to win but will not disqualify your future submissions, provided those submissions are fully reproducible and eligible. However we reserve the right to check any and all submissions. If there is evidence that a team is knowingly using ineligible data and/or weights on unselected submissions, this may impact their eligibility.
3. If the original training code and permissible training data is available for full reproducibility by the end of the competition, yes, those weights would be allowed.

---     comment by Jusamonix (2026-10-23, votes {'totalVotes': -1, 'canUpvote': True}):
Hi @mariekillian,

Thank you for the clarification. 

One follow-up: if a team's two final selected submissions are not fully reproducible, does this affect only prize eligibility, or also the team's final leaderboard ranking and medals?

---     comment by Marie Killian (2026-10-27, votes {'canUpvote': True}):
We reserve the right to remove submissions that are not reproducible from the leaderboard, regardless of ranking, which would affect the final leaderboard and medal eligibility.

--- comment by Marie Killian (2026-10-13, votes {'canUpvote': True}):
Thank you for asking for clarification! Here are answers to your questions:

A. Reproducibility and compliance
1. For the approved MassSpecGym, GLACIER/ICEBERG, and DreaMS checkpoints, it is sufficient to deliver the released checkpoint, a reference to the authors’ original training code and permitted training data, and your own complete fine-tuning and inference code because this provides the full resources to reproduce the weights if necessary. You do not need to re-run the pretraining. 
For DreaMS, the approval includes the self-supervised backbone provided the weights are not derived from NIST or other prohibited data.
2. Yes, retraining a participant-shared model architecture on permitted data and providing the training code is sufficient. Alternatively, existing third-party weights may be used if the original training code and permitted training data needed to reproduce them are provided.
Please note that we reserve the right to check any and all submissions.

B. Specific models and data
1. Yes, weights from TabPFN v2 and TabPFN 2.5 and later are eligible under their non-commercial licenses provided you include a reference to the authors’ original training code and permitted training data.
2. Yes, the official FRIGID checkpoints are allowed with a reference to the authors’ public training code and data.
3. Yes, the PubChem approval extends to publicly available CID-PMID, CID-Patent, and CID-SID counts used as ranking features, subject to any applicable source  licensing requirements. LOTUS and NPAtlas are also acceptable as structure sources under their respective open licenses.

C. Data and scoring
1. The live scorer uses first-match MRR and is identical to the published scorer (casmi-mean-reciprocal-rank v13). Adding valid, distinct guesses after an unchanged rank-1 guess will not lower that row’s MRR score, provided the submission passes validation and is scored successfully.
2. The electron-mass correction was applied only to the hidden test set (not the Enveda-180 data in train.parquet or the Enveda-180 Zenodo release). To apply the same correction to those datasets, subtract 0.000548 Da from positive-mode m/z values. 
3. We are not revealing details of the public/private split, but participants should expect members of all three classes in both sets.

---   comment by WEI ZIHE12 (2026-10-14, votes {'canUpvote': True}):
Many thanks!!!

---   comment by WEI ZIHE12 (2026-10-14, votes {'canUpvote': True}):
Follow-up on the PubChem counts approval in this thread. Thank you for confirming that CID-PMID, CID-Patent and CID-SID counts are allowed as ranking features. To make sure we stay within "applicable source licensing requirements": the CID-PMID and CID-Patent files aggregate links from several upstream sources (PubChem depositors, MeSH, publishers, Google Patents under CC BY 4.0, and other depositors whose terms are not stated individually). We plan to use only per-compound counts (the number of linked PMIDs or patents per CID), computed once from the public PubChem FTP files, and to include only a table of these counts in a private Kaggle dataset read by our notebook. The table would contain no PMIDs, no patent numbers and no article or patent content, and our write-up would credit PubChem/NCBI and Google Patents. Is this acceptable for prize eligibility, or should we restrict the counts to particular link sources?

---     comment by Marie Killian (2026-10-14, votes {'canUpvote': True}):
Per compound counts calculated from publicly available PubChem data are permitted. Any information gathered by following references in PubChem would depend on the licensing of that particular source.

---     comment by None (2026-10-15, votes {}):


---     comment by WEI ZIHE12 (2026-10-15, votes {'canUpvote': True}):
Thank you!!!

---   comment by WEI ZIHE12 (2026-10-14, votes {'canUpvote': True}):
Also, are public leaderboard scores rounded or truncated to three decimals?

---   comment by WEI ZIHE12 (2026-10-30, votes {'canUpvote': True}):
Hi, thank you again for the clarifications in this thread. A few more questions:

1. Test-time adaptation. R-3544964 (thread 752297) allows automated, unsupervised processing across test spectra at inference time. Does this also cover updating embeddings or model weights at inference time using only the test spectra themselves, with no labels and no external information about the test set?

2. Final selections. We have the same question as thread 753502, which has no answer yet: if only one of a team's two selected submissions is reproducible, is the team ranked by its best compliant selection, or is the whole entry removed?

3. BMDMS-NP. BMDMS-NP is a public MS/MS library of 2,739 commercially available plant natural products, about 289,000 spectra (https://github.com/chalbori/bmdms-np ; Phytochemistry 2020, https://doi.org/10.1016/j.phytochem.2020.112427). The repository's code is AGPL-3.0, but no licence is stated for the spectral data. May it be used as external training or reference data, with citation?

4. Retraining with another competitor's public training code. Another competitor has published MIT-licensed training code as a public Kaggle Dataset. If we retrain all weights ourselves with that code, run only on permitted data, keep the complete training logs, seeds and configs, and publish our modified version of the code with the original MIT notice, does this satisfy R-3538174 ("the training code actually used") and R-3545813 ("retrain equivalent models with your own published code and permitted data")?

Thank you!

--- comment by None (2026-11-02, votes {}):



=== TOPIC 754732 | Is EnvedaDark allowed as external data? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/754732 | by pavan rajr (TOPIC) | votes None | posted 2026-11-01 | last 2026-11-01
Hi, a question about external data.

Enveda has published EnvedaDark, a set of natural products described as absent from structure databases. Would using it be allowed under the competition’s external-data rules, either:

for validation only (measuring our pipeline offline, not submitted inside the notebook), or
for training models used in the submission?

If the answer depends on whether any of its molecules appear in the hidden test set, we’d prefer to avoid it entirely, so a simple “allowed / not allowed” for each case would be very helpful.

Thanks!

--- comment by pavan rajr (2026-11-01, votes {'totalVotes': -1, 'canUpvote': True}):
Hi, following the ruling that model weights without published training code may be removed from the leaderboard, could you clarify how it applies to a few common cases? A yes/no for each would be very helpful:

Official pretrained checkpoints from papers with public code, e.g. DreaMS, or ICEBERG/GLACIER trained on MassSpecGym. Allowed as-is?
Community Kaggle datasets containing model weights (fingerprint networks, rankers) where the author has not published the training script. Not allowed unless the training code is published?
Weights trained by a team on derived data, e.g. a ranker trained on simulated candidate rows, where the code that generated those rows is unpublished. Does the data-generation code also need to be published, or only the training script?
Candidate tables built from public databases (PubChem, COCONUT, ChEBI, LIPID MAPS) without a published build script. Do these need reproducible build code, or only the model weights?
Timing: must the training code be public before the final submission deadline, or is it enough that winners provide it with their winner’s package?

Many public notebooks depend on shared asset bundles, so a clear answer would help everyone plan final submissions. Thanks!


=== TOPIC 745134 | ICEBERG PubChem atlas (predicted spectra from a NIST'23-trained model) — usable as a spectral library? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745134 | by Zihao Ou (TOPIC) | votes None | posted 2026-10-02 | last 2026-11-01
The MIT Coley group's ICEBERG atlas (iceberg-ms.mit.edu) offers downloadable predicted MS/MS spectra for 91,424,208 PubChem structures. The page states "All NIST'23 structures are excluded to avoid license conflict", and the ms-pred README distributes the NIST'23-trained ICEBERG weights only on proof of a NIST licence, while the MassSpecGym-trained weights are open. The atlas page states no data licence. Two readings: (a) the atlas spectra are model outputs publicly offered by the authors, so a solution may use them as an in-silico library, as with CFM-ID/ISDB (thread 743774); (b) outputs of NIST-trained weights fall under "any solution using or trained on NIST" (thread 744470) and are ineligible. Which reading applies to atlas-predicted spectra used only as library entries?

--- comment by QuantQT (2026-11-01, votes {'canUpvote': True}):
Thanks for confirming that the ICEBERG PubChem atlas is permitted. Does that still hold under the Oct 30 guidance in topic 753662, that solutions can be disqualified if the models generating pre-built intermediates used impermissible data? The question that opened this thread describes the atlas as generated with NIST’23-trained weights. Or is the atlas an explicit exception? An answer would help teams plan their final selections. Thank you  

--- comment by VUMANIAcom (2026-10-17, votes {'canUpvote': True}):
Hi Marie / David, thank you for the 10-14 and 10-16 answers on the ICEBERG PubChem atlas. One last compliance point for a prize-eligible solution:

The atlas spectra come from NIST'23-trained ICEBERG weights that are not public (the ms-pred README releases them only on proof of a NIST licence). The atlas page states no data licence and excludes NIST'23 structures.

1. May a solution ship, as a private Kaggle dataset attached to the notebook, precomputed atlas predictions for the candidate structures it can reach (the pool/candidate universe), together with the script that queries iceberg-ms.mit.edu (WebDAV / query_smiles) to rebuild them? Is that "generation code + access to permitted data" for the reproducibility rule, even though the generating weights are NIST-trained and cannot be retrained by a reviewer?
2. Would a much smaller artifact be acceptable: only the atlas MEMBERSHIP list (InChIKey-14 of the structures in the atlas, no spectra), used as a candidate feature?
3. Or must atlas-like spectra be regenerated inside the notebook with the public MassSpecGym ICEBERG weights?
A yes/no for each is enough. Thanks!

---   comment by Marie Killian (2026-10-28, votes {'canUpvote': True}):
1. Yes, the atlas spectra are model outputs publicly offered by the authors and can be used. You may include these predictions in a private Kaggle Dataset, provided you include the code used to retrieve and process them.
2. Yes, the membership list can be used.
3. No, that is not necessary.

--- comment by Young Uk Song (2026-10-15, votes {'canUpvote': True}):
Thank you for the clear answer on this topic. One follow-up, so that a prize-eligible solution can comply when it is shipped: the atlas page states no data licence. If a solution uses atlas spectra as library entries, may it include only the subset it uses (the predicted spectra of its candidate structures) as a private Kaggle dataset attached to the submission notebook, as described in topic 749209 for PubChem data? Or should such spectra instead be regenerated within the solution with the public MassSpecGym-trained ICEBERG weights?

---   comment by Marie Killian (2026-10-16, votes {'canUpvote': True}):
It should be fine to provide the notebook with only the predicted spectra as a dataset, but include the code used to generate those spectra. You don't need to regenerate them within the notebook, but we do require that you provide sufficient documentation for reproducibility (training code and access to permitted data) . 

--- comment by Marie Killian (2026-10-14, votes {'canUpvote': True}):
The first reading applies. The atlas spectra are model outputs publicly offered by the authors and can be used. 

---   comment by WEI ZIHE12 (2026-10-30, votes {'canUpvote': True}):
Follow-up to your answer in this thread (2026-10-28): may the ICEBERG PubChem atlas spectra also be used as training data or as a teacher for our own models (for example, to train or distill our own spectrum predictor or spectrum encoder), provided we include the code used to retrieve and process them? Or would a model trained on these predictions count as a NIST-derived model under the 2026-10-17 clarification?


=== TOPIC 753900 | Request: generation code for a few widely reused public assets (prize eligibility) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753900 | by Gustavo Mota (TOPIC) | votes 3 | posted 2026-10-29 | last 2026-10-31
Hi all,

Most top public notebooks are built on the same shared assets, and the host has said that weights and intermediates need public generation code to be prize eligible (748065, 748882, 749397, 745072). Topics 753662 and 753775 asked about some of these and are still open. To help everyone who reuses these assets, could the authors share the code that produced the items below, if it is available?

1. @megayak, casmi26-simulated-ranker-rows: the code that generates sim_rank_rows_nofp.npz.
2. @prvsiyan, casmi26-ranker-features: the code that produces the fingerprint caches used by make_ranker3.py (the 12 fingerprint columns of rank_train.npz), and the input data versions used for casmi26-fp-models-v2.
3. @ahmedberatozer, casmi26-pubchem-tier: the build script for pc_mass / pc_off / pc_smiles (CID-SMILES filter, stereo removal, element and mass range, source download date).
4. @dmitriigluzdov, casmi26-natural-product-knowledge-table: the harmonisation code for the 751 external MassBank / MoNA / GNPS spectra.

Thank you for publishing these assets; much of the public leaderboard is built on them. If any of this is already public and I missed it, a link would be great.

--- comment by Shishir Adhikari (2026-10-31, votes {'canUpvote': True}):
Following up on your 2026-10-30 answer here, one clarification so teams can plan final selections.

Does "pre-built datasets are fine to use as long as they are free and openly accessible and they were not trained on or built
from proprietary data" also cover datasets that contain model weights — e.g. ahmedberatozer/casmi26-fpnet-full1,
prvsiyan/casmi26-fp-models-v2, dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets — or does the 2026-10-16 / 2026-10-26
rule still apply to those, i.e. the original training code and permitted training data must be deliverable?

And if a third party has published their training code and permitted data, so the weights can be retrained (not necessarily
bit-identically), is a solution that loads those weights compliant?

A one-line yes/no is enough — it decides whether teams build on those assets or must retrain everything themselves. Thank you.


=== TOPIC 754610 | Clarification on permitted external resources for final submissions | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/754610 | by blaise yonga (TOPIC) | votes -1 | posted 2026-10-31 | last 2026-10-31
Hello organizers. Could you please clarify the following for final-submission eligibility?

    Is a model fine-tuned from an officially released checkpoint (for example a DreaMS-derived model) permitted, when the checkpoint's own pretraining data is not fully documented?
    Are public datasets permitted that contain training rows or features produced by a participant's own simulation code, when that code is not published?
    Must a final submission be reproducible end-to-end from the competition data and openly documented resources?
    Could a score relying on such artifacts be removed retroactively, and if so, on what basis?

Could you please confirm before the final-submission deadline, so participants can still adjust their selections? Thank you.


=== TOPIC 754574 | External data declaration — Zenodo 20042904, COCONUT, PubChem popularity prior | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/754574 | by Stefan Dinu (TOPIC) | votes -3 | posted 2026-10-31 | last 2026-10-31
Declaring the external data used in our submissions, per the clarification on permitted external sources.

1. Harmonized GNPS + MassSpecGym MS/MS spectra (top128 release)
   Zenodo: https://zenodo.org/records/20042904
   DOI: 10.5281/zenodo.20042904 (v3) · concept DOI: 10.5281/zenodo.20036407
   Author: Cappelletti, Luca
   License: CC BY 4.0
   443,905 spectra / 45,007 unique canonical SMILES, from GNPS ALL_GNPS.mgf and MassSpecGym.
   We use a subset of 184,633 spectra covering 38,288 structures.
   File identity verified by md5 against the record (e2b792e384a9c9f577b17daad6c4247d).

2. COCONUT (open natural products database), used as a candidate structure source.

3. CASMI26 PubChem Popularity Prior — public Kaggle dataset by Dmitrii Gluzdov
   https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-pubchem-popularity-prior
   Used for PubChem documentation counts and depositor-group flags. The dataset
   publishes the scripts that build it (build_*.py, TECHNICAL_NOTES.md, manifests
   with source checksums), so the "code that generates the intermediates"
   requirement is met.

All three are openly licensed, free, and equally accessible to all participants.
No NIST data, and no proprietary or access-restricted sources, are used anywhere
in our pipeline.

Happy to provide further detail if the hosts need it.


=== TOPIC 754140 | A picture book of the training data: browse molecules in 2D/3D and compare real spectra | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/754140 | by nori8774 (TOPIC) | votes 6 | posted 2026-10-30 | last 2026-10-30
Hi all,

I made a small notebook for getting a feel for what is actually inside `train.parquet`:
**https://www.kaggle.com/code/norimasayamamoto/casmi26-training-molecule-explorer**

It shows training data only (the hidden test set is not visible, and the dummy `test.parquet` is not used). Only RDKit and 3Dmol.js are used, and no external data.

**What you can see**
- A searchable catalog of training molecules: 2D structure, formula, exact mass, SMILES, number of spectra, which libraries / adducts / instruments they come from, and a rotatable 3D view. All `enveda-np-examples` structures are included, plus a random sample from every other library.
- Try typing `C15H10O5` into the search box: four isomers with exactly the same formula and mass (an anthraquinone, a flavone, an aurone and an isoflavone) appear side by side. Telling molecules like these apart is a big part of this competition.

![Screenshot 1: shot1a_catalog_search](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F17932193%2F425e2370b1819fc9b4260cbc7d83af8f%2Fshot1_catalog_search.png?generation=1793368488570255&alt=media)

- Press “View in 3D” on any card to see a rotatable 3D structure of the molecule (drag to rotate, scroll to zoom).
![Screenshot 1: shot1b_3d_view](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F17932193%2Fbbed748a692f1ac753dad69c91bf8678%2Fshot1b_3d_view.png?generation=1793368654013397&alt=media)
- Three mirror plots of real spectra: the same molecule in two libraries (timsTOF vs Orbitrap), two isomers with the same formula, and the same molecule at two collision energies.

![Screenshot 2: shot2_spectra_mirror.png](https://www.googleapis.com/download/storage/v1/b/kaggle-forum-message-attachments/o/inbox%2F17932193%2F18f879c557430d3aad7674bd8827775d%2Fshot2_spectra_mirror.png?generation=1793368564116661&alt=media)

**How to use it**
1. Open the notebook and scroll to the catalog. Type a formula, a SMILES fragment or an InChIKey14 into the search box, or pick a library from the menu. Press "View in 3D" on a card (drag to rotate, scroll to zoom).
2. Want a different slice? Fork it and edit the settings cell: `FORMULA_FILTER = "C15H10O5"` keeps only isomers of that formula; there are also `LIBRARIES`, `MASS_RANGE` and `N_PER_LIBRARY`.
3. Prefer a browser tab? Download `molecule_catalog.html` from the notebook output. It works offline, except that the 3D view needs to load 3Dmol.js from the web.

The 3D views are illustrations only: one RDKit conformer per molecule. The scoring ignores stereochemistry (it compares the first 14 characters of the InChIKey after tautomer normalization), so one conformer is enough to look at.

Feedback and ideas for more views are welcome. If you find it useful, an upvote helps others find it.


=== TOPIC 754292 | Clarification: pre-built ranker datasets without generation code (prvsiyan/ranker-features, megayak/simulated-ranker-rows) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/754292 | by blaise yonga (TOPIC) | votes -1 | posted 2026-10-30 | last 2026-10-30
Hi David,

Thank you for your earlier answer on pre-built datasets. I would like to check two specific cases, since the general rule leaves the outcome depending on how each dataset was produced.

Our best public notebook (LB 0.477) is an unmodified copy of a public notebook. It mounts dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets, which contains byte-identical copies of these two datasets:

prvsiyan/casmi26-ranker-features (one file, training features for a candidate ranker, CC-BY-NC-SA-4.0)
megayak/casmi26-simulated-ranker-rows (simulated ranker training rows, CC0-1.0)
We could not find the code that generated either dataset, nor a statement of which models and training data produced them. Three questions:

Are notebooks that rely on these two datasets eligible for the private leaderboard and for prizes, if the authors cannot supply the generation code?
If the authors can document the data they used (competition train.parquet only, or MassSpecGym, PubChem and other open sources), does that document alone satisfy the "code and permitted data" requirement?
If a dataset cannot be traced, is the expected outcome removal from the leaderboard, or only ineligibility for prizes?
For reference, we confirmed that the other components we use are covered by your earlier answers: ICEBERG and GLACIER (MassSpecGym weights), COCONUT, PubChem subsets, and a spectrum model trained from scratch on train.parquet with its training code.

Thanks for your time.


=== TOPIC 753724 | 🔥 Massive Pre-training Dataset for CASMI26 | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753724 | by Rishav Yadav (TOPIC) | votes 16 | posted 2026-10-29 | last 2026-10-29
Hey folks,

Since mass spectra identification in **CASMI 2026** needs a solid candidate database for unknown spectra, I spent time cleaning, desalting, and organizing a reference database of **~1.8 Crore (18M+) chemical structures** so you don't have to spend hours processing raw files from scratch:

* 📦 **Dataset:** [CASMI 2026 Candidate Database](https://www.kaggle.com/datasets/rishavae/casmi-2026-candidate-database)
  * **coconut/**: 460k natural products from COCONUT 2.0.
  * **pubchem/**: Bio-active small molecules (100–1200 Da, 8–75 heavy atoms).
  * **100% deduplicated** on 14-character InChIKey scaffolds.

* 🚀 **Starter Notebook:** [20M+ Candidate Retrieval Baseline](https://www.kaggle.com/code/rishavae/casmi-2026-20m-candidate-retrieval-baseline)
  * Streams all shards in **< 250MB RAM** using Polars.
  * Inverts **all 10 competition adduct mass offsets**.
  * Runs binary search to fetch matching structures in **< 2 milliseconds**.
  * Draws **2D molecular structures with RDKit**.

Hope this saves you time and GPU memory for your training and inference pipelines. 

If this helps your workflow, an **upvote on the dataset and notebook** would mean a lot! 🧪


=== TOPIC 753686 | Loving this challenge so far! | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753686 | by Le Gia Khanh (TOPIC) | votes 3 | posted 2026-10-29 | last 2026-10-29
Hi all,

Just wanted to give a quick shout-out to the organizers. Predicting molecular structures directly from MS/MS spectra is definitely one of the most interesting and unique challenges on Kaggle recently. 

Kudos to the Enveda team for putting together such an inspiring problem and dataset. Having a blast experimenting with this!

Happy kaggling everyone! ✨

--- comment by katie curry (2026-10-29, votes {'canUpvote': True}):
Nice. Im eager to learn more.


=== TOPIC 753775 | Reproducibility: are checkpoints published by other participants (without training code) treated as public pretrained models? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753775 | by Elazar fuchs (TOPIC) | votes None | posted 2026-10-29 | last 2026-10-29
Follow-up to 748065 / 748270: several public notebooks load trained models that other participants published as Kaggle datasets (for example gradient-boosted rankers, fine-tuned fingerprint networks and precomputed feature tables) whose training code and training data have not been published. Are such checkpoints treated like public pretrained models (as the MassSpecGym ICEBERG/GLACIER checkpoints are), so that a team using them is compliant? Or must a team that uses them be able to retrain them from allowed data with code it can deliver? In the second case, is it enough to deliver our own training code and our own retrained weights, even though they are not identical to the public checkpoint?

--- comment by None (2026-10-29, votes {'totalVotes': -1}):



=== TOPIC 752541 | Follow-up on eligibility: do non-reproducible final submissions stay on the private LB / medal ranking? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752541 | by LeeDongHyuk (TOPIC) | votes 3 | posted 2026-10-25 | last 2026-10-28
Thanks for the clarifications in #750612 and #748882 (weights need their original training code; non-reproducible submissions are not eligible to win).

A follow-up on how this is applied to the final leaderboard. A yes/no per item is enough:

1. If a team's selected final submissions use weights or intermediates without available original training/generation code (for example weights shared in public notebooks), will those submissions be removed from the private leaderboard, or only be ineligible for prizes?
2. Will the private leaderboard be re-ranked after the compliance checks, so that medals follow the eligible ranking?
3. Will compliance checks cover all medal-zone teams, or only prize-zone teams?

Thank you!

--- comment by David Healey (2026-10-26, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
We reserve the right to remove submissions that are not reproducible from the leaderboard, regardless of ranking. 

--- comment by PC Jimmmy (2026-10-25, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
As a general practice the compliance checks have only occurred for money winning or I think on a few occasions the gold metals.  

---   comment by greySnow (2026-10-28, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
In LEAP hosts wanted to check all gold medals for eligibility and Kaggle said they can't do it, they can only check prize solutions.
It's so strange every competition different rules 🤣

---     comment by PC Jimmmy (2026-10-28, votes {'totalVotes': 3, 'canUpvote': True, 'totalUpvotes': 3}):
Yes - got to wonder about reserving the right.  I reserve the right to run 100 yards for cold beer on a hot day, but at 80 years old that's probably beyond my capacity.  


=== TOPIC 753400 | Negative result: rule-based biotransformation of spectral analogs recovers few Class 3 molecules | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753400 | by blaise yonga (TOPIC) | votes 2 | posted 2026-10-28 | last 2026-10-28
I tested whether a simple generator can reach Class 3 molecules (structure in no database) and wanted to share the numbers, since the answer is mostly negative.

**Method.** For each molecule, I take the 15 nearest library molecules by spectral similarity (cosine on a spectrum vector, excluding the molecule itself and any tautomer of it). I apply 65 hand-written biotransformation rules (hydroxylation, methylation, glycosylation, hydrogenation and so on, up to 2 steps) and keep products within 10 ppm of the precursor-derived mass. Candidates are scored with the same fingerprint model as the other candidates, with a penalty so they rank below database hits.

**Benchmark.** 248 natural products from the public NP panel, with the true structure removed from the candidate pool, so it can only be found by generation. Sanity check: with the answer absent from all channels the score is exactly 0.

**Results**

| Analogs allowed (max Tanimoto to truth) | Truth generated |
|---|---|
| no limit | 46% |
| <= 0.70 | 32% |
| <= 0.55 | 16.5% |

Even when the truth is generated, it ranks poorly. At a penalty of 20 the Class 3 MRR is 0.080 / 0.056 / 0.030 for the three rows above. The same penalty costs 0.004 to 0.011 MRR on molecules that are in the pool. Gating (generate only when the pool is not confident) cuts that cost but also cuts the gain.

**Net effect.** If 20% of test molecules were Class 3 (a pure guess), the expected gain is between +0.004 and +0.010 MRR. That is below the noise of the public leaderboard, so I am not using it.

**Caveats.** The panel molecules are known natural products with close analogs in train, so these numbers are optimistic for truly novel structures. I do not know the real Class 3 share in the test set.

Has anyone made a generator (FRIGID, DiffMS or other) work on Class 3 with a measurable gain? I would be glad to compare notes on the validation setup.



=== TOPIC 753525 | What is 0.005 MRR worth? Public LB noise with ~125 molecules | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753525 | by Harshit Kumar (TOPIC) | votes 1 | posted 2026-10-28 | last 2026-10-28
With about 125 public molecules, moving one answer from rank 2 to rank 1 is worth 0.5/125 = 0.004 MRR. So the gap between the 0.472 pile and a 0.477 notebook is about one molecule.

Notebook with the leaderboard shape and a small simulation: https://www.kaggle.com/code/harshitsama/casmi-2026-leaderboard-noise-check

Measured from the public leaderboard (4,235 teams, 2026-10-28): 273 teams sit at exactly 0.472, 176 at 0.464, 619 teams are within 0.466-0.4725, and only 16 are above 0.48.

Modelled (assumption, labelled in the notebook; swap in your own out-of-fold ranks): with a per-molecule rank distribution whose mean is about 0.46, the standard error of mean MRR is about 0.04 on 125 molecules and 0.023 on 400. For two pipelines that agree on 85% of molecules, a change with ZERO true gain looks 0.005 better by luck about 40% of the time.

What I take from it: do not trust knob sweeps (w_mid 0.70 vs 0.75) judged only on public; prefer changes you can check offline (candidate recall, rank of the true answer); and keep one diverse final submission, since the other ~275 molecules decide the private board.

If you have out-of-fold rank distributions I would like to compare against my assumed one.


=== TOPIC 753511 | How much of a +0.005 public gain is real? A noise model for a ~125-molecule leaderboard | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753511 | by Akhil nath reddy (TOPIC) | votes 1 | posted 2026-10-28 | last 2026-10-28
With 258 teams tied at 0.472 and many forks separated by 0.002–0.005, I wanted to know what the public board can actually resolve. Below is a small simulation with its assumptions stated, so you can swap in your own.

**Setup.** Public ≈ 125 molecules (31% of ~400), private ≈ 275. Compare two submissions where a share *q* of molecules change between them, each by one rank-1 ↔ rank-2 swap (±0.5). The ~0.016 standard error [Udam Liyanage reported](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743254) corresponds to q ≈ 0.13 here.

**Two submissions with no true difference**

| q | SE public | SE private | P(public ≥ +0.005) | P(\|public\| ≥ 0.010) |
|---|---|---|---|---|
| 0.05 | 0.010 | 0.007 | 0.27 | 0.31 |
| 0.10 | 0.014 | 0.010 | 0.34 | 0.47 |
| 0.20 | 0.020 | 0.013 | 0.38 | 0.62 |

**Winner's curse:** pick the best public score of K variants that all have zero true gain (q = 0.10).

| K variants | Expected public gain of the best | Private gain |
|---|---|---|
| 3 | +0.012 | 0 |
| 7 | +0.019 | 0 |
| 20 | +0.026 | 0 |

**A real gain of +0.005:** the public board shows it as a loss 31% of the time, and the private board 27%.

**What I take from it**

- One public comparison can't separate +0.005 from zero. Even a ±0.010 swing happens by chance in about half of comparisons when 10% of molecules change.
- Picking the best of 7 probes adds about +0.019 of pure noise on public, none of which carries to private.
- Identical submissions get identical private scores, so the 0.472 block will move together. A real gain moves you past that whole block at once.
- A paired offline comparison on 600 held-out molecules has a standard error of ~0.0065, about half the public board's. That's where decisions should be made.

**Caveats.** The rank-change model is crude. Real changes include misses turning into hits (worth up to 1.0), which makes noise larger. Probes from the same pipeline are correlated, so the winner's-curse numbers are an upper bound for very similar variants.

```python
import numpy as np
rng = np.random.default_rng(0)

def paired_diff(n, q, e, size):
    # with prob q a molecule's rank changes by one 1<->2 swap (+/-0.5); e = share improving
    changed = rng.random((size, n)) < q
    up = rng.random((size, n)) < (1 + e) / 2
    return np.where(changed, np.where(up, 0.5, -0.5), 0.0).mean(axis=1)

pub = paired_diff(125, 0.10, 0.0, 200_000)          # public, no true gain
print("SE public:", pub.std(), "P(>= +0.005):", (pub >= 0.005).mean())
best7 = paired_diff(125, 0.10, 0.0, 140_000).reshape(-1, 7).max(axis=1)
print("best of 7, expected public gain:", best7.mean())
```

**A question for you:** on your own validation set, what share of molecules change their top-1 between two of your variants? That *q* sets your noise floor, and I'd like to calibrate this with real numbers. Also, if anyone has pinned down the public split size more precisely, I'll update the tables.


=== TOPIC 753502 | Final selections: how is reproducibility applied if only one of the two selected submissions is reproducible? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753502 | by Elazar fuchs (TOPIC) | votes -1 | posted 2026-10-28 | last 2026-10-28
Hi! A question on the reproducibility rule (thread 748065, "any winning solution needs to be reproducible…"). As we understand it, compliance is checked on the two selected submissions. Suppose a team selects one fully reproducible submission and one that uses public weights which can't be retrained (no training code available), and the second scores higher on the private LB. Is the team ranked by its best compliant selection, or would the whole entry be disqualified? Knowing this helps teams pick their two selections. Thanks!


=== TOPIC 753419 | Question about collision_energy_ev on timsTOF spectra | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753419 | by Ekrem Torun (TOPIC) | votes 1 | posted 2026-10-28 | last 2026-10-28
Hi, quick question about the collision_energy_ev column in the test data. On timsTOF instruments the collision energy is often ramped together with ion mobility during PASEF acquisition. Is the value in this column the actual energy that was applied for that spectrum, or a nominal value from the acquisition method that may stand for a ramp? And when the list has more than one value, does that always mean several acquisitions were merged into one spectrum? Thanks a lot!


=== TOPIC 753363 | Class 3 scores CV LB reflection  | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/753363 | by Ace (TOPIC) | votes None | posted 2026-10-27 | last 2026-10-27
0.0043 class 3 


=== TOPIC 750684 | Database versions and snapshot dates used in CASMI 2026 | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750684 | by Chybgyz (TOPIC) | votes None | posted 2026-10-19 | last 2026-10-27
Hi CASMI 2026 organizers,

Could you please clarify the database versions and reference dates used for this competition?

Training spectral libraries: Which release/version and download date were used for each of the 11 sources listed under ingest_lib in train.parquet? Is there a source manifest with this information?

The three molecule groups: Which database snapshots or cutoff dates were used to distinguish:

structures with publicly available reference MS/MS spectra;

known structures in PubChem or COCONUT without public reference spectra;

novel structures absent from PubChem?

Subsequent updates: Are these categories fixed according to those snapshots, even if a structure or its reference spectra become publicly available later?

I found publication dates for some public releases, but could not identify the exact versions used to prepare the competition data or the reference date for defining these groups.

A table with source name, version, and snapshot/download date would help us make database comparisons reproducible and design appropriate validation sets.

Thank you!

--- comment by Marie Killian (2026-10-27, votes {'canUpvote': True}):
We will not release the information about class categories. Note that these categories were used to describe the test set and in no way impact scores. You are welcome to use more recent updates of the data sources used in train.parquet. 


=== TOPIC 745072 | Prize eligibility: code and weights shared in public Kaggle datasets with an "Other (non-commercial)" licence | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745072 | by gennexuslabsDDM (TOPIC) | votes 8 | posted 2026-10-02 | last 2026-10-27
Hi David and the Enveda team,

  Many public notebooks in this competition run inference code and model weights stored in public Kaggle datasets. Examples are ahmedberatozer/casmi26-v4b-models, 
  -fpnet-full1, -v2-pool, -v3-models, -iceberg and -glacier. Their licence field is "Other". The v4b-models description says the assets are for use "under the 
  (respective) source licenses (non-commercial, with attribution)", because they are derived from the competition training data (CC BY-NC) and COCONUT (CC BY 4.0). The 
  training scripts for the weights are not published.
  
  We have two questions about prize-eligible solutions:
  
  1. Does Foundational Rule 6.b (Public Code Sharing) also cover code that was shared publicly for this competition inside Kaggle datasets? That rule says shared code is 
  deemed licensed under an OSI-approved licence that does not limit commercial use. If it does, a winning solution could include that code and deliver it under the MIT 
  winner licence.
  2. Under rule 2.5.3, can a winning solution use those published pretrained weights as they are? We would deliver our own training and inference code plus references to 
  the public datasets, even though the code used to train the weights is not public.
  
  A short answer would help the many teams building on the public notebooks. Thank you!

--- comment by Mansur Nurmukhambetov (2026-10-11, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Hi @ahmedberatozer , thank you for publishing the casmi26 v4b/v2/fpnet datasets, they made this competition much more accessible. Following David's clarification that train.parquet-derived artefacts are fine to use (above), the one open point for prize eligibility is the code itself: the casmi / fe_v4 package inside these datasets has no licence file, and winners must license their solution MIT. Would you be willing to add an explicit MIT or Apache-2.0 licence for the code (and confirm the weights may be redistributed)? That would let everyone build on your work in prize-eligible solutions. Many thanks!

--- comment by David Healey (2026-10-09, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Hello, thank you for your patience.

1. train.parquet should be considered open source, as it is a compilation of open sourced libraries. (The noncommercial provision on the kaggle data license was intended to cover the test data). So any datasets that are only noncommercial by inheriting from train.parquet are fine to use. As are the large molecule libraries like PubChem and COCONUT that are generally treated as open source, and in general most of the external datasets that are prominently published as open source are fine to use.  Our concerns about data are mostly about the proprietary datasets with very restrictive redistribution licenses, like NIST and the proprietary libraries from the mass spectrometer manufacturers. 

2. Regarding penalties, we retain the option to disqualify any solutions that are not in compliance with the rules. This includes removal from the leaderboard. 

3. I will get back to you when I know more about the compliance check scope, but developing your solutions on the datasets you have mentioned here should be fine. 

--- comment by Mike.X (2026-10-06, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Looks like the organizers aren’t going to do anything about it.

---   comment by nofreewill42 (2026-10-07, votes {'canUpvote': True}):
So it's possible you think that the top 100 will be eliminated and the first without using anything forbidden is 101th, getting 1st price? and then looking for the 2nd who hasnt gone against the rules, then 3rd etc?

---     comment by MarvinTMB (2026-10-09, votes {'canUpvote': True}):
Why do you assume all the top is using forbidden code/data? 

---     comment by gennexuslabsDDM (2026-10-09, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Thanks for stopping by, and congrats on 0.484, that's a seriously impressive lead! Agreed, nobody should assume that. This thread only asks the hosts to clarify 
  ▎ which licenses are prize-eligible, so every team can pick compliant final submissions. Looking forward to learning from your write-up after the competition!
🤣the god is here.

---     comment by sixk_tagged (2026-10-09, votes {'canUpvote': True}):
Well done on the lead, I hope you keep breaking highs <3

--- comment by Asan Ashirov (2026-10-04, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Adding to the questions above: several of these datasets (for example ahmedberatozer/casmi26-v4b-models, casmi26-v2-pool and casmi26-fpnet-full1) contain code together with models and tables derived from train.parquet, which you have confirmed can be open-sourced (threads 742265 and 743236).

1. If an author publicly relicenses such a dataset under MIT, Apache-2.0 or CC0, can it then be used in a prize-eligible solution?
2. For assets that keep a non-commercial licence: does using them only forfeit prize eligibility, or can it also affect leaderboard placement and medals?

Thank you!

--- comment by Truthseeking (2026-10-02, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Hi David, a follow-up on the question above. Several public notebooks use ahmedberatozer/casmi26-v4b-models, -v3-models, -fpnet-full1 and -v2-pool. As far as we can tell they contain models and candidate pools trained or built only on train.parquet and COCONUT (CC BY 4.0), but their description says "non-commercial, with attribution", which seems inherited from the competition data's CC BY-NC licence. Given your earlier answer that models trained on train.parquet are fine for solutions, could you confirm these datasets are acceptable in a prize-eligible solution? Thanks.

--- comment by Mike.X (2026-10-02, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
I also have a few questions below.🤣

>>Public code in Kaggle datasets
Does Foundational Rule 6.b also apply to source code shared publicly through a Kaggle Dataset? If so, is that code treated as commercially usable even when the dataset says “Other” or mentions non-commercial terms?

>>Public pretrained weights
Can prize-winning solutions use publicly available pretrained weights if those weights or their README are subject to non-commercial terms, or must the weights themselves be commercially licensed?

>>Reproducibility requirement
For third-party pretrained checkpoints, is it enough to reproduce the final submission using the published weights, or must winners also be able to reproduce the training process that created those weights?

>>Non-commercial external data
Can a prize-winning solution use a public candidate database licensed CC BY-NC / CC BY-NC-SA, or would that make the solution ineligible even though the dataset is publicly accessible?

--- comment by Truthseeking (2026-10-25, votes {'canUpvote': True}):
Thank you for the clarification that train.parquet-derived datasets are fine to use, and that developing on the datasets named in this thread is acceptable.

One point remains open from the follow-up in thread 742265: for the winner's package (rule 2.8), is it sufficient to cite and link the public v3 dataset (ahmedberatozer/casmi26-v3-models), which includes the model definition and inference code under MIT but does not include the original training loop (no optimizer, no backward pass)?

Specifically: does the winner's package need to include the training script that reproduces the v3 weights, or is the public inference code plus a link to the dataset sufficient?


---   comment by nofreewill42 (2026-10-27, votes {'canUpvote': True}):
I'm pretty sure that for a prize winner the training run needs to be reproducible.

---   comment by Marie Killian (2026-10-27, votes {'canUpvote': True}):
The winner's package would need to include the training script that reproduces the v3 weights. As we have stated, for any weights used, the original training code and access to permitted training data must be available.

--- comment by Truthseeking (2026-10-21, votes {'canUpvote': True}):
In discussion 745072 you wrote: “A team cannot use shared weights without the original training code.” Our solution would use two third-party components whose training code is not published: ahmedberatozer/casmi26-fpnet-full1 (FPNet weights trained on the competition training data) and the feature set in prvsiyan/casmi26-ranker-features. We can provide our own inference and ranking code and cite both datasets, but not the original training code for either. Under your ruling, are these components eligible for a prize-eligible solution? If not, does retraining equivalent models with our own published code and permitted data satisfy the rule?

---   comment by Marie Killian (2026-10-27, votes {'canUpvote': True}):
Without the original training code, these components are not eligible. But if you retrain equivalent models with your own published code and permitted data, that would satisfy the rule.

--- comment by kowero (2026-10-12, votes {'canUpvote': True}):
Hi David and the Enveda team,

Thanks for the clarifications in this thread. Before we choose final submissions, we want to make sure a solution built partly on public competition datasets is prize-eligible. Could you confirm each point (a yes/no per item is enough)?

1. **Third-party model weights trained only on train.parquet.** For example ahmedberatozer/casmi26-fpnet-full1 and the FPNet weights inside casmi26-v4b-models / v3-models. You said datasets derived from train.parquet are fine. Rule 2.8 asks winners to provide code to reproduce the solution. If the original training code for such weights is not public, is it enough that we (a) retrain equivalent weights with our own published training code, or (b) would using the published weights as-is also be acceptable?

2. **Engine code published in public competition datasets without an explicit licence file** (e.g. the `casmi` package in casmi26-v4b-models). Does rule 6.b ("code publicly shared for the competition is deemed OSI-licensed") cover using it in a winning solution, provided we release our full solution under MIT?

3. **Publisher-applied CC BY-NC-SA labels on datasets derived only from train.parquet plus CC0 or CC BY sources** (e.g. prvsiyan/casmi26-ranker-features, prvsiyan/coconut-casmi26-candidates). Our plan is to rebuild these ourselves from the primary sources (COCONUT CC0, NCBI PubChem, train.parquet), so we would not ship the labelled files. Is a rebuilt equivalent fine?

4. **Components we will not use**, for completeness: anything NIST-derived, NPAtlas (CC BY-NC), HMDB data records (spectra or structure rows taken from HMDB as candidates or training examples), and MassBank/MoNA records marked NC/ND. Items 5 and 6 below are separate cases we are unsure about.

5. **FRIGID weights (CC BY-NC).** Topic 746430 asked this and is still open. Are they usable in a prize-eligible solution, or should we treat them as excluded like NIST?

6. **Permissively licensed generative models whose decoder was pretrained on HMDB structures** (e.g. DiffMS, MIT code and weights). Is the HMDB pretraining a problem for eligibility?

If anything above would make a solution ineligible, we would rather know now and rebuild that part.

Thank you!

---   comment by Marie Killian (2026-10-14, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Hi @kowero Thank you for asking for clarification!

1. A winning solution can include third party weights, including those shared by other competitors, only if it provides the original training code and access to the permitted data needed to reproduce them. A team cannot use shared weights without the original training code. Alternatively, teams may retrain equivalent models themselves using permitted data and provide their own training code.
2. Use of public competition datasets and code shared by other competitors is allowed, provided they are derived from permissible sources and comply with applicable licensing requirements. For pretrained model weights, the original training code and access to the permitted training data needed to reproduce them must also be available.
3. Yes.
4. Open datasets with noncommercial provisions are permitted. Datasets that are proprietary, paywalled, or have restrictive licensing terms that prohibit their use or the required redistribution of derived artifacts are not permitted. NPAtlas and HMDB are acceptable. NIST and NIST-derived models or datasets are not permitted except for previously approved sources.
5. The official FRIGID checkpoints are allowed with a reference to the authors’ public training code and data.
6. HMDB is allowed (see 4) so pretraining on HMDB does not cause a problem for eligibility. Please note that winning teams must provide the original training code and access to the permissible training data needed to reproduce the weights used.


--- comment by kenneth uchegbu (2026-10-09, votes {'canUpvote': True}):
please who can help me with the reson why code has been saying submission error for like 4 submissions now? what could possibly be wrong?


---   comment by Shehab Alshehabi (2026-10-09, votes {'canUpvote': True}):
Are you sure you are following the submission format correctly? Have you checked your notebook produces a `submissions.csv` in the correct format?

From the competitions page:
>Fewer than 25 guesses is allowed but there is no penalty for a wrong guess beyond the rank it occupies. A submission is rejected if it is missing the molecule_id or smiles column, is empty, contains nulls in either column, repeats a molecule_id, or gives more than 25 semicolon-separated guesses for any molecule.

That said I had two notebook submissions that were rejected a few days ago that worked fine when I resubmitted.

---     comment by kenneth uchegbu (2026-10-09, votes {'canUpvote': True}):
ok. Thank you very much. i will do that.

--- comment by Gisel Regina Benítez Calvillo (2026-10-09, votes {'canUpvote': True}):
Hi David and the Enveda team, thank you for the clarification in thread 745841 that models trained on train.parquet and redistributed artifacts are fine. Could you please confirm how this applies to ahmedberatozer/casmi26-v4b-models, casmi26-v3-models, casmi26-v2-pool and casmi26-fpnet-full1, whose descriptions still contain a non-commercial source note? It would also help to confirm casmi26-pubchem-tier, which lists its licence as Other and identifies PubChem as its source.

The remaining distinction seems to be code versus data/weights: is the bundled casmi/fe_v4 source code covered by Rule 6.b when shared inside a public Kaggle Dataset, or does Rule 6.c require an explicit OSI-approved software licence from its author? The v4b LICENSE-NOTICE.txt appears specific to DreaMS.

For the Rule 2.8 winner deliverables, are published third-party checkpoints plus a team's own training/inference code and documented dataset references sufficient when the original checkpoint training scripts are unavailable?

Could you also clarify whether compliance is checked only for selected final submissions or for earlier experimental submissions too? This would help teams make compliant final selections while the dataset-specific questions remain open. Thank you.

--- comment by Subhranil Paul (2026-10-07, votes {'canUpvote': True}):
 Hi, thank you for publishing the casmi26 code and datasets. They've been a huge help to many of us in this competition.  

A quick licensing question: the casmi / fe_v4 code inside casmi26-v4b-models (and the related v2/v3 datasets) doesn't seem to include a licence file for the code itself. The LICENSE-NOTICE.txt covers DreaMS, and the dataset's "other / non-commercial" note mentions data and models.

Since the competition rules ask that any open-source code used in a winning solution be under an OSI-approved licence, would you consider adding an explicit code licence, for example MIT or Apache-2.0, to these datasets? That would make it clear for everyone building on your work, and keep teams that use it eligible.

Thanks again for sharing!

--- comment by Jusamonix (2026-10-07, votes {'canUpvote': True}):
Hi David, +1 to the open questions in this thread. Two points that have not been asked yet:

1. **Scope of the compliance review.** Will the end-of-competition check look only at the two submissions a team selects for final scoring, or at every submission the team has made? Many teams use these public datasets for experiments now and plan to replace them before the final selection, so knowing the scope would let them do that safely.
2. **Timing.** Could you share roughly when the broader announcement on leaderboard and medal eligibility you mentioned in 745841 will be posted?

Thank you!


--- comment by Shalini S (2026-10-07, votes {'canUpvote': True}):
Hi David, thank you for the Oct 5 clarification in thread 745841 that train.parquet "can be treated effectively as open-source and any model trained on it is fine, redistributed artifacts are fine."

I'd like to confirm how that applies to the public datasets asked about here: ahmedberatozer/casmi26-v4b-models, -v3-models, -v2-pool and -fpnet-full1. As far as we can tell, they contain models and candidate tables derived only from train.parquet and COCONUT (CC BY 4.0). Their Kaggle licence field is "Other", and the training scripts for some of the weights are not published.

Could a prize-eligible solution use these artifacts as published, treating them like other public pretrained models (as with ICEBERG/GLACIER)? We would deliver our own code, cite the datasets, and identify the components we did not retrain ourselves. Or does the winner obligation to deliver training code mean the submitting team must retrain those weights from train.parquet?

Thank you!


=== TOPIC 752735 | What building an honest retrieval baseline taught me about validating on this task | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752735 | by Pathik Patel (TOPIC) | votes 1 | posted 2026-10-26 | last 2026-10-26
Sharing validation lessons from my retrieval pipeline. Public scores were modest (0.281 to 0.303), but the measurement discipline is the part worth discussing, because my local metric and the leaderboard disagreed three times out of three.

Lesson 1: Build a validation split that can actually be zero. The obvious local metric leaves the true structure in the candidate pool, so it never measures recall. I used an honest-recall split where the target survives in its mass window only if an external database genuinely has it. Under a naive library-search baseline, Class 2 scores exactly 0.0000 by construction. With mass-shifted analog propagation it reached 0.2226 locally, and the full pipeline 0.3448 on that honest split.

Lesson 2: Check that your shortcut detector detects shortcuts. My first spectrum-blind control (swap the peaks for an unrelated molecule, keep the mass window) read a reassuring 0.0000. It was vacuous: candidate coverage under it was 0, so 0.0000 was arithmetically forced. Fixed, the blind floor was 0.0741 on a 36-candidate pool and 0.0348 on a 3,908-candidate pool, against 0.3448 sighted. If your blind control reads 0, check its candidate coverage before trusting it.

Lesson 3: Find out where each molecule is actually lost. A per-molecule failure ledger (seed-0, n=500) broke down as: in no database at all 21.6%, in the window but ranked outside the top 25 14.8%, found but ranked 2 to 25 39.4%, and ranked first already 23.8%. MRR was 0.3448 overall but 0.4420 conditional on the answer being in the window. The biggest recoverable bucket is not what you miss, it is what you retrieve and rank badly.

Lesson 4: The representation was not the bottleneck. I measured how often the true structure shares its entire 2048-bit Morgan vector with a decoy in its own mass window. Only 11.8% of in-window targets had even one bit-identical decoy, median nearest-decoy Tanimoto 0.698. Larger fingerprints were not the answer.

Lesson 5: A channel can look great standalone and vanish in fusion. A fingerprint ranker scored standalone on the full pool at 0.1475 for v1 and 0.1847 for a retrained version, and on dense candidate windows it rose from 0.0964 to 0.1669. Fused with a fixed multiplicative rule, that same channel moved the result from 0.3448 to 0.3465, a paired +0.0017 (t = 0.36). Measure every channel standalone before trusting a fused number.

Lesson 6: Local gains did not predict the leaderboard. Three changes with a clear local delta: the fingerprint ranker was +0.0093 locally (t=2.41) and +0.019 on the leaderboard; a 97M-structure pool expansion was +0.1129 locally (t=8.25) and +0.003 on the leaderboard; a larger ranker with a higher fusion weight was +0.0111 locally (t=1.74) and -0.011 on the leaderboard. One over-delivered, one under-delivered by more than 30x, one flipped sign. I stopped using local significance to decide what to ship.

Happy to go deeper on any of these in the comments.


=== TOPIC 752846 | Why the visible split says 0.99 and the leaderboard says 0.41: twenty negative results from CASMI26, with controls | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752846 | by Marco Pereira (TOPIC) | votes -2 | posted 2026-10-26 | last 2026-10-26
### 9.2 The number that should stop you from optimising on the visible split

A competition ships two splits. If the visible one is drawn from the same rows as the
provided training data, then **a pipeline measured on it is measuring itself.**

We can quantify this, and it is not a small effect.

**The measurement.** We rebuilt one of our own submissions offline — the exact same
payloads, replayed through the exact same fusion code, producing a `submission.csv`
that matched our submitted file in **400 of 400 rows**. We then scored that file
against the answers, which are present in the provided `train.parquet` because the
visible test rows *are* training rows.



=== TOPIC 752297 | Rules question: automated processing across test spectra at inference | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752297 | by Odim David Emeka (TOPIC) | votes 1 | posted 2026-10-24 | last 2026-10-26
Hi David,

A quick rules clarification. Is it permitted for a submission notebook to apply automated, unsupervised processing that uses relationships across the test spectra at inference time? Examples would be clustering test spectra by similarity, or using a confidently identified test molecule to help rank candidates for similar test molecules.

Everything would be fully automated inside the notebook, with no hand labelling and no human prediction (Rule 2.5.b), and no external information about the test set.

A yes/no would be very helpful. Thank you!

--- comment by Marie Killian (2026-10-26, votes {'canUpvote': True}):
Yes, automated, unsupervised processing across test spectra at inference time is allowed.

--- comment by PC Jimmmy (2026-10-24, votes {'canUpvote': True}):
Its always been ok to use test data in fashion you describe, see no reason this would be different.

--- comment by Vitalii Neibauer (2026-10-24, votes {'canUpvote': True}):
+1, a short yes/no here would help many teams plan their final selections. Specifically: is it allowed for a notebook to use, fully automatically and label-free, the similarity between test spectra of different molecule_ids at inference (e.g. letting a confidently identified test molecule inform the ranking of candidates for a spectrally related test molecule)? Thank you!

--- comment by None (2026-10-26, votes {}):



=== TOPIC 751373 | Which third-party pretrained spectrum models are OK? (MS2DeepScore, FIORA, SIRIUS/CSI:FingerID) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751373 | by GEN.CHOVY (TOPIC) | votes 1 | posted 2026-10-21 | last 2026-10-26
Following up on the earlier clarification that any weights need the original training code plus permitted training data, could you confirm how this applies to a few commonly used open models and artifacts?

1. Models trained only on public libraries (GNPS / MassBank / MoNA) with public training code, e.g. MS2DeepScore 2.0 or FIORA-OS: allowed?
2. SIRIUS / CSI:FingerID: the training set isn't fully public and may include NIST, so I assume not allowed?
3. Chemical language / graph models pretrained on PubChem structures only (no spectra), used just as a prior over candidates: allowed?
4. For weights whose training code is public, is it enough to have the code and the permitted data, or does every intermediate file (e.g. a ranker's training table shipped in a public notebook) need to be reproducible bit-for-bit?
5. PubChemLite (a CC BY 4.0 subset of PubChem) as a candidate source, with attribution: fine?

Thanks, just want to make sure we don't build on something that gets disqualified later.

--- comment by David Healey (2026-10-22, votes {'canUpvote': True}):
1.  Models trained only on public libraries: correct, allowed
2. SIRIUS / CSI:FingerID: correct, not allowed
3. Chemical language / graph models correct, allowed
4.  We need the code that generates the intermediates as well
5. Yes PubChem Lite is fine

---   comment by XZXZZX (2026-10-25, votes {'canUpvote': True}):
Thank you for the answer. Two short follow-ups; a yes/no per item is enough.

1. Intermediates (your point 4). Is it sufficient that the code that generates the intermediates (candidate tables, ranker training rows, etc.) and the permitted input data are available so they can be regenerated, or must the shipped intermediate files be reproducible bit-for-bit (for example, when an upstream public source such as COCONUT or PubChem has since released a newer version)?

2. Using relationships across test spectra (thread 752297, which so far has only a participant reply). Is fully automated, label-free use of similarity between test spectra of different molecule_ids at inference time allowed, e.g. letting a confidently identified test molecule inform the ranking of candidates for a spectrally similar one?

Thank you!

---     comment by David Healey (2026-10-26, votes {'canUpvote': True}):
1. yes its sufficient to just make sure the code and permitted data are there; bit for bit reproducibility isn't required where versions are changing. However, we would ask that you provide a version number or download date so that it could be reproducible. 

2. yes its allowed

--- comment by Satwik (2026-10-22, votes {'canUpvote': True}):
I think a general rule to follow based on the hosts' previous comments is that both training data and training code need to be publicly available under a valid license for it to be eligible.

--- comment by GEN.CHOVY (2026-10-21, votes {'canUpvote': True}):
Follow-up question on one specific case: coleygroup released MIST checkpoints on Zenodo (record 23303289) on Oct 20 under MIT, with the training code public. They are trained on MassSpecGym; the "aug" variant additionally uses simulated spectra from GLACIER-MSG. I assume these are allowed on the same basis as the GLACIER/ICEBERG MassSpecGym weights, but wanted to confirm since the augmented one is partly distilled from another model. Thanks!

---   comment by David Healey (2026-10-26, votes {'canUpvote': True}):
yes allowed


=== TOPIC 749397 | Clarification on Section 2.5.a.3: pretrained checkpoints loaded at inference | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749397 | by Truthseeking (TOPIC) | votes None | posted 2026-10-14 | last 2026-10-26
Section 2.5.a.3 states that pretrained models with an incompatible licence do not need an open-source grant when “used to generate your winning solution.”
A candidate solution loads a pretrained model (CC BY-NC 4.0 weights, Apache-2.0 code) at inference time. The submission ships code and inference outputs (candidate lists), not the model weights. Our own code and models trained on train.parquet are MIT-licensed.
Two questions:
Does 2.5.a.3 cover pretrained weights loaded at inference and not redistributed?
Does the answer change if the submission ships only candidate lists produced by the model, rather than the model or its weights?
Please also link any thread where a commercial-use restriction on external components was clarified, if one exists.


--- comment by Marie Killian (2026-10-26, votes {'canUpvote': True}):
Thank you for your patience. 
Section 2.5.a.3 does cover permitted pretrained weights used at inference, provided you provide the original training code and permitted training data. The training code and permitted training data need to be provided if the pretrained weights are used anywhere in your solution (including generating the candidate list). Section 2.5.a.3 does not change the reproducibility requirement.
If you are using candidate lists from another pretrained model, but the model weights themselves were not used to generate those lists, then if the candidate list falls within the regulations for permitted data, that candidate list can be used.
Clarification on permitted external data sources is given in https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330


=== TOPIC 752234 | Looking for MS/MS / structure annotation advisor (MetFrag, SIRIUS, analog ranking). prize-share. Serious only. | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752234 | by Ekrem Torun (TOPIC) | votes -1 | posted 2026-10-24 | last 2026-10-25
Hi, we're a small team competing in Enveda CASMI 2026 (Kaggle).
We need advice on MS/MS structure annotation:

- candidate ranking (analog + MetFrag-style)
- fragmentation logic
- avoiding common pitfalls (ppm, adduct, tautomer)

2–5 hours/week for a few weeks. Prize share.
If interested or can refer someone, please reply.

--- comment by fagbola peter (2026-10-24, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Hi Ekrem, I’m also competing in CASMI 2026 and have an existing candidate-generation and ranking pipeline. I’m interested in whether our teams’ work is complementary. How are you validating generalization, and do you have an independently sourced panel with traceable acquisition history? Happy to discuss roles and a possible merger before exchanging private code.

---   comment by Ekrem Torun (2026-10-25, votes {'canUpvote': True}):
We are looking for a chemist who works primarily with ms spectra.

---     comment by fagbola peter (2026-10-25, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Thanks for clarifying. My work is mainly ML and candidate ranking, so I’m probably not the advisor you need. Best of luck finding an MS/MS chemist.


=== TOPIC 752498 | CASMI26 team recruitment: please read the public Code guide before applying | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752498 | by cosmorin (TOPIC) | votes -2 | posted 2026-10-25 | last 2026-10-25
We are looking for a teammate interested in candidate generation, ranking, cheminformatics or validation.

Please read our public Code guide first:
https://www.kaggle.com/code/cosmorin/casmi26-how-to-reproduce-a-0-465-public-score

This is a dated reproduction guide with pinned upstream sources, input requirements and limitations, not a claim that the short article run performs inference. Please retain the original authors' credits and review the separate input licenses.

If you are interested in joining, apply by replying here after reading the guide. Briefly describe which part you could contribute to and one experiment or validation check you would propose. We are particularly interested in testing generalization beyond the public leaderboard.

We currently have one open team place. We will discuss fit and competition eligibility before any invitation; applying does not guarantee a place.

--- comment by PC Jimmmy (2026-10-25, votes {'totalVotes': -1, 'canUpvote': True}):
You been pretty busy for someone who just joined 6 days ago - good luck on the kaggle adventure.

--- comment by fagbola peter (2026-10-25, votes {'canUpvote': True}):
Hi cosmorin, I have an existing CASMI candidate-generation and ranking project and am interested in exploring whether our approaches complement each other. What part of feature engineering or ranking would you most want a teammate to own? I’m also interested in how you validate generalization beyond the public leaderboard. Happy to discuss team fit.


=== TOPIC 752356 | Three changes on top of the 0.464 base: one lost 0.008, one pair reached 0.465, and what we think is left | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/752356 | by Aryan Awasthi (TOPIC) | votes -1 | posted 2026-10-24 | last 2026-10-24
## TL;DR

We started from the public 0.464 base (dmitriigluzdov's *The Data Behind Spectra to Structures*, credited in our notebooks) and tested three changes on it. Results below. We are sharing the negative result and one bench that we found useful.

| Change on the 0.464 base | Public score |
|---|---|
| none (the base) | 0.464 |
| engine-2 `max_depth` 6 → 7 | **0.456** (−0.008) |
| candidate-level PubChem gate + features-frozen generation | **0.465** (+0.001) |

The last two changes were submitted together, so we can't say which one produced the +0.001.

## Our changes

1. **Depth 7** (two lines). On older bases it had given +0.003 and +0.004. On this base it lost 0.008, so the engine-2 rankers here look already tuned around depth 6.
2. **Candidate-level PubChem gate.** After the ICEBERG/GLACIER re-order, the PubChem candidate at rank 1 can differ from the one whose channel-level S / popularity / margin the promotion gate used. We recompute the gate on the **promoted candidate's own evidence**, thresholds unchanged, and write an audit CSV of which decisions changed.
3. **Features-frozen generation ("genfix").** Engine 1's ranker uses **list-relative features** (ranks, z-scores, gap to best, softmax, formula share), so adding generated candidates re-scores the originals; we measured their top 5 reshuffling in roughly half of molecules. Genfix keeps the original engine-1 run exactly, runs a second wider generation (20 parents, 100 per parent, 500 total), and inserts only structures the first run lacks, on the first run's score scale minus a penalty (δ = 2). The originals cannot be re-scored.

## A bench that sees the problem

On a "thin class-1" bench (class-1 answers keep only 1-5 library spectra), ungated gen20 pushed the correct answer off rank 1 in **18 of 270** molecules (6.7%); genfix did so in **0 of 270**. This is the first bench of ours that sees the failure that cost ungated gen20 −0.010 on the leaderboard. None of our benches is calibrated to the leaderboard, so we use it as a safety check, not a forecast.

## What the field is doing

From dariushafshar's public-chain table (481 versions): the leaders are one lineage. The big repeatable steps (+0.008 each) all came from **giving the ICEBERG/GLACIER simulators evidence on more molecules** (N1A proxies, the N1 challenger). PubChem promotion thresholds bought +0.006 once. Around 20 other tweaks (gate thresholds, a sixth slot, LOTUS and popularity weights) were flat.

## Would we reach gold?

Gold (about 0.471) is roughly one more molecule on the public set, since one molecule at rank 1 is worth about +0.0076. With what we have we expect to fall short. The levers we can see are: (1) forward-model coverage for molecules that still lack ICEBERG/GLACIER scores; (2) retraining the engine-1 ranker with source flags (the real class-3 lever, but 10-40 CPU hours per setting); (3) a neural re-rank inside the top 25. We put our odds of 0.471 this month at **low**.

## Questions

- Has anyone separated the gate fix from other changes on the 0.465?
- Has anyone measured ICEBERG/GLACIER coverage by class?
- Has anyone seen depth 7 help on this base?

Credits: prvsiyan, Ahmed Berat Özer, Igor Zharov, Seyit Kaan Güneş, Dmitrii Gluzdov, Saner Turhaner (sanpier), dariushafshar.


=== TOPIC 751300 | Has anyone managed to improve their Class 3 score? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751300 | by Bull (TOPIC) | votes 8 | posted 2026-10-21 | last 2026-10-23
I've been working on improving my Class 3 score for the past two weeks, but I still haven't managed to get any improvement on the leaderboard.

My methods show improvements on local validation problems I've created from the training data, but those improvements don't translate to the LB at all.

How is everyone else doing with Class 3?

--- comment by Tra Crew (2026-10-23, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
I managed a class 3 lever with consistent tiny leaderboard gains but I am having a little trouble getting any more than +.003-.004 for weeks now..
 I think I may be close to another lever worth a +.007-.010 LB gain , but ive run out of GPU a few days ago -- just when I was really making some progress it seems...if I win, I am totally investing in a Spark or something. 

---   comment by Bull (2026-10-23, votes {'canUpvote': True}):
Are you doing local validation for Class 3? If so, is there a correlation between your local validation scores and the leaderboard scores?

--- comment by Mansur Nurmukhambetov (2026-10-21, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Same here, I have my local / proxy class-3 metrics move, but the LB basically flat for me too. I don’t really trust validation carved from training anymore; feels optimistic vs true novelty (analogs, wrong difficulty). Still chasing recall not rerank tweaks, no clean LB win to report yet.

--- comment by ZavodRobotov (2026-10-23, votes {'canUpvote': True}):
Is there main problem is overfitting or underfitting? Train, validation, and LB datasets are small or big? Is the class balance shifted between CV and LB?

---   comment by Bull (2026-10-23, votes {'canUpvote': True}):
I think my local validation problems are not accurately representative of the Class 3 problems on LB.

---     comment by ZavodRobotov (2026-10-23, votes {'canUpvote': True}):
data balance (or class balance) shift is a very common reason of inconsistency of CV and LB


=== TOPIC 751356 | How do I get validated in this competition? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751356 | by Mark (TOPIC) | votes 2 | posted 2026-10-21 | last 2026-10-23
I have been trying to create something that correlates reasonably well with the LB (leaderboard), but so far, I am only getting a low correlation. My current approach is to train the model on all the data, excluding the "envenda np examples."

--- comment by Tra Crew (2026-10-23, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
I have built a fairly accurate mock scorer by making a hidden test set, holding out from the training data.
Its fairly accurate now after some calibration and tuning, ive been able to prevalidate my submissions score and predict exactly the last 15 or so submission scores.
 Its saved me a few wasted runs and helped me catch countless bugs in my notebook prevalidation gates, try holding out a few hundred molecules from your training data and tune the scoring against your submissions until you are consistently getting really close with your predictions. 

--- comment by Jake (2026-10-22, votes {'canUpvote': True}):
I created a set aside validation subset of the training data and simulated type 1/2/3 molecules from it by masking features from inference.  For example, simulated type2 molecules have their spectra masked from the reference catalog that my inference pipeline uses but the molecule itself is still allowed to be in the catalog.  Simulated type3 molecules get completely masked.

--- comment by Md Mobashir Rahman (2026-10-22, votes {'canUpvote': True}):
Thats a huge problem for me as well.


=== TOPIC 751908 | Certificate of Participation | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751908 | by Vincentius Adisurya Fransisco Antu (TOPIC) | votes None | posted 2026-10-23 | last 2026-10-23
I would like to confirm whether participants will receive a certificate of participation on this competition. Please let me know. Thank you


=== TOPIC 751689 | Looking for fresh ideas. | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751689 | by Ravi Singh (TOPIC) | votes -3 | posted 2026-10-22 | last 2026-10-22
I am currently confused by diminishing returns on fusion/reranking, where is the nextreal signal coming from? Any wild suggestions and ideas are welcome.


--- comment by None (2026-10-22, votes {'totalVotes': -1}):



=== TOPIC 751474 | Training-spectrum provenance and pinned MRR scorer version | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/751474 | by fagbola peter (TOPIC) | votes None | posted 2026-10-21 | last 2026-10-21
I'm evaluating source-independent library matching in the Enveda CASMI 2026 training data. Is there a released or obtainable crosswalk from each training Parquet row — by zero-based row ordinal or another stable identifier — to its original library record/accession and its original acquisition or raw run/scan? For merged or redistributed spectra, could that crosswalk include parent record and acquisition IDs, or explicitly mark lineage as unknown? A source-library label alone can't distinguish a new measurement from a copy of one already represented in another library.

My preserved `train.parquet` has SHA-256 `9423f90ec08b941a9646b535bf0606183e86ff0c5a297978f5a70693d41bcd98`. Does that hash identify the currently distributed training revision? If not, is a row crosswalk available for that earlier revision as well as the current one? A versioned file hash and exact field definitions would let me join the mapping reliably.

Could you also identify the scoring notebook version or `scriptVersionId` currently pinned to this competition, and whether the same version was used for leaderboard scores on 13 October 2026? The Overview links to the public scorer, but its current public revision doesn't establish the competition deployment pin.


=== TOPIC 750252 | Pretrained models whose training data includes CC BY-NC sources (e.g., HMDB) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750252 | by uki (TOPIC) | votes 1 | posted 2026-10-17 | last 2026-10-21
Hi organizers, a quick question on external models. Some public de novo generators (for example DiffMS, MIT weights on Zenodo 15122968, and DualLGD, CC BY 4.0 weights on Zenodo 20281201) were pretrained on structure lists that include HMDB, which is licensed CC BY-NC 4.0. The code is MIT and the weights are free and public. Is using such pretrained weights allowed under the external data and model rules? Thank you!


--- comment by nofreewill42 (2026-10-20, votes {'canUpvote': True}):
If you use that model, will it make your solution also Non-Commercial? If yes then I suspect that you can't use it.

---   comment by Marie Killian (2026-10-21, votes {'canUpvote': True}):
As announced in 750330, we have removed the restriction on noncommercial license open source data.

--- comment by Marie Killian (2026-10-19, votes {'canUpvote': True}):
Yes, these weights are allowed. (In 750330, the rules on external data were clarified and HMDB is allowed.). Just please make sure that, for any weights used, the original training code and access to permitted training data are available for your final solution.


=== TOPIC 750703 | Looking for a Team to Learn and Collaborate | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750703 | by JUNPITO SALIM (TOPIC) | votes None | posted 2026-10-19 | last 2026-10-19
Hi everyone!

I'm a Data Science graduate with experience in Python, machine learning, and deep learning.

I'm new to mass spectrometry and molecular structure prediction, but I'm really interested in learning through this competition.

I'd love to join a team where I can learn, collaborate, and contribute whatever I can.

If anyone has an open spot, I'd be happy to join!

Thanks!


=== TOPIC 750612 | Clarification on pretrained weights and training code | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750612 | by Truthseeking (TOPIC) | votes None | posted 2026-10-19 | last 2026-10-19
Clarification on pretrained weights and training code

Following the discussion on train.parquet and open-source models: does the requirement to provide "original training code and access to permitted training data" apply to models trained exclusively on train.parquet? For example, if a competitor releases weights for an FPNet model trained only on train.parquet but does not release the training script, are those weights eligible for use in a winning solution?

--- comment by Marie Killian (2026-10-19, votes {'canUpvote': True}):
No, the requirement applies to all weights, including competitor released weights trained on train.parquet. You need to have access to the original training code to include weights in your solution.


=== TOPIC 750614 | Question about training code for models trained on train.parquet.  | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750614 | by Truthseeking (TOPIC) | votes None | posted 2026-10-19 | last 2026-10-19
Question about training code for models trained on train.parquet. If a model is trained only on train.parquet and its weights are released without the training script, are those weights eligible for use in a prize-eligible solution?

--- comment by kenneth uchegbu (2026-10-19, votes {'canUpvote': True}):
please does draft session have to be always turned on while working on your notebook on kaggle. I am asking because i always get timed out once it hits the max before the week runs out.


=== TOPIC 750461 | per-compound counts derived from PubChem’s | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750461 | by Oleksandr Bilochenko (TOPIC) | votes None | posted 2026-10-18 | last 2026-10-19
Is it allowed to use per-compound counts derived from PubChem’s public FTP Extras files (number of substance records via CID-SID, number of PubMed references via CID-PMID) as a ranking feature in a prize-eligible solution?

--- comment by Marie Killian (2026-10-19, votes {'canUpvote': True}):
Yes, those are allowed.


=== TOPIC 750401 | Questions About Pretrained Molecular Generators | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750401 | by Zorojuro (TOPIC) | votes None | posted 2026-10-18 | last 2026-10-19
I have a few questions about pretrained molecular generation models:

1. **FRIGID**: Has anyone found the official NGBoost token-length predictor and its feature file? They seem to be missing from the public release.

2. **Formula consistency**:Has anyone found a reliable way to make formula-conditioned generators produce molecules that exactly match the requested formula?

3. **Alternative models**:Does anyone know other pretrained MS/MS-to-structure generators with publicly available weights and reproducible training data (without restricted NIST data)?

Any references or suggestions would be appreciated. Thanks

--- comment by kenneth uchegbu (2026-10-19, votes {'canUpvote': True}):
please, i have a question. Do i always have to put my draft session on everytime i am working on my notebook on Kaggle?



=== TOPIC 749217 | Compliance: is the approved-dataset list exhaustive, and does "trained on NIST" reach models whose training corpus CONTAINS NIST-derived data? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749217 | by Marco Pereira (TOPIC) | votes None | posted 2026-10-14 | last 2026-10-19
Four yes/no questions on dataset compliance, asked narrowly because we can act on one-line answers.

We have read the answers compiled in the 748270 table and the threads it cites (741359, 744338, 744556), and we believe we follow them. Four points remain ambiguous, and each one changes what we may ship.

1. Is the approved list EXHAUSTIVE, or is the rule "anything not NIST-derived is acceptable"? The 748270 table liberates COCONUT, PubChemLite, ChEBI, LIPID MAPS, MassSpecGym, GLACIER/ICEBERG, DreaMS, CFM-ID 4, GNPS/MassBank/MoNA releases, GNPS-NIST14-MATCHES, Enveda-180, PubChem and train.parquet. Is using a collection NOT on that list permitted as long as it is not NIST-derived — or is the list itself the rule?

2. Does "trained on NIST" reach a MODEL whose training corpus merely CONTAINS NIST-derived data? This is the practical version of the question and it is the one that blocks us. A concrete case: DreaMS is MIT-licensed and its code and weights are freely released — but its pre-training corpus, GeMS, redistributes DreaMS_Atlas/nist20_mona_clean_merged_spectra_dreams_hidden_nist20.hdf5, i.e. a NIST20 derivative. Does using DreaMS (a) as released, (b) retrained on a NIST-free corpus, or (c) not at all, follow from your rule? We ask because the answer is not deducible: the model is not NIST-derived, but its training data is.

3. MassSpecGym models specifically. The host note we have (742991) says MassSpecGym and models trained on it are fair game. Does that hold for every checkpoint released on the MassSpecGym Hub, or only for those whose training split excludes any NIST-derived spectra? If some are excluded, is there a list, or a rule we can apply ourselves?

4. Reference spectra released by GNPS/MassBank/MoNA. Most of these libraries are redistributions that aggregate multiple upstream sources. Is the correct procedure to (i) take the release as a whole, (ii) audit the per-record provenance and drop specific records, or (iii) only use an explicitly NIST-free subset? GNPS-NIST14-MATCHES is on the approved list despite the name, so we want to be sure we are not over- or under-reading it.

Our reading, stated so it can be corrected: we will treat any artifact whose own manifest or archive contents show a NIST20/NIST-derived member as excluded, and we will audit provenance from inside the artifact (manifests, hashes, archive listings) rather than from names or documentation. If that rule is stricter than yours, we would rather be told than assume.

A one-line answer to each — or a single "the list is exhaustive; audit per-record" — is all we need. Thank you.

--- comment by Marco Pereira (2026-10-19, votes {'canUpvote': True}):
One procedural question about the Final Submissions, because the rules leave one case open and it changes what we do.

The rules say we may select up to two Final Submissions, and that a Final Submission is the one selected by the user — "or automatically selected by Kaggle in the event not selected by the user." That is clear for the normal case.

What is not clear: if a team selects ONE Final Submission and deliberately leaves the second slot empty, does Kaggle fill that empty slot automatically with the team's next-best scoring submission — or does the team stand judged on the one submission it selected?

Why we ask, concretely. We would rather submit fewer things than be judged on something we did not intend to stand behind. If the empty slot is filled automatically, the safe move is to fill both slots ourselves, even with our weaker candidate. If an empty slot simply means "judged on what I selected", then selecting one is a legitimate choice and we will make it deliberately.

We are asking rather than assuming because the answer is not in the rules, and because both readings are reasonable. One line is enough.

Thank you.

--- comment by Marco Pereira (2026-10-15, votes {'canUpvote': True}):
Follow-up with what we found when we went to check, because it narrows my earlier question to one specific point.

I asked whether a fine-tune of an approved model inherits that model's approval. While waiting, we audited the base model from its own artifacts rather than assuming, and we want to report the result — it is more favourable than our first reading, and it moves the question.

On the base model (DreaMS):

Its training recipe pins a single dataset: pre_train.sh sets --dataset_pth "…/GeMS_A/GeMS_A10.hdf5", and train_argparse.py marks it required.
The NIST20 material lives in a different directory (DreaMS_Atlas/), not in the GeMS_A/ training split — and the authors state it themselves: "a NIST20 spectrum which was masked in the public version of the Atlas due to the NIST20 licensing restrictions."
⇒ Under your criterion — "whether NIST-derived data was used to train the weights" — we find no gradient path from NIST to the base model's weights. (We had earlier flagged the base as excluded because one redistributed listing contains a NIST-derived member. On re-reading your criterion, that was us answering a redistribution question with a training rule. We withdraw it.)
What remains, and it is the only thing left:

We use a fine-tune of DreaMS, published by a third party, whose own training recipe is NOT published. We can show the fine-tune is light and weight-only — 64 of 64 backbone tensors match the base by name and shape, median relative difference 6.2 % — but it cannot be audited from the inside: the artifact carries no training record at all (zero trainer markers, nine keys, no corpus field, no validation set). The base is auditable; the derivative is not, even with the file in hand.

So, one question: when a competitor uses a third-party derivative whose recipe is unpublished and whose artifact carries no training record, does the burden fall on us to prove a negative — or is "the base is clean, and the derivative is a light weight-space fine-tune" acceptable?

And so you know our position either way: we would rather rebuild than argue. We can drop that checkpoint and the five features it feeds in one submission — one slot, and the leaderboard keeps the best, so it costs us nothing but the work. We are asking because your answer decides whether the work is necessary, not because we intend to contest it.

Thank you — and the same question applies to any third-party repackaged checkpoint, so an answer here helps more than us.

---   comment by Marie Killian (2026-10-16, votes {'canUpvote': True}):
Thank you for clarifying! Any third-party derivatives (including fine-tuned models) must have the original training code and access to the permitted training data to show how they were developed. So, no, a third-party derivative whose recipe is unpublished and whose artifact carries no training record would not be permitted.

--- comment by Marco Pereira (2026-10-15, votes {'canUpvote': True}):
One follow-up, and it is a yes/no that decides whether we rebuild something.

Your Q2 answer — "the relevant question is whether NIST-derived data was used to train the weights" — is clear for a base model. It is not clear for a FINE-TUNE, and that is our exact situation.

The concrete case. We use a checkpoint that is a fine-tune of DreaMS. We can establish that objectively from the artifact, and we did: 64 of 64 backbone tensors match the officially released DreaMS by name and shape, with a median relative weight difference of 6.2 % — a light fine-tune, and the file itself records its base ("ssl_ckpt": "data/external/dreams/ssl_model.ckpt"). The fine-tune's own training data is not recorded in the artifact and is not published, so we cannot audit it.

So the question is about inheritance, and it splits in two:

Does a fine-tune of an approved model inherit that model's approval? Concretely: DreaMS is MIT-licensed and was approved by name, but its pre-training corpus (GeMS) redistributes a member named …hidden_nist20.hdf5. If the base model's pre-training is the question, a fine-tune of it inherits the answer — and we would stop using it. If the question is only the fine-tune's OWN training run, then a fine-tune is judged on its own data.
And if the answer is "judged on its own data" — is that data something you can check on your side, or does the burden fall on us to prove a negative? We ask because "we reserve the right to check any and all submissions" makes the second reading expensive for us and cheap for you.
What we will do with either answer:

"inherits" ⇒ we rebuild without it. We already know it is feasible: the checkpoint lives inside a third-party dataset, so we would pass a different bank to our engine and drop the five feature columns it feeds. One submission slot, and the leaderboard keeps the best, so this costs us nothing but the work.
"judged on its own data" ⇒ we keep it, and we will audit what we can and say plainly in our write-up what we could not.
We are asking rather than assuming, precisely because we cannot deduce it — and because a disqualification is a worse outcome than a lost tenth of a point. One line is enough. Thank you.

--- comment by Marco Pereira (2026-10-14, votes {'canUpvote': True}):
Withdrawing question 1, and narrowing this to the three that are still open.

Q1 is answered elsewhere on this forum — "Competitors are not limited to the external datasets that have been explicitly approved by name. Other publicly available datasets may be used, provided they comply with the competition's external-data rules and applicable licensing requirements." We had asked it again here because we failed to read the reply before posting. That was our error, and it is now fixed on our side (our tooling reads the forum by two independent routes and cross-checks them, precisely because a silent parse failure is how we missed it).

So the list is not a ceiling — and we have since measured what that permits. Eight public collections, all between 95.2 % and 100 % inside PubChem; the one genuinely independent corpus we found contributes 2 answers, none of which are in our evaluation set. The constraint we are actually hitting is coverage, not permission. That is reported back on the original thread and is not a question for you.

The three that remain genuinely open, and each is a yes/no we can act on:

Q2 (the one that blocks us). The adjacent answer we have speaks to the weights: "the weights are not derived from NIST or other prohibited data." Our case is the training corpus, not the weights. Concretely: DreaMS is MIT, its code and weights are freely released, and its pre-training corpus (GeMS) redistributes a member named …hidden_nist20.hdf5, i.e. a NIST20 derivative. Does "not derived from NIST" (a) reach the corpus, (b) only the weights, or (c) is it undefined and we should simply avoid the checkpoint? We ask because we cannot deduce it: the model is not NIST-derived, but the data it was trained on is — and the answer decides whether an entire class of published models is usable.

Q3. Is every checkpoint released with MassSpecGym "fair game", or only those whose training split excludes NIST-derived spectra — and if there is a distinction, is it a list, or a rule we can apply ourselves?

Q4. For GNPS / MassBank / MoNA releases that aggregate upstream sources: (i) take the release as a whole, (ii) audit per-record provenance and drop specific records, or (iii) use only an explicitly NIST-free subset? GNPS-NIST14-MATCHES appears as allowed in the community-compiled table, which is a third-party summary — we would rather have it from you.

Our working rule, stated so it can be corrected: treat any artifact whose own manifest or archive contents show a NIST20/NIST-derived member as excluded, and audit provenance from inside the artifact rather than from names or documentation. If that is stricter than your rule, we would rather be told.

One line each is enough. Thank you.

---   comment by Marie Killian (2026-10-14, votes {'canUpvote': True}):
Q2 As David stated in 748799, “If the model weights aren’t a derivative of NIST then they are not in violation of the NIST license so should be fine.” The relevant question is whether NIST-derived data was used to train the weights.

Q3 Only checkpoints whose training data excludes NIST-derived spectra are allowed (except for the previously approved exception for GNPS-NIST14-MATCHES).

Q4 Publicly released libraries (GNPS, MassBank, MoNA) can generally be used as distributed. However, competitors should avoid using data known to violate applicable licensing requirements, including restrictions on NIST-derived data.
As David stated in 745832, “Yes, specifically GNPS-NIST14-MATCHES is allowed, because it has been in the GNPS open repository for many years and we won't require everyone to remove it from their GNPS library dumps. Allowed for library matching and training. However, I believe NIST would consider any newly created such datasets to be derivatives and in violation of their license."

---     comment by WEI ZIHE12 (2026-10-15, votes {'canUpvote': True}):
Thank you for the clarification in 3538798. Following your criterion ("whether NIST-derived data was used to train the weights"), could you confirm that these three official checkpoints are allowed?

1. DreaMS ssl_model.ckpt (Zenodo 10997887): the hyperparameters stored in the checkpoint show it was trained from scratch only on GeMS-A10 (unlabeled MassIVE spectra) and checkpointed on GeMS validation loss. NIST20 was used only to evaluate the frozen backbone (a linear probe on a ~6k NIST20+MoNA subset, and NIST20 similarity metrics in the authors' ablations), never for gradient updates.

2. GLACIER, official MassSpecGym checkpoint (coleygroup/ms-pred): trained only on MassSpecGym, whose GNPS part includes GNPS-NIST14-MATCHES and no other NIST library. It shares most hyperparameters with the authors' NIST20 config, but no NIST spectra were used in training.

3. ICEBERG, official MassSpecGym checkpoints (gen and inten_contr): trained only on MassSpecGym; missing collision energies were imputed by an ICEBERG model also trained only on MassSpecGym, and contrastive decoys come from PubChem.

Can we treat these as allowed under 3538798?

---     comment by Marie Killian (2026-10-16, votes {'canUpvote': True}):
Yes, all of those are allowed.

---     comment by WEI ZIHE12 (2026-10-17, votes {'canUpvote': True}):
Thanks a lot!!!


=== TOPIC 750491 | El Espejismo del Leaderboard: Cómo pasar de 0.133 a 0.094 (y por qué es una gran noticia) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750491 | by Manuel lasarte León (TOPIC) | votes 1 | posted 2026-10-18 | last 2026-10-18
El Espejismo del Leaderboard: Por qué limpiar fugas de datos redujo mi score público de 0.133 a 0.094 (Y qué nos sugiere esto sobre el test set)
Hola a todos,

Durante el desarrollo de nuestro pipeline para la identificación molecular en esta competición, nos hemos topado con una dinámica interesante: corregir errores metodológicos en nuestro pipeline hizo que nuestra puntuación en el Leaderboard público descendiera, pasando de un 0.133 a un 0.094.

Analizar este descenso ofrece una perspectiva útil sobre cómo las fugas de datos (data leaks) interactúan con la evaluación pública y por qué un score más bajo puede reflejar un modelo que ya no depende de atajos en sus características.

1. La autopsia: ¿Dónde estaban las inconsistencias metodológicas?
Nuestras primeras iteraciones alcanzaban scores más altos en el LB público, pero un análisis profundo destapó dos factores críticos en la ingeniería de características:

La auto-referencia de Tanimoto: Al buscar vecinos con FAISS sobre el índice de entrenamiento (index_train), las moléculas pertenecientes a train encontraban su propia huella exacta (Tanimoto = 1.0). El modelo aprendió a priorizar esa señal explícita, ventaja con la que no contaban los candidatos externos de COCONUT.

Contaminación del Banco Espectral global (spec_bank): Los espectros de referencia se construían de manera combinada, filtrando indirectamente cierta información en la validación.

2. Una hipótesis sobre el Leaderboard Público
Un modelo con fugas en las características de entrenamiento se infla internamente en la validación local, pero en teoría no debería mejorar el score de un test set independiente a menos que exista una relación específica entre ambos conjuntos.

Si un pipeline con estas fugas puntuaba más alto en el Leaderboard público (0.133 frente a 0.094), esto sugiere como hipótesis que el conjunto de test público podría contener cierto solapamiento (overlap) con las estructuras de entrenamiento. Si ese solapamiento existe, el modelo anterior lograba aprovecharlo para obtener mejor puntuación.

3. Cambios en la versión limpia y composición de predicciones
Al aislar los bancos de referencia y corregir la auto-referencia (cambios que también se ejecutaron en paralelo junto con la incorporación de soporte multi-aducto para evaluar candidatos adicionales):

El modelo dejó de utilizar el acceso directo de la auto-coincidencia.

La distribución de las predicciones cambió: el 34% de las predicciones Top-1 pasaron a ser candidatos externos de COCONUT.

El score público cambió a 0.094, probablemente al reducirse la capacidad del modelo para aprovechar eventuales solapamientos con el conjunto de entrenamiento.

Conclusión
Aunque en un Leaderboard público la memorización o el uso de atajos puede traducirse en una métrica superior cuando existe solapamiento, en el conjunto de test privado (donde la distribución suele primar estructuras no vistas) este tipo de dependencias podría penalizar el rendimiento final.

¿Habéis observado patrones similares o indicios de solapamiento en vuestros pipelines? ¡Será muy interesante leer vuestras observaciones en los comentarios!


=== TOPIC 750444 | DiffMS Pretrained Checkpoints — Reproducibility and Competition Eligibility | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750444 | by Zorojuro (TOPIC) | votes 1 | posted 2026-10-18 | last 2026-10-18
I'm looking into pretrained molecular structure generators, particularly DiffMS, and had a few questions.

The DiffMS maintainers acknowledged a reproducibility issue with the MIST encoder in GitHub issue #27.

Has anyone seen a corrected DiffMS checkpoint release?

Is there a verified training-data provenance record confirming that the released weights do not rely on restricted NIST data?

Has anyone confirmed whether these pretrained weights are eligible under the competition's external-data rules?

Are there other publicly available spectrum-to-structure generators with clearly documented training sources and pretrained checkpoints?

Any official references or clarifications would be appreciated.


=== TOPIC 750572 | Team up — open to merging (ranks ~6-60, different pipelines) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750572 | by yves mouaha (TOPIC) | votes -3 | posted 2026-10-18 | last 2026-10-18
Hi all, yves mouaha here. I'm open to a team merge before the Dec 7 deadline.

What I bring:
- A reproducible 0.455 base and 35+ scored submissions (COCONUT/PubChem popularity priors, ICEBERG and GLACIER rescoring, MetFrag-lite, tautomer handling), including what did NOT help, so we don't waste submissions.
- A validation bench on enveda-180 (same instrument as the test) in progress, to tune without overfitting the 31% public split.
- Daily availability for experiments and submission management.

What I'm looking for: a team whose pipeline differs from the public 0.455 lineage, so that a rank-level fusion adds real diversity.

Prize split: Kaggle default (even shares). No code or data shared before a merge, per the rules. Comment below or send a team invite to "yves mouaha".


=== TOPIC 750330 | Clarification regarding permitted external data sources | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330 | by David Healey (HOST) | votes 23 | posted 2026-10-17 | last 2026-10-17
Hi all,

We’ve received many inquiries regarding use of external data, and have decided to remove the restriction on noncommercial license open source data (for example, CC-BY-NC). We have  been approving them each individually anyway, but from here on, solutions can use external data that is open sourced with noncommercial provisions.  I will edit the welcome message accordingly.

External data that is not open source, is not freely available to all, or is proprietary remains against the rules. We have in particular received questions regarding NIST.  NIST is not permitted, as it is not open or freely available and the data including derivatives such as model weights cannot be redistributed.

As a reminder, we reserve the right to check all solutions for compliance and remove from the competition participants found in violation. 

Thanks all, and happy modeling!

David


=== TOPIC 741359 | Welcome to CASMI 2026! | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741359 | by David Healey (HOST) | votes 28 | posted 2026-09-14 | last 2026-10-17
Welcome to CASMI 2026! Identifying molecules from their mass spectra is one of the most important challenges in life sciences, but the number of machine learning scientists who have worked on mass spectra is very small relative to the size and importance of the scientific problem. This creates a great opportunity to have a large impact in a short amount of time. Hence this competition!  

The kinds of methods that have been developed in recent years against standing benchmarks like MassSpecGym span a wide variety of approaches that resemble those used across technology and life sciences. We are very excited to see the approaches this community comes up with to tackle this problem. We are especially excited to be providing spectra for many molecules whose structures have not been previously described. 

**A note on external data and licensing**

We want everyone to have a fair and enjoyable competition, so a quick reminder on the use of external data and models.

Per the competition rules, the winning solution cannot include any licenses that would otherwise prohibit (EDIT)  ~~commercial use or~~ redistribution. When you submit a winning solution, you grant us, the Competition Sponsor, a license to that solution and represent that you have the unrestricted right to grant it. Any external data, models, or tools you rely on must be compatible with that license.

We're aware that datasets exist which carry licenses that fall into this category, i.e. terms that (EDIT) restrict ~~commercial use or~~ redistribution. These should be avoided. Solutions built on data or tools that (EDIT) are not open source ~~do cannot be commercially licensed~~ will not be eligible to win, and we reserve the right to disqualify any submission that does not comply or can’t be reproduced with allowed data and tools.

As always, any external data used must be *free to use*, publicly available and equally accessible to all participants.

Special thanks to the Kaggle team Ashley, Walter, and Addison for all their support!

Happy modeling! 

EDIT 17 Oct 2026 please see the discussion topic here.  Open source external data with noncommercial provisions are acceptable
https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750330


--- comment by kenneth uchegbu (2026-10-09, votes {'canUpvote': True}):
please who can help me with the reson why code has been saying submission error for like 4 submissions now?

---   comment by Oktavianus Misro Adrianto (2026-10-17, votes {'canUpvote': True}):
Maybe check your internet connection.

--- comment by Amirah Alimi (2026-10-03, votes {'canUpvote': True}):
Looking to form or join a team for CASMI 2026 - need two more people.

Where I'm at: I've completed a thorough EDA pass on the training data molecule-level train/validation splitting (to avoid spectra from the same structure leaking across both sets), rebalancing the heavy spectra-per-molecule skew, checking precursor mass and adduct coverage against the test set's documented ranges, and isolating a systematic adduct-mislabeling bug that was corrupting ~40k rows (traced to an adduct-standardization error, fixed rather than discarded). Background: final-year Biochemistry student, currently a Machine Learning Engineering intern, comfortable in Python and ML fundamentals, with real domain chemistry knowledge to bring to structure elucidation. Worth noting this is my first Kaggle competition specifically, though not my first serious ML project.

What I need: two teammates who'll engage seriously and contribute real work I'm not filtering by experience level, just looking for genuine commitment. Complementary skills that would help a lot: cheminformatics/RDKit experience, deep learning or generative modeling (spectrum-to-structure especially), or bandwidth to help split up retrieval-baseline and modeling work.

Comment or DM if you're interested, or if you've got a team with a spot open.

— Dara

---   comment by kenneth uchegbu (2026-10-03, votes {'canUpvote': True}):
i already responded to your message. can you hmu on Linkedin for further discussion. Username: Kenneth Uchegbu

---   comment by Luis Angel Urdez Rojas (2026-10-04, votes {'canUpvote': True}):
Please contact me [Angel Urdez](https://www.linkedin.com/in/luis-%C3%A1ngel-urdez-rojas-203253301)

---   comment by TICY (2026-10-06, votes {'canUpvote': True}):
Hi Amin,

I saw your team-up post. I work on text-based person search (TBPS) — cross-modal retrieval, embedding learning, and re-ranking, so analysing retrieval baselines is squarely in my area, and it's what you said you're looking for help with.

The part of your post that stuck with me most was the ~40k-row systematic adduct mislabeling you traced back to the adduct-standardization step. Bugs like that quietly destroy a retrieval pipeline, and I've spent a lot of my own time guarding against the equivalent failure on the retrieval side.

On time — I want to be concrete rather than vague about this:​

I can commit weekday evenings plus most weekends from now until the Dec 7 merge deadline, and through the Dec 14 final submission.
I'd rather show up steadily than in occasional heroics. In a competition like this, consistency compounds more than intensity.
I don't expect to be the strongest person on the team. I just want to actually deliver my part and not leave anyone waiting on me.
What I'd bring:​

Retrieval-side modelling — candidate scoring, cross-modal embedding alignment, re-ranking, and ensemble selection under a submission runtime budget.
Validation infrastructure — this is my strongest area. Leakage in a validation split is the most common way retrieval pipelines lose quietly, so I've put a lot of work into split design and leakage self-checks. I'd like to build a harness that can actually tell configurations apart, rather than just report one number.
Pipeline and kernel iteration offline, so experiments don't eat into submit-time budget.
On division of labour:​ the chemistry side — molecular formula inference, isomer disambiguation, adduct standardisation — is where I'm weakest and where you're strongest. I'd want you leading that, and me handling retrieval and validation.

One more thing: there's a thread on hard-coded molecule_id → SMILES mappings (discussion 745715) that a couple dozen teams appear to be using. I don't want any ambiguity around our submission, so I'd exclude that line entirely. Happy to compare notes on how to handle it if you've seen that discussion too.

You mentioned you're looking for two more people. If you have someone in mind, I'd be glad to talk with them too.

---     comment by Amirah Alimi (2026-10-06, votes {'canUpvote': True}):
[Amirah Alimi](www.linkedin.com/in/amirah-alimi-11947b288) contact

--- comment by Naseem Akhtar (2026-10-02, votes {'canUpvote': True}):
What if I learn every concept from Gemini?? Means of python , data science and every skill needed?? Is it that reliable or I should use some different app?? Please guide me.

---   comment by kenneth uchegbu (2026-10-02, votes {'canUpvote': True}):
Using gemini is very reliable. Also, you will need to watch youtube tutorials or register for a course that will be guiding you on how to go about learning. Lastly, practice with previous competitions from kaggle

--- comment by kenneth uchegbu (2026-10-01, votes {'canUpvote': True}):
please what technique do i use to Concatenate key spectral metadata as tabular features: precursor_mz, ionization_mode, adduct (one-hot encoded), collision_energy_ev, and instrument_type.

--- comment by None (2026-09-17, votes {}):



=== TOPIC 750241 | new molecules (not in any database)'s prediction:how can we improve that? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/750241 | by Kino Lutor (TOPIC) | votes 4 | posted 2026-10-17 | last 2026-10-17
Hi everyone!
V22 performs almost perfectly on known molecules, but on 130 molecules absent from the candidate databases, it places the correct structure first only 7 times.
The encouraging finding: Engine 1’s generator could produce the correct structure for 100 of those 130 molecules when given suitable starting analogs. However, the default pipeline starts generation from only the 6 closest known molecules. We’re now testing 12, 20 and 30 parents on CPU, without using GPU resources.
Has anyone investigated this bottleneck?
- Does expanding the parent set improve final identification, or mostly add distracting candidates?
- Would selecting structurally diverse parents work better than simply taking more nearest analogs?
- How would you distinguish generation failures from cases where the correct generated candidate is lost during filtering or ranking?
The 100/130 figure is generation potential, not end-to-end identification accuracy. Any suggestions for controlled experiments would be appreciated!

--- comment by ZavodRobotov (2026-10-17, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Same problem has been observed in AlphaStar training to play StarCraft. Learning from human games in initial stage was crutical, because model cannot learn new tactics by itself. First attempts for new tactics give bad results for model, so model drop these new tactics. You can read paper about training AlphaFold and AlphaStar to find some interesting.

---   comment by Kino Lutor (2026-10-17, votes {'canUpvote': True}):
ok,thank you so much


=== TOPIC 749251 | Stuck in 0.440 and teammate hiring | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749251 | by Kino Lutor (TOPIC) | votes 2 | posted 2026-10-14 | last 2026-10-17
plz;orz;plz help me !!!!!!!
Could someone please help me understand why my public score keeps staying at 0.440, despite several changes to my pipeline?
I’m building on the public E007 pipeline, with full attribution to the original authors. It combines spectral-library matching, fingerprint models, two ranking engines, PubChem/COCONUT candidates, and ICEBERG/GLACIER rescoring.
Here is what I have tried:
- Metric-aware deduplication: RDKit 2026.03.3, tautomer canonicalization, stereochemistry removal, and InChIKey14 matching.
- Fusion shortlist expansion: comparing the inherited 40-candidate approach with an 80-candidate fusion window. However, some upstream lists are already truncated, so the effective candidate expansion may be limited.
- LambdaRank: replacing the second engine’s no-fingerprint classifier with a query-group-trained ranking model. A preliminary experiment improved conditional ranking on a held-out query-group split, but that comparison was against a single classifier, and cross-source structure overlap was not fully audited. It did not establish an end-to-end improvement.
- Simulator fallback: checking finite GLACIER/ICEBERG scores and using ICEBERG where GLACIER has no usable evidence.
- Candidate completion: filling unused slots from existing ranked overflow and engine candidates.
- Fragment explanations: candidate-conditioned bond cleavage, accurate fragment masses, adduct handling, element conservation, and neutral-loss annotations.
- Five experimental controls: baseline, single-bond fragments, single-bond fragment rarity, two-bond fragments, and mismatched same-adduct spectra.
I also found implementation problems in the first five-control version: the baseline was accidentally routed through rescoring, the mismatched control did not use the same scoring function as the rarity treatment, and the rarity normalization could overreward a small number of weak matched peaks. I have prepared corrections, including restricting the single-bond arm to non-ring single bonds. These latest changes still need leaderboard validation.
Execution itself seems healthy. A complete run processed all 400 public example molecules with no unprocessed placeholder rows. ICEBERG and GLACIER completed without prediction errors. That run took approximately 2 hours 38 minutes. I understand this is an execution check, not independent validation on the hidden test set.
One concern is that most changes only reorder existing candidates. Another is that the modified ranker contributes only 12% of the second engine’s internal blend. In the earlier fragment experiment, the 300-second budget also left 161/400 molecules using their upstream predictions.
For anyone working on a similar pipeline:
1. Would you investigate candidate recall, ranking calibration, or simulator coverage first?
2. How would you build a reliable structure-disjoint validation set while accounting for overlap in pretrained models?
3. Have you found fragment rarity or deeper candidate shortlists helpful on weak-library queries?
4. What diagnostics would distinguish “the correct structure is missing” from “it is present but ranked badly”?
Any suggestions or pointers to relevant public discussions would be greatly appreciated. Thank you!!!
 Anyway,im hiring a teammate;so if you want to work in group;plz contact me!!

--- comment by Md Mobashir Rahman (2026-10-14, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
1. The ranker
2. The public notebooks dont deal with class-3 molecules. Looking at the scoreboard, I am guessing that nobody have yet made any progress in it.

---   comment by Kino Lutor (2026-10-15, votes {'canUpvote': True}):
Is it necessary to deal with class-3 molecules?I haven't thought of that before

---     comment by None (2026-10-15, votes {}):


--- comment by symmys (2026-10-15, votes {'canUpvote': True}):
Would you please give me a detailed explanation of the fragment explanation?

---   comment by Kino Lutor (2026-10-15, votes {'canUpvote': True}):
Thanks for asking. By “fragment explanation,” I mean checking whether fragments derived from a candidate SMILES can explain the observed MS/MS peaks.

The current workflow is:

1. Check precursor mass: Calculate the candidate’s exact mass and account for the reported adduct, such as `[M+H]+` or `[M-H]-`.
2. Generate fragments:Break non-ring single bonds and calculate fragment compositions while preserving the parent’s atom counts. A separate experimental arm allows two bond cuts and limited hydrogen adjustments.
3. Match peaks: Compare predicted fragment-ion masses with observed peaks using a tolerance of max(0.002 Da, 10 ppm). Record fragment formulas, neutral losses, mass errors, and unexplained peaks.
4. Score candidates: Measure explained spectrum intensity. A rarity-weighted version gives more credit to peaks that fewer candidates can explain.

Currently, this only reranks same-formula candidate groups without usable ICEBERG/GLACIER evidence. It preserves the existing Top-1 prediction. I also use mismatched same-adduct spectra as a negative control.

These explanations are mass- and graph-consistent hypotheses, not confirmed fragmentation mechanisms. I haven’t established an independent validation gain yet. I’d appreciate suggestions on improving their chemical validity and ability to distinguish isomers.

---     comment by symmys (2026-10-17, votes {'canUpvote': True}):
Thank you for your explanation. It seems that your fragment explanation method is conducted after the model infers the ranking for the reranking. But I wonder if the model performance will increase when it consider the chemical formula candidates of the fragment peak. I think this is the genuine way to explain the fragments.

--- comment by Aryan Awasthi (2026-10-14, votes {'canUpvote': True}):
Similar spot here (0.437–0.438 on the same lineage), so here’s what my own measurements say on your three questions:

1. Recall vs ranking vs simulators. Reordering changes transfer to the LB much smaller than they look offline. On my structure-disjoint CV, a LambdaRank ranker with fragmentation features gained +0.14 MRR, while the LB moved +0.03–0.04 for the same steps. The one change that moved the 0.437 public pipeline at all was adding new candidates from an independent engine (my own spectrum→fingerprint MLP + ranker over PubChem/COCONUT), merged by reciprocal-rank fusion over metric identities with the source’s top-1 protected: 0.437 → 0.438. So I’d look at recall/diversity before more re-ranking.

2. Structure-disjoint validation. I hold out structures (by InChIKey14) from all training libraries and keep the answer reachable only through PubChem (~5k–10k candidates per molecule). Two splits that behave very differently:

250 enveda-np-examples structures (all have public spectra elsewhere)
490 enveda-180 structures with no public spectra (class-2-like)

Popularity puts the answer at #1 for 67% of the first split and ~0% of the second, so a library-only CV overrates any prior. For pretrained models I retrain my own with the same holdout excluded; I can’t audit the public FPNet banks the same way.

3. Fragments. Yes, they help, but as a relative feature: explained intensity of 1–2 bond cuts (±2 H, 10 ppm), expressed as the gap to the best candidate in the same molecule, was my single most important ranker feature (no-public-spectra split 0.502 → 0.627). Two cautions from my side: your 300 s budget leaving 161/400 molecules unscored would hide most of the gain, and ranking with a different model than the ranker was trained on cost me ~0.02 LB.

Write-up with the numbers: https://www.kaggle.com/code/aryanawasthiteykik/casmi26-gpu-fingerprint-fragmentation-ranker

Re teaming: I’d be open to it. I can bring an independent engine (GPU-trained fingerprint model + fragmentation/analog ranker, 0.272 alone, not derived from the public lineage) plus the validation splits above, which could complement your E007 work. Happy to talk if you’re interested.

---   comment by Kino Lutor (2026-10-15, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
hi,yes i do use the LambadaRank ranker,Anyway,my last version ran all 400 molecules,with all rated,totally about 2h44m,it's still that point haha;I just want to know what may be in the hidden rating standard,About teaming,I'm really glad to cooperate with you,sir,im just green hands in this field,so plz give me your contact information so i can find you,thank you so much and looking forward to working together with you!

---     comment by Aryan Awasthi (2026-10-15, votes {'canUpvote': True}):
haha same, I’m stuck around the same point too  most of the hidden test seems to be novel molecules, so re-ranking alone barely moves it.

and yes let’s team up! I’ll send you a team merge request from the competition’s Team tab, just accept it from yours. once we’re in, let’s figure out how to split the 5 daily submissions so we don’t step on each other’s experiments

---     comment by Aryan Awasthi (2026-10-15, votes {'canUpvote': True}):
once we’re teamed up we share 5 submissions/day right? I’ve got 5 lined up for tomorrow morning testing the 0.443 public base + my engine. could you hold off tomorrow, and from Saturday we split 3/2 or alternate days? also, which of your versions scored best? happy to compare notes. It'll probably push us further !

---     comment by Kino Lutor (2026-10-15, votes {'canUpvote': True}):
OKOK,to be honest i'm now participating in a new competition,do you see that? NAME LLM project, how can i contact with you?

---     comment by Kino Lutor (2026-10-15, votes {'canUpvote': True}):
I think we can chat more often, can you give me a way to contact with you at any time?And how to call you

---     comment by Aryan Awasthi (2026-10-15, votes {'canUpvote': True}):
haha nice, a new comp! my discord is teykik, add me there, way easier than calling internationally, if discord doesn’t work for you (I know it’s blocked in some places), tell me what you use and we’ll figure something out. 

---     comment by Kino Lutor (2026-10-15, votes {'canUpvote': True}):
it's Ok now

---     comment by Kino Lutor (2026-10-16, votes {'canUpvote': True}):
bro,plz accept my discord application.How you get out of the 0.440 point,you even reach to 0.443,plz tell me more🥲

---     comment by Kino Lutor (2026-10-16, votes {'canUpvote': True}):
bro，you are crazy😬,how you do that,plz ,i really want to know


=== TOPIC 749799 | Can I use a private Kaggle Dataset for preprocessed data? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749799 | by ujihash (TOPIC) | votes None | posted 2026-10-16 | last 2026-10-17
Hi everyone,

I have a quick question about the external data rules.

I'm planning to use a publicly available dataset with a compatible license. However, preprocessing takes a long time, so I'd like to save the processed data as a **private Kaggle Dataset** and load it in my submission notebook.

Is this allowed, or do I need to make the processed dataset public as well?

Thanks!😀

--- comment by PC Jimmmy (2026-10-16, votes {'canUpvote': True}):
You can use private dataset and have no need to make it public.

---   comment by ujihash (2026-10-17, votes {'canUpvote': True}):
That's good to know! Thanks for clarifying!


=== TOPIC 745841 | Are non-commercial public datasets/weights allowed in a prize-eligible solution? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745841 | by Farah Mohamed Ahmed (TOPIC) | votes None | posted 2026-10-04 | last 2026-10-17
For prize eligibility, are public Kaggle datasets and model weights under non-commercial licenses (for example GLACIER weights, ICEBERG weights, and ChEBI/LIPID MAPS candidates under CC BY-NC-SA) allowed in a prize-eligible solution? Do such inputs only affect prize eligibility, or also leaderboard rank and medals? Thank you.

--- comment by Marco Pereira (2026-10-05, votes {'canUpvote': True}):
Question on prize eligibility for redistributed artifacts trained on the Competition Data

Following up on the points raised in 745072 and 745615, which are still unanswered. We've now verified most of this ourselves and only one question remains.

What we established (so the question can be answered narrowly):

The spectral models we use are the MassSpecGym-trained ICEBERG / GLACIER checkpoints from ms-pred (sha256 5a47cecca707d3ab…), which you approved by name in topic 744338. No NIST or METLIN data is involved — we verified this at the artifact level, not from the licence label.

Several public Kaggle Datasets we depend on are trained on train.parquet and redistributed under the licence label "Other (non-commercial)". You stated in topic 742193 that models trained on train.parquet are fine for solutions.

The question we cannot resolve from the published rules:

Does the non-commercial licence of train.parquet make such a redistributed artifact prize-ineligible — or does it only restrict commercial use, leaving the solution eligible for the leaderboard, medals and prizes?

Related, if you can confirm: the DreaMS encoder (MIT / CC-BY-4.0, pre-trained on GeMS/GNPS, NIST used only for evaluation) sits in our inference path. That looks analogous to CFM-ID 4, which you approved in 743774 — but DreaMS itself remains unconfirmed (745604).

We're asking now because Rule 6 (External Data and Tools) states that external data and models are acceptable unless specifically prohibited, and clause 6(a)(3) contemplates inputs with incompatible licences — so we want to confirm the intended reading before finalising rather than after.

Thank you.

---   comment by David Healey (2026-10-05, votes {'canUpvote': True}):
Thanks for asking for clarification. 
GLACIER/ICEBERG, DreaMS and ChEBI/LIPID MAPS are all fine.  

Regarding leaderboard rank and medals, I will make a broader announcement but I believe the compliance check at the end can remove teams from the leaderboard entirely, not just disqualify from prizes. 

Regarding the training data: the train.parquet file can be treated effectively as open-source and any model trained on it is fine, redistributed artifacts are fine.  The noncommercial provision of the Kaggle data license is primarily to protect the test data; the training data is already a compilation of open source libraries. 

---     comment by Shalini S (2026-10-07, votes {'canUpvote': True}):
Hi David, thank you for the clarification that train.parquet "can be treated effectively as open-source and any model trained on it is fine, redistributed artifacts are fine."

I'd like to confirm how that applies to the public datasets asked about here: ahmedberatozer/casmi26-v4b-models, -v3-models, -v2-pool and -fpnet-full1. As far as we can tell, they contain models and candidate tables derived only from train.parquet and COCONUT (CC BY 4.0). Their Kaggle licence field is "Other", and the training scripts for some of the weights are not published.

Could a prize-eligible solution use these artifacts as published, treating them like other public pretrained models (as with ICEBERG/GLACIER)? We would deliver our own code, cite the datasets, and identify the components we did not retrain ourselves. Or does the winner obligation to deliver training code mean the submitting team must retrain those weights from train.parquet?

Thank you!

---     comment by Marie Killian (2026-10-13, votes {'canUpvote': True}):
@shals14 Thank you for asking for clarification!

A winning team must provide the training code actually used to produce the weights in the solution, using permitted training data (such as train.parquet). The team does not need to retrain the weights itself.

A winning solution can include third party weights, including those shared by other competitors, provided the team supplies the training code and access to the permitted data needed to reproduce them.

If the training code needed to reproduce those weights is unavailable, the weights would not meet the reproducibility requirement for a prize-eligible solution. 

---     comment by XZXZZX (2026-10-15, votes {'canUpvote': True}):
Hi hosts, thank you for clarifying that compliance checks may cover all submissions.

Could you clarify how this applies to earlier submissions that a team has since abandoned?

Suppose those submissions used publicly shared third-party weights, but neither final selected submission uses those weights, their predictions, or models derived from them. If the original training code for the abandoned weights is unavailable:

1. Could those earlier submissions alone affect the team's final leaderboard position, medals, or prize eligibility, even when both final selected solutions are fully reproducible and compliant?

2. If so, what corrective action can the team take before the deadline?

Thank you!

---     comment by Marie Killian (2026-10-16, votes {'canUpvote': True}):
At this point in the competition, prior submissions that are not fully reproducible will not be eligible to win but will not disqualify your future submissions, provided those submissions are fully reproducible and eligible.

---     comment by XZXZZX (2026-10-17, votes {'canUpvote': True}):
Thank you for the clarification! That answers my question and clears up my concerns. I really appreciate your help!


=== TOPIC 749908 | Your notebook of a 0.44+ notebook scores lower? got (0.451+)   | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749908 | by Aryan Awasthi (TOPIC) | votes 2 | posted 2026-10-16 | last 2026-10-16
Copies of top notebooks scoring lower? Check your environment

Pin the Docker image. Several top notebooks assert Python 3.12 and RDKit versions. A copy that runs on the latest image (Python 3.13) can silently score lower. One of our unpinned copies of a 0.441 notebook scored 0.427; the pinned copy scored 0.441. In the notebook’s settings choose Pin to original environment, or copy docker_image from kaggle kernels pull -m.

What separates the 0.446+ notebooks from the 0.443 ones, as far as we can tell from the public code: a lower PubChem promotion threshold (rel > 150), a metric-identity-exact engine-2 rank-2 insert, and the CC-BY ChEBI/LMSD candidate set.

Quick tip after burning a few submissions: when we copied some of the top public notebooks, a few scored noticeably lower than their source, one by over 0.01.

The cause wasn’t the code; it was the runtime environment. Some of these pipelines are sensitive to the Python/library versions they were built on. Matching the original environment fixed it, and our copies reproduced the original scores exactly.

Two other small lessons:

- A title’s score isn’t always the notebook’s real score. Check the score on the notebook page.
- Most of our “small improvements” on top of strong pipelines ended up slightly worse than the untouched version.

--- comment by Kino Lutor (2026-10-16, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
we are looking for equally skilled Team member's here!if you want to join,leave your contact information or just come to contact us!!!🥳

---   comment by AlexMoura2023 (2026-10-16, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Hi! I'm interested in exploring a potential collaboration with your team.

I'm **Alex Moura, an Associate Professor at the Federal University of Juiz de Fora (UFJF), Brazil**.

A brief overview of my academic background:

****- Ph.D. in Electrical Engineering — Federal University of Minas Gerais (UFMG).
- M.Sc. in Mathematics — University of Brasília (UnB), specializing in Mathematical Analysis.
- B.Sc. in Mathematics — Federal University of Espírito Santo (UFES).****

My research experience includes applied mathematics, numerical methods, computational modeling, discrete exterior calculus, electromagnetics, and large-scale numerical problems.

I'm currently working extensively on AI-driven molecular identification from MS/MS spectra, developing candidate retrieval strategies, fragmentation analysis, ensemble ranking, and machine-learning approaches for CASMI 2026.

My team has achieved a public leaderboard score of 0.446, and we are actively researching approaches to push beyond 0.500.

I believe my mathematical and computational background could complement your team's expertise. I'd be happy to discuss a potential collaboration and exchange ideas.

Kaggle: AlexMoura2023

Best regards,
Alex Moura

---     comment by Kino Lutor (2026-10-16, votes {'canUpvote': True}):
ok,of course,professor,how can we get contact?

---     comment by Kino Lutor (2026-10-16, votes {'canUpvote': True}):
If available,you can add me on discord:Kino

---     comment by AlexMoura2023 (2026-10-16, votes {'canUpvote': True}):
alexmoura1714

---     comment by AlexMoura2023 (2026-10-16, votes {'canUpvote': True}):
in discord
alexmoura1714

---     comment by Kino Lutor (2026-10-16, votes {'canUpvote': True}):
OK,i sent asking  permission to you

---     comment by Aryan Awasthi (2026-10-16, votes {'canUpvote': True}):
well ofcourse, will add you in discord and connect with you there


---     comment by Aryan Awasthi (2026-10-16, votes {'canUpvote': True}):
alright check my username would be teykik there


=== TOPIC 749778 | How to begin competition in unknown field | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749778 | by Harsh_2035 (TOPIC) | votes 1 | posted 2026-10-16 | last 2026-10-16
I am assuming that most of the kagglers in this competition come from computer science or IT related field

How do you know which model will work or which method will work on the dataset of the competition

Do you guys do research on the problem?

Do you go to ChatGPT or Claude or your favourite llm and ask them to plan the architecture to create a model such that it gives higher accuracy?

OR

Do you guys create your own custom model or do Transfer Learning?

Looking Forward to your thoughts and approach!


=== TOPIC 744470 | Chasing medals with price ineligible sources | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744470 | by greySnow (TOPIC) | votes 18 | posted 2026-09-29 | last 2026-10-16
Well, pretty much this. Is using NIST dataset, gated weights etc. is going to be enforced somehow on gold medals? My Claude agent insist we need the NIST based model for better score 🤣 Since I don't care about the money, I might as well go and do it if I can (?) Who knows maybe this is what top teams do already 😁😅

--- comment by Chen Ken (2026-10-16, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
Could you clarify two source-provenance cases for prize eligibility?

1. MassSpecGym's supplement describes NIST20/23-assisted filtering of public-library spectra and states that NIST spectra were not disclosed or used in subsequent analyses. Does using NIST only to remove suspect public spectra make downstream weights trained on the retained public data ineligible? This is distinct from training on NIST spectra or NIST-derived pseudoannotations. The question concerns the filtering step; it does not assert that any particular checkpoint's entire lineage has been verified.

2. The Rules, section 2.5.a, provide an exception from relicensing incompatible input data and pretrained models, while the welcome announcement says external resources must allow commercial use and redistribution. For features derived solely from the provided competition training data, does a public contributor's noncommercial/share-alike label prevent use or reproduction of a winning model, or does the competition-data exception apply?

Sources: [MassSpecGym supplement](https://papers.nips.cc/paper_files/paper/2024/file/c6c31413d5c53b7d1c343c1498734b0f-Supplemental-Datasets_and_Benchmarks_Track.pdf), [Rules](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/rules), [welcome announcement](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741359).

--- comment by MarvinTMB (2026-10-09, votes {'totalVotes': 4, 'canUpvote': True, 'totalUpvotes': 4}):
You do not need NIST or any additional data for a better score.

--- comment by David Healey (2026-09-29, votes {'totalVotes': 6, 'canUpvote': True, 'totalUpvotes': 7}):
I’m sorry, the NIST dataset is not permitted for solutions, any solution using or trained on NIST will be disqualified.  It is not freely available and its  license has restrictions on redistribution of itself or derivatives, including model weights.

---   comment by M Sato (2026-09-30, votes {'totalVotes': 4, 'canUpvote': True, 'totalUpvotes': 4}):
I understand that prize-eligible teams are required to disclose their methods, which should make it possible to review their data sources. However, is there any way to verify compliance for participants who are not eligible for prizes and are therefore not required to disclose their methods?

---   comment by greySnow (2026-09-30, votes {'totalVotes': 10, 'canUpvote': True, 'totalUpvotes': 10}):
How do you exactly plan to enforce this rule? We as participants don't have to disclose our solutions. In this sense, un-enforceable limitation actually put all the undisclosed results in qurstion (=every solution except those that disclose for price- and even 1st place don't have to disclose afaik he can just forgo the price, keeping his place and medal)

In LEAP there was a similar situation with a limitation that was enforceable only for disclosed solution, and after the competition ended the host said he want to enforce it for all gold range at the very least but turn out that by kaggle rule he cannot force non-price participanta to disclose their solutions and so it was enforced only for price-receiving participants, putting the legitimacy of all non-price medals in question.

This is not a theoretical question, when this competition finish every rule-abiding participant may very well ask himself if all the people above him did not use some NIST or similar source.

Well this is not the first time a competition is in such a situation....IDK I just don't like this uncertainty when its so easy to 'cheat'. All the people chasing medals should be aware to the situation (unless they are here mainly for price, then it's not a problem)

---     comment by nofreewill42 (2026-10-01, votes {'canUpvote': True}):
So if I understand it correctly (I'm new here), there is a possibility to cheat from inside kaggle's submission framework? How severe is it? If someone is just here for a medal, and they cheat, and they dont want to get caught and earn a medal, they wanna aim for landing outside the prize pool so their cheating wont be detected and keep the medal?

---     comment by nofreewill42 (2026-10-01, votes {'canUpvote': True}):
Is this "cheat" that severe?

---     comment by nofreewill42 (2026-10-01, votes {'canUpvote': True}):
if yes its that severe then how'bout hyperparam tuning and covering it up? lol, dont do that. if your medals are mainly from "cheatable" competitions, thats suss af

---   comment by yuanzhe zhou (2026-10-01, votes {'totalVotes': 5, 'canUpvote': True, 'totalUpvotes': 5}):
How would the host review solutions? Restricting data usage is very hard.

--- comment by Yan Zhou (2026-09-30, votes {'totalVotes': 2, 'canUpvote': True, 'totalUpvotes': 2}):
This brings back some bad memories from the NeurIPS - Open Polymer Prediction 2025 competition.

---   comment by greySnow (2026-09-30, votes {'canUpvote': True}):
It was the same there too? How the situation enfolded?

---     comment by Yan Zhou (2026-09-30, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Yeah, it was pretty similar. There were the same concerns about external data and whether non-prize medalists would actually be checked.

In the end, I don’t remember anyone being disqualified over external data. Though honestly, that became a pretty minor issue compared to everything else that went wrong in that competition 😅

---     comment by greySnow (2026-09-30, votes {'canUpvote': True}):
This is what I don't like with bio competitions..sigh


--- comment by hengck23 (2026-10-02, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Another Kaggle competition called "Detect illegal use of forbidden training data (e.g., inducing poison data in hidden test data)". I think some papers claim to "detect" training data, maybe it is possible

--- comment by PC Jimmmy (2026-09-30, votes {'canUpvote': True}):
When I was looking for additional data it seemed like the NIST price was outrageous.  Am I thinking of the wrong data set?

---   comment by greySnow (2026-09-30, votes {'canUpvote': True}):
Well a lot of people already would have access to it through lab/work/friends in a lab/work


=== TOPIC 746430 | FRIGID checkpoints are CC BY-NC: OK to use, or do we need to retrain? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/746430 | by Alpha223 (TOPIC) | votes 3 | posted 2026-10-07 | last 2026-10-16
Hi David / Enveda team,

Quick licensing question about one specific model, following up on your answer in 742991 (models trained on MassSpecGym and released under permissive licenses are fair game).

FRIGID from the Coley group (github.com/coleygroup/FRIGID) generates candidate structures from a spectrum: a MIST encoder predicts a fingerprint, and a diffusion decoder writes molecules from that fingerprint plus the formula. The code is Apache-2.0, and as far as we can tell everything was trained on public data only (MassSpecGym and NPLIB1, no NIST or METLIN). The catch is that the pretrained checkpoints on Zenodo (record 19685145, which contains the decoder and the MIST encoders) are released under CC BY-NC 4.0.

So two questions:

1. Can a prize-eligible solution use these checkpoints as they are released, even though the weights themselves carry a non-commercial license?
2. If not, is it fine to retrain the models ourselves with the Apache-2.0 code on allowed data (MassSpecGym, train.parquet, public structure databases like PubChem / COCONUT) and use our own weights under a permissive license instead?

Asking before we build anything on it, since you mentioned before that the final compliance check can remove teams from the leaderboard.

Thanks!

--- comment by Marie Killian (2026-10-13, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Yes, the official FRIGID checkpoints are allowed for prize-eligible solutions. Teams do not need to retrain the models themselves, but must provide the original training code and access to the permitted training data needed to reproduce the weights.

--- comment by Truthseeking (2026-10-15, votes {'canUpvote': True}):
MS-GPT MIST encoder: do FRIGID checkpoint terms cover third-party mirrors?


Question on the FRIGID checkpoint terms: the MS-GPT project (github.com/VIKI623/MS-GPT) redistributes MIST spectrum encoders that originate from the FRIGID checkpoint release. Do the FRIGID checkpoint terms in your reply extend to redistributed copies of those checkpoints in third-party mirrors, or only to the official release? We are proceeding under the conservative reading (CC BY-NC 4.0 with disclosed provenance) unless you say otherwise.


---   comment by Marie Killian (2026-10-16, votes {'canUpvote': True}):
The previous statement was only about the official FRIGID release. But if these third-party mirrors comply with the licensing rules and you can provide the original training code and permitted training data to fully reproduce them, they would be permitted to be used.

--- comment by Truthseeking (2026-10-13, votes {'canUpvote': True}):
Hello, a question on Rule 2.5.a.3 for the FRIGID checkpoints discussed in this thread.
Rule 2.5.a.3 says that pretrained models with an incompatible licence need no open-source grant when they are “used to generate your winning solution”. FRIGID’s checkpoints on Zenodo (record 19685145) are CC BY-NC 4.0, and its code is Apache-2.0.
Does 2.5.a.3 cover those checkpoints if a solution loads them at inference but does not redistribute the weights? And does it still cover them if the submission contains only the model’s outputs?
We are asking before deciding whether to build on them.


--- comment by Odim David Emeka (2026-10-12, votes {'canUpvote': True}):
Following up on this question: we’d also like a host ruling on whether model checkpoints released under CC BY-NC 4.0 (e.g. FRIGID from the Coley group) count as “released with permissive licenses” for prize-eligible submissions. If not, is training from the published code with our own data acceptable? Thank you!

--- comment by Patrick Chan (2026-10-07, votes {'canUpvote': True}):
One more check for your question: is NPLIB1 itself NIST-derived? The question asserts "no NIST or METLIN", but NPLIB1 is the CANOPUS natural-product library — worth confirming its provenance, since NIST-derived training data is NOT allowed?

---   comment by Alpha223 (2026-10-07, votes {'canUpvote': True}):
Thanks Patrick, both fair points.

On NPLIB1: I checked the MIST repo (Coley group), which is where the dataset was assembled. It describes NPLIB1 (originally "canopus_train") as public data extracted from GNPS, prepared for the 2021 CANOPUS paper. NIST only shows up there for a separate dataset (CSI2022), which isn't the one in question. So as far as I can tell NPLIB1 is GNPS-only, but happy to be corrected if anyone has seen otherwise.

On the licence, I agree it could be read either way, which is why I'd rather have an explicit answer. @David, since ChEBI/LIPID MAPS were confirmed fine in 745841, could you say whether the same applies to the CC BY-NC FRIGID checkpoints, or whether we should retrain them from the Apache-2.0 code?

--- comment by Patrick Chan (2026-10-07, votes {'canUpvote': True}):
The competition's own data is CC BY-NC 4.0, so the whole challenge is a non-commercial context. CC BY-NC 4.0 weights permit non-commercial use — so using them inside this competition is arguably consistent with their licence, not a violation. But the hosts' earlier guidance ("models trained on MassSpecGym and released under permissive licences are fair game") points the other way: they singled out permissive, and CC BY-NC is not permissive. Can the host help confirm above?


=== TOPIC 748524 | Validation stragegy | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748524 | by Bull (TOPIC) | votes 12 | posted 2026-10-12 | last 2026-10-15
The public LB covers only about 130 molecules (estimated), so a single molecule moving from "outside the top 25" to "rank 1" shifts the score by about 0.008. For that reason, we decide what to adopt using local validation built from the training data.

However, the class shares in the test set are not disclosed in this competition, which makes it hard to make local validation resemble the test. At first, our local estimate came out as much as 0.16 higher than the LB. Below we share our current approach and what we learned along the way. We'd love to hear how you validate, too.

Note that our candidates come from COCONUT and the training-data structures (we don't use PubChem).

## Validation data

We hold out 1,250 structures from training, together with all of their spectra in every library. We decide whether two structures are the same using the first block of the InChIKey, as the evaluation metric does.

| Structures | How they are chosen | Why |
|---|---|---|
| 250 | All structures in enveda-np-examples | Closest to the test (natural products measured on timsTOF) |
| 600 | From the other natural-product libraries, limited to structures that are in COCONUT and not in MassSpecGym | Test class 2 molecules are in COCONUT or PubChem, so we match that. Also lets us evaluate models trained on MassSpecGym fairly (see below) |
| 400 | From the other natural-product libraries, structures not in COCONUT | Simulates molecules that our candidates cannot find |

- From each structure we draw a few spectra and treat them as one test molecule. The number of spectra follows the test's "spectra per molecule" distribution, and adducts are limited to the 10 types that appear in the test. We draw 5 times per structure (with a single draw, results varied by about ±0.01).

From every structure we simulate all three classes by changing what we remove.

| Class | Removed from the library | Removed from the candidates |
|---|---|---|
| 1 | The true structure's spectra in the library we drew from | Nothing |
| 2 | All spectra of the true structure | Nothing |
| 3 | All spectra of structures similar to the truth (Tanimoto ≥ 0.7) | Structures similar to the truth |

## Matching the LB

Without knowing the test class shares, the LB estimate ranges from 0.30 to 0.60 depending on the assumption.

So we estimate the shares from the LB scores of several submissions, as follows.

| Class | Share |
|---|---|
| Class 1 | ~28% |
| Class 2 | ~20% |
| Class 3 | ~52% |

In our first submission after weighting local scores by these shares, the estimate was 0.334 and the LB was 0.322.

## What we watch out for

- **We compare two settings by their score difference on the same validation molecules.** We check whether the difference is just chance with a bootstrap that resamples structures. If the 95% interval crosses 0, we treat the two as no different.
- **Changes that retrain a model are trained several times with different random seeds and compared on the average.** Changing only the seed moved class 2 MRR by about 0.02. With one run per side, differences below 0.02 can't be trusted.
- **Models trained on MassSpecGym (ICEBERG, etc.) are evaluated only on structures not in MassSpecGym.** Test class 2 and 3 molecules have no public spectra, so they should not be in MassSpecGym either. Many of our validation structures, on the other hand, are in MassSpecGym, and evaluating on them makes the model look better by however much it has memorized the answers. In fact, re-ranking candidates with ICEBERG gave +0.02 on class 2 overall, but about 0 when measured only on structures not in MassSpecGym.
- **We don't adopt improvements that depend on molecule types whose share in the test is unknown based on local results alone.** For example, inserting PubChem candidates at fixed ranks (5th, 10th, etc.) gave +0.01 to +0.02 locally, but the LB dropped from 0.295 to 0.288. Locally we had assumed that a fair number of test molecules exist only in PubChem, but there appear to be almost none. Only the harm remained: the inserted candidates pushed the correct answer down the ranking.


--- comment by Aryan Awasthi (2026-10-14, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Thanks for sharing this, very close to what I ended up with. Two things that changed my decisions:

1. Split by “has public spectra”, not just by library. I use two splits where the answer is reachable only through PubChem (~5k–10k candidates per molecule, answers removed from the training-structure tier):

S1: the 250 enveda-np-examples structures (all have public spectra elsewhere)
S2: 490 held-out enveda-180 structures with no public spectra (class-2-like)

They disagree sharply on priors: ranked by PubChem popularity alone, the answer is #1 for 67% of S1 but ~0% of S2. A popularity prior added +0.50 MRR on S1 but only +0.075 on the LB. Since then I only accept a change if it helps S2.

2. Ranking gains transfer to the LB at a much smaller size. With a LambdaRank ranker, in-silico fragmentation (1–2 bond cuts, explained intensity) lifted S2 from 0.502 to 0.627 and analog features to 0.660. On the LB the same steps were +0.03 to +0.04. The direction matched every time, the size never did, which fits your point that coverage and class mix dominate.

Your class-share estimate (~28/20/52) is interesting. Did you fit it with a fixed per-class MRR from CV, or jointly? My own estimate from cosine-only runs put class 1 lower (~16%), but I didn’t control for adduct mix.

Notebook with the S1/S2 numbers and the v2→v3 model comparison: https://www.kaggle.com/code/aryanawasthiteykik/casmi26-gpu-fingerprint-fragmentation-ranker

--- comment by Bianco Chiu (2026-10-15, votes {'canUpvote': True}):
Thanks for sharing. I wonder how to estimate the number of molecules in public lb?


=== TOPIC 748029 | Adding valid guesses at ranks 2–25 lowers the public score? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748029 | by Antriksh Arya (TOPIC) | votes 4 | posted 2026-10-10 | last 2026-10-14
Hi, I am seeing something I can’t explain with the published metric (v14, first-match MRR).

With the same notebook and the identical rank-1 guess for every molecule (we assert this in the notebook):

rank 1 only (1 guess per molecule): 0.426
rank 1 + our original ranks 2–25: 0.426
rank 1 + different valid ranks 2–25 (RDKit-parseable, neutral, single-fragment, ≤25 guesses): 0.388–0.397 (three separate variants)

Since only the first correct guess should count, extra guesses after rank 1 shouldn’t be able to lower the score. Is there anything in the live scorer (timeouts, per-row limits, guess validation) that could make a row score 0 when more or different guesses are present? This looks related to the “filler guesses poison a row” report in discussion 742265.

Thanks!

--- comment by Aryan Awasthi (2026-10-14, votes {'canUpvote': True}):
From the metric source (the scoring function in the competition’s metric notebook): each row’s guesses are canonicalised (stereo removed, tautomer-canonical InChIKey first block) and the loop stops at the first match, scoring 1/rank. So appending guesses after your existing ones can never lower that row’s score. Inserting them before the answer can.

If your score dropped, two common causes:

1) The new guesses moved the answer down. Check whether you appended or merged/re-sorted.
2) Run-to-run noise. The GPU stages in the public pipelines aren’t bit-reproducible. I’ve seen identical code score 0.437 and 0.440. With ~130 public molecules, one molecule changing rank moves the score by ~0.008.

A quick check: diff the two submission.csv files and compare, for each molecule, the position of its old top-1 in the new list.

---   comment by Antriksh Arya (2026-10-14, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
yeah, thanks I figured it out later, this public test set is a bit weird with only about 132 public molecules and almost half of it are novel architectures

---     comment by Aryan Awasthi (2026-10-14, votes {'canUpvote': True}):
That matches what others are estimating. Bull’s CV-fitted class shares in the “Validation strategy” thread put class 3 at ~52%, so “almost half novel” is consistent. It also explains why re-ranking gains look big offline and tiny on the LB.

Out of curiosity, are you attacking the novel ones with candidate generation (beyond PubChem/COCONUT), or still within the existing pools? On my side, an independent fingerprint+ranker engine merged by RRF only moved things +0.001, so I suspect the remaining headroom is mostly in class 3.

---     comment by Antriksh Arya (2026-10-14, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
yeah its is in class 3, reranking can get you gains but only through rule based reranking and even then the ceiling is low.
for class 3 you will have to generate candidate and that's the toughest part because you get so less hits on the LB

---     comment by Aryan Awasthi (2026-10-14, votes {'canUpvote': True}):
yeah makes sense, that’s exactly what I’m seeing too. big gains offline, almost nothing on the LB 

I’m thinking of trying generation from analogs instead of de novo. Take the closest library hits (usually same scaffold, different side chain), tweak them a bit (add/remove CH2, OH, sugar etc.) and only keep the ones that match the formula. Then rank them normally.

did you try any de novo generators? or is the hit rate too low to be worth the runtime?


=== TOPIC 749430 | Rerun / Rescore Complete | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749430 | by inversion (ADMIN) | votes 1 | posted 2026-10-14 | last 2026-10-14
All notebooks that were submitted before the update to the metric and the hidden test set have been rescored. You'll notice previous notebooks have slight changes to scores.


=== TOPIC 749209 | Is using PubChem (structures and metadata) allowed as external data? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749209 | by Masa.Yamashita_00 (TOPIC) | votes None | posted 2026-10-14 | last 2026-10-14
Hi everyone, and hosts,

I understand that the Rules allow external data in general, but I am not sure whether PubChem qualifies, so I would like to confirm before relying on it.

Specifically:

1. Candidate structures: Can I use PubChem compound records (SMILES / InChIKey / exact mass) to extend the candidate pool used for retrieval and ranking?

2. Metadata: Can I use PubChem-derived statistics (for example, the number of depositing substances or linked PubMed articles) as a prior or feature in a ranking model?

3. Offline use: Internet access is disabled at submission time, so I would need to upload a processed snapshot as a Kaggle Dataset and attach it to my notebook. Is this acceptable, and does the Dataset need to be public?

4. License: As far as I understand, NCBI places no restrictions on the use of PubChem itself, but individual data providers may claim rights over their records. Is there anything else participants should consider?

5. Test set: PubChem may contain the ground-truth structures of the test molecules. Is there any concern about this from the hosts' side?

Thank you in advance for any clarification.

--- comment by Marie Killian (2026-10-14, votes {'canUpvote': True}):
Thank you for asking for clarification!

1. Yes
2. Yes, PubChem-derived statistics are permitted as ranking features. Any additional information gathered by following references in PubChem would depend on the licensing of that particular source.
3. Yes, uploading PubChem data as a Kaggle Dataset for offline use is acceptable. The dataset would need to be included with a prize-eligible solution but does not need to be public during the competition.
4. See the answer to 2. 
5. No. PubChem is an allowed resource.

--- comment by None (2026-10-14, votes {}):



=== TOPIC 749412 | A safe +0.002 on E006-based notebooks: insert engine 2’s top-1 at rank 2 (0.440 → 0.442, 0.441 → 0.443) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/749412 | by Antriksh Arya (TOPIC) | votes -2 | posted 2026-10-14 | last 2026-10-14
Hi all, sharing a small, robust improvement that works on top of the current public E006 / v7c notebooks.

### The observation

The E006 pipeline fuses two candidate engines (engine 1 = v4n ranker, engine 2 = two-ranker BIO+AFIX) plus a PubChem channel. When **engine 2's own top-1 disagrees with the final rank 1**, who's right? I measured it with masked LB probes: submit a single guess per molecule and a never-matching placeholder (`CCO`) everywhere else.

| Probe (on E006) | Public score | ≈ molecules |
|---|---|---|
| Engine 2's top-1 only where it differs from E006's #1 | 0.023 | ~3 where engine 2 is right, E006 wrong |
| E006's #1 only on those same disagreements | 0.102 | ~13 where E006 is right |

So on disagreements E006 wins ~13 : 3. Swapping engine 2's pick to rank 1 is a bad idea (it scored **0.403**), but those ~3 buried answers are still worth rescuing.

### The fix: one appended cell

Where engine 2's top-1 differs from the final rank 1, keep the final #1 and **insert engine 2's top-1 at rank 2**, deduplicating by the metric key.

- It can never lose a rank-1 hit.
- Answers engine 2 got right move up to rank 2.
- The only cost is a one-rank shift of positions 2-25 on disagreement molecules.

### Results

| Base | Before | After |
|---|---|---|
| E006 | 0.440 | **0.442** |
| v7c (E006 + MetFrag-lite) | 0.441 | **0.443** |

The same +0.002 on two different bases, so it looks like a real effect rather than a lucky shuffle.

**What didn't help:** the same insert for engine 1's top-1 at rank 3 was neutral (0.442). Engine 1 and the PubChem channel rarely hold buried rank-1 answers on public (~1 molecule each, by the same probe method).

**Notebook:** https://www.kaggle.com/code/antriksharya/casmi26-v7c-e2rank2-0-443

### Credits

This builds entirely on @canqiang (E006), @saddamaditya (v7c / MetFrag-lite port), @flexonafft (metric-identity fusion), @samanyu1808 (ICE fallback), @obstacledeveloper (metric-safe tail), @ahmedberatozer (engine 1, ICEBERG/GLACIER packages), @prvsiyan and the two-ranker authors (engine 2), and everyone credited upstream. Thanks!

### One tip on probing

If you run masked probes, **never hard-code the visible test size (400)**. The hidden test has a different number of molecules. A failing `assert` in the last cell makes Kaggle silently score the previous `submission.csv`, which can give you a convincing but completely wrong probe result. That cost me a couple of days.


=== TOPIC 748552 | Are the four approved sources meant to extend coverage beyond PubChem? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748552 | by Marco Pereira (TOPIC) | votes -2 | posted 2026-10-12 | last 2026-10-14
THE QUESTION, IN ONE LINE
Do the four sources that were approved by name — COCONUT, PubChemLite, ChEBI and LIPID MAPS — contain any molecule that is NOT already in PubChem? If the intent was to extend coverage beyond PubChem, the released data does not allow it.

WHAT WE MEASURED (and how)
We measured, against our local instrument (a sample of 2,000 identity+scaffold-disjoint queries), how many ground truths each source contains that are NOT already in PubChem:

source	% unique truths vs PubChem	note
COCONUT 10-2024 (already in our pool)	0.1000% (2 of 2,000)	already integrated · +0 truths
PubChemLite	0	already integrated · +0
ChEBI	0 (0.0004% on the scorer_key ruler)	not separable on disk
LIPID MAPS	0 (0.0022% in train + visible test)	+33 candidates, +0.004%
UNION of the four (dedup by InChIKey)	0.1000% — TWO molecules	marginal = 0.001 of MRR
⇒ The union reaches 90.55% coverage; PubChem ALONE already gives 90.45%. On the scorer_key, both give exactly 89.48% — the union adds nothing.

And no single source pays for itself: running the pipeline with one source only — COCONUT 0.1065 · PubChemLite 0.1040 · LIPID MAPS 0.0140 · ChEBI 0.0000 — all of them below our own pool (0.1480). So not even substitution is justified.

Our reading: the approved sources are, in practice, PubChem re-indexed (95.19–99.99%). They cannot contain what PubChem does not have — and that is precisely what we would need.

WHY THIS MATTERS FOR THE COMPETITION
We measured where the answers are and where we reach:

the ground truth sits in the PubChem formula bucket 89.85% of the time;
our pool reaches 13.90% of queries;
and 75.35% of the truths that sit inside the bucket fall outside what we deliver.
⇒ Roughly 11% of the answers are NOT in PubChem. That fraction is what none of the four sources can reach — the most the union adds is 2 molecules out of 2,000.

THE REQUEST, AND IT IS NARROW
A structure collection that is largely ABSENT from PubChem — or, if that is not possible, confirmation that the competition dataset was designed so that the answer IS in PubChem, so that we stop looking for coverage outside it and focus on what exists.

Two natural candidates, if it helps: LOTUS (v11) and NP Atlas — we measured them without using them in any kernel, and they add 0.0435% and 0.0007% respectively on the train+visible-test ruler (+940 and +65 candidates). Small, but it is the only direction with a measured marginal gain.

And the compliance question, which matters most: is using a collection not approved by name subject to the same compliance rules already answered in 741359, 744338 and 744556? If it is, we would rather have the answer than the assumption.

WHAT WE ARE NOT ASKING
we are not asking for hidden-test data, nor for anything that reveals the private split;
we are not asking for a rule exception — if the answer is "there is no complementary collection", that is a useful answer and we will stop this line of investigation;
we are not asking for a deadline — the competition is long and we know there are other questions in the queue.
WHAT WE WILL DO WITH THE ANSWER
"There is no complementary collection" ⇒ we close the coverage line and turn our attention to what exists (an answer that saves weeks);
"Here is collection X" ⇒ we audit provenance from inside the artifact (our usual practice: manifest/hashes against names already approved), measure the marginal coverage before integrating, and only then build;
"The answer is in PubChem by design" ⇒ we change direction and treat the bottleneck as ordering/ambiguity, with a corrected ruler.
Thank you for your time — and for the work on "Rerun test dataset updated" and on RemoveStereochemistry, which we verified and which did not cost us any score.


--- comment by Marie Killian (2026-10-13, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Competitors are not limited to the external datasets that have been explicitly approved by name. Other publicly available datasets may be used, provided they comply with the competition’s external-data rules and applicable licensing requirements.

By definition, class 3 structures are not in PubChem at all and must be predicted de novo.

--- comment by Marco Pereira (2026-10-14, votes {'canUpvote': True}):
Thank you — that answers our question, and it closes a line we had been pursuing for three weeks.

We had asked whether the four sources named in the approved list were meant to extend coverage beyond PubChem. Your answer is that the list is not a ceiling: "Competitors are not limited to the external datasets that have been explicitly approved by name."

We then did the measurement your answer made possible, and it is worth reporting back, because the result is about the DATA and not about the rules.

We measured eight publicly available structure collections (LOTUS v11, NP Atlas, COCONUT, PubChemLite, ChEBI, LIPID MAPS, HMDB, MassSpecGym) for how much of each is genuinely absent from PubChem, and how many evaluation answers each contributes that PubChem alone does not:


=== TOPIC 745832 | Eligibility question about external pretrained models | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745832 | by Joakim Eklund (TOPIC) | votes None | posted 2026-10-04 | last 2026-10-14
Hi David,

I have a narrow eligibility question about external pretrained models.

Suppose a publicly released model was trained on a public dataset that includes community spectra whose annotations were derived from matching against NIST, but does not redistribute the proprietary NIST library itself.

Would such pretrained weights be eligible for CASMI26, or would any NIST-derived subset need to be excluded and the model retrained?

Thanks!

--- comment by Joakim Eklund (2026-10-07, votes {'canUpvote': True}):
Thank you, David. One narrow follow-up on inference inputs: we generate our own candidate structures for each unknown spectrum, and each candidate has a molecular formula derived from that candidate structure. Would it be permitted to use that candidate-derived formula as an input when scoring that same candidate with an eligible pretrained model, provided that no ground-truth formula or structure is used? The scores would only be used to rerank candidates sharing the same molecular formula, not to compare scores across different formulas.

---   comment by Marie Killian (2026-10-14, votes {'canUpvote': True}):
Yes, using molecular formulas for candidate structures as inputs to an eligible pretrained model is permitted.

--- comment by David Healey (2026-10-07, votes {'canUpvote': True}):
Actually I will make an exception here after looking into it more.  There is at least one dataset in GNPS that has this form, with fairly old and small NIST data.  We'll say if it was on GNPS well before the competition started (say, 6 months), and hasn't been taken down, its fair game. 

---   comment by Amin (2026-10-09, votes {'totalVotes': 1, 'canUpvote': True, 'totalUpvotes': 1}):
Thank you, David, that is very helpful. To make sure we apply it correctly, could you confirm whether it covers the GNPS spectral library GNPS-NIST14-MATCHES (https://external.gnps2.org/gnpslibrary)? As far as we understand, it holds spectra from public GNPS/MassIVE datasets whose structure annotations came from matches against NIST14, and it has been publicly downloadable from GNPS for several years.

If it is covered, may we use it (a) as reference spectra for library matching at inference time and (b) as training data for our own models? We would not use any NIST library itself or any model trained on NIST data.

Thanks again!

---     comment by David Healey (2026-10-09, votes {'canUpvote': True}):
Yes, specifically GNPS-NIST14-MATCHES is allowed, because it has been in the GNPS open repository for many years and we won't require everyone to remove it from their GNPS library dumps.  Allowed for library matching and training.

However, I believe NIST would consider any newly created such datasets to be derivatives and in violation of their license.

--- comment by David Healey (2026-10-07, votes {'canUpvote': True}):
@joakim thank you, interesting question.  I'm inclined to say yes, this would be a derivative of NIST and NIST does not allow derivatives.  And it would give you annotated data that is only available because of access to NIST.  But if you point me to the dataset in question I will take a look in more depth, there may be a well established exception.


=== TOPIC 742265 | Clarifications: eligibility of public model weights, live grader version, accepted GPUs | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742265 | by Fernando Faria (TOPIC) | votes None | posted 2026-09-21 | last 2026-10-14
Three questions for the hosts/staff, so teams don't find out late.

**1. Public artifacts derived from train.parquet.** Some public Kaggle datasets contain model weights or ranker-training rows that were produced from `train.parquet` (CC BY-NC 4.0) and are labelled CC0 by their uploader. Given thread 741844 and the MIT winner license: may a prize-eligible solution use such third-party artifacts as published, or must the weights be trained by the submitting team from `train.parquet`? Does the answer change for weights a team trained itself on `train.parquet`?

**2. Grader version.** Is the live scorer identical to the published `metric/casmi-mean-reciprocal-rank` (v13)? In v13, an unparseable guess only consumes a rank position, and I checked locally with RDKit 2026.03.3 that filler after the correct answer does not change the score. One forum post (thread 742088) reports a submission padded with filler SMILES scoring 0.000, so I'd like to be sure the live grader treats invalid SMILES the same way.

**3. Accelerators.** The Overview says "GPU Notebook <= 9 hours" without naming a GPU. Are P100 sessions accepted for submissions, or only T4? (Some earlier Kaggle code competitions refused P100.)

Thanks!

--- comment by Abhinav Kumar (2026-10-04, votes {'canUpvote': True}):
Thanks, David, that's very helpful on pretrained weights. One follow-up on code, so teams don't find out late:
some public models are loaded through small Python files (a model definition and a featurization module) that
carry no licence header, and the dataset licence field says "Other". For a prize-eligible solution, do such
files need an explicit OSI-approved licence (rule 3.6.c), or is attaching them to a public competition notebook
enough (3.6.b)? And for winners (2.8), is citing and linking public weights sufficient, or must the winner's
package include training code that reproduces them?

---   comment by Marie Killian (2026-10-14, votes {'canUpvote': True}):
Hi @abhinavkumar93 ! 

Use of public competition datasets and code shared by other competitors (including code files inside public models) is allowed, provided they come from permissible sources and comply with applicable licensing requirements. 

For pretrained model weights, citing or linking the weights alone is not sufficient. The original training code and access to the permitted training data needed to reproduce them must also be available.


--- comment by Marie Killian (2026-09-28, votes {'canUpvote': True}):
We've clarified 2 and 3:

2: The live scorer is identical to the published casmi-mean-reciprocal-rank v13. It has not changed. We are investigating the concerns raised in the thread you referenced.

3: The P100s have been sunsetted. Here's a post with the announcement and suggestions of alternative options. (https://www.kaggle.com/discussions/product-announcements/735239)

--- comment by David Healey (2026-09-25, votes {'canUpvote': True}):
I will address #1, and we'll double check with the Kaggle hosts on #2 and #3.

Yes, any open source models trained on train.parquet are fair game.  train.parquet is compiled from open source libraries and we are essentially just redistributing them with some minor touching up and normalization.  


=== TOPIC 748065 | Prize eligibility: shared model datasets without published training code (yes/no needed) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748065 | by Fasil (TOPIC) | votes 5 | posted 2026-10-10 | last 2026-10-13
Hello hosts,

Many public notebooks, including most of those above about 0.40 on the public leaderboard, load pretrained artifacts from participant-shared Kaggle datasets. Examples: ahmedberatozer/casmi26-v4b-models, casmi26-v3-models, casmi26-fpnet-full1 and casmi26-v2-pool, and prvsiyan/casmi26-fp-models-v2. These datasets are labelled "Other" (described as non-commercial) or CC BY-NC-SA, and for some of the weights the training code has not been published.

The rules ask winners to deliver training code and to license their solution under an OSI-approved licence. The welcome post says that solutions built on data or tools that cannot be commercially licensed will not be eligible to win. On 5 October you confirmed that models trained on train.parquet, and redistributed artifacts of them, are fine.

Could you please confirm three points, so that teams can plan their final selections?

(1) Is a solution that loads such third-party weights as-is prize-eligible if the team cannot deliver the code that trained them? Or must every model used at inference be retrained with code the winner can deliver?

(2) Does a "non-commercial" or CC BY-NC-SA label on a participant-shared dataset, derived only from train.parquet and public databases, make a solution that uses it ineligible?

(3) Does the final compliance check apply only to a team's two selected submissions, or to all of its submissions?

A short yes or no on each would settle a question raised in several threads (745072, 745841). Thank you.

--- comment by David Healey (2026-10-13, votes {'canUpvote': True}):
1.  No, for now any winning solution needs to be able to be reproducible. If there's no way to retrain the weights can be retrained on allowed datasets, or to that would be a problem. 

2. No, solutions derived from open source datasets even with NC, are fine to use. 

3. I believe the compliance check only applies to the selected submissions, but will clarify if otherwise


=== TOPIC 748363 | Licence clarification for CC-BY-NC-SA external datasets | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748363 | by Zaid Wali (TOPIC) | votes 2 | posted 2026-10-11 | last 2026-10-13
Several widely used public datasets for this competition are licensed CC-BY-NC-SA-4.0 (non-commercial, share-alike), and others list "other" or no licence. Rule 6a requires external data to be "publicly available and equally accessible to use by all Participants of the Competition for purposes of the competition at no cost," and rule 5a.3 exempts incompatible-licence data from the winner's open-source grant. Could the host confirm whether CC-BY-NC-SA-4.0 datasets, and datasets with "other" or unspecified licences that are freely downloadable on Kaggle, count as compliant external data for prize-eligible submissions?

--- comment by David Healey (2026-10-13, votes {'canUpvote': True}):
Those should be fine but feel free to ask about specific instances.  For external data we're mostly worried about datasets with very restrictive redistribution licenses, like NIST


=== TOPIC 748799 | Is a model pretrained only on public MassIVE/GNPS data allowed if its authors monitored a NIST20 probe during pretraining? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748799 | by HIDEYO CHIBA (TOPIC) | votes None | posted 2026-10-13 | last 2026-10-13
Hi organizers, a quick eligibility question about Discussion 744470 (NIST-trained solutions are disqualified).

We are considering the self-supervised DreaMS backbone (Bushuiev et al., Nat. Biotechnol. 2025; weights on Zenodo 10997887, CC BY 4.0). Its pretraining data is GeMS only (public MassIVE/GNPS LC-MS/MS files). We would not use any of the released fine-tuned heads, since some of those were fine-tuned on NIST20/MoNA, and we would fine-tune only on train.parquet / MassSpecGym.

One detail: during pretraining, the authors' code logged a validation metric computed by a separate linear probe trained on a NIST20+MoNA subset. The backbone itself received no gradients from NIST data (the probe ran under torch.no_grad), but the released checkpoint might have been chosen partly by looking at that metric.

Would using this self-supervised backbone be considered "using NIST" under the rule? Thank you!

--- comment by David Healey (2026-10-13, votes {'canUpvote': True}):
If the model weights aren't a derivative of NIST then they are not in violation of the nist license so should be fine.  

---   comment by HIDEYO CHIBA (2026-10-13, votes {'canUpvote': True}):
Thank you very much, David, for the quick and clear answer!

Just to confirm our understanding: we will use only the self-supervised DreaMS backbone (ssl_model.ckpt, pretrained on GeMS / public MassIVE data), which is not derived from NIST. We will not use any of the released fine-tuned heads, since some of those may have been trained on NIST20. Any further training on our side will use only the competition data and other permitted sources.

Thanks again for clarifying, and for hosting this competition!


=== TOPIC 748357 | Rule 2.4.b: does a model trained on MassSpecGym (MIT) count as redistribution of competition data? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748357 | by Truthseeking (TOPIC) | votes 1 | posted 2026-10-11 | last 2026-10-13
Hello organisers,

Rule 2.4.b prohibits redistributing Competition Data to non-participants. Could you confirm in writing whether the following are permitted in a prize-eligible, open-source (MIT) winning solution:

A model or retrieval library trained on MassSpecGym (MIT, Bushuiev et al. 2024) and on public spectral libraries with licences CC BY 4.0 or CC0 (MoNA, Zenodo 11193898 "GNPS cleaned", record-level MassBank records under CC BY 4.0), with attribution.
A model trained on the Competition Data (train.parquet) and released with the solution.
We are not redistributing the Competition Data or the test set; the question is whether the trained artefacts and the rebuilt public-source library fall within the rules.

Thank you.

--- comment by David Healey (2026-10-13, votes {'canUpvote': True}):
Yes those are all fine.  


=== TOPIC 745615 | Non-commercial inputs: prize-ineligible only, or also excluded from the final leaderboard and medals? | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745615 | by Amin (TOPIC) | votes 1 | posted 2026-10-03 | last 2026-10-13
Hi David and the Enveda team,
Thank you for the licensing note in the welcome post (741359) and for the NIST ruling (744470). One point is still unclear,
and it affects what teams build for their final selections.
Several public notebooks near the top of the public leaderboard attach datasets whose Kaggle licence is "Other
(non-commercial)" or CC BY-NC-SA, for example mirrors of ChEBI / LIPID MAPS and some pretrained-model and candidate-pool
datasets. The notebook authors point this out themselves.
The Competition-Specific Rules (5.a.3) say a winner "does not need to grant an open source license" for input data or
pretrained models with an incompatible licence. The welcome post says solutions built on data or tools that cannot be
commercially licensed "will not be eligible to win", and that you "reserve the right to disqualify any submission that
does not comply".
Could you clarify:
1. Is a solution that uses non-commercial-licensed inputs (and no NIST) only ineligible for prizes, or will it also be
removed from the final private leaderboard and medal ranking?
2. If a top-ranked team is prize-ineligible for this reason, does the prize pass to the next prize-eligible team, as in
the Foundational Rules ("Determining Winners", 7.b: "In the event a potential winner is disqualified for any reason,
the Submission that received the next highest score rank will be chosen as the potential winner")?
3. How will compliance be checked for teams that do not claim a prize, i.e. medal positions?
4. For prize-seeking teams, does the welcome-post guidance take precedence over section 5.a.3? In other words, should
every non-commercial input (data, pretrained weights, candidate databases) be treated as not allowed?
A clear answer now would help everyone plan their final submissions.
Thank you!

--- comment by Marie Killian (2026-10-13, votes {'canUpvote': True}):
Open-source datasets with noncommercial licensing provisions are permitted, provided they otherwise comply with the competition rules. A noncommercial license does not automatically make a solution ineligible for prizes or medals.

All submissions must comply with the competition rules, regardless of whether a team is pursuing prizes or medals. Submissions found to be noncompliant may be disqualified and removed from the leaderboard. 

If a potential winner is disqualified, prize eligibility will be determined according to the competition’s Foundational Rules.


=== TOPIC 748540 | COCONUT natural products with Morgan + MACCS fingerprints (no pickle) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748540 | by Aryan Awasthi (TOPIC) | votes None | posted 2026-10-12 | last 2026-10-12
I’ve shared 436k COCONUT 2.0 natural products, sorted by mass, with precomputed Morgan-2048 + MACCS fingerprints in plain Parquet/NumPy, so there’s no pickle to load and no RDKit needed to use them. The description has a 10 ppm window example and code to add the training structures yourself (they can’t be redistributed).

Dataset: https://www.kaggle.com/datasets/aryanawasthiteykik/casmi26-coconut-morgan-maccs-fingerprints
It matches the outputs of my spectrum→fingerprint model: https://www.kaggle.com/datasets/aryanawasthiteykik/casmi26-spectrum-to-fingerprint-mlp

Credit to @prvsiyan 's COCONUT candidates dataset and to the COCONUT team. Feedback welcome.


=== TOPIC 748270 | Table: which datasets, data and models can be used (host answers) | https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/748270 | by Nebou Rocket (TOPIC) | votes 17 | posted 2026-10-11 | last 2026-10-11
I summarized which datasets, data and models can be used, in a table. Each row quotes the host's reply in the linked thread.

| Dataset / data / model | Can use? | Host reply | Thread |
| :--- | :--- | :--- | :--- |
| `train.parquet` and models trained on it | Yes | "can be treated effectively as open-source and any model trained on it is fine, redistributed artifacts are fine" | [745841](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745841) |
| Datasets that are non-commercial only because they come from `train.parquet` | Yes | "any datasets that are only noncommercial by inheriting from train.parquet are fine to use" | [745072](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745072) |
| MassSpecGym and models trained on it | Yes | "we consider MassSpecGym and models trained on it and released with permissive licenses as fair game" | [742991](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/742991) |
| GLACIER / ICEBERG (MassSpecGym-trained) | Yes | "MassSpecGym is allowed, so is GLACIER" / "GLACIER/ICEBERG, DreaMS and ChEBI/LIPID MAPS are all fine" | [744338](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744338), [745841](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745841) |
| DreaMS | Yes | "DreaMS weights are allowed" | [745604](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745604) |
| ChEBI / LIPID MAPS | Yes | "GLACIER/ICEBERG, DreaMS and ChEBI/LIPID MAPS are all fine" | [745841](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745841) |
| CFM-ID 4 | Yes | "CFM ID 4 is fine" | [743774](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743774) |
| Newer GNPS / MassBank / MoNA releases | Yes | "Newer releases of public datasets are fine to use and CC BY-SA records are acceptable" | [745228](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745228) |
| GNPS-NIST14-MATCHES | Yes | "Allowed for library matching and training" | [745832](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745832) |
| Enveda-180 Zenodo release | Yes | "Data in the Zenodo release of Enveda-180 are fine to use" | [745148](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745148) |
| PubChem | Yes | "PubChem structures for retrieval are acceptable" / "submitting subsets of PubChem is fine" | [741857](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741857) |
| COCONUT | Yes | "the large molecule libraries like PubChem and COCONUT that are generally treated as open source" are fine | [745072](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745072) |
| NIST (and models trained on it) | No | "any solution using or trained on NIST will be disqualified" | [744470](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/744470) |
| Newly created NIST-derived datasets | No | "NIST would consider any newly created such datasets to be derivatives and in violation of their license" | [745832](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/745832) |
