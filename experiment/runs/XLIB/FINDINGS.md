# XLIB: extra experimental reference spectra (forum hint 1), 12-13 night

Kernel `hosen42/casmi26-xlib` (`work/xlib/build_xlib.py`). Sources (licence per dataset / row): yehudaitkin zenodo-top128 (CC BY 4.0),
arsen123 FragHub novel refs (CC BY 4.0; FragHub March 2026 = Zenodo 18888110 CC BY 4.0), sergiomalv open MS/MS (CC BY-SA 4.0 per row),
aryanawasthiteykik GNPS community (CC0), develuse extclean (MassBank 2026.11 + GNPS MULTIPLEX, CC BY / CC BY-SA per row).
Rows whose source name contains nist / isdb / in-silico / predict dropped (39). Library kept = structures absent from train.parquet:
651,777 spectra, 285,883 structures, 15.9M peaks; 152,454 exact duplicate spectra removed; no missing keys or masses; every
row's SMILES regenerates its InChIKey-14.

False fires (cohort C, the truth never in the novel library, so any novel hit >= t is wrong):
- v1, all query spectra: 15 of 516 at t 0.80 (12 at 0.90). Inspection: 4 other formula, 1 the truth itself under another key,
  10 same-formula isomers. Most cohort query spectra come from public libraries, so this overstates nothing about the test.
- v2, timsTOF query spectra only (189 molecules, closest to the hidden test): 3 at 0.80, 1 at 0.85, 1 at 0.90 (kmin 4);
  kmin 8: 2 at 0.80. When the truth's own spectra are in the library (180 of 189), the top hit is the truth at t 0.80 for
  149 of 150 fires (true-hit rate 83 %); at 0.85: 128 of 180.

Coverage vs the libraries XR5's APEX already reads (`hosen42/casmi26-xlib-cov`): APEX = 164,138 structures; XLIB adds
144,081 structures not in APEX or train, of which FragHub 142,494 (zenodo128 1,314, openmsms 146, extclean 118, gnpscc0 62).
FragHub's new structures include 124k negative-mode ones; FragHub lists ISDB (in silico) and MetaboAnalyst among its inputs.
Open question being checked (`hosen42/casmi26-xlib-fhsrc`): are the MetaboAnalyst rows predicted spectra? If yes they must be
dropped (in-silico insertion XIW3I scored 0.531).

## v3 / v4 and submission (12-13 23:30-23:50)
- FragHub's MetaboAnalyst rows (290,074 spectra, 148,473 structures) are rule-based in-silico spectra (templated intensities 0.1-0.4,
  identical fragment lists across [M-H]- / [M+HCOO]- / [M-H-H2O]- for one structure). Dropped in v3 (`metaboanalyst` in the name filter).
- v4 deploy library = structures in neither train.parquet nor the APEX libraries (GNPS-full ext_meta + MassBank harmonized; 164,138
  structures): **10,665 spectra, 2,740 structures** (zenodo128 4,923 rows, FragHub GNPS/MoNA 3,690, extclean 1,353, openmsms 606,
  gnpscc0 93); licences CC BY 4.0 / CC BY / CC BY-SA / CC0. No missing keys or masses.
- False fires (timsTOF query spectra of 189 cohort molecules, truth never in the library): 2 at cos >= 0.75 (kmin 6), 1 at >= 0.85.
- XL smoke (`hosen42/casmi26-xl-smoke`): unit 7/7; on the cohort the cell fired on exactly the 2 molecules the kernel's search found
  (same keys, same cosines): LZFZMUMEGBBDTC tier 1 (truth was rank 1 -> rank 2, -0.5), UZKQTCBAMSWPJD tier 2 (truth stays rank 1, 0).
  Cohort cost -0.001 MRR; the gain side (test truths inside the 2,740 structures) cannot be measured offline.
- Submitted with the user's explicit instruction ("আজকে 4টা"): XL ref 59822157 (23:49), XFL = XF3 + XL ref 59822204 (23:50).
