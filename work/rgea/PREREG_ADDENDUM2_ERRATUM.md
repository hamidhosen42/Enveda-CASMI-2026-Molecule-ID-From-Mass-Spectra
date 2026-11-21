# Erratum to RGEA pre-registration addendum 2 (2026-11-21)

Refers to `PREREG_ADDENDUM2.md` (SHA-256 289f08e25a70ae164ee3fe8eebf928ddb6807bea3d5cecae0f0346ee2be9b687,
committed in 15b4e7a at 2026-11-21T06:39:24Z). That file is left unchanged. This erratum corrects one statement
in it and records a deviation in the B2 training code. The commit time of this file is its registration time.

## 1. Corrected statement of state

Addendum 2 says: "No RGEA model, router, ranker, or expert B2-B5 has been implemented." This is wrong for expert B2.
The correct timeline (UTC) is:

- 2026-11-21 04:20: `work/rgea/build_rg2.py` (expert B2, contrastive encoder) is committed in acefea0, together
  with PREREG.md.
- 05:47: smoke run of B2 (3 epochs), Kaggle kernel `casmi26-rg2-smoke` version 1, is pushed. Cancelled at
  05:49. No output was downloaded.
- 06:35: smoke version 2 is pushed. Status at the last local poll, 06:39: running. No output of this run had been
  downloaded or inspected when this erratum was written.
- 06:39: addendum 2 is committed.

Routers, rankers, and experts B3-B5 had not been implemented when addendum 2 was committed. The statement that no
result of any RGEA component had been computed or inspected stays correct as far as the local records show. No
B2 output, curve, or T1/T2 metric has been seen.

## 2. Deviation: T1 was in the B2 training validation set

In the committed `build_rg2.py`, the diagnostic validation set of the B2 encoder contained the enveda-np-examples
structures, which are T1. The training loop computed a T1 MRR (`np_mrr`) every 8 epochs and wrote it to
`curve.json`. The script also wrote T1 and T2 MRR of B2 to `manifest.json`.

- These values did not affect training. There is no early stopping (patience 10^6), and the model used is the SWA
  average of the last 24 epochs, with a fixed epoch count.
- T1 structures were never training positives or negatives.
- Smoke versions 1 and 2 ran with this code. Their outputs are discarded unread. Smoke v2's `curve.json` and
  `manifest.json` will not be opened, apart from checking whether the run crashed.

Fix, committed together with this erratum:

- The validation set is now 1,000 hashed fold-0 'hold' structures only. An assertion fails if a T1 structure enters
  it.
- No T1 or T2 metric is computed in the B2 kernel. T1/T2 candidate scores are stored without labels. They are
  evaluated only in the pre-registered evaluation step, after every RGEA choice is fixed.
- The full 120-epoch B2 run will use only the fixed code.

## 3. Unchanged

The test sets, candidate rule, primary metric, baselines, claim rule, and items 1-8 of addendum 2 are unchanged.
