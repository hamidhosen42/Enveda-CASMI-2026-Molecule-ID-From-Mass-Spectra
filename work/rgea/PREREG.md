# RGEA pre-registration (written 2026-11-21, before any RGEA result exists)

## Test sets (fixed now; never used for training, tuning or model selection)
- T1: enveda-np-examples spectra (ingest_lib == 'enveda-np-examples', timsTOF) of the 'np' fold of
  dmitriigluzdov/casmi26-fold-safe-fpnet split.parquet; query = (structure, polarity), up to 8 spectra merged.
  Only structures present in the candidate pool are scored for ranking metrics; the others count as misses
  in the end-to-end metric.
- T2: XN = the 400 structures in work/xn/xn_keys.json (GNPS-full extlib, not in train.parquet, in the pool,
  NP-flagged, 150-1200 Da, CHNOPS+halogens), their extlib spectra in the 10 test adduct types, |ppm| <= 20,
  intensities squared back to linear; query = (structure, polarity), up to 8 spectra merged.

## Training / validation data
- Fold-0 'hold' structures of the same split (55,102), scored by fpnet_fold0 (never trained on them).
  Model selection uses a structure-disjoint validation part of fold 0 only.

## Candidates
- Pool (710,701 PubChem structures) within +-10 ppm of the neutral mass computed from the first spectrum's
  precursor m/z and adduct.

## Primary metric
- MRR@25 (InChIKey first block, identity of pool entries), per test set, with paired bootstrap 95% CI
  (10,000 resamples of queries) for differences against each baseline. Secondary: top-1, top-10.
- Strata: truth popularity above / below the median of its candidate window; T1 vs T2.

## Baselines (fixed now)
- B0 FPNet fold-0 score only.
- B1 z(FPNet) + 0.25 * pop (the public pipeline's PubChem-channel rule).
- B2 single LambdaMART on all features (no router).
- B3 rule gate (neural/spectral weight raised when best library cosine < 0.9, as in EL8b).

## Claim rule
- RGEA is reported as better than a baseline only if the CI of the paired MRR difference excludes 0 on BOTH T1 and T2.
  All results are reported whatever their sign.
