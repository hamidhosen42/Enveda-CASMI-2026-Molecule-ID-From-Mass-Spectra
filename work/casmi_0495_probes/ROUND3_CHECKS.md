# Round-3 GPT patches (gpt/CASMI26_0495_ROUND3_CLAUDE_PAPER_SCREEN_PATCHES.zip) — 3 owner-approved checks, 2026-11-21

Nothing was run on Kaggle; no submission; no notebook executed. Patched notebooks only written to scratch.

## Check 1: patches vs the real 0.495 notebook
- work/tp/t0.ipynb SHA-256 50fdafc3… (unchanged before/after).
- APEX cell 27 normalized SHA = 2ee1ffff… = GPT's BASE_SHA. All 7 patches apply cleanly (context match, ast.parse OK).

## Check 2: MassBank harmonized (samartalwar/casmi-2026-spectral-library-massbankharmonized/spectra.parquet, 139,744 rows)
- Has `precursor_mz` (double) and `adduct`; `is_casmi_subset` is a real bool -> **E07 inert, killed**.
- Usable rows 139,096; measured precursor present in 115,115. E01 moves 29,154 references (>10 ppm from exact_mass±H):
  - gains correct placement for non-H adducts: [M]+ 2,605, [M+HCOO]- 1,014, [M+Na]+ 1,008, acetate ~1,750, [M+NH4]+ 318, …
  - **but also moves ~15,800 [M+H]+/[M-H]- references** whose recorded precursor is nominal/rounded (median 633 ppm,
    Δ ≈ +0.6 Da; LC-ESI-QTOF 9,676, LC-ESI-QQ 4,953). Today these sit at the correct exact_mass±H; E01 would push them
    outside the 10 ppm window and silently remove matches that APEX can make now. **E01 as written: reject.**
  - Fix (E01b, not written/run): keep exact_mass±H for [M+H]+/[M-H]-; for other recognized adducts use
    exact_mass + theoretical adduct offset (or the measured value only if it agrees with that within 10 ppm).
- Licences mixed (CC BY 48,669; CC BY-NC-SA 32,754; CC BY-SA 21,630; dl-de/by-2-0 20,658; CC BY-NC 8,434; CC0 6,951);
  the dataset is already used by the public 0.495 notebook.

## Check 3: data/test.parquet (400 molecules, 1,213 timsTOF spectra; whether it equals the hidden rerun test is unverified)
- Adducts: [M+H]+ 959, [M-H]- 193, [M+CH2O2-H]- 31, [M+Na]+ 22, [M+NH4]+ 4, [M+K]+ 2, [M+Cl]- 2 spectra.
- Molecules with any non-H adduct: 38; with Na/NH4/K: 20 -> upper bound of molecules E01b could touch.
- `collision_energy_ev` is a **list** (e.g. [20, 40, 60]); E02 does float(list) -> TypeError -> ce=None -> **E02 never
  fires (bug)**. If parsed, 353 molecules have a CE spread >= 8 eV.
- E03: 107 molecules have >= 2 recognized adducts (mostly [M+H]+ and [M-H]- of the same molecule).

## Verdict
| Patch | Status |
|---|---|
| E01 | reject as written (drops ~15.8k valid H-adduct refs); E01b fix is the only candidate worth a CPU count run |
| E02 | inert (list CE bug); even fixed, targets the 0.74–0.80 band that AP6 showed neutral |
| E03 | applies; rank-2 only, band 0.74–0.80; low expected value |
| E04 | literal-SMILES compare -> practically never fires; attacks the +0.007 band; reject |
| E05 | rare; negligible |
| E06 | hygiene, < 0.001 |
| E07 | inert (bool column); killed |

## E01b static upper bound (2026-11-21, work/casmi_0495_probes/e01b_static_count.py, read-only)
- E01b re-places 6,593 MassBank references (1,402 structures; [M]+ 2,667, [M+Na]+ 1,135, formate 881, acetate 1,190,
  [M+NH4]+ 337, ...); 0 [M+H]+/[M-H]- references move (as designed).
- data/test.parquet: 27 molecules get a re-placed reference inside APEX's precursor window, but **0** reach cosine
  >= 0.80 with >= 4 peaks (0 even at 0.75-0.80). Upper bound of E01b list changes on this test file = 0 -> E01b rejected,
  no Kaggle run needed. (Caveat: assumes data/test.parquet is representative of the hidden rerun test.)

## CORRECTION (2026-11-21, APDIAG kernel hosen42/casmi26-apdiag)
APEX's own reference set and cosine give **0** hits >= 0.80 (12 pairs >= 0.6 in total) on the visible
competition test.parquet (400 molecules, 1,213 spectra), although APEX demonstrably fires on the hidden test (AP4 off
0.488 vs 0.495). The visible test file therefore does not contain the hidden spectra. The E01b and new-GNPS2 static
counts above ("0 molecules") were measured on this file and are NOT evidence about the hidden test. Those two
experiments are undecided, not rejected.
