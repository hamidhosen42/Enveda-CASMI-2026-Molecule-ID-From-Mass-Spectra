# RGEA pre-registration — addendum 2 (2026-11-21)

Refers to `PREREG.md` (SHA-256 7d3adfcf21dae675a5bd44c60b66d71172862ae0fd622e69d9513f069041161d, hashed
2026-11-20T19:20:14Z, committed in acefea0 at 2026-11-21T04:20:52Z) and `PREREG_ADDENDUM.md` (addendum 1,
committed in c2c74ba at 2026-11-21T06:19:29Z).

Written 2026-11-21T06:38Z at repository HEAD 1084ad2. Its SHA-256 and commit are recorded at commit time; the
commit time of this file is its registration time.

State when this addendum was written: same as addendum 1. Phase 1 (RG1 candidate windows and the B0 fold-0
fingerprint baseline) is done. No RGEA model, router, ranker, or expert B2-B5 has been implemented, and no result
for any of them has been computed. Neither T1 nor T2 has been scored with anything other than B0.

Reason for this addendum: an external manuscript review (2026-11-21) found an inference-incompatible
definition of expert B4 and an ambiguity in how the reference-availability regimes are tested. Both are fixed here,
before any result exists.

The primary metric, the test sets, the candidate rule, the baselines B0-B3, and the claim rule of PREREG.md are
unchanged.

## 1. Expert B4 (analog library): candidate-level exclusion (correction)

The manuscript draft said B4 excludes "the query's own structure". At inference the answer is unknown, so that rule
would use the target label. It is replaced by:

- B4(q, c) = highest modified cosine between the merged query spectrum and the library spectra of structures s with
  Tanimoto(s, c) >= 0.7 **and s != c** (InChIKey first block). The exclusion depends only on the candidate c.
- The same rule is used when building features for fold-0 training, fold-0 validation, T1, and T2.
- B4 = 0 with an indicator "no analog in library" when no structure qualifies; the number of qualifying analog
  structures is a second feature.
- A check that is run and reported before scoring T1/T2: for every split, the B4 feature code receives no answer
  identity (unit test: permuting the answer labels of a list leaves all B4 values unchanged).

## 2. Direct library match is not a candidate feature

No candidate-level feature uses the library spectra of the candidate's own structure (no direct-match cosine, no
"candidate has library spectra" indicator). Such features encode training/library membership, which is the leakage
channel of manuscript Section V. Reference availability enters the model only through query-level quantities: the
highest library cosine over the whole library, l_q, and the other router inputs, which use no candidate identity.
Adding any candidate-level direct-match feature later requires a further addendum committed before any RGEA
result.

## 3. Regime simulation for training (clarification)

For fold-0 lists simulated in R1, the library used for l_q and the router inputs contains the other spectra of the
answer structure (never the query's own spectra). In R2 it contains no spectrum of the answer structure. Because
of rule 1, B4 is computed identically in both regimes; R1 and R2 differ only in what the library contains.
Regime labels for the router are these simulated labels. The R1 share of the router's training lists is 0.5.

## 4. Statement of what T1 and T2 test

In both T1 and T2 the answer has no spectrum in the library available at inference (T1: the enveda-np-examples
structures are removed from the library; T2: the structures are not in the training file and their external
references are removed). Both primary test sets therefore test regime R2 only. The claim rule applies to these
sets as registered. Claims about R1 behavior are restricted to the analyses of sections 5 and 6.

## 5. Controlled R1/R2 comparison on T1 and T2 (new secondary analysis)

Purpose: test whether the router responds to reference availability itself, rather than to differences between
datasets.

- Eligible queries: T1 and T2 queries with at least 2 spectra.
- For each eligible query, its spectra are sorted by a deterministic hash (SHA-256 of spectrum id, ascending); the
  first spectrum is the query spectrum and the others are reference spectra.
- Condition R2c: the query spectrum alone, library without any spectrum of the answer structure (as in section 4).
- Condition R1c: the same query spectrum, library plus the reference spectra of that query's answer structure.
- Both conditions use the same query spectrum and the same candidate list. They differ only in the library.
- Reported: the number of eligible queries per set; the mean router output g_R1 in R1c and in R2c, with a paired
  structure-level bootstrap CI of the difference; MRR@25 and top-1 of RGEA, B2, and B3 in each condition; and the
  paired RGEA - B2 difference in each condition.
- Exploratory. Not covered by the claim rule. Reported whatever the sign. If fewer than 30 queries in a set are
  eligible, that set's result is reported as underpowered, with no interval-based conclusion.

## 6. Router evaluation on R1 (clarification of addendum 1, item 5)

The router AUROC, Brier score, and expected calibration error of addendum 1 are computed on held-out fold-0
validation lists. These lists are simulated in both regimes with the rule of section 3. They are reported
separately from the R1c/R2c results of section 5.

## 7. Confidence intervals (clarification)

- Primary (claim rule): paired bootstrap over queries, 10,000 resamples, as in PREREG.md.
- Secondary (addendum 1, item 2): paired bootstrap over structures, 10,000 resamples. All queries of a resampled
  structure are kept together.
- Both use seed 20261121 and resample the same units for all methods (paired). No multiplicity adjustment is
  applied. The claim rule already requires the CI to exclude zero on both sets, and all comparisons are reported.

## 8. Leaderboard probes (manuscript Section IV; no effect on RGEA)

For the record: in the manuscript, the 17 probes are now described as controlled interventions, and four of them
(EL6, EL8b, NL1, NF1) are marked as bundled. The sign-test probability is reported only descriptively (tie
excluded: 17/2^16 = 2.6e-4). These are corrections of the description of existing results, not new analyses.
