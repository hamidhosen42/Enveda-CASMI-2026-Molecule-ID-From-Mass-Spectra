# Audit of CASMI26_CLAUDE_0495_NOTEBOOK_FIXES_EXPERIMENTS.zip (2026-11-21)

Base: work/tp/t0.ipynb, SHA-256 50fdafc36ce77406dd400aa07bfd1d8b7d431b2092d7275ffb63dc4135d1d4a3 (fork of
taeyangg4/casmi26-lb-0-495-network-fr-p5-tail, public 0.495; AP1-AP6 were built from this file). Not modified.

## Code checks
- All 7 .py files compile. test_handoff.py: 6/6 PASS (synthetic, 1 molecule, local RDKit 2025.09.2 substituted for the
  pinned version by the test itself). These test logic only, not ranking quality.
- patch_0495_notebook.py on the real base: validates (network 26, APEX 27, FR 35, P5 37), writes 3 variants with only
  cell 27 instrumented and a new cell 28. Globals used by the probe (PIPELINE_DONE, ROOT, INPUT, COMP) exist in the base.
- Probe fails closed without a public Kaggle dataset + manifest -> as shipped it changes nothing (diagnostic = R1 = R2).
- Minor: probe takes library_max as max per molecule, APEX takes .first(); test only covers one molecule.

## Decisive check: is GNPS2 reference coverage new? (work/top1121/gnps2_overlap.py, MGFs from library.gnps2.org)
| Library | spectra | unique k14 | in train | NEW vs train+extlib+MassBank | new & in pool |
|---|---|---|---|---|---|
| NIH-NP ROUND2 POSITIVE | 7,782 | 3,390 | 3,376 | 14 | 6 |
| NIH-NP ROUND2 NEGATIVE | 1,852 | 1,420 | 1,416 | 4 | 1 |
| GNPS-LIBRARY | 12,730 | 4,256 | 4,046 | 180 | 115 |
| TUEBINGEN NP | 941 | 331 | 312 | 15 | 15 |
| LEAFBOT | 779 | 289 | 285 | 0 | 0 |
Train spectra are already searched by the frozen pipeline's own library engine, so structures in train are covered.

## Decision
GNPS_R1 / GNPS_R2 REJECTED: the proposed library (NIH-NP Round 2) adds 18 structures (7 in the candidate pool) out of
4,810; expected hidden-test hits ~0. Diagnostic variant not run: it would cost a GPU run to log APEX cosines we can
already get from XN/NPV logs. No dataset published, nothing pushed or submitted.
