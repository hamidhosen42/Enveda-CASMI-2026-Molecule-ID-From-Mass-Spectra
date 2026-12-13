# FIORA forward-model voter (12-13 night)

**Model.** FIORA OS v1.0.0 (BAMeScience/fiora, MIT; weights trained on MSnLib v7, CC BY 4.0, no NIST), public Kaggle dataset
`ahmedberatozer/casmi26-fiora-os-v1` (weights, pinned source, scorer). Score of a candidate = mean weighted entropy similarity
between its predicted spectrum and the molecule's spectra, run on CPU.

**Cohort run.** Kernel `hosen42/casmi26-fio1` (CPU, 975 s): top 10 candidates (XIW3 order) of the 516 cohort-C molecules;
4,866 candidates scored, 13,427 predictions, 0 errors; 7 molecules have no [M+H]+ / [M-H]- spectra. 818 of 2,174 query rows
had no usable collision energy and used 35 eV.
Commands: `python3 work/fiora/build_fio.py all 10 experiment/FIO1.ipynb`, `python3 work/tools/push_cpu.py experiment/FIO1.ipynb
hosen42/casmi26-fio1 casmi26-fio1 experiment/sources_FIO1.json`, `.venv/bin/python -I work/fiora/eval_fio.py
experiment/runs/FIO1/fiora_cohort.json experiment/runs/FIO1/eval_fio.txt`.

**Leak control.** MSnLib = train.parquet `ingest_lib == pluskal_ms2`. 305 scored cohort molecules have spectra there (FIORA saw
them), 204 do not ("unseen"), 53 have neither pluskal_ms2 nor gnps spectra ("strict"). Only 23 unseen molecules are in the NP group.

**FIORA alone** is weaker than the list order (truth in scored top 10: FIORA top-1 0.47 vs list 0.555; unseen 0.50 vs 0.61).
**Ranks 2..K reordering** with FIORA: no gain at any K / weight (all intervals cross 0). Closed.
**Rank-1 swap** (challenger at rank 2-3, FIORA margin over the leader, neural votes): positive on unseen molecules.

| Rule (rank ≤ 3, margin 0.1) | all 509 | unseen 204 | confirmation half |
|---|---|---|---|
| FIORA margin + 4/4 neural | 35 fires, 23 up / 1 down | 9 fires, 8 up / 0 down | 15 fires, 12 up / 0 down |
| 4/4 neural only | 109 fires, 46 up / 14 down | 34, 15 / 4 | 44, 23 / 3 |
| 4/4 neural, FIORA disagrees (< 0) | 37 fires, 9 up / 9 down | 8, 2 / 2 | 12, 2 / 3 |
| FIORA margin only | 54 fires, 27 up / 9 down | 17, 9 / 2 | 23, 14 / 1 |

FIORA separates good neural swaps (23/1) from coin-flip ones (9/9).

**Frozen rule XF3** (parameters copied from rule i: maxrank 3, margin 0.10, 4/4 neural; plus same formula, cap 30;
`work/fiora/fio_expected.py`): 30 fires, 20 up / 1 down / 9 neutral; unseen 8 fires 7/0; confirmation 13 fires 10/0;
np 13 fires 8/1; by rank: rank 2 16/0, rank 3 4/1. dMRR on the cohort about +0.02 (grid row J3 m0.1 npos4: all +0.022
[+0.013, +0.032], unseen +0.020 [+0.007, +0.035]).

**Caveats.** (1) The margin/rank grid was looked at before freezing; the frozen values are rule i's, not the grid's best.
(2) Cohort lists are FPNet-only + neural fusion + rule i, weaker than the real pipeline's; earlier cohort gains of this size
(rule i +0.02, N3 +0.05) gave 0.532 and 0.526 on the public LB. (3) Unseen NP evidence is nil (0 fires on 23 molecules).
(4) On the test the rule needs [M+H]+ or [M-H]- spectra and a same-formula challenger at rank 2-3 that all four neural scorers
prefer; on ICE-blind lists arm a has already swapped those, so most fires will be on ICE-covered lists.

**Notebook.** `experiment/XF3.ipynb` = XIW3 + `work/fiora/fio_block.py` in cell 40 (`work/fiora/build_xf.py`); only cells 0 and 40
differ from XIW3; + dataset `ahmedberatozer/casmi26-fiora-os-v1`. Local unit tests 8/8 (4 FIORA-rule cases with a table scorer,
4 XIW3 cases). Any error / time guard / no fire leaves XIW3's output.

## XF3 CPU smoke (12-13 23:00): PASS
Kernel `hosen42/casmi26-xf3-smoke` v1 (`work/fiora/build_xf_smoke.py`): unit 8/8; cohort parity with the real FIORA model on CPU:
expected 30 fires, cell 30; missing / extra / other challenger: none; max margin difference 1e-06; rows changed 30.
Cost: setup 34 s + scoring 44 s for 103 prefiltered lists of 516 (714 predictions, 0 errors). Not GPU-committed, not submitted.

## XFG = XIW3 + GPT's pre-registered F3 thresholds (12-13 23:22): CPU smoke PASS
Rule: rank-2 challenger only, >= 3/4 neural, FIORA margin >= 0.08 over the leader and >= 0.04 over rank 3, same formula,
top 12 by margin (`work/fiora/build_xf.py XFG margin:0.08 npos:3 maxrank:2 cap:12 gap3:0.04`). GPT froze these values before
any FIORA cohort score existed. Cohort (`work/fiora/fio_expected.py ... 2 0.08 3 12 0.04`): 22 eligible, 12 written,
9 up / 0 down / 3 neutral; FIORA-unseen 4 fires 3/0; np 5 fires 3/0.
Kaggle CPU smoke `hosen42/casmi26-xfg-smoke` v2: unit 8/8 (XFG-specific cases); parity 12 of 12 expected, max margin diff 0.0;
rows changed 12; setup 36 s + scoring 73 s for 142 prefiltered lists. (v1 failed only because the unit-test expectations
were written for XF3's parameters.) XF3 smoke v2 also PASS (30/30). Neither GPU-committed nor submitted.
GPT package audit: gpt/CLAUDE_AUDIT_F3.md.

## 12-13 23:30 additions
- **T4 smoke PASS** (`hosen42/casmi26-xfg-smoke-t4` v1, GPU image: Python 3.13.16, torch 2.11.0+cu130, cuda True): unit 8/8,
  XFG cohort parity 12/12, max margin diff 0.0, FIORA setup 27 s + scoring 64 s on CPU inside the GPU session, 0 errors.
- **Outcome bug fixed** (found by an external review): `fio_expected.py` counted a rank-3 promotion that pushes a rank-2 truth to
  rank 3 as neutral. Exact reciprocal-rank outcomes (`work/fiora/analyze_fio.py`, output `analyze_fio.txt`):
  XF3 30 fires, 20 up / **3 down** / 7 neutral, dMRR +0.0193 [+0.0105, +0.0291]; unseen 8 fires 7/1, +0.0172 [+0.0049, +0.0319];
  XFG 12 fires 9/0/3, +0.0088 [+0.0039, +0.0147]; unseen 4 fires 3/0.
- Overlap: 10 of XFG's 12 fires are XF3 fires with the same challenger. XF3-only: 20 fires, 12 up / 3 down (unseen 5 fires 4/1).
- No XF3 or XFG fire on the 30 lists where rule i changed rank 1 (no reversal of XIW3 swaps on the cohort).
- FIORA + ISDB consensus (rule frozen in the script docstring before running): 9 fires, 3 up / 1 down, 8 overlap XF3, 0 unseen
  fires -> rejected.
- Generalization: pairwise accuracy (leader vs same-formula challenger at rank 2-5, exactly one true): FIORA seen 0.773,
  unseen 0.791 (no sign that FIORA's accuracy comes from memorising MSnLib); np 0.709; np-unseen 0.742 on 31 pairs vs neural 0.806.
  When FIORA and the >=3/4 neural vote agree they are right 86.5% of the time; errors are correlated (both wrong 91 vs 39
  expected if independent).
