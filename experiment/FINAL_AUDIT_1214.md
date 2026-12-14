# Final read-only audit of XF3 and XFU (2026-12-14 16:57 Asia/Dhaka)

No GPU job, no submission, no change to either candidate. Model development frozen.

## Identity, scores and versions

| | XF3 | XFU |
|---|---|---|
| Submission ref | 59821847 (2026-12-13 17:41 UTC) | 59840077 (2026-12-14 02:00 UTC) |
| Status / public score | complete / **0.535** | complete / **0.535** |
| Kernel | hosen42/casmi26-xf3, Version 1, scriptVersionId 382367348 | hosen42/casmi26-xfu, Version 1, scriptVersionId 382512527 |
| Local notebook | experiment/XF3.ipynb (git-tracked), sha256 ad2d9003... | experiment/XFU.ipynb (untracked), sha256 f7b9206e... |
| Local code cells vs Kaggle source (API pull) | 41/41 identical | 41/41 identical |
| Pre-submit checks (run logs) | version, code cells identical, GPU on, internet off, datasets, kernels, competition: all True; 400 rows, 25/25 | same, all True |
| Output size | 550,964 B | 550,964 B |

## Final selection status (Kaggle UI, read only, 16:50)
**0/2 selected.** Kaggle: "If less than 2 are selected, Kaggle will automatically select from your best scoring submissions."
Four submissions tie at 0.535 (XFU, XF2W, XFL, XF3), so auto-selection may not pick XF3 + XFU. The user must select them manually
before the deadline. Nothing was clicked.

## Deadline
API deadline 2026-12-14T23:59:00Z = **2026-12-15 05:59 Asia/Dhaka (UTC+6)**; page showed "13 hours to go" at 16:50.
5 submissions per UTC day; UTC 12-14 used 3 (XT3, XTU, XFU), 2 left.

## Data sources and licences (identical for XF3 and XFU: 23 datasets + 2 kernels + competition data; all checked via API)
All 23 datasets are public. Licences: CC BY-NC-SA 4.0 (samartalwar massbankharmonized, taeyangg4 extlib + fr3to25, dmitriigluzdov
v4g assets, ishankarnick x1full / vt0 / vtlp / vtpid), CC0 (5 jnliang scorers, sanpier catalogue), Apache 2.0 (sanpier spectrum model),
Other-in-description (dmitriigluzdov fold-safe-fpnet / NP table / NP panel / PubChem prior, ahmedberatozer iceberg / glacier /
fiora-os-v1), Unknown (metric/rdkit wheel = Kaggle's RDKit, BSD upstream). Kernels: popwenman/casmi26-scorer-train-v80 public;
**hosen42/casmi26-isdbw private (ours)**.
Rules s.6a: external data must be publicly available and equally accessible at no cost; no pre-deadline disclosure thread is required
by the rules (winners must describe and share code under s.2.8).

## Checkpoint licensing and training provenance
- MassSpecGym ICEBERG / GLACIER (frozen_0465 cell 41): allowed by host, 761105 (2026-11-23). VERIFIED.
- FIORA OS v1.0.0: MIT code, trained on MSnLib v7 (CC BY 4.0), no NIST, training code public (fiora-train). The FIORA paper model
  (NIST'17) is not used. VERIFIED.
- ISDB v5 (CFM-ID 4 in-silico, Zenodo 14887271 CC BY 4.0): host 743774 "CFM ID 4 is fine". VERIFIED.
- jnliang V7/V9/V10/V11 scorers: training code public in jnliang/casmi26-scorers-training-code (CC0, found 12-11); checkpoint
  sha256 not yet compared with its checkpoint_configs.json. LOW-MEDIUM.
- ishankarnick/casmi-scorer-x1full: CC BY-NC-SA, trained with the sanpier Apache kit, config in dataset, original training notebook
  removed. LOW-MEDIUM.
- Other neural / ranker artifacts: training code shipped (work/elig/AUDIT.md). OK.
- NIST: XR5 cell 18 EXTLIB_NIST_CLEAN drops NIST rows; GNPS-NIST14-MATCHES rows allowed by host.

## Shared dependency risk
XF3 and XFU load exactly the same 25 sources; they differ only in the FIORA rule parameters (FIO_W2). Any eligibility ruling hits both.
The only lower-risk hedge scored is S3C (0.521, no jnliang / ICE-GL) - far below; not recommended.

## Prediction diversity (cohort smoke outputs: XT3S pre-ICE = XF3 cell, XTUS pre-ICE = XFU cell; hidden-test outputs are not downloadable)
XF3 vs XFU: rank 1 differs on 17 / 516 lists (3.3 %); 499 lists identical; same top-25 candidate sets. XIW3 vs XF3 30 (5.8 %),
XIW3 vs XFU 47 (9.1 %). On cohort the 17 differing lists: XFU right 10, XF3 right 2. The two picks are near-duplicates.

## Public leaderboard (API, 16:45; 7,374 teams)
Team rank **363**, SILVER (silver cut = rank 368 at 0.535; 126 teams tie at 0.535, ranks 308-433). Gold cut rank 24 = 0.555;
top 50 = 0.547; top 100 = 0.543; 0.536 = ranks 272-307.

## Unresolved items
1. URGENT, user action: select XF3 (59821847) and XFU (59840077) as finals in the Kaggle UI (now 0/2).
2. LOW: hosen42/casmi26-isdbw is a private kernel used by both finals (derived from public CC BY 4.0 data); making it public removes
   any doubt (user decision; publishing needs the user's yes).
3. LOW-MEDIUM, unchanged: jnliang checkpoint hashes not compared; x1full training notebook removed. Shared by both finals and by the
   public 0.524-0.535 lineage.
4. Preservation: experiment/XFU.ipynb, sources_XFU.json, work/fiora/cell40_XFU.py and the 12-14 experiment files are untracked; the
   fio_block.py edits for XFU are uncommitted. Nothing deleted. A local git commit would preserve them (needs the user's yes).
