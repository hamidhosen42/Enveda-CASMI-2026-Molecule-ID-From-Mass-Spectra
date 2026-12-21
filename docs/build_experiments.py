"""Write docs/EXPERIMENTS.md from docs/submissions.csv plus the phase notes below.
usage: python docs/build_experiments.py"""
import csv, pathlib

HERE = pathlib.Path(__file__).parent
ROWS = list(csv.DictReader(open(HERE / "submissions.csv")))

# (title, first ref date, last ref date, notes)
PHASES = [
    ("Baselines", "2026-09-15", "2026-09-29", """
**Question:** how far do spectral matching and a learned ranker go?

- Analog propagation scored 0.255–0.265 public. A fast spectral cosine baseline and a two-ranker engine reached 0.342–0.350.
- Our own fingerprint models did not beat the public one: 0.333–0.335 public, against 0.342–0.346 for similar runs with the public model.
- Public two-engine notebooks (V4H, V4M) then took us to 0.378 public and 0.339 private."""),
    ("Engine fusion and a pipeline from scratch", "2026-09-30", "2026-10-15", """
**Question:** can we build our own pipeline, or is it better to improve the public one?

- Fusing two engines with ICEBERG and GLACIER raised public to 0.441 and private to 0.36–0.37.
- Our own pipeline (`own-v0.1`, `own-v0.2`) reached only 0.290 public, so we went back to the public lineage.
- The 10-12 submission scored 0.369 private. Only one submission (NF1) beat that on private before December."""),
    ("Tuning ranks 2–25", "2026-10-16", "2026-11-09", """
**Question:** which reranking signals help on the 0.47–0.48 pipeline?

- Public rose from 0.451 to 0.487. Private stayed between 0.348 and 0.359.
- A timsTOF mass prior (EB1, EB2) added 0.001 public and private.
- Our retrained neural scorers (ED7, ED8) lowered public by 0.011 and 0.030.
- A learned isomer reranker (EA1, EA2) lowered public by 0.004–0.006 but raised private by 0.002."""),
    ("Test-set network and learned rerankers", "2026-11-10", "2026-11-17", """
**Question:** can test molecules support each other, and can larger neural models replace the public ones?

- Reranking with a molecular network inside the test set gave a small gain. The best weight was 0.35 (0.492 public).
- Changing the neural ensemble weights only hurt public (EG1–EG3, EI1–EI3).
- EL8b, a new neural model combined with a gated consensus, failed badly: 0.386 public and 0.318 private."""),
    ("Library promotion and generation", "2026-11-18", "2026-11-23", """
**Question:** how strict should library matches be, and do generated neighbours help?

- External-library thresholds (AP1–AP8) were flat, or lost 0.007 public when promotions were stricter or off.
- Adding generated library neighbours at rank 2 or 3 hurt (LGA–LGC).
- **NF1** let the fragment reranker change rank 2. It lost 0.008 public and we rejected it, but it gained 0.006 private (0.373). That private score was not beaten until 12 December.
- EL10, a learned isomer reranker, shows the same pattern: −0.002 public and +0.009 private against EL4."""),
    ("Virtual natural products", "2026-11-24", "2026-11-30", """
**Question:** can enumerated derivatives reach molecules that are in no database?

- The public virtual natural-product tier brought public to 0.509, and one insertion per list (`kmax 1`) to 0.511.
- Our tuning of its margins, fill and evidence weights was flat or slightly worse.
- DreaMS library evidence (DBX1) lost 0.004 public, although it looked strong offline.
- Most submissions in this phase scored 0.356–0.362 private, below the 0.365–0.368 of the runs just before it. The public gains did not carry over."""),
    ("Overlays and isomer fusion", "2026-12-01", "2026-12-06", """
**Question:** how should ICEBERG, GLACIER and the neural scorers be fused inside groups with the same formula?

- Public work on formula consensus, analogs and selective reranking took public from 0.514 to 0.526.
- Our own analog ranker (R4), trained on structure-disjoint folds, scored the same as the original within 0.001 (S3 against C1).
- Doubling the fusion weights (X2) gave +0.001 public and +0.004 private."""),
    ("The 0.532 base and licence clean-up", "2026-12-07", "2026-12-10", """
**Question:** what can we keep if every component must be reproducible and licensed?

- Doubled fusion weights on the public 0.531 notebook gave 0.532 public and 0.368 private (X531). Quadrupling them hurt public (X4, 0.527).
- XR4 and XR5 replaced or removed components with unclear training code or licences, at a cost of 0.002 private.
- Letting an adduct-pattern prior change rank 1 (XK1) lost 0.005 public."""),
    ("Rank-1 swaps with independent evidence", "2026-12-11", "2026-12-14", """
**Question:** when is it safe to replace the leader?

- **XC1**, a neural-only swap, was rejected at 0.526 public. At 0.379 it is our best private score of all submissions.
- **XIW3** added predicted spectra from ISDB: +0.004 private.
- **XF3, XF2W and XFU** added FIORA: 0.535 public, and 0.369, 0.378 and 0.376 private.
- timsTOF ICEBERG agreement (XT3, XTU) lost 0.005 and 0.013 public, but gained 0.005 and 0.000 private.
- Final picks: XF3 and **XFU**, which set our final score."""),
]

f = lambda r, k: float(r[k])
o = ["# Experiment log", "",
     "Every submission our team made, grouped by phase, with public and private MRR@25.",
     "The table data is in [submissions.csv](submissions.csv). This file is generated by [build_experiments.py](build_experiments.py).", "",
     "**How to read it**", "",
     "- Descriptions are the ones written at submission time. \"Notebook …\" entries and \"copy\" or \"verbatim fork\" entries are mostly public notebooks we ran as they were.",
     "- The public split has roughly 125 molecules, so one molecule moving from rank 2 to rank 1 is worth about 0.004. Differences of 0.001–0.003 are within noise.",
     "- Blank scores are failed runs.", "",
     "## Phases", "", "| # | Phase | Dates (UTC) | Submissions | Best public | Best private |", "|---|---|---|---|---|---|"]
groups, used = [], 0
for t, a, b, n in PHASES:
    g = [r for r in ROWS if a <= r["date_utc"] <= b]
    groups.append(g); used += len(g)
assert used == len(ROWS), (used, len(ROWS))
for i, ((t, a, b, n), g) in enumerate(zip(PHASES, groups), 1):
    s = [r for r in g if r["public"] and r["private"]]
    o.append(f"| {i} | [{t}](#phase-{i}) | {a[5:]} to {b[5:]} | {len(g)} | {max(f(r,'public') for r in s):.3f} | {max(f(r,'private') for r in s):.3f} |")
for i, ((t, a, b, n), g) in enumerate(zip(PHASES, groups), 1):
    o += ["", f'<a id="phase-{i}"></a>', "", f"## {i}. {t}", n.rstrip(), "", "<details>", f"<summary>All {len(g)} submissions</summary>", "",
          "| Date | Ref | Public | Private | Description |", "|---|---|---|---|---|"]
    for r in g:
        d = r["description"].replace("|", "\\|").replace("<", "&lt;") or "(no description)"
        o.append(f"| {r['date_utc'][5:]} | {r['ref']} | {r['public']} | {r['private']} | {d} |")
    o += ["", "</details>"]
(HERE / "EXPERIMENTS.md").write_text("\n".join(o) + "\n")
print("wrote EXPERIMENTS.md,", used, "submissions")
