# CASMI 2026: competition analysis and final-pick plan (12-12 23:05 local)

Data: public leaderboard download 12-12 21:27 local (`work/research_1212b/lb.csv`), team submission list, forum scan
(`work/research_1212b/disc2/`), public notebooks ≥ 0.530 (`work/research_1212b/kernels/`), our run logs.

## 1. Where we stand

| | |
|---|---|
| Teams | 7,302 |
| Our public score / rank | 0.532 / 444 (Hack2Publish) |
| Teams above 0.532 | 421 |
| Teams tied at 0.532 | 1,013 (ranks 422-1434; ties ordered by submission time) |
| Gold (about top 24) | ≥ 0.555 on public now |
| Silver line (top 5% = rank 365) | 0.533 (a new 0.533 would rank after the 71 earlier ones, so a new entry needs 0.534) |
| Bronze line (top 10% = rank 730) | 0.532 (we are inside it on public) |

Public = about 31% of the 400 test molecules (about 124); private = about 69% (about 276).
One molecule moving from a miss to rank 1 is worth about 0.008 on public and about 0.0036 on private.
The 1,013-team block at 0.532 is mostly copies of the same public notebooks; on private it will spread out, so one or two
extra private molecules can move a team by a hundred ranks or more. Silver therefore depends on the **private** score of
our best pick being one or two molecules better than the copy block, not on the public number.

## 2. What the teams above us did (their own forum disclosures)

| Team (public) | On top of the public stack |
|---|---|
| SpectraAI (#12, 0.558) | own forward MS/MS model (MassSpecGym pre-training, train.parquet fine-tune) |
| DragonDu (#36, 0.546) | ISDB-LOTUS in-silico spectra + own small rerankers |
| bobber (#59, 0.543) | C2 arm b + own retrains of the jnliang scorers (2 seeds) + a hard-negative rank-1 isomer scorer |
| kemaloban (0.540) | DreaMS-GINE 5-fold fine-tune |
| yuuuuuub / lowasitgoes (0.539) | ICEBERG / GLACIER fine-tuned on train.parquet |

No public notebook scores above 0.532. Two new forum threads (12-12): one team stuck at 0.532 after five variants; one
asks about shake-up risk (heavy reliance on popularity priors and public-LB-tuned post-processing).

Common thread: independent spectrum-prediction evidence (forward models / in-silico spectra). Our rule-i variants
(XI = ISDB-LOTUS, XIW = ISDB LOTUS + Wikidata) are the step in that direction that fits in the remaining time.

## 3. Our candidates

| Submission (ref) | Public | What it is | Leak-free evidence | Eligibility |
|---|---|---|---|---|
| **XR5** (59632576) | 0.532 | XR4 minus scorer-v2 (unknown licence) | base | jnliang training code public (CC0, 12-08); analog_ranker3 replaced by own R4; NIST rows dropped (`EXTLIB_NIST_CLEAN = True`, checked in the decoded code 12-12); residual: x1full |
| XR4 (59557442) | 0.532 | X531 + own R4 ranker | - | as XR5 plus scorer-v2 (unknown licence) |
| X531 / XG2 / XG3 / Z25 | 0.532 | sanpier 0.531 + lams x2 (+ gates / cap) | - | analog_ranker3 has no training code: **not for finals** |
| XR5N (59660544) | 0.532 | XR5 + cosmorin neon17 fusion (verbatim) | none | neon scorers: training code not checked |
| XR5N-J (59664637) | 0.532 | XR5 + neon17 fusion with jnliang scorers only | none | as XR5 |
| XB1-XB4 | 0.532 | XR5 + C2 arm b (ICE-covered rank-1 swap) variants | ICE/GL offline numbers leak-suspect | as XR5 |
| XC2 (59722837) | 0.532 | XR5 + neural rule N3, only when the challenger is already rank 2 | N3 on cohort C (FPNet lists): fix 21 / break 0 on 265 unseen | as XR5 |
| XC1 (59722836) | **0.526** | XR5 + N3 on all ICE-covered lists | same | rejected (−0.006) |
| XH1 (59739129) | 0.532 | XR5 with V10 seed 2 = own hard-negative fine-tune | pre-registered rule NO-GO | own training code |
| S3C (59684297) | 0.521 | jnliang-free hedge | - | shares the x1full risk |
| XI1 (committed v2, not submitted) | - | XR5 + in-silico rank-1 rule i (ISDB-LOTUS / CFM-ID 4), challenger at any rank | cohort C: 40 fires, 22 up / 12 down, +0.020 [+0.011, +0.031]; confirmation +0.015 [+0.004, +0.027]; truth masked −0.004 | as XR5 + ISDB (CC BY 4.0; host: CFM-ID 4 fine) |
| **XI2** (smoke OK 12-12, not submitted) | - | rule i, challenger already rank ≤ 2 of the final list | cohort C: 18 fires, **17 up / 0 down**, +0.016 [+0.009, +0.024]; np dev +0.035 (14/0), confirmation +0.006 (3/0); truth masked 0.000 | as XI1 |
| XI3 (59766248, submitted 12-12 23:39) | 0.532 | rule i, challenger already rank ≤ 3 | cohort C: 26 fires, 21 up / 2 down, +0.021 [+0.012, +0.031]; np dev +0.034 (14/1), confirmation +0.015 (7/1); truth masked −0.001 | as XI1 |
| **XIW3** (59765929, submitted 12-12 23:30) | **0.532** | XI3 with ISDB v5 LOTUS + Wikidata (1.0M structures instead of 150k) | cohort C: truth covered 64.9% (LOTUS 43.6%); 30 fires, 23 up / 2 down, **+0.023 [+0.014, +0.033]**; confirmation **+0.020 (9/1)**; masked −0.001 | as XI1; library = Zenodo 14887271 (CC BY 4.0) via our kernel output |
| XIW2 (GPU commit v2 OK 12-13 01:35, not submitted) | - | XI2 with the same larger library | 20 fires, 18 up / 0 down, +0.017 [+0.010, +0.025]; confirmation +0.008 (4/0); masked 0.000 | as XIW3 |

Rule i in short: the challenger is the same-formula candidate with the best cosine to its CFM-ID 4 spectrum; it moves to
rank 1 only if cosine ≥ 0.30, the leader has no in-silico spectrum or one at least 0.10 lower, all 4 neural scorers rank it
above the leader, the list is not library-guarded and arm a did not fire there; at most 30 lists; any error leaves XR5's output.

Caveat on XI2/XI3: the rank limits (2 and 3) were chosen after looking at the fires-by-rank table of the same 516 molecules
(rank 2: 17/0, rank 3: 4/2, rank 4-5: 1/5, rank 6-25: 0/5), so their cohort numbers are optimistic. The rule itself
(cosine, margin, 4/4 neural) was fixed before the cohort run.

Smoke checks (Kaggle CPU, real ISDB library, cohort lists in the fused order): XI2 fired on exactly the 18 expected lists and
XI3 on exactly the 26 expected, with identical challengers and cosine difference 0.0; 6/6 synthetic cases (error,
missing library, commit mode) leave XR5's output.
Same for XIW3 (30/30, real 2.26M-spectrum library mounted from our kernel output, rule time 187 s on 516 lists) and
XIW2 (20/20).

Expected effect on the hidden test (my estimate, not measured): about +0.002 to +0.006 MRR. The rule can only act where the
truth sits at rank 2-3 of a list that is not library-matched and has an in-silico spectrum; the share of such lists on the
hidden test is unknown (on cohort C: 30 fires in 516 lists with the larger library). Because the challenger must already be
rank 2-3, a wrong fire costs at most 0.5-0.67 of one molecule. On public that is at most one or two molecules, so 0.532-0.540
is the likely public range. (Correction 12-12 23:00: an earlier note said about 48% of test truths are in COCONUT and 52% are
unreachable; that cannot hold, because a public MRR of 0.532 needs at least 53% of molecules with the truth in the list.)

## 4. Final-pick rule

Kaggle scores a team on the better of its two picks on private, so the second pick never lowers the result; it should be
the submission with the best chance of beating XR5 on private.

1. Pick 1 = **XR5** (best public, eligibility checked).
2. Pick 2 = the in-silico variant with the best leak-free evidence whose public score is ≥ 0.532, in this order:
   **XIW3** → XI3 → XIW2 → XI2 → else **XC2** (flat on public, leak-free support, same eligibility as XR5).
   XIW3 leads because the larger library covers more truths (the test is mostly natural products, and LOTUS covers only part
   of COCONUT) at the same precision. Its downside is covered by XR5, so the order follows expected gain, not variance.
   Public differences between these variants (one molecule ≈ 0.004-0.008) are noise and do not reorder them; only a drop
   below 0.532 removes a variant.
3. S3C is dropped from the plan: at 0.521 it would not reach a medal even if XR5 were removed, and it shares the x1full risk,
   so it does not protect the silver goal. (Keep it only if the user prefers a "never zero" hedge.)

**Applied 12-13 07:30:** XIW3 scored 0.532 (ties XR5), so **pick 2 = XIW3**. XI3 also 0.532.
A tie means the rule changed no public rank-1 result, or the changes cancelled out; one rank 2→1 swap would move public by
about ±0.004. So public neither confirms nor refutes the cohort gain; the choice rests on the leak-free cohort evidence.

## 5. What would change the plan

- Any candidate with public ≥ 0.534 and the same eligibility as XR5 → becomes pick 1 or 2 (re-check its evidence first).
- A host statement against a component (jnliang scorers, x1full, ISDB) → drop every pick that uses it.
- Last submission 12-14 16:00 local; picks fixed after the last score arrives (scores take about 7.5 h).
