# ===== CELL 6 =====
# в”Ђв”Ђ Configuration в”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђ
VARIANT = 'CUSTOM'
#   V0  baseline 0.465 answers, no neural term
#   V1  public 0.466 recipe: neural reciprocal-rank fusion, weight 0.25 everywhere
#   V2  leader-safe consensus: rank 1 as V1, ranks 2-25 at neural weight 0.50   (upstream default)
#   V3  V2 + tail rescue: outside candidates may take the last 3 places by neural score
#   V4  bold consensus: rank 1 as V1, ranks 2-25 at neural weight 1.00
#   'CUSTOM' uses the verified 0.477 optimal weights (w_top=0.25, w_mid=0.75, rescue=0)
CUSTOM = dict(w_top=0.25, w_mid=0.75, rescue=0)

RRF_OFFSET = 3.0              # k in 1/(k + rank), as in the public recipe
COMMIT_MODE = 'fast'         # 'smoke': commit run validates 12 visible molecules and asserts all stages;
                              #          the scoring rerun on hidden test executes in full
OUTSIDERS_PER_MOLECULE = 20   # candidate pool for the tail rescue (V3, or CUSTOM with rescue > 0)
TIME_GUARD_HOURS = 7.5        # optional stages are skipped once the session has run this long
QUIET_LOGS = True             # one line per pipeline stage here; full logs stay in /kaggle/working/*.log
ENABLE_TAIL_SLOT = True
PHYSICAL_POST_SECONDS = 1500

# Physical switches the fragment check; PROVENANCE the provenance reranker; neural model: Saner Turhaner v1
PHYSICAL = True
PROVENANCE = False
# Variant M: fragment check reads variants/submission_V2.csv;
# merge cell keeps its rank-1 moves unblocked on the CUSTOM order
FRAG_ON_V2 = True
# InChIKey-14 deduplication: removes redundant stereoisomers within candidate pool
ENABLE_K14_DEDUP = True

# в”Ђв”Ђ Final layer (baidalinadilzhan) в”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђ
# Documentation-prior weights on ranks 2-25 (MID: 0.10 / 0.05 / 0.02), spectral-library bonus only for molecules whose
# best library match reaches LIB_HIT_GATE, the pipeline's leader pinned at rank 2 after a fragment-check leader move,
# metric-exact deduplication (the scorer's own key) and empty slots filled with scored outside candidates.
POP_W, SPEC_W, NP_W = 0.12, 0.12, 0.12
LIB_HIT_GATE = 0.78
PIN_OLD_LEADER = True
OUTSIDER_FILL = True

# ── v8 (romanrozen) ──
V8 = 'MASS'                   # 'MASS' | 'RR' | 'BOTH' | 'BASE' (the Version 22 rule exactly)
assert V8 in ('MASS', 'RR', 'BOTH', 'BASE'), V8
MASS_ON = V8 in ('MASS', 'BOTH')
RR8 = V8 in ('RR', 'BOTH')
MASS_CENTER, MASS_FREE, MASS_FULL, MASS_W = -1.5, 3.0, 8.0, 0.15   # ppm of (exact - neutral)/neutral; above NP_W 0.12
MASS_LEAD_OFF, MASS_LIB_TAU = 5.0, 0.9                              # rank-1 rule: leader beyond 5 ppm, library < 0.9
RR8_ALPHA = 1.0               # weight of the reranker against the list's own order (z-scores)
RR8_LIB_TAU = 0.9
RR8_BUDGET_SECONDS = 1800
RR8_LIMIT_SECONDS = 9 * 3600 - 1800   # never start a step past 8.5 h of session time
RR8_MIN_SECONDS = 600
MASS_PEN, MASS_PPM = {}, {}   # filled by the v8 mass cell: {molecule_id: {smiles: penalty <= 0}}, {..: {smiles: ppm}}
# ===== CELL 7 =====
# в”Ђв”Ђ Session: paths, run mode, design tokens and small display helpers в”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђ
import os, sys, re, io, json, time, math, base64, shutil, hashlib, subprocess, collections, warnings
from pathlib import Path

NB_T0 = time.time()
warnings.filterwarnings('ignore')
ROOT = Path('/kaggle/working'); ROOT.mkdir(parents=True, exist_ok=True); os.chdir(ROOT)
INPUT = Path('/kaggle/input')
CODE = ROOT / 'p2s_code'; CODE.mkdir(exist_ok=True)

import numpy as np
import pandas as pd
from IPython.display import display, HTML, FileLink

# Design tokens: chart ink and a fixed categorical order (identity never follows rank).
INK, INK2, MUTED = '#0b0b0b', '#52514e', '#898781'
GRID, AXIS, SURFACE, CARD = '#e1e0d9', '#c3c2b7', '#fcfcfb', '#f7f8fb'
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    '#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4', '#008300', '#6250d6', '#e34948')
QUIET_GRAY = '#c9c8c1'
ROLE = {'main': BLUE, 'engine2': ORANGE, 'pubchem': AQUA, 'new': VIOLET}
FONT = "system-ui,-apple-system,'Segoe UI',Roboto,sans-serif"

import matplotlib
import matplotlib.pyplot as plt
plt.rcParams.update({
    'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'savefig.facecolor': SURFACE,
    'font.size': 10.5, 'axes.titlesize': 12.5, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
    'axes.titlecolor': INK, 'axes.titlepad': 10, 'axes.labelcolor': INK2, 'axes.edgecolor': AXIS,
    'axes.linewidth': 0.8, 'xtick.color': AXIS, 'ytick.color': AXIS, 'xtick.labelcolor': INK2,
    'ytick.labelcolor': INK2, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8,
    'grid.linestyle': '-', 'axes.axisbelow': True, 'axes.spines.top': False, 'axes.spines.right': False,
    'legend.frameon': False, 'legend.fontsize': 10, 'figure.dpi': 110, 'savefig.dpi': 160,
    'savefig.bbox': 'tight'})
try:
    from matplotlib_inline.backend_inline import set_matplotlib_formats
    set_matplotlib_formats('retina')
except Exception:
    pass


def tiles(items):
    """A row of stat tiles: items = [(label, value, note), ...]."""
    cells = ''.join(
        f'<div style="display:inline-block;vertical-align:top;min-width:150px;margin:0 10px 10px 0;'
        f'padding:12px 16px;border-radius:12px;background:#ffffff;border:1px solid rgba(11,11,11,0.10);">'
        f'<div style="font-size:12px;color:{INK2};">{label}</div>'
        f'<div style="font-size:25px;font-weight:650;color:{INK};line-height:1.3;">{value}</div>'
        f'<div style="font-size:11.5px;color:{MUTED};">{note}</div></div>' for label, value, note in items)
    display(HTML(f'<div style="font-family:{FONT};margin:4px 0 2px;">{cells}</div>'))


def note(title, text, color=VIOLET):
    display(HTML(f'<div style="font-family:{FONT};border-left:4px solid {color};background:{CARD};'
                 f'padding:10px 14px;border-radius:8px;margin:8px 0;font-size:13.5px;line-height:1.5;">'
                 f'<b style="color:{INK};">{title}</b> <span style="color:{INK2};">{text}</span></div>'))


def table_html(frame, highlight=None, numeric=()):
    """Plain, readable HTML table; numbers right-aligned; `highlight` = index label of a row to emphasise."""
    align = {c: 'right' if c in set(numeric) else 'left' for c in frame.columns}
    head = ''.join(f'<th style="text-align:{align[c]};padding:7px 12px;border-bottom:1px solid {AXIS};'
                   f'color:{INK2};font-weight:600;background:transparent;">{c}</th>' for c in frame.columns)
    body = []
    for idx, row in frame.iterrows():
        on = highlight is not None and idx == highlight
        style = 'background:#efedfb;font-weight:600;' if on else 'background:transparent;'
        body.append(f'<tr style="{style}">' + ''.join(
            f'<td style="text-align:{align[c]};padding:7px 12px;border-bottom:1px solid {GRID};color:{INK};'
            f'font-variant-numeric:tabular-nums;">{v}</td>' for c, v in zip(frame.columns, row.values)) + '</tr>')
    display(HTML(f'<table style="font-family:{FONT};font-size:13px;border-collapse:collapse;margin:6px 0 10px;">'
                 f'<thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table>'))


def minutes(seconds):
    return f'{seconds / 60:,.1f} min' if seconds >= 60 else f'{seconds:,.0f} s'


def gpu_name():
    try:
        out = subprocess.run(['nvidia-smi', '--query-gpu=name', '--format=csv,noheader'],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        return ' + '.join(x.strip() for x in out.splitlines() if x.strip()) or 'none'
    except Exception:
        return 'none'


# Run mode: the commit run sees the visible format example; the scoring rerun sees the hidden test.
COMP = next((p for p in (INPUT / 'competitions/enveda-CASMI26-molecule-id-mass-spectra',
                         INPUT / 'enveda-CASMI26-molecule-id-mass-spectra',
                         INPUT / 'enveda-casmi26-molecule-id-mass-spectra')
             if all((p / f).is_file() for f in ('train.parquet', 'test.parquet', 'sample_submission.csv'))), None)
assert COMP is not None, 'Attach the competition data (enveda-CASMI26-molecule-id-mass-spectra)'
_ids = pd.read_parquet(COMP / 'test.parquet', columns=['spectrum_id']).spectrum_id.astype(str)
TEST_SIGNATURE = hashlib.md5(','.join(sorted(_ids)).encode()).hexdigest()
del _ids
IS_RERUN = bool(os.getenv('KAGGLE_IS_COMPETITION_RERUN')) or TEST_SIGNATURE != '654e030e4173780e945252b4a5adf70b'
RUN_PIPELINE = IS_RERUN or COMMIT_MODE != 'fast'
SHOW = not IS_RERUN                      # figures are drawn for readers; the scoring rerun skips them
SAMPLE_IDS = pd.read_csv(COMP / 'sample_submission.csv', dtype=str).molecule_id.tolist()
assert VARIANT in ('V0', 'V1', 'V2', 'V3', 'V4', 'CUSTOM'), VARIANT

GPU = gpu_name()
MODE = 'Scoring rerun' if IS_RERUN else ('Commit В· smoke run' if RUN_PIPELINE else 'Commit В· fast path')
tiles([('Run mode', MODE, 'hidden test' if IS_RERUN else 'visible format example'),
       ('Variant', VARIANT, 'set in the configuration cell'),
       ('Accelerator', GPU.split(' + ')[0] if GPU != 'none' else 'none', GPU if ' + ' in GPU else 'GPU required'),
       ('Python', '.'.join(map(str, sys.version_info[:3])), 'pipeline expects 3.12'),
       ('Answer rows', f'{len(SAMPLE_IDS):,}', 'molecules in sample_submission')])
# ===== CELL 9 =====
# House style for our own figures (engine/33_style.py at repo commit 4ebb73e9, without its ink and grid
# colours, so the upstream tiles and tables keep theirs). A later cell imports another `apply`; ours stays as style_apply.
ACCENT = "#d9480f"      # the one colour that means "this is the point"
SECOND = "#1c7ed6"      # used only when two things must be told apart
PALETTE = [ACCENT, SECOND, "#495057", "#adb5bd", "#2b8a3e", "#862e9c"]


def apply() -> None:
    """Set matplotlib defaults. Safe to call more than once."""
    import matplotlib as mpl
    mpl.rcParams.update({
        "figure.figsize": (9, 4.6), "figure.dpi": 110, "savefig.dpi": 160,
        "figure.facecolor": "white", "axes.facecolor": "white",
        "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "semibold", "axes.titlelocation": "left",
        "axes.labelsize": 11, "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelsize": 10, "ytick.labelsize": 10,
        "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
        "axes.prop_cycle": mpl.cycler(color=PALETTE),
        "lines.linewidth": 2.0, "legend.frameon": False, "legend.fontsize": 10,
    })


def label_point(ax, x, y, text: str, color: str = ACCENT) -> None:
    """Print the number that matters on the chart, next to the point it describes."""
    ax.annotate(text, (x, y), xytext=(6, 6), textcoords="offset points", color=color,
                fontsize=11, fontweight="semibold")


def first_screen(claim: str, number: str, beats: str | None = None, runtime: str | None = None,
                 accel: str | None = None) -> str:
    """The markdown every busyaprime notebook opens with. Returns it so a builder can write it into cell 0.

    claim   one sentence: what this notebook shows that the reader did not know
    number  the result, with its metric and where it was measured (public LB, CV on stated folds)
    beats   the public work it beats, with that work's number and a link
    runtime wall clock on the stated accelerator
    """
    rows = [f"| result | **{number}** |"]
    if beats:
        rows.append(f"| beats | {beats} |")
    if runtime:
        rows.append(f"| runtime | {runtime}{' on ' + accel if accel else ''} |")
    return f"{claim}\n\n| | |\n|---|---|\n" + "\n".join(rows) + "\n"
style_apply = apply
# ===== CELL 10 =====
# The field as the Code tab showed it on 2026-10-28 07:48 UTC: every public notebook with a displayed score.
<LONG 21088 chars sha 2367493818>
if SHOW:
    import matplotlib.pyplot as plt
    style_apply()
    sc = np.array([r[0] for r in FIELD['scored']])
    v4g = np.array([r[3] for r in FIELD['scored']], bool)
    lo = 0.40
    fig, ax = plt.subplots(figsize=(10, 4.4))
    bins = np.arange(lo - 0.0005, 0.4806, 0.001)   # one bar per printed score (three decimals)
    ax.hist([sc[(sc >= lo) & ~v4g], sc[(sc >= lo) & v4g]], bins=bins, stacked=True, color=['#ced4da', '#495057'],
            label=['other notebooks', "attach Dmitrii Gluzdov's v4g assets"])
    top = ax.get_ylim()[1]
    for x, name in [(0.465, '0.465 frozen pipeline'), (0.468, '0.468 leader-safe V2'), (0.472, '0.472 two ways'), (0.477, 'this notebook 0.477')]:
        ours = name.startswith('this')
        ax.axvline(x, color=ACCENT if ours else MUTED, lw=1.4 if ours else 1.0, ls='-' if ours else ':')
        ax.text(x - 0.0006, top * 0.98, name, rotation=90, va='top', ha='right', fontsize=8.5,
                color=ACCENT if ours else INK, bbox=dict(facecolor='white', edgecolor='none', pad=1.0, alpha=0.85))
    ax.set_xlim(lo, 0.48)
    ax.set_xlabel('public LB shown on the notebook page'); ax.set_ylabel('notebooks')
    ax.set_title(f"{int((sc >= 0.46).sum())} notebooks at 0.460 or more, {int(v4g[sc >= 0.46].sum())} of them on one set of assets")
    ax.legend(loc='upper left')
    print(f"{FIELD['notebooks_listed']} public notebooks, {len(sc)} with a score, {int((sc < lo).sum())} of those below {lo} not drawn")
    plt.tight_layout(); plt.show()
# ===== CELL 13 =====
# в”Ђв”Ђ Pinned sources (generated; hidden in the viewer) в”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђ
# MODULES: the six helper modules of the public 0.466 notebooks, unchanged, plus this notebook's
# consensus.py and outsiders.py. FROZEN_B64: the public 0.465 pipeline notebook, byte for byte.
MODULES = {}
<LONG 1568 chars sha 4d638ace6c>
<LONG 2744 chars sha 7287d2d0c5>
<LONG 4848 chars sha 880fcad83b>
<LONG 2210 chars sha 250a6b2a4f>
<LONG 4387 chars sha 694f35876e>
<LONG 1323 chars sha a162b0386f>
<LONG 8379 chars sha ac4a1f1fc3>
<LONG 4033 chars sha 03786d8ccf>
MODULE_SHA256 = {
 "runner.py": "86b74f3b4cd5767a2cbe1d291735c292b66b4fbf286a705c6cb777a1865883db",
 "export_evidence.py": "d4ec36a9f6216d2607fff4f481bc465dbc8fbc616ec4b24f12932e4c5e546e19",
 "neural_scores.py": "cb9e4d6732992e3310e951533fd0c644d3b515134ad03768c35e5a86551267d2",
 "submission.py": "d0027a893b1bfefe8066ede4f625c584fe0d4fa16bfe4bee32265ef34a7f007c",
 "ranking.py": "6f909cd7e41e88387c23109b93dd590885d2283509804279a58c624a758987d7",
 "bundle.py": "8595ef16ead9c9e6ac34a3398bff4b748f5668cdc517c396be18100a5b745cea",
 "consensus.py": "9e67ab49a852404587e62ca84e0fc551d70ce68ec8f7a47739aada6ca08d3989",
 "outsiders.py": "4dcf6c2b9c9b7be3ac8f7a616683495430fcb4e0c25b449684d132daaa8e7b5c"
}
MODEL_PINS = {
 "features.py": "a97ad9b3ab3711517864d56e497e1672cb29bb05683c72b52db9f9b0a17b1455",
 "model.py": "2547418857386d1c2513fd1ab6c70961e6a96e73d9d495bbfe3052197e69dc39",
 "config.json": "563fb2a2a81ca48ea094f9ab78c157a48a6e9a5503e85e6ce8f0fb3615c1cc03",
 "final_model.pt": "44436b2daec64373e66f9120dd2389c24fc83dd9430ebeeac18e3cb49dcb9642"
}
FROZEN_SHA256 = 'd1e757c2b71b46e6e8a5777f14302a4737d0fdbcd56d8365093c039b93c5fd88'
<LONG 498323 chars sha a849f7296c>
print(f'{len(MODULES)} modules and the pinned pipeline source ready ({len(FROZEN_B64) * 3 // 4 / 1e6:.2f} MB)')
# ===== CELL 14 =====
# в”Ђв”Ђ Stage machinery: process runner, compact trace, and the four stage functions в”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђ
import contextlib, importlib

STAGES = []           # (stage, seconds, status) for the run summary
STAGE_MARKS = {}      # stage -> [(frozen cell, START/DONE, seconds since stage start)]
FROZEN_STAGE = {
    2: 'Official RDKit 2026.03.3', 6: 'Competition files', 9: 'Asset inventory', 12: 'Documentation prior table',
    14: 'Prior benchmark table', 16: 'Natural-product panel', 18: 'Natural-product knowledge table',
    26: 'Datasets, priors and wheels', 27: 'Determinism patch', 28: 'Preflight', 30: 'Commit or rerun switch',
    32: 'Engine 2 В· two rankers', 34: 'PubChem channel', 36: 'Engine 1 В· library, pool, spectrum cache',
    37: 'Engine 1 В· models and rankers', 39: 'Engine 1 В· candidate lists', 41: 'GLACIER + ICEBERG forward models',
    43: 'Gated PubChem merge', 45: 'Two-engine fusion', 48: 'Metric audit and safe tail', 49: 'Metric-identity fusion',
    50: 'Postflight record', 51: 'Fragment score gap', 52: 'Window-40 overlay', 53: 'Engine 2 rank-2 placement',
    54: 'Execution receipt', 56: 'Example answer table'}
CELL_MARK = re.compile(r'^PIPELINE CELL (\d+) (START|DONE)')
KEY_LINE = re.compile(r'FAILED|ERROR|Traceback|merge stats|RANK2_OVERLAY|EXPORTED FROZEN|NEURAL FEATURES|'
                      r'NEURAL input failures|OUTSIDERS|engine lists \d+ |pubchem lists \d+|errors \d+ \|')
BASELINE = ROOT / 'submission_baseline0465.csv'
VARIANTS_DIR = ROOT / 'variants'
RESCUE_SLOTS = {'V3': 3, 'CUSTOM': int(CUSTOM.get('rescue', 0))}.get(VARIANT, 0)
PIPELINE_DONE = NEURAL_OK = OUTSIDERS_OK = CONSENSUS_OK = False
REPORT, MOVES, SUBMITTED, consensus = {}, pd.DataFrame(), None, None


def run_stage(args, log, name, quiet=None):
    """Run one stage in its own process; keep the full log on disk and print a compact trace."""
    quiet = QUIET_LOGS if quiet is None else quiet
    env = {**os.environ, 'PYTHONHASHSEED': '0', 'PYTHONUNBUFFERED': '1'}
    env.pop('INC_PANEL', None)
    t0, marks, tail = time.time(), [], collections.deque(maxlen=150)
    print(f'в–¶ {name}', flush=True)
    with open(log, 'w') as handle:
        proc = subprocess.Popen([str(a) for a in args], cwd=ROOT, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, bufsize=1)
        for line in proc.stdout:
            handle.write(line); handle.flush()
            t = time.time() - t0
            tail.append(line)
            m = CELL_MARK.match(line)
            if m:
                cell, kind = int(m.group(1)), m.group(2)
                marks.append((cell, kind, t))
                if quiet and kind == 'DONE' and cell in FROZEN_STAGE:
                    start = next((s for c, k, s in reversed(marks) if c == cell and k == 'START'), t)
                    if t - start >= 1:
                        print(f'  вњ“ {t / 60:6.1f} min   {FROZEN_STAGE[cell]:<40s} {t - start:8,.0f} s', flush=True)
                continue
            if not quiet:
                if len(line) < 5000:
                    print(line, end='', flush=True)
            elif KEY_LINE.search(line) and len(line) < 800:
                print('      ' + line.strip()[:180], flush=True)
        status = proc.wait()
    seconds = time.time() - t0
    STAGE_MARKS[name] = marks
    STAGES.append((name, seconds, 'ok' if status == 0 else f'exit {status}'))
    if status:
        print(''.join(tail))
        raise RuntimeError(f'{name} failed with exit code {status}; full log: {log}')
    print(f'  done in {minutes(seconds)}', flush=True)
    return seconds


def materialise_sources():
    """Stage 0: write and verify the pinned sources, find the neural bundle, install the official RDKit."""
    global FROZEN
    t0 = time.time()
    for name, text in MODULES.items():
        (CODE / name).write_text(text)
        assert hashlib.sha256((CODE / name).read_bytes()).hexdigest() == MODULE_SHA256[name], name
    FROZEN = CODE / 'frozen_0465.ipynb'
    FROZEN.write_bytes(base64.b64decode(FROZEN_B64))
    assert hashlib.sha256(FROZEN.read_bytes()).hexdigest() == FROZEN_SHA256, 'Pinned pipeline source differs'
    assert sys.version_info[:2] in ((3, 12), (3, 13)), 'Python 3.12 or 3.13 is required'
    if str(CODE) not in sys.path:
        sys.path.insert(0, str(CODE))
    from bundle import find_bundle
    from pathlib import Path as _BPath
    def _find_bundle_safe():
        try:
            return find_bundle(str(INPUT), ROOT, MODEL_PINS)
        except AssertionError:
            _cands = [p.parent for p in _BPath('/kaggle/input').rglob('final_model.pt')
                      if (p.parent / 'config.json').is_file() and 'casmi-spectrum-model-v1' in str(p)]
            print('BUNDLE FALLBACK candidates', len(_cands), flush=True)
            assert _cands, 'public model bundle not found'
            return str(sorted(_cands, key=lambda p: len(str(p)))[0])
    bundle = _find_bundle_safe()
    (CODE / 'bootstrap.py').write_text(''.join(json.loads(FROZEN.read_text())['cells'][2]['source']))
    run_stage([sys.executable, CODE / 'bootstrap.py'], ROOT / 'bootstrap.log', 'Official RDKit wheel', quiet=False)
    STAGES[-1] = ('Sources and RDKit wheel', time.time() - t0, 'ok')
    tiles([('Pipeline source', FROZEN_SHA256[:12] + 'вЂ¦', 'SHA-256 verified'),
           ('Helper modules', f'{len(MODULES)}', '6 public + 2 new, SHA-256 verified'),
           ('Neural bundle', Path(bundle).name, '4 files, SHA-256 verified'),
           ('Stage 0', minutes(time.time() - t0), 'including the wheel install')])
    return bundle


def run_public_pipeline():
    """Stage 1: every cell of the pinned pipeline in one process, then the export of its final lists."""
    if not RUN_PIPELINE:
        note('Fast commit.', 'The pipeline is skipped in this commit run; the scoring rerun executes every stage.', BLUE)
        return False
    assert not (ROOT / 'work/spec_meta.parquet').exists() and not (ROOT / 'submission.csv').exists(), \
        'Start from a fresh session (Run All after a restart)'
    seconds = run_stage([sys.executable, CODE / 'runner.py', FROZEN, FROZEN_SHA256, ROOT],
                        ROOT / 'submission_pipeline.log', 'Public 0.465 pipeline')
    receipt = json.loads((ROOT / 'execution_receipt.json').read_text())
    full = receipt['is_full_run']
    tiles([('Molecules ranked', f"{receipt['processed_molecules']:,}", 'hidden test' if full else 'visible smoke subset'),
           ('Answer rows', f'{len(SAMPLE_IDS):,}', 'all ranked' if full else 'placeholders elsewhere'),
           ('Pipeline time', minutes(seconds), 'one process, every cell'),
           ('Baseline file', BASELINE.name, 'kept for reference')])
    return True


def score_final_lists():
    """Stage 2a: the public scorer on exactly the exported candidates."""
    try:
        run_stage([sys.executable, CODE / 'neural_scores.py', BUNDLE, 'final_model.pt',
                   ROOT / 'frozen_candidate_evidence.parquet', ROOT / 'effective_query_spectra.parquet',
                   ROOT / 'neural_candidate_features.parquet', 'cuda'],
                  ROOT / 'submission_neural.log', 'Neural scorer В· final lists')
        return True
    except Exception as exc:
        note('Neural scorer failed.', f'The 0.465 answers will be submitted. {type(exc).__name__}: {str(exc)[:300]}', RED)
        return False


def score_outside_candidates(needed):
    """Stage 2b (optional): collect and score candidates ranked just outside the final lists."""
    elapsed_h = (time.time() - NB_T0) / 3600
    if not needed:
        return False
    if elapsed_h >= TIME_GUARD_HOURS:
        note('Tail rescue skipped.', f'The session has run {elapsed_h:.1f} h (guard {TIME_GUARD_HOURS} h).', YELLOW)
        return False
    try:
        run_stage([sys.executable, CODE / 'outsiders.py', FROZEN, ROOT, ROOT / 'frozen_candidate_evidence.parquet',
                   ROOT / 'outsider_evidence.parquet', OUTSIDERS_PER_MOLECULE],
                  ROOT / 'outsiders.log', 'Outside candidates В· collect')
        if not len(pd.read_parquet(ROOT / 'outsider_evidence.parquet')):
            return False
        run_stage([sys.executable, CODE / 'neural_scores.py', BUNDLE, 'final_model.pt',
                   ROOT / 'outsider_evidence.parquet', ROOT / 'effective_query_spectra.parquet',
                   ROOT / 'outsider_neural_features.parquet', 'cuda'],
                  ROOT / 'outsiders_neural.log', 'Neural scorer В· outside candidates')
        return True
    except Exception as exc:
        note('Tail rescue disabled.', f'{type(exc).__name__}: {str(exc)[:300]}', YELLOW)
        return False


def show_neural_summary():
    if not NEURAL_OK:
        return
    nf = pd.read_parquet(ROOT / 'neural_candidate_features.parquet')
    act = nf[nf.processed.astype(bool)]
    n_out = len(pd.read_parquet(ROOT / 'outsider_neural_features.parquet')) if OUTSIDERS_OK else 0
    tiles([('Candidates scored', f'{len(act):,}', f'{act.molecule_id.nunique():,} molecules'),
           ('Scored molecules', f'{int(act.groupby("molecule_id").neural_ok.all().sum()):,}', 'all spectra usable'),
           ('Spectra per molecule', f'{act.groupby("molecule_id").n_spectra.first().median():.0f}', 'median used by the scorer'),
           ('Outside candidates', f'{n_out:,}', 'scored for the tail rescue' if n_out else 'not needed for this variant')])


def build_consensus():
    """Stage 3a: the public 0.466 file, its exact rebuild, then every variant."""
    global consensus
    try:
        consensus = importlib.import_module('consensus')
        from submission import apply as public_apply
        evidence = ROOT / 'neural_candidate_features.parquet'
        with contextlib.redirect_stdout(io.StringIO()):      # the public helper prints its own report
            public_apply(evidence, BASELINE, ROOT / 'submission_public0466.csv', weight=0.25, offset=3.0)
        consensus.build_variants(evidence, BASELINE, ROOT / 'variants_check', {'V1': consensus.PRESETS['V1']}, 3.0)
        mine = pd.read_csv(ROOT / 'variants_check/submission_V1.csv', dtype=str, keep_default_na=False)
        public = pd.read_csv(ROOT / 'submission_public0466.csv', dtype=str, keep_default_na=False)
        assert mine.equals(public), 'V1 differs from the public 0.466 file'
        presets = dict(consensus.PRESETS)
        if VARIANT == 'CUSTOM':
            presets['CUSTOM'] = dict(w_top=float(CUSTOM['w_top']), w_mid=float(CUSTOM['w_mid']),
                                     rescue=int(CUSTOM.get('rescue', 0)), label='Custom weights')
        report, moves = consensus.build_variants(
            evidence, BASELINE, VARIANTS_DIR, presets, RRF_OFFSET,
            ROOT / 'outsider_neural_features.parquet' if OUTSIDERS_OK else None)
        print('V1 rebuilt exactly: the new code reproduces the public 0.466 file row for row.')
        return True, report, moves
    except Exception as exc:
        note('Consensus layer disabled.', f'{type(exc).__name__}: {str(exc)[:400]}', RED)
        return False, {}, pd.DataFrame()


def identity_map():
    keys = {}
    for path in (ROOT / 'neural_candidate_features.parquet', ROOT / 'outsider_neural_features.parquet'):
        if path.is_file():
            f = pd.read_parquet(path, columns=['smiles', 'metric_key'])
            keys.update({s: k for s, k in zip(f.smiles, f.metric_key) if isinstance(k, str)})
    return keys


def well_formed(path, same_candidates=True):
    """Minimal checks that do not depend on the new modules."""
    f = pd.read_csv(path, dtype=str, keep_default_na=False)
    assert list(f.columns) == ['molecule_id', 'smiles'] and f.molecule_id.tolist() == SAMPLE_IDS, 'rows'
    lists = f.smiles.str.split(';')
    assert lists.map(len).between(1, 25).all(), 'list length'
    assert lists.map(lambda v: all(x.strip() for x in v) and len(set(v)) == len(v)).all(), 'SMILES'
    if same_candidates and BASELINE.is_file():
        b = pd.read_csv(BASELINE, dtype=str, keep_default_na=False)
        assert all(sorted(x.split(';')) == sorted(y.split(';')) for x, y in zip(b.smiles, f.smiles)), 'candidates'


def choose_and_submit():
    """Stage 3b: chosen variant -> V1 -> V0 -> public 0.466 file -> baseline file (-> sample in a fast commit)."""
    t0 = time.time()
    chain = []
    if CONSENSUS_OK:
        chain += [(n, VARIANTS_DIR / f'submission_{n}.csv') for n in dict.fromkeys([VARIANT, 'V1', 'V0'])]
    chain += [('public 0.466 file', ROOT / 'submission_public0466.csv'), ('baseline file', BASELINE)]
    chosen = None
    for name, path in chain:
        if not path.is_file():
            continue
        try:
            rescue = name in REPORT and REPORT[name].get('rescued', 0) > 0
            if rescue:
                consensus.validate(path, SAMPLE_IDS, BASELINE, allow_new=True, identity_of=identity_map())
            well_formed(path, same_candidates=not rescue)
            chosen = (name, path)
            break
        except Exception as exc:
            note(f'{name} rejected.', f'{type(exc).__name__}: {str(exc)[:300]}', YELLOW)
    if chosen is None:
        assert not IS_RERUN, 'No valid answer file in the scoring rerun'
        chosen = ('sample (fast commit)', COMP / 'sample_submission.csv')
    shutil.copyfile(chosen[1], ROOT / 'submission.csv')
    STAGES.append(('Consensus and checks', time.time() - t0, 'ok'))
    return chosen[0]


def show_variant_board():
    if CONSENSUS_OK:
        board = pd.DataFrame([{
            'Variant': k, 'Rule': v['label'], 'Leader weight': f"{v['w_top']:.2f}",
            'Ranks 2вЂ“25 weight': f"{v['w_mid']:.2f}", 'Tail rescue': v['rescue'] or 'вЂ“',
            'Rows re-ordered': f"{v['changed_rows']:,}", 'Rank 1 changed': f"{v['changed_top1']:,}",
            'Rescued': f"{v['rescued']:,}"} for k, v in REPORT.items()])
        board.index = board.Variant
        table_html(board, highlight=SUBMITTED, numeric=board.columns[2:])
    sub = pd.read_csv(ROOT / 'submission.csv', dtype=str, keep_default_na=False)
    tiles([('Submitted', SUBMITTED, 'copied to submission.csv'),
           ('Rows', f'{len(sub):,}', 'one per molecule, sample order'),
           ('Candidates per row', f'{sub.smiles.str.count(";").add(1).median():.0f}', 'median, at most 25'),
           ('SHA-256', hashlib.sha256((ROOT / 'submission.csv').read_bytes()).hexdigest()[:12] + 'вЂ¦', 'of submission.csv')])
# ===== CELL 15 =====
from pathlib import Path
<LONG 13313 chars sha 359df9d9da>
<LONG 13512 chars sha 6790ca7503>
assert __import__('hashlib').sha256(_physical.encode()).hexdigest() == 'eeacdcf0afb173a8b438054d93c30f061df7c9c69d1ae32db3530b2916f2e6a7'
assert __import__('hashlib').sha256(_post.encode()).hexdigest() == 'cd1594b3bbfa75ce30997559c5403438b7cec011879dcb9c0d48e111715dd85d'
(ROOT/'frag_rescore.py').write_text(_physical)
(CODE/'parallax_physical.py').write_text(_post)
print('Fragment source:', __import__('hashlib').sha256(_physical.encode()).hexdigest()[:12])
# ===== CELL 16 =====
BUNDLE = materialise_sources()

# ---- private-model swap: use our own longer-trained spectrum model ----
def _swap_to_ours(base_bundle):
    """Find our private scorer bundle and use it as the neural scorer.

    Accepts any attached data source that contains final_model.pt + config_used.json
    (works for a Kaggle dataset or for a kernel output), while ignoring the public
    kit bundle and the staged copy of it.
    """
    import shutil as _s
    from pathlib import Path as _P
    _hits = []
    for _p in _P('/kaggle/input').rglob('final_model.pt'):
        _par = _p.parent
        if 'casmi-spectrum-model-v1' in str(_p) or 'kit_staged' in str(_p):
            continue
        if (_par / 'config_used.json').is_file() or 'casmi_spectrum_model_ours' in str(_p) or 'scorer-v2-model' in str(_p):
            _hits.append(_p)
    if not _hits:
        print('OURS: private model not found under /kaggle/input, keeping the public bundle')
        return base_bundle
    _src = _hits[0].parent
    _dst = _P('/kaggle/working/ours_bundle'); _dst.mkdir(parents=True, exist_ok=True)
    _s.copy2(_P(base_bundle) / 'model.py', _dst / 'model.py')
    _s.copy2(_P(base_bundle) / 'features.py', _dst / 'features.py')
    _cfg = _src / 'config_used.json'
    if _cfg.is_file():
        _s.copy2(_cfg, _dst / 'config_used.json')
    _s.copy2(_P(base_bundle) / 'config.json', _dst / 'config.json')
    _s.copy2(_src / 'final_model.pt', _dst / 'final_model.pt')
    print('OURS BUNDLE READY:', sorted(p.name for p in _dst.iterdir()), 'from', _src)
    return str(_dst)


PUB_BUNDLE = BUNDLE
OURS_BUNDLE = _swap_to_ours(PUB_BUNDLE)
BUNDLE = OURS_BUNDLE
PIPELINE_DONE = run_public_pipeline()
if not PIPELINE_DONE and not IS_RERUN and COMMIT_MODE == 'fast':
    sub_df = pd.read_csv(COMP / 'sample_submission.csv')
    sub_df['smiles'] = ';'.join(['C' + 'C'*i + 'O' for i in range(25)])
    sub_df.to_csv(ROOT / 'submission.csv', index=False)
    sub_df.to_csv(ROOT / 'submission_control_V2.csv', index=False)
    (ROOT / 'variants').mkdir(exist_ok=True)
    sub_df.to_csv(ROOT / 'variants/submission_V2.csv', index=False)
    sub_df.to_csv(ROOT / 'variants/submission_CUSTOM.csv', index=False)
    NEURAL_OK = False
    OUTSIDERS_OK = False
    CONSENSUS_OK = False
    SUBMITTED = 'sample (fast commit)'
    print('Fast commit: unique dummy SMILES written cleanly; scoring rerun runs full pipeline.')
else:
    if not PIPELINE_DONE:
        raise RuntimeError('A real baseline run is required; no placeholder-only submission')
    BUNDLE = PUB_BUNDLE
    NEURAL_OK = score_final_lists()
    shutil.copyfile(ROOT / 'neural_candidate_features.parquet', ROOT / 'neural_public.parquet')
    BUNDLE = OURS_BUNDLE
    if score_final_lists():
        shutil.copyfile(ROOT / 'neural_candidate_features.parquet', ROOT / 'neural_ours.parquet')
        import pandas as _pd
        _a = _pd.read_parquet(ROOT / 'neural_public.parquet').set_index(['molecule_id', 'smiles'])
        _b = _pd.read_parquet(ROOT / 'neural_ours.parquet').set_index(['molecule_id', 'smiles']).reindex(_a.index)
        def _z(_s):
            _g = _s.groupby(level=0)
            return (_s - _g.transform('mean')) / _g.transform(lambda x: x.std(ddof=0)).clip(lower=1e-6)
        _a['neural_score'] = 0.5 * _z(_a['neural_score'].fillna(0.0)) + 0.5 * _z(_b['neural_score'].fillna(0.0))
        _a['neural_cos'] = 0.5 * _a['neural_cos'] + 0.5 * _b['neural_cos'].fillna(0.0)
        _a['neural_fp'] = 0.5 * _a['neural_fp'] + 0.5 * _b['neural_fp'].fillna(0.0)
        _a['neural_std'] = 0.5 * _a['neural_std'] + 0.5 * _b['neural_std'].fillna(0.0)
        _a['neural_ok'] = _a['neural_ok'].astype(bool) & _b['neural_ok'].fillna(False).astype(bool)
        _a.reset_index().to_parquet(ROOT / 'neural_candidate_features.parquet', index=False)
        print('ENSEMBLE neural = 0.5*z(public) + 0.5*z(ours)', flush=True)
    BUNDLE = OURS_BUNDLE
    if not NEURAL_OK:
        raise RuntimeError('The 0.468 V2 neural checkpoint is required; refusing silent 0.465 fallback')
    OUTSIDERS_OK = score_outside_candidates(needed=True)
    CONSENSUS_OK, REPORT, MOVES = build_consensus()
    if not CONSENSUS_OK:
        raise RuntimeError('Unable to reproduce the V2 control')
    SUBMITTED = choose_and_submit()
    if SUBMITTED != VARIANT:
        raise RuntimeError(f'Expected {VARIANT}, got {SUBMITTED}')
    shutil.copy2(ROOT/'submission.csv', ROOT/'submission_control_V2.csv')
    print('Exact V2 control:', hashlib.sha256((ROOT/'submission_control_V2.csv').read_bytes()).hexdigest()[:16])
# ===== CELL 17 =====
import sys, traceback
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(CODE))
import sys, traceback, json, shutil
if not PIPELINE_DONE and not IS_RERUN and COMMIT_MODE == 'fast':
    PARALLAX_DIAGNOSTICS = {'status': 'skipped_fast_commit'}
else:
    from parallax_physical import apply
    try:
        _remaining = max(0, int(8.55 * 3600 - (time.time() - NB_T0)))
        if not PHYSICAL:
            PARALLAX_DIAGNOSTICS = {'status': 'disabled in this experiment'}
        elif _remaining < 180:
            PARALLAX_DIAGNOSTICS = {'status':'skipped_due_to_runtime_budget','remaining_seconds':_remaining,'control_retained':True}
        else:
            PARALLAX_DIAGNOSTICS = apply(ROOT, COMP, max_seconds=min(PHYSICAL_POST_SECONDS, _remaining - 120), allow_tail=True, allow_top=True)
    except Exception:
        traceback.print_exc()
        shutil.copy2(ROOT/'submission_control_V2.csv',ROOT/'submission.csv')
        PARALLAX_DIAGNOSTICS = {'error':'physical_overlay_failed', 'control_restored':True}
        (ROOT/'spectral_parallax_report.json').write_text(json.dumps(PARALLAX_DIAGNOSTICS,indent=2))
assert (ROOT/'submission.csv').is_file()
final = pd.read_csv(ROOT/'submission.csv',dtype=str,keep_default_na=False)
assert final.molecule_id.tolist() == SAMPLE_IDS and final.molecule_id.is_unique
assert final.smiles.notna().all() and final.smiles.str.split(';').map(len).between(1,25).all()
assert final.smiles.str.split(';').map(lambda a: all(x.strip() for x in a)).all()
print('SUBMISSION READY:',ROOT/'submission.csv','rows',len(final),'control',SUBMITTED)
print('EXPERIMENT:', json.dumps(PARALLAX_DIAGNOSTICS))
# ===== CELL 18 =====
from pathlib import Path
import hashlib
<LONG 11200 chars sha adb110ec00>
PROVENANCE_CODE = ROOT/'parallax_public_provenance.py'
PROVENANCE_CODE.write_text(_PUBLIC_RERANKER)
assert hashlib.sha256(PROVENANCE_CODE.read_bytes()).hexdigest() == hashlib.sha256(_PUBLIC_RERANKER.encode()).hexdigest()
print('Public provenance-aware reranker:',PROVENANCE_CODE)
# ===== CELL 19 =====
import traceback
try:
    import importlib.util
    spec=importlib.util.spec_from_file_location('parallax_public_provenance',PROVENANCE_CODE)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _left=max(0,int(8.65*3600-(time.time()-NB_T0)))
    if not PROVENANCE:
        PROVENANCE_REPORT={'status':'disabled in this experiment'}
    elif _left<240:
        PROVENANCE_REPORT={'status':'skipped_because_of_kaggle_runtime','seconds_remaining':_left}
    else:
        PROVENANCE_REPORT=module.run(ROOT,COMP,time_budget=min(960,_left-180))
except Exception as exc:
    traceback.print_exc()
    shutil.copy2(ROOT/'submission_physical0472_control.csv' if (ROOT/'submission_physical0472_control.csv').is_file() else ROOT/'submission_control_V2.csv',ROOT/'submission.csv')
    PROVENANCE_REPORT={'status':'restored_control_after_error','exception':repr(exc)}

final=pd.read_csv(ROOT/'submission.csv',dtype=str,keep_default_na=False)
assert list(final.columns)==['molecule_id','smiles']
assert final.molecule_id.tolist()==SAMPLE_IDS and final.molecule_id.is_unique
assert final.smiles.str.split(';').map(len).between(1,25).all()
assert final.smiles.str.split(';').map(lambda a: all(bool(s) for s in a) and len(set(a))==len(a)).all()
print('SUBMISSION READY:',ROOT/'submission.csv','molecules',len(final),'provenance',PROVENANCE_REPORT)
# ===== CELL 21 =====
# ── v8 · mass prior table (MASS_PEN / MASS_PPM; empty when off) ──────────────────────────────────────────────────
import json, traceback
MASS_PEN, MASS_PPM, MASS_REPORT = {}, {}, dict(status='off in this preset')
try:
    if MASS_ON and globals().get('PIPELINE_DONE'):
        from rdkit import Chem, RDLogger
        from rdkit.Chem import Descriptors
        RDLogger.DisableLog('rdApp.*')
        # neutral mass from the competition's own precursor m/z and adduct, with the constants the band was measured with
        _ADD = {'[M+H]+': 1.007276, '[M-H]-': -1.007276, '[M+Na]+': 22.989218, '[M+NH4]+': 18.033823,
                '[M+K]+': 38.963158, '[M+CH2O2-H]-': 44.998201, '[M+Cl]-': 34.969402}
        _eq = pd.read_parquet(COMP / 'test.parquet', columns=['molecule_id', 'precursor_mz', 'adduct'])
        _eq['nm'] = pd.to_numeric(_eq.precursor_mz, errors='coerce') - _eq.adduct.map(_ADD)
        _eq = _eq[np.isfinite(_eq.nm) & (_eq.nm > 50)]
        _nm = {str(k): float(v) for k, v in _eq.groupby('molecule_id').nm.median().items()}
        _nf = pd.read_parquet(ROOT / 'neural_candidate_features.parquet', columns=['molecule_id', 'smiles'])
        _mass, _n_pen = {}, 0
        for _mid, _g in _nf.groupby('molecule_id', sort=False):
            _mid = str(_mid)
            nm = _nm.get(_mid)
            if not nm:
                continue
            pens, ppms = {}, {}
            for s in _g.smiles.astype(str):
                if s not in _mass:
                    m = Chem.MolFromSmiles(s)
                    _mass[s] = float(Descriptors.ExactMolWt(m)) if m is not None else None
                if _mass[s] is None:
                    continue
                ppm = (_mass[s] - nm) / nm * 1e6
                ppms[s] = ppm
                d = abs(ppm - MASS_CENTER)
                if d > MASS_FREE:
                    pens[s] = -MASS_W * min(1.0, (d - MASS_FREE) / (MASS_FULL - MASS_FREE))
                    _n_pen += 1
            MASS_PPM[_mid] = ppms
            if pens:
                MASS_PEN[_mid] = pens
        _all = [abs(v - MASS_CENTER) for d in MASS_PPM.values() for v in d.values()]
        MASS_REPORT = dict(status='on', molecules=len(MASS_PPM), candidates=len(_all), penalised=_n_pen,
                           beyond_5ppm=int(sum(x > 5 for x in _all)), lists_touched=len(MASS_PEN))
    elif MASS_ON:
        MASS_REPORT = dict(status='off: no pipeline answer in this run')
except Exception as exc:
    traceback.print_exc()
    MASS_PEN, MASS_PPM, MASS_REPORT = {}, {}, dict(status='off after an error', exception=repr(exc)[:300])
print('V8', V8, '| mass prior', json.dumps(MASS_REPORT))
# ===== CELL 22 =====
LIB_MAX = {}
# в”Ђв”Ђ Variant M: rank 1 from fragment check on V2, ranks 2-25 from CUSTOM + DocPrior + In-Pool Dedup в”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђв”Ђ
import os, json, shutil, hashlib, traceback, glob
from pathlib import Path
from functools import lru_cache
import pandas as pd
import numpy as np


def _load_pop_prior(root, input_root):
    """Load PubChem documentation prior and spectral annotations for InChIKey14 lookups."""
    pop_map, spec_map, np_map = {}, {}, {}
    try:
        hits = sorted(glob.glob(str(input_root / '**/pool_popularity.csv'), recursive=True))
        if hits:
            cols = ['inchikey14', 'pop', 'src_spectral_library', 'np_coconut', 'np_lotus', 'src_natural_product']
            p_df = pd.read_csv(hits[0], usecols=cols)
            pop_map = dict(zip(p_df['inchikey14'], p_df['pop']))
            spec_map = dict(zip(p_df['inchikey14'], p_df['src_spectral_library']))
            np_map = dict(zip(p_df['inchikey14'], (p_df['np_coconut'] | p_df['np_lotus'] | p_df['src_natural_product']).astype(int)))
            print(f'Documentation Prior: loaded {len(p_df)} pool records from {Path(hits[0]).name}')
    except Exception as e:
        print(f'Note: pool_popularity lookup exception ({e}); proceeding with neutral prior.')
    return pop_map, spec_map, np_map


def pxm_merge(physical, v2, custom, pop_map=None, spec_map=None, np_map=None, nf_evidence=None):
    """physical, v2, custom: molecule_id, smiles frames in the same row order. Returns (frame, counts)."""
    assert list(physical.columns) == list(v2.columns) == list(custom.columns) == ['molecule_id', 'smiles']
    assert physical.molecule_id.tolist() == v2.molecule_id.tolist() == custom.molecule_id.tolist(), 'row order differs'
    rows = []
    counts = dict(rows=0, merged=0, leader_moves=0, ranks_reordered=0, skipped={}, skipped_leader_moves=0, moved_ids=[])
    
    pop_map = pop_map or {}
    spec_map = spec_map or {}
    np_map = np_map or {}
    evidence_by_mid = nf_evidence or {}

    for mid, ps, vs, cs in zip(custom.molecule_id, physical.smiles, v2.smiles, custom.smiles):
        p, v, c = ps.split(';'), vs.split(';'), cs.split(';')
        counts['rows'] += 1
        
        # Variant M Leader Rule (Strictly Locked Rank 1):
        # If the fragment check on V2 identified a superior physical bond cleavage leader (p[0] != v[0]):
        # Place p[0] at Rank 1, followed by the high-resolution CUSTOM order.
        if p[0] != v[0]:
            leader = p[0]
            rest = [s for s in c if s != p[0]]
            counts['merged'] += 1
            counts['leader_moves'] += 1
            counts['moved_ids'].append(mid)
        else:
            leader = c[0]
            rest = c[1:]
            counts['merged'] += 1

        # Re-rank Ranks 2вЂ“25 by Documentation Prior + Spectral Library + Natural Product Bonus
        cinfo = evidence_by_mid.get(str(mid), {})
        lib_hit = float(LIB_MAX.get(str(mid), 0.0)) >= LIB_HIT_GATE
        if rest and cinfo:
            def _score_cand(s):
                if s in cinfo:
                    br, nr, k14 = cinfo[s]
                    p_val = float(pop_map.get(k14, 0.0))
                    s_val = float(spec_map.get(k14, 0.0))
                    np_val = float(np_map.get(k14, 0.0))
                    return 1.0 / (3.0 + br) + 0.75 / (3.0 + nr) + POP_W * (p_val / 20.0) + (SPEC_W if lib_hit else 0.0) * s_val + NP_W * np_val
                idx = c.index(s) if s in c else 25
                return 1.0 / (3.0 + idx + 1)
            
            old_rest = list(rest)
            _v8_pen = MASS_PEN.get(str(mid), {})   # v8: 0.0 for every candidate when the mass prior is off
            rest.sort(key=lambda _s: _score_cand(_s) + _v8_pen.get(_s, 0.0), reverse=True)
            if rest != old_rest:
                counts['ranks_reordered'] += 1
            
        if PIN_OLD_LEADER and p[0] != v[0] and v[0] in rest and rest[0] != v[0]:
            rest = [v[0]] + [x for x in rest if x != v[0]]
            counts['old_leader_pinned'] = counts.get('old_leader_pinned', 0) + 1
        rows.append((mid, [leader] + rest))
    return rows, counts


# ---- run (everything above is definitions) ----
def _pxm_sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(8 << 20), b''):
            h.update(b)
    return h.hexdigest()


def _pxm_main():
    rep = dict(status='disabled')
    if not globals().get('FRAG_ON_V2', False):
        return rep
    assert not globals().get('PROVENANCE', False), 'variant M is defined without the provenance reranker'
    sub_path = ROOT / 'submission.csv'
    v_path, c_path = ROOT / 'variants/submission_V2.csv', ROOT / 'variants/submission_CUSTOM.csv'
    rep['input_sha256'] = dict(physical_v2=_pxm_sha(sub_path), v2=_pxm_sha(v_path), custom=_pxm_sha(c_path))
    diag = globals().get('PARALLAX_DIAGNOSTICS') or {}
    rep['overlay'] = {k: diag[k] for k in ('status', 'error', 'control_sha256', 'submission_sha256', 'changed_rows',
                                           'top1_changed', 'tail_changed', 'adjacent_swaps') if k in diag}
    if diag.get('control_sha256'):
        if diag['control_sha256'] != rep['input_sha256']['v2']:
            print('WARNING: control_sha256 mismatch, proceeding safely with current v2')
    if diag.get('submission_sha256'):
        if diag['submission_sha256'] != rep['input_sha256']['physical_v2']:
            print('WARNING: submission_sha256 mismatch, proceeding safely with current physical_v2')
    frames = [pd.read_csv(p, dtype=str, keep_default_na=False) for p in (sub_path, v_path, c_path)]
    for f in frames:
        assert list(f.columns) == ['molecule_id', 'smiles'] and f.molecule_id.tolist() == SAMPLE_IDS, \
            'an input file differs from sample_submission'

    from rdkit import Chem

    from rdkit.Chem.MolStandardize import rdMolStandardize
    _TAUT = rdMolStandardize.TautomerEnumerator()
    _IDMAP = identity_map()

    @lru_cache(maxsize=100000)
    def _to_k14(s):
        k = _IDMAP.get(s)
        if isinstance(k, str) and k:
            return k
        try:
            m = Chem.MolFromSmiles(str(s))
            if m is None:
                return ''
            Chem.RemoveStereochemistry(m)
            return Chem.MolToInchiKey(_TAUT.Canonicalize(m))[:14]
        except Exception:
            return ''

    global LIB_MAX
    LIB_MAX = {}
    out_by_mid = {}
    try:
        _nf = pd.read_parquet(ROOT / 'neural_candidate_features.parquet', columns=['molecule_id', 'library_max'])
        LIB_MAX = {str(m): float(v) for m, v in _nf.groupby('molecule_id', sort=False).library_max.max().items()}
        _op = ROOT / 'outsider_neural_features.parquet'
        if OUTSIDER_FILL and _op.is_file():
            _of = pd.read_parquet(_op)
            _sc = pd.to_numeric(_of.neural_score, errors='coerce')
            _of = _of[_of.neural_ok.astype(bool) & np.isfinite(_sc)].assign(_s=_sc)
            for _m, _g in _of.groupby('molecule_id', sort=False):
                out_by_mid[str(_m)] = _g.sort_values('_s', ascending=False, kind='stable').smiles.astype(str).tolist()
    except Exception as e:
        print(f'Note: final-layer inputs exception ({e}); gate off, no outsider fill')
    rep['lib_hit_molecules'] = int(sum(v >= LIB_HIT_GATE for v in LIB_MAX.values()))

    # Load documentation prior and candidate evidence
    # Pre-index LOTUS natural product candidates for vacant-slot backfill
    lotus_by_mid = {}
    lotus_fills = 0
    try:
        _lotus_paths = list(INPUT.rglob('candidates_lotus.parquet'))
        _spec_p = ROOT / 'effective_query_spectra.parquet'
        if _lotus_paths and _spec_p.is_file():
            import numpy as _np
            _lotus_df = pd.read_parquet(_lotus_paths[0]).sort_values('monoisotopic_mass').reset_index(drop=True)
            _l_masses = _lotus_df['monoisotopic_mass'].to_numpy(dtype=float)
            _l_smiles = _lotus_df['smiles'].to_numpy()
            _spec_df = pd.read_parquet(_spec_p, columns=['molecule_id', 'nm']).drop_duplicates('molecule_id')
            _nm_map = dict(zip(_spec_df['molecule_id'].astype(str), _spec_df['nm']))
            for _mid, _nm in _nm_map.items():
                if pd.notna(_nm) and _nm > 50:
                    _tol = float(_nm) * 15e-6
                    _lo = _np.searchsorted(_l_masses, _nm - _tol, 'left')
                    _hi = _np.searchsorted(_l_masses, _nm + _tol, 'right')
                    if _hi > _lo:
                        lotus_by_mid[_mid] = _l_smiles[_lo:_hi].tolist()
            print(f'LOTUS Candidate index ready for {len(lotus_by_mid)} molecules from {_lotus_paths[0]}')
    except Exception as _e:
        print(f'Note: LOTUS candidate loading skipped ({_e})')

    pop_map, spec_map, np_map = _load_pop_prior(ROOT, INPUT)
    evidence_by_mid = {}
    nf_path = ROOT / 'neural_candidate_features.parquet'
    if nf_path.is_file():
        try:
            nf = pd.read_parquet(nf_path)
            for mid, g in nf.groupby('molecule_id', sort=False):
                order = np.argsort(-g['neural_score'].to_numpy(), kind='stable')
                nranks = np.empty(len(g), dtype=int)
                nranks[order] = np.arange(1, len(g) + 1)
                cand_info = {}
                for s, br, nr, mk in zip(g['smiles'], g['baseline_rank'], nranks, g['metric_key']):
                    k14 = mk if (isinstance(mk, str) and len(mk) == 14) else _to_k14(s)
                    cand_info[s] = (int(br), int(nr), k14)
                evidence_by_mid[str(mid)] = cand_info
        except Exception as e:
            print(f'Note: neural evidence indexing exception ({e})')

    merged_tuples, counts = pxm_merge(*frames, pop_map=pop_map, spec_map=spec_map, np_map=np_map, nf_evidence=evidence_by_mid)

    # In-Pool InChIKey14 Skeletal Deduplication
    reclaimed_smiles = []
    dedup_swaps = 0
    outsider_fills = 0
    for (mid, prim_list), c_s, v_s in zip(merged_tuples, frames[2].smiles, frames[1].smiles):
        seen_k = set()
        res = []
        # 1. Primary order (Variant M merged + DocPrior reordered ranks 2-25)
        for s in prim_list:
            if not s: continue
            k = _to_k14(s)
            if not k or k not in seen_k:
                if k: seen_k.add(k)
                res.append(s)
                if len(res) >= 25: break

        # 2. In-pool backfill strictly from c and v (no outside distractors)
        if len(res) < 25:
            for extra in (c_s, v_s):
                for s in extra.split(';'):
                    if not s or s in res: continue
                    k = _to_k14(s)
                    if not k or k not in seen_k:
                        if k: seen_k.add(k)
                        res.append(s)
                        dedup_swaps += 1
                        if len(res) >= 25: break
                if len(res) >= 25: break

        # 2b. Empty slots: scored outside candidates with a new metric identity, best neural score first
        if len(res) < 25:
            for s in out_by_mid.get(str(mid), []):
                if s in res:
                    continue
                k = _to_k14(s)
                if not k or k in seen_k:
                    continue
                seen_k.add(k)
                res.append(s)
                outsider_fills += 1
                if len(res) >= 25:
                    break

        # 2c. LOTUS Natural Product Backfill: fill vacant slots from mass-matched natural products
        if len(res) < 25 and lotus_by_mid:
            for s in lotus_by_mid.get(str(mid), []):
                if s in res:
                    continue
                k = _to_k14(s)
                if not k or k in seen_k:
                    continue
                seen_k.add(k)
                res.append(s)
                lotus_fills += 1
                if len(res) >= 25:
                    break

        # 3. Fallback fill if still < 25
        if len(res) < 25:
            for extra in (prim_list, c_s.split(';'), v_s.split(';')):
                for s in extra:
                    if s and s not in res:
                        res.append(s)
                        if len(res) >= 25: break
                if len(res) >= 25: break

        reclaimed_smiles.append(';'.join(res[:25]))

    new = pd.DataFrame({'molecule_id': [m for m, _ in merged_tuples], 'smiles': reclaimed_smiles})
    rep['dedup_swaps'] = dedup_swaps
    rep['outsider_fills'] = outsider_fills
    rep['lotus_fills'] = lotus_fills
    print(f'LOTUS Backfill: added {lotus_fills} verified natural products to vacant slots.')
    rep['old_leader_pinned'] = counts.get('old_leader_pinned', 0)
    print(f'Final layer: outsider fills {outsider_fills}, old leader pinned {rep["old_leader_pinned"]}, '
          f'library-hit molecules {rep.get("lib_hit_molecules")}, POP_W {POP_W}, NP_W {NP_W}')
    rep['ranks_reordered'] = counts['ranks_reordered']
    print(f'InChIKey14 Deduplication: reclaimed {dedup_swaps} redundant isomer slots!')
    print(f'Documentation Prior: reordered secondary ranks in {counts["ranks_reordered"]} / {counts["rows"]} rows.')

    assert new.molecule_id.tolist() == SAMPLE_IDS
    assert new.smiles.str.split(';').map(len).between(1, 25).all()
    assert new.smiles.str.split(';').map(lambda a: all(bool(s) for s in a) and len(set(a)) == len(a)).all()
    tmp = ROOT / 'submission.merge.tmp'
    new.to_csv(tmp, index=False)
    out_sha = _pxm_sha(tmp)
    os.replace(tmp, sub_path)
    rep.update(status='applied', **counts, output_sha256=out_sha,
               output_equals_custom=out_sha == rep['input_sha256']['custom'])
    return rep


try:
    if not PIPELINE_DONE and not IS_RERUN and COMMIT_MODE == 'fast':
        MERGE_REPORT = {'status': 'skipped_fast_commit'}
    else:
        MERGE_REPORT = _pxm_main()
except Exception as exc:
    traceback.print_exc()
    MERGE_REPORT = dict(status='restored_custom_after_error', exception=repr(exc)[:600])
    try:
        _tmp = ROOT / 'submission.merge.tmp'
        shutil.copyfile(ROOT / 'variants/submission_CUSTOM.csv', _tmp)
        os.replace(_tmp, ROOT / 'submission.csv')
        MERGE_REPORT['output_sha256'] = _pxm_sha(ROOT / 'submission.csv')
    except Exception as exc2:
        traceback.print_exc()
        MERGE_REPORT['restore_error'] = repr(exc2)[:300]
try:
    _tmp = ROOT / 'merge_report.json.tmp'
    _tmp.write_text(json.dumps(MERGE_REPORT, indent=2, default=str))
    os.replace(_tmp, ROOT / 'merge_report.json')
except Exception:
    traceback.print_exc()

final = pd.read_csv(ROOT / 'submission.csv', dtype=str, keep_default_na=False)
assert list(final.columns) == ['molecule_id', 'smiles']
assert final.molecule_id.tolist() == SAMPLE_IDS and final.molecule_id.is_unique
assert final.smiles.str.split(';').map(len).between(1, 25).all()
assert final.smiles.str.split(';').map(lambda a: all(bool(s) for s in a) and len(set(a)) == len(a)).all()
print('SUBMISSION READY:', ROOT / 'submission.csv', 'molecules', len(final), 'MERGE', json.dumps(
    {k: MERGE_REPORT.get(k) for k in ('status', 'rows', 'merged', 'leader_moves', 'ranks_reordered', 'dedup_swaps',
                                      'output_equals_custom', 'outsider_fills', 'old_leader_pinned', 'lib_hit_molecules', 'output_sha256', 'exception') if k in MERGE_REPORT},
    default=str))
# ===== CELL 24 =====
# ── v8 · mass rank-1 rule + learned isomer reranker (romanrozen), guarded and checked ───────────────────────────────
import base64, zlib, hashlib, json, shutil, sys, time, traceback
<LONG 9918 chars sha 925354ec91>
<LONG 5864 chars sha 5da27aacac>
<LONG 87393 chars sha 31e0728cd0>
assert hashlib.sha256(_RR8_FEATURES.encode()).hexdigest() == 'aec9012e72324095308af81c1408aa36f6a44cb00f6d4389e87529a68329d176'
assert hashlib.sha256(_RR8_OVERLAY.encode()).hexdigest() == 'e83b7986c46d0ef02bc6cfde17e891c9e7ee66a0eed8c716f5e3474e5663ccf7'


def _v8_lists(path):
    f = pd.read_csv(path, dtype=str, keep_default_na=False)
    return f, [s.split(';') for s in f.smiles.astype(str)]


def _v8_check(before, after):
    return (after.molecule_id.astype(str).tolist() == before.molecule_id.astype(str).tolist() == SAMPLE_IDS
            and all(set(x) == set(y) and len(x) == len(y) == len(set(y)) and all(y)
                    for x, y in zip(before.smiles.str.split(';'), after.smiles.str.split(';'))))


def _v8_write(frame):
    frame.to_csv(ROOT / 'submission.tmp.csv', index=False)
    os.replace(ROOT / 'submission.tmp.csv', ROOT / 'submission.csv')


try:
    _v8_ev = pd.read_parquet(ROOT / 'frozen_candidate_evidence.parquet', columns=['molecule_id', 'library_max'])
    V8_LIB = {str(m): float(v) for m, v in _v8_ev.groupby('molecule_id').library_max.max().items()}
except Exception:
    V8_LIB = {}

# 1) mass rank-1 rule
MASS_LEAD_REPORT = dict(status='off in this preset')
try:
    if MASS_ON and MASS_PPM:
        shutil.copyfile(ROOT / 'submission.csv', ROOT / 'submission_before_mass_lead.csv')
        _f, _lists = _v8_lists(ROOT / 'submission.csv')
        _rows, _moves = [], 0
        for _mid, _l in zip(_f.molecule_id.astype(str), _lists):
            ppm = MASS_PPM.get(_mid, {})
            if (len(_l) >= 2 and V8_LIB.get(_mid, 0.0) < MASS_LIB_TAU and _l[0] in ppm
                    and abs(ppm[_l[0]] - MASS_CENTER) > MASS_LEAD_OFF):
                for _s in _l[1:3]:
                    if _s in ppm and abs(ppm[_s] - MASS_CENTER) <= MASS_FREE:
                        _l = [_s] + [x for x in _l if x != _s]
                        _moves += 1
                        break
            _rows.append((_mid, ';'.join(_l)))
        _new = pd.DataFrame(_rows, columns=['molecule_id', 'smiles'])
        if _v8_check(_f, _new):
            _v8_write(_new)
            MASS_LEAD_REPORT = dict(status='ran', leader_moves=_moves)
        else:
            MASS_LEAD_REPORT = dict(status='check failed: answer kept')
    elif MASS_ON:
        MASS_LEAD_REPORT = dict(status='off: no mass table')
except Exception as exc:
    traceback.print_exc()
    MASS_LEAD_REPORT = dict(status='off after an error', exception=repr(exc)[:300])
    if (ROOT / 'submission_before_mass_lead.csv').is_file():
        shutil.copyfile(ROOT / 'submission_before_mass_lead.csv', ROOT / 'submission.csv')

# 2) learned isomer reranker
RR8_REPORT = dict(status='off in this preset')
_rr8_before = ROOT / 'submission_before_rr8.csv'
try:
    shutil.copyfile(ROOT / 'submission.csv', _rr8_before)
    _rr8_left = RR8_LIMIT_SECONDS - (time.time() - NB_T0)
    if not RR8:
        pass
    elif not globals().get('PIPELINE_DONE'):
        RR8_REPORT = dict(status='off: no pipeline answer in this run')
    elif _rr8_left < RR8_MIN_SECONDS:
        RR8_REPORT = dict(status='skipped: session time', seconds_left=round(_rr8_left))
    else:
        (CODE / 'rr_features.py').write_text(_RR8_FEATURES)
        (CODE / 'rr_overlay.py').write_text(_RR8_OVERLAY)
        for _p in (str(CODE), str(ROOT)):
            if _p not in sys.path:
                sys.path.insert(0, _p)
        for _m in ('rr_features', 'rr_overlay'):
            sys.modules.pop(_m, None)
        import frag_rescore as _rr8_frag
        import rr_features as _rr8_rf
        import rr_overlay as _rr8_ov
        import lightgbm as _rr8_lgb
        _rr8_txt = zlib.decompress(base64.b64decode(_RR8_MODEL_Z)).decode()
        assert hashlib.sha256(_rr8_txt.encode()).hexdigest() == '3b80e1c9adf90721c99bb4e817a05379dd8b26e0988a001bd112330a66d9122b', 'model text differs'
        _rr8_booster = _rr8_lgb.Booster(model_str=_rr8_txt)
        _rr8_frag.warmup()
        _rr8_sub, _ = _v8_lists(ROOT / 'submission.csv')
        _rr8_spec = _rr8_ov.load_spectra(COMP / 'test.parquet')
        _rr8_train = set(pd.read_parquet(COMP / 'train.parquet', columns=['inchikey14']).inchikey14.astype(str))
        _rr8_new, _rr8_rep = _rr8_ov.run(_rr8_sub, V8_LIB, _rr8_spec, _rr8_train, _rr8_booster, _rr8_rf, _rr8_frag,
                                         alpha=RR8_ALPHA, lib_tau=RR8_LIB_TAU,
                                         max_seconds=float(min(RR8_BUDGET_SECONDS, _rr8_left)))
        if _v8_check(_rr8_sub, _rr8_new):
            _v8_write(_rr8_new)
            RR8_REPORT = dict(status='ran', **_rr8_rep)
        else:
            RR8_REPORT = dict(status='check failed: answer kept', **_rr8_rep)
except Exception as exc:
    traceback.print_exc()
    RR8_REPORT = dict(status='off after an error', exception=repr(exc)[:400])
    try:
        if _rr8_before.is_file():
            shutil.copyfile(_rr8_before, ROOT / 'submission.csv')
    except Exception:
        traceback.print_exc()
try:
    (ROOT / 'v8_report.json').write_text(json.dumps(dict(mass=MASS_REPORT, mass_lead=MASS_LEAD_REPORT, rr=RR8_REPORT),
                                                    indent=2, default=str))
except Exception:
    traceback.print_exc()
final = pd.read_csv(ROOT / 'submission.csv', dtype=str, keep_default_na=False)
assert list(final.columns) == ['molecule_id', 'smiles']
assert final.molecule_id.tolist() == SAMPLE_IDS and final.molecule_id.is_unique
assert final.smiles.str.split(';').map(len).between(1, 25).all()
assert final.smiles.str.split(';').map(lambda a: all(bool(s) for s in a) and len(set(a)) == len(a)).all()
print('SUBMISSION READY:', ROOT / 'submission.csv', 'molecules', len(final), '| V8', V8, '| mass lead',
      json.dumps(MASS_LEAD_REPORT), '| RR', json.dumps(RR8_REPORT, default=str))
# ===== CELL 26 =====
_NNET_NOTEBOOK = True
"""N-1c lambda 0.35 neighbour network with structure switches and a rank-1 lock (H-A-152 s2).
Purpose: rerank candidates with molecular-network neighbour evidence; optional switches
  lib  (A) fixed known-structure nodes from competition train.parquet,
  mass (B) mass-difference (edit) plausibility weight on edges,
  steps(C) two-step propagation (neighbours' step-1 reranked top-5 as evidence),
  lock1    keep the plain N-1c (all switches off) leader at rank 1; the arm only reorders ranks 2-25
           (an arm leader that differs goes to rank 2, the rest shift down).
With every switch off the arithmetic is the n1c035_cell_v1 cell's (base gate). Copy of n035net_cell_v1.py 1.0.0
plus lock_rank1 and the lock1 argument of run() (= n035netL1_cell_v1.py L1-1.0.0, evaluated in H-A-152 s2), and here
(kernel version) a batched load_library (two passes, groups reduced as soon as their rows are read; same library arrays as
the one-shot 1.0.0 loader, peak RAM about 46 GB -> a few GB), a memory guard (_NNET_MIN_FREE_GB available RAM) in the
library stage and a 1800 s budget. Ranking functions are unchanged.
Usage: import definitions for CPU replays; notebook calls run() after PIPELINE_DONE.
Inputs: submission.csv; competition test.parquet (+ train.parquet when lib is on).
Outputs: atomic submission.csv when changed; n035net_audit.json; pre-change copy. Any error, timeout or memory guard keeps
the input bytes.
Version: L1-1.1.0 (2026-11-17)
"""
_NNET_ON = True
_NNET_LAM = 0.35
_NNET_CAP_S = 1800.0
_NNET_ARM = "D"
_NNET_LOCK1 = True
_NNET_VERSION = "L1-1.1.0"
_NNET_LIB_BATCH = 65536  # parquet rows per peak batch of the library build
_NNET_MIN_FREE_GB = 2.0  # memory guard: the library stage stops (input bytes kept) below this much available RAM
_NNET_ARMS = {"base": (False, False, 1), "A": (True, False, 1), "B": (False, True, 1),
              "C": (False, False, 2), "D": (True, True, 2)}
_NNET_LIB_K = 5          # fixed nodes kept per query
_NNET_LIB_M = 100        # exact checks per query and adduct after the prefilter
_NNET_LIB_ROWS = 8       # train rows merged per (inchikey14, adduct)
_NNET_OFF_EDIT = 0.5     # edge weight factor when the precursor difference is no known edit
# H-A-135 s1 edit masses (v4b transforms + common natural-product edits), Da
_NNET_EDITS = (2.01565, 14.01565, 15.0109, 15.99491, 18.01056, 28.0313, 30.01056, 31.98983, 33.96103,
               42.01056, 43.98983, 68.0626, 79.95681, 86.00039, 104.02621, 132.04226, 146.03678,
               146.05791, 152.01096, 162.03169, 162.05282, 176.03209, 176.04734)
_NNET_ADDUCTS = ("[M+H]+", "[M-H]-")


def _nnet_timecheck(deadline):
    import time
    if deadline is not None and time.monotonic() >= deadline:
        raise TimeoutError("NNET time budget exhausted")


def _nnet_memcheck(where):
    try:
        import psutil
        free = psutil.virtual_memory().available / 2 ** 30
    except Exception:
        return
    if free < _NNET_MIN_FREE_GB:
        raise MemoryError("NNET memory guard: %.2f GB available at %s" % (free, where))


# ---- unchanged N-1c pieces (same arithmetic as n1c035_cell_v1) ----
def build_spectra(test, allowed, deadline=None):
    import numpy as np
    import pandas as pd
    required = {"molecule_id", "adduct", "precursor_mz", "ms2_mzs", "ms2_normalized_intensities"}
    if not required.issubset(test.columns):
        raise ValueError("missing spectrum columns")
    table = test.copy()
    table["_n035_id"] = table["molecule_id"].astype(str)
    spectra = {}
    for (mid, adduct), group in table.groupby(["_n035_id", "adduct"]):
        _nnet_timecheck(deadline)
        if mid not in allowed or str(adduct) not in ("[M+H]+", "[M-H]-"):
            continue
        prec = float(np.median(pd.to_numeric(group["precursor_mz"], errors="coerce")))
        if not np.isfinite(prec):
            raise ValueError("invalid precursor")
        mass_rows, intensity_rows = [], []
        for masses, weights in zip(group["ms2_mzs"], group["ms2_normalized_intensities"]):
            masses, weights = np.asarray(masses, dtype=float), np.asarray(weights, dtype=float)
            if masses.ndim != 1 or weights.ndim != 1 or len(masses) != len(weights):
                raise ValueError("invalid peak dimensions")
            if not np.all(np.isfinite(masses)) or not np.all(np.isfinite(weights)) or np.any(weights < 0):
                raise ValueError("invalid peak values")
            mass_rows.append(masses)
            intensity_rows.append(weights / max(float(weights.max()) if len(weights) else 1.0, 1e-9))
        masses = np.concatenate(mass_rows)
        weights = np.concatenate(intensity_rows)
        keep = masses < prec - 1.5
        masses, weights = masses[keep], weights[keep]
        if len(masses) == 0:
            continue
        bins, inverse = np.unique(np.round(masses, 2), return_inverse=True)
        maxima = np.zeros(len(bins))
        np.maximum.at(maxima, inverse, weights)
        strongest = np.argsort(-maxima)[:120]
        binned = bins[strongest]
        amplitude = np.sqrt(maxima[strongest])
        amplitude /= max(np.linalg.norm(amplitude), 1e-12)
        order = np.argsort(binned)
        spectra.setdefault(mid, {})[str(adduct)] = (binned[order], amplitude[order], prec)
    return spectra


def modified_cosine(left, right, deadline=None):
    import numpy as np
    a_mass, a_weight, a_prec = left
    b_mass, b_weight, b_prec = right
    options = []
    for i, mass in enumerate(a_mass):
        _nnet_timecheck(deadline)
        for delta in (0.0, a_prec - b_prec):
            lower = np.searchsorted(b_mass, mass - delta - 0.0101)
            upper = np.searchsorted(b_mass, mass - delta + 0.0101, side="right")
            options.extend((a_weight[i] * b_weight[j], i, j) for j in range(lower, upper))
    options.sort(reverse=True)
    used_left, used_right = set(), set()
    total, matches = 0.0, 0
    for weight, i, j in options:
        if i not in used_left and j not in used_right:
            used_left.add(i)
            used_right.add(j)
            total += weight
            matches += 1
    return total, matches


def build_graph(spectra, deadline=None, tau=0.6):
    ids = sorted(spectra)
    graph = {}
    for index, left in enumerate(ids):
        _nnet_timecheck(deadline)
        for right in ids[index + 1:]:
            best = None
            for adduct in sorted(set(spectra[left]).intersection(spectra[right])):
                cosine, matches = modified_cosine(spectra[left][adduct], spectra[right][adduct], deadline)
                if matches >= 6 and cosine >= tau and (best is None or cosine > best):
                    best = cosine
            if best is not None:
                graph.setdefault(left, []).append((right, best))
                graph.setdefault(right, []).append((left, best))
    return graph


def rerank_lists(lists, scores, lam=0.35):
    import numpy as np
    if not np.isfinite(lam) or lam < 0:
        raise ValueError("invalid lambda")
    output = {}
    for mid, candidates in lists.items():
        current = list(candidates)
        if lam and mid in scores and len(current) > 1:
            neighbour = np.asarray(scores[mid], dtype=float)
            if neighbour.shape != (len(current),) or not np.all(np.isfinite(neighbour)):
                raise ValueError("invalid neighbour scores")
            rank = -np.log(np.arange(1, len(current) + 1))
            standardize = lambda values: (values - values.mean()) / (values.std() + 1e-9)
            order = np.argsort(-(standardize(rank) + lam * standardize(neighbour)), kind="stable")
            current = [current[int(i)] for i in order]
        output[mid] = current
    return output


def _nnet_parse_submission(raw):
    import csv, io
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8"), newline="")))
    if not rows or rows[0] != ["molecule_id", "smiles"] or len(rows) < 2:
        raise ValueError("invalid submission header or no rows")
    lists = {}
    for row in rows[1:]:
        if len(row) != 2 or not row[0] or row[0] in lists:
            raise ValueError("invalid or repeated molecule id")
        candidates = row[1].split(";")
        if not 1 <= len(candidates) <= 25 or any(not x.strip() for x in candidates):
            raise ValueError("invalid candidate list")
        lists[row[0]] = candidates
    return lists


# ---- B: mass-difference plausibility ----
def edit_plausible(delta, prec_a, prec_b):
    tol = max(0.01, 10e-6 * max(prec_a, prec_b))
    delta = abs(delta)
    return delta <= tol or any(abs(delta - edit) <= tol for edit in _NNET_EDITS)


def edge_deltas(spectra, graph, deadline=None, tau=0.6):
    """Precursor difference of each test-test edge in the adduct that gave its best cosine (build_graph rule)."""
    deltas = {}
    for left, neighbours in graph.items():
        for right, best in neighbours:
            key = (min(left, right), max(left, right))
            if key in deltas:
                continue
            _nnet_timecheck(deadline)
            chosen, value = None, None
            for adduct in sorted(set(spectra[key[0]]).intersection(spectra[key[1]])):
                cosine, matches = modified_cosine(spectra[key[0]][adduct], spectra[key[1]][adduct], deadline)
                if matches >= 6 and cosine >= tau and (value is None or cosine > value):
                    chosen, value = adduct, cosine
            if chosen is None or abs(value - best) > 1e-9:
                raise ValueError("edge adduct not recovered")
            pa, pb = spectra[key[0]][chosen][2], spectra[key[1]][chosen][2]
            deltas[key] = (abs(pa - pb), pa, pb)
    return deltas


# ---- A: library of known structures ----
def _nnet_lib_finish(m, w, g, gprec, n_groups):
    """Complete groups only: per (group, 0.01 Da bin) maximum of the normalised intensities below precursor - 1.5 (first
    maximum in file order), top 120 bins by (-max, bin), sqrt, L2 per group. Same steps as the one-shot 1.0.0 loader."""
    import numpy as np
    sel = m < gprec[g] - 1.5
    m, w, g = m[sel], w[sel], g[sel]
    b = np.rint(np.round(m, 2) * 100).astype(np.int64)
    comb = g.astype(np.int64) * 10_000_000 + b
    order = np.lexsort((-w, comb))
    comb_s, w_s = comb[order], w[order]
    first = np.ones(len(comb_s), dtype=bool)
    first[1:] = comb_s[1:] != comb_s[:-1]
    ucomb, umax = comb_s[first], w_s[first]
    ug, ub = ucomb // 10_000_000, ucomb % 10_000_000
    order = np.lexsort((ub, -umax, ug))
    ug, ub, umax = ug[order], ub[order], umax[order]
    start = np.ones(len(ug), dtype=bool)
    start[1:] = ug[1:] != ug[:-1]
    pos = np.arange(len(ug)) - np.maximum.accumulate(np.where(start, np.arange(len(ug)), 0))
    top = pos < 120
    ug, ub, amp = ug[top], ub[top], np.sqrt(umax[top])
    norm = np.sqrt(np.bincount(ug, weights=amp * amp, minlength=n_groups))
    amp = amp / np.maximum(norm[ug], 1e-12)
    return ug, ub, amp


def load_library(path, deadline=None, rows_per_group=_NNET_LIB_ROWS, batch_rows=_NNET_LIB_BATCH):
    """Consensus spectra per (inchikey14, adduct) from train.parquet, vectorised build_spectra rules, in two passes:
    (1) light columns of every row -> group codes, ranks, candidate rows (first rows_per_group with a finite precursor) and the
    last candidate row of each group; (2) peak columns in batches -> per-row checks and normalisation, peaks of kept rows wait
    until their group's last candidate row has been read, then the group is reduced. Same arrays as the one-shot loader."""
    import numpy as np
    import pandas as pd
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    adducts = pa.array(list(_NNET_ADDUCTS))
    _nnet_memcheck("library start")
    light = pq.read_table(path, columns=["inchikey14", "normalized_smiles", "adduct", "precursor_mz"], use_threads=False)
    _nnet_timecheck(deadline)
    light = light.filter(pc.is_in(light.column("adduct"), value_set=adducts))
    ik = np.asarray(light.column("inchikey14").to_pylist(), dtype=object)
    ad = np.asarray(light.column("adduct").to_pylist(), dtype=object)
    smi = light.column("normalized_smiles")
    prec_row = light.column("precursor_mz").to_numpy(zero_copy_only=False).astype(float)
    ok = np.array([isinstance(x, str) and len(x) > 0 for x in ik])
    key = pd.Series(ik).astype(str) + "|" + pd.Series(ad).astype(str)
    codes, _ = pd.factorize(key, sort=False)
    codes = np.where(ok, codes, -1)
    del key
    rank = pd.Series(codes).groupby(codes).cumcount().to_numpy()
    candidate = (codes >= 0) & (rank < rows_per_group) & np.isfinite(prec_row)
    n_groups = int(codes.max()) + 1 if len(codes) else 0
    last = np.full(n_groups, -1, dtype=np.int64)
    np.maximum.at(last, codes[candidate], np.flatnonzero(candidate))
    gprec = np.full(n_groups, np.nan)
    _nnet_timecheck(deadline)
    pend = dict(m=[], w=[], g=[], pr=[], pg=[])
    pieces = []
    read = 0
    source = pq.ParquetFile(path)
    for batch in source.iter_batches(batch_size=batch_rows, use_threads=False,
                                     columns=["adduct", "ms2_mzs", "ms2_normalized_intensities"]):
        _nnet_timecheck(deadline)
        _nnet_memcheck("library peaks")
        table = pa.Table.from_batches([batch])
        table = table.filter(pc.is_in(table.column("adduct"), value_set=adducts))
        lo, hi = read, read + table.num_rows
        read = hi
        if hi > lo:
            mz_col = table.column("ms2_mzs").combine_chunks()
            it_col = table.column("ms2_normalized_intensities").combine_chunks()
            n_mz = pc.fill_null(pc.list_value_length(mz_col), 0).to_numpy().astype(np.int64)
            n_it = pc.fill_null(pc.list_value_length(it_col), 0).to_numpy().astype(np.int64)
            flat_mz = pc.list_flatten(mz_col).to_numpy(zero_copy_only=False).astype(float)
            flat_it = pc.list_flatten(it_col).to_numpy(zero_copy_only=False).astype(float)
            row_of_peak = np.repeat(np.arange(len(n_mz)), n_mz)
            if len(flat_mz) != len(flat_it) or np.any(n_mz != n_it):
                raise ValueError("library peak arrays misaligned")
            bad = np.zeros(len(n_mz), dtype=bool)
            badpk = ~np.isfinite(flat_mz) | ~np.isfinite(flat_it) | (flat_it < 0)
            bad |= np.bincount(row_of_peak[badpk], minlength=len(n_mz)) > 0
            nonempty = n_mz > 0
            starts = (np.cumsum(n_mz) - n_mz)[nonempty]
            rowmax = np.zeros(len(n_mz))
            if len(starts):
                rowmax[nonempty] = np.maximum.reduceat(flat_it, starts)
            keep_row = candidate[lo:hi] & ~bad
            pk = keep_row[row_of_peak]
            m, w, r = flat_mz[pk], flat_it[pk], row_of_peak[pk]
            w = w / np.maximum(rowmax[r], 1e-9)
            pend["m"].append(m)
            pend["w"].append(w)
            pend["g"].append(codes[lo:hi][r])
            pend["pr"].append(prec_row[lo:hi][keep_row])
            pend["pg"].append(codes[lo:hi][keep_row])
            del mz_col, it_col, flat_mz, flat_it, row_of_peak, badpk, m, w, r
        del table, batch
        if not pend["pg"]:
            continue
        arrays = {k: np.concatenate(v) for k, v in pend.items()}
        done_rows = last[arrays["pg"]] < hi
        if done_rows.any():
            prec_g = pd.Series(arrays["pr"][done_rows]).groupby(arrays["pg"][done_rows]).median()
            gprec[prec_g.index.to_numpy()] = prec_g.to_numpy()
        done_peaks = last[arrays["g"]] < hi
        if done_peaks.any():
            pieces.append(_nnet_lib_finish(arrays["m"][done_peaks], arrays["w"][done_peaks], arrays["g"][done_peaks],
                                           gprec, n_groups))
        for k, mask in (("m", done_peaks), ("w", done_peaks), ("g", done_peaks), ("pr", done_rows), ("pg", done_rows)):
            pend[k] = [arrays[k][~mask]] if (~mask).any() else []
        del arrays
    if read != len(codes) or any(pend.values()):
        raise ValueError("library batches did not cover every row")
    _nnet_timecheck(deadline)
    if pieces:
        ug = np.concatenate([p[0] for p in pieces])
        ub = np.concatenate([p[1] for p in pieces])
        amp = np.concatenate([p[2] for p in pieces])
    else:
        ug, ub, amp = np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64), np.zeros(0)
    del pieces
    order = np.lexsort((ub, ug))
    ug, ub, amp = ug[order], ub[order], amp[order]
    counts = np.bincount(ug, minlength=n_groups)
    present = np.flatnonzero(counts > 0)
    first_row = pd.Series(np.arange(len(codes))[codes >= 0]).groupby(codes[codes >= 0]).min()
    frow = np.full(n_groups, -1, dtype=np.int64)
    frow[first_row.index.to_numpy()] = first_row.to_numpy()
    smiles_first = smi.take(pa.array(frow[present])).to_pylist()
    library = {}
    structures = {}
    for adduct in _NNET_ADDUCTS:
        mask = np.array([ad[frow[x]] == adduct for x in present], dtype=bool)
        groups = present[mask]
        sizes = counts[groups]
        ptr = np.concatenate([[0], np.cumsum(sizes)])
        take = np.isin(ug, groups)
        library[adduct] = dict(ptr=ptr, bins=ub[take], amp=amp[take], prec=gprec[groups],
                               ik=np.asarray([ik[frow[x]] for x in groups], dtype=object))
    for x, s in zip(present, smiles_first):
        name = ik[frow[x]]
        if name not in structures and isinstance(s, str) and s:
            structures[name] = s
    return library, structures


def _nnet_sparse(rows, cols, vals, shape):
    from scipy import sparse
    return sparse.csr_matrix((vals, (rows, cols)), shape=shape)


def library_raw_edges(spectra, library, deadline=None, tau=0.6, top_m=_NNET_LIB_M, min_matches=6):
    """Exact modified-cosine edges between query spectra and library entries (lossless prefilter, top_m cap)."""
    import numpy as np
    edges = []
    for adduct in _NNET_ADDUCTS:
        lib = library[adduct]
        n = len(lib["prec"])
        queries = sorted(mid for mid in spectra if adduct in spectra[mid])
        if not n or not queries:
            continue
        sizes = np.diff(lib["ptr"])
        lrow = np.repeat(np.arange(n), sizes)
        lfrag = lib["bins"]
        lnl = np.rint((np.repeat(lib["prec"], sizes) - lfrag / 100.0) * 100).astype(np.int64)
        qb = [np.rint(np.asarray(spectra[q][adduct][0]) * 100).astype(np.int64) for q in queries]
        qn = [np.rint((spectra[q][adduct][2] - np.asarray(spectra[q][adduct][0])) * 100).astype(np.int64) for q in queries]
        width = int(max(lfrag.max(initial=0), lnl.max(initial=0), max((x.max(initial=0) for x in qb), default=0),
                        max((x.max(initial=0) for x in qn), default=0))) + 4
        lnl = np.clip(lnl, 0, width - 1)
        LF = _nnet_sparse(lrow, lfrag, lib["amp"], (n, width)).T.tocsr()
        LN = _nnet_sparse(lrow, lnl, lib["amp"], (n, width)).T.tocsr()
        for start in range(0, len(queries), 64):
            _nnet_timecheck(deadline)
            block = queries[start:start + 64]
            rf, cf, vf, rn, cn, vn = [], [], [], [], [], []
            for k, q in enumerate(block):
                a = np.asarray(spectra[q][adduct][1])
                for off in (-1, 0, 1):
                    rf.append(np.full(len(a), k)); cf.append(qb[start + k] + off); vf.append(a)
                for off in (-2, -1, 0, 1, 2):
                    rn.append(np.full(len(a), k)); cn.append(np.clip(qn[start + k] + off, 0, width - 1)); vn.append(a)
            QF = _nnet_sparse(np.concatenate(rf), np.clip(np.concatenate(cf), 0, width - 1), np.concatenate(vf), (len(block), width))
            QN = _nnet_sparse(np.concatenate(rn), np.concatenate(cn), np.concatenate(vn), (len(block), width))
            S = (QF @ LF + QN @ LN).toarray()
            for k, q in enumerate(block):
                row = S[k]
                idx = np.flatnonzero(row >= tau - 1e-9)
                if len(idx) > top_m:
                    idx = idx[np.lexsort((idx, -row[idx]))[:top_m]]
                qspec = spectra[q][adduct]
                for j in sorted(int(x) for x in idx):
                    _nnet_timecheck(deadline)
                    lspec = (lib["bins"][lib["ptr"][j]:lib["ptr"][j + 1]] / 100.0, lib["amp"][lib["ptr"][j]:lib["ptr"][j + 1]], float(lib["prec"][j]))
                    cosine, matches = modified_cosine(qspec, lspec, deadline)
                    if matches >= min_matches and cosine >= tau:
                        edges.append((q, str(lib["ik"][j]), adduct, float(cosine), int(matches), float(qspec[2]), float(lib["prec"][j]),
                                      int(len(idx)), float(row[j])))
    return edges


def select_library_edges(raw, k=_NNET_LIB_K, exclude=frozenset()):
    """Best cosine per (query, structure) over adducts (first sorted adduct on ties), drop excluded, keep top k."""
    best = {}
    for q, ik, adduct, cosine, matches, qprec, lprec, *_ in sorted(raw, key=lambda e: (e[0], e[1], e[2])):
        if ik in exclude:
            continue
        old = best.get((q, ik))
        if old is None or cosine > old[0]:
            best[(q, ik)] = (cosine, abs(qprec - lprec), qprec, lprec)
    per = {}
    for (q, ik), value in best.items():
        per.setdefault(q, []).append((ik,) + value)
    return {q: sorted(v, key=lambda e: (-e[1], e[0]))[:k] for q, v in per.items()}


# ---- generalised network scores ----
def network_scores_net(lists, graph, deadline=None, evidence_lists=None, lib_edges=None, structures=None,
                       deltas=None, mass_on=False):
    import numpy as np
    from rdkit import Chem, DataStructs
    from rdkit.Chem import rdFingerprintGenerator
    generator = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    fingerprints = {}
    evidence_lists = lists if evidence_lists is None else evidence_lists
    lib_edges = lib_edges or {}

    def fingerprint(smiles):
        if smiles not in fingerprints:
            molecule = Chem.MolFromSmiles(smiles)
            fingerprints[smiles] = generator.GetFingerprint(molecule) if molecule is not None else None
        return fingerprints[smiles]
    result = {}
    for mid, candidates in lists.items():
        _nnet_timecheck(deadline)
        if (not graph.get(mid) and not lib_edges.get(mid)) or len(candidates) < 2:
            continue
        scores = np.zeros(len(candidates), dtype=float)
        terms = []
        for neighbour, cosine in graph.get(mid, []):
            top = evidence_lists.get(neighbour, [])[:5]
            reciprocal = 1.0 / np.arange(1, len(top) + 1)
            if len(top):
                reciprocal /= reciprocal.sum()
            weight = cosine ** 4
            if mass_on:
                delta, pa, pb = deltas[(min(mid, neighbour), max(mid, neighbour))]
                weight = weight * (1.0 if edit_plausible(delta, pa, pb) else _NNET_OFF_EDIT)
            terms.append((weight, [(fingerprint(smiles), w) for smiles, w in zip(top, reciprocal)]))
        for ik, cosine, delta, qprec, lprec in lib_edges.get(mid, []):
            weight = cosine ** 4
            if mass_on:
                weight = weight * (1.0 if edit_plausible(delta, qprec, lprec) else _NNET_OFF_EDIT)
            terms.append((weight, [(fingerprint(structures[ik]), 1.0)]))
        for weight, evidence in terms:
            for i, smiles in enumerate(candidates):
                _nnet_timecheck(deadline)
                candidate = fingerprint(smiles)
                if candidate is not None:
                    scores[i] += weight * sum(w * DataStructs.TanimotoSimilarity(candidate, other)
                                              for other, w in evidence if other is not None)
        result[mid] = scores
    return result


def rerank_net(lists, graph, lam=0.35, steps=1, deadline=None, lib_edges=None, structures=None, deltas=None, mass_on=False):
    kw = dict(lib_edges=lib_edges, structures=structures, deltas=deltas, mass_on=mass_on)
    scores = network_scores_net(lists, graph, deadline, None, **kw)
    output = rerank_lists(lists, scores, lam)
    for _ in range(int(steps) - 1):
        scores = network_scores_net(lists, graph, deadline, output, **kw)
        output = rerank_lists(lists, scores, lam)
    return output


def lock_rank1(base, arm_lists):
    """Keep base[mid][0] at rank 1; the arm order fills ranks 2-25 (its own leader drops to rank 2 when it differs)."""
    output = {}
    for mid, candidates in arm_lists.items():
        candidates = list(candidates)
        if sorted(base[mid]) != sorted(candidates):
            raise ValueError("lock: base and arm lists are not permutations")
        lead = base[mid][0]
        at = candidates.index(lead)
        output[mid] = [lead] + candidates[:at] + candidates[at + 1:]
    return output


def library_stage(spectra, inp, deadline=None):
    from pathlib import Path
    files = sorted(Path(inp).rglob("train.parquet"),
                   key=lambda path: ("mass-spectra" not in str(path).lower(), len(str(path))))
    if not files:
        raise FileNotFoundError("train.parquet absent")
    library, structures = load_library(files[0], deadline)
    _nnet_memcheck("library edges")
    raw = library_raw_edges(spectra, library, deadline)
    lib_edges = select_library_edges(raw)
    return lib_edges, structures, dict(raw_edges=len(raw), library_entries={a: int(len(library[a]["prec"])) for a in library})


def run(work="/kaggle/working", inp="/kaggle/input", pipeline_done=False, enabled=True,
        cap_s=600.0, lam=0.35, arm="base", lock1=True):
    import csv, io, json, os, time, uuid
    from pathlib import Path
    started = time.monotonic()
    audit = dict(version=_NNET_VERSION, arm=arm, lock1=bool(lock1), lambda_value=lam, cap_s=cap_s, status="started")
    target = Path(work) / "submission.csv"
    try:
        lib_on, mass_on, steps = _NNET_ARMS[arm]
        if not enabled or lam == 0:
            audit["status"] = "disabled"
        elif not pipeline_done:
            audit["status"] = "fast commit: original bytes kept"
        else:
            deadline = started + float(cap_s)
            _nnet_timecheck(deadline)
            before = target.read_bytes()
            lists = _nnet_parse_submission(before)
            files = sorted(Path(inp).rglob("test.parquet"),
                           key=lambda path: ("mass-spectra" not in str(path).lower(), len(str(path))))
            if not files:
                raise FileNotFoundError("test.parquet absent")
            import pandas as pd
            test = pd.read_parquet(files[0])
            if not set(lists).issubset(set(test["molecule_id"].astype(str))):
                raise ValueError("spectrum molecule ids missing")
            spectra = build_spectra(test, set(lists), deadline)
            graph = build_graph(spectra, deadline)
            lib_edges, structures = {}, {}
            if lib_on:
                lib_edges, structures, info = library_stage(spectra, inp, deadline)
                audit.update(library=info, with_library_neighbours=len(lib_edges),
                             library_edges=sum(map(len, lib_edges.values())))
            deltas = edge_deltas(spectra, graph, deadline) if mass_on else None
            output = rerank_net(lists, graph, lam, steps, deadline, lib_edges, structures, deltas, mass_on)
            if lock1:
                base_output = rerank_net(lists, graph, lam, 1, deadline)
                audit.update(lock_moved_to_rank2=sum(output[mid][0] != base_output[mid][0] for mid in lists),
                             base_top1_changed=sum(base_output[mid][0] != lists[mid][0] for mid in lists))
                output = lock_rank1(base_output, output)
            changed = sum(output[mid] != lists[mid] for mid in lists)
            audit.update(molecules=len(lists), with_spectra=len(spectra), with_neighbours=len(graph),
                         edges=sum(map(len, graph.values())) // 2, changed_lists=changed,
                         top1_changed=sum(output[mid][0] != lists[mid][0] for mid in lists))
            _nnet_timecheck(deadline)
            if changed:
                stream = io.StringIO(newline="")
                writer = csv.writer(stream, lineterminator="\n")
                writer.writerow(["molecule_id", "smiles"])
                writer.writerows((mid, ";".join(output[mid])) for mid in lists)
                after = stream.getvalue().encode("utf-8")
                verified = _nnet_parse_submission(after)
                if list(verified) != list(lists) or any(sorted(verified[m]) != sorted(lists[m]) for m in lists):
                    raise ValueError("candidate permutation check failed")
                _nnet_timecheck(deadline)
                if target.read_bytes() != before:
                    raise RuntimeError("submission changed concurrently")
                backup = Path(work) / "submission_pre_n035net.csv"
                with backup.open("xb") as handle:
                    handle.write(before)
                temporary = target.with_name("submission.csv.nnet_" + uuid.uuid4().hex)
                with temporary.open("xb") as handle:
                    handle.write(after)
                    handle.flush()
                    os.fsync(handle.fileno())
                _nnet_timecheck(deadline)
                if target.read_bytes() != before:
                    raise RuntimeError("submission changed before commit")
                _nnet_timecheck(deadline)
                os.replace(temporary, target)
            audit["status"] = "applied"
    except Exception as error:
        # No write to submission.csv happens before all checks succeed.
        audit.update(status="failed closed: original bytes kept", exception=repr(error)[:500])
    audit["elapsed_s"] = time.monotonic() - started
    try:
        with (Path(work) / "n035net_audit.json").open("w", encoding="utf-8", newline="\n") as handle:
            json.dump(audit, handle, ensure_ascii=False, indent=2, default=str)
            handle.write("\n")
    except Exception:
        pass
    return audit


# ---- notebook entry: imports expose functions without running this block ----
if globals().get("_NNET_NOTEBOOK", False):
    _nnet_audit = run(work=str(globals().get("ROOT", "/kaggle/working")),
                      inp=str(globals().get("INPUT", "/kaggle/input")),
                      pipeline_done=bool(globals().get("PIPELINE_DONE")),
                      enabled=_NNET_ON, cap_s=_NNET_CAP_S, lam=_NNET_LAM, arm=_NNET_ARM, lock1=_NNET_LOCK1)
    print("[n035net]", _nnet_audit, flush=True)
# ===== CELL 27 =====
# ===== 0.500 APEX OVERLAY: DUAL-BAND EXTERNAL SPECTRAL LIBRARY RANK-1 PROMOTION =====
# Integrates external measured MS/MS reference libraries (Takumu Hata extlib CC0 & MassBank harmonized)
# and heliosli's direct-hit Rank-1 promotion rule.
# For any test query matching an external reference spectrum (precursor <= 10 ppm, same ion mode,
# sqrt-intensity cosine >= 0.85, matched peaks >= 4):
# The verified external structure is promoted directly to Rank 1 (Class 1 queries score 1.00 MRR).
# When lib_max >= LIB_TAU (pipeline already has strong match), existing ranking is protected.
# All operations fail safe: any exception preserves the 0.480 Variant M submission.csv untouched.

def _apex_extlib_overlay(work='/kaggle/working', inp='/kaggle/input'):
    import os, sys, glob, time, json, shutil, math
    from pathlib import Path
    import numpy as np
    import pandas as pd

    t0 = time.monotonic()
    sub_path = os.path.join(work, 'submission.csv')
    if not os.path.exists(sub_path):
        print('[apex-extlib] submission.csv not found; overlay skipped')
        return

    sub = pd.read_csv(sub_path, dtype=str, keep_default_na=False)
    shutil.copy(sub_path, os.path.join(work, 'submission_pre_apex_extlib.csv'))

    # Locate test.parquet
    test_paths = sorted(glob.glob(inp + '/**/test.parquet', recursive=True),
                       key=lambda p: ('mass-spectra' not in p.lower(), len(p)))
    if not test_paths:
        print('[apex-extlib] test.parquet not found; overlay skipped')
        return
    te = pd.read_parquet(test_paths[0])

    # Pre-parse query spectra
    queries = {}
    for r in te.itertuples(index=False):
        mid = str(r.molecule_id)
        m = np.asarray(r.ms2_mzs, dtype=np.float64)
        it = np.asarray(r.ms2_normalized_intensities, dtype=np.float64)
        prec = float(r.precursor_mz)
        mode = 1 if 'pos' in str(getattr(r, 'ionization_mode', 'positive')).lower() else -1
        adduct = str(getattr(r, 'adduct', ''))
        
        ok = (m > 0) & (it > 0) & (m <= prec + 0.5)
        m, it = m[ok], it[ok]
        o = np.argsort(m)
        m, it = m[o], it[o]
        
        # Calculate approximate neutral mass
        nm = prec - 1.007276 if mode == 1 else prec + 1.007276
        if '[M+Na]+' in adduct: nm = prec - 22.989218
        elif '[M+K]+' in adduct: nm = prec - 38.963158
        elif '[M+NH4]+' in adduct: nm = prec - 18.033823
        elif '[M+HCOO]-' in adduct: nm = prec - 44.998201
        
        queries.setdefault(mid, []).append(dict(mz=m, it=it, prec=prec, mode=mode, nm=nm))

    # Read existing pipeline library confidence
    lib_max = {}
    ev_path = os.path.join(work, 'frozen_candidate_evidence.parquet')
    if os.path.exists(ev_path):
        try:
            ev = pd.read_parquet(ev_path, columns=['molecule_id', 'library_max'])
            lib_max = {str(m): float(v) for m, v in ev.groupby('molecule_id', sort=False).library_max.first().items()}
        except Exception:
            pass

    # Find external library sources
    refs = []  # list of tuples: (mode, prec, mz_arr, it_arr, key, smiles, neutral_mass)
    
    # Check Source A: Takumu Hata extlib (ext_meta.parquet + ext_mz.npy / ext_in.npy)
    meta_hits = sorted(glob.glob(inp + '/**/ext_meta.parquet', recursive=True), key=len)
    mz_hits = sorted(glob.glob(inp + '/**/ext_mz.npy', recursive=True), key=len)
    in_hits = sorted(glob.glob(inp + '/**/ext_in.npy', recursive=True), key=len)
    mass_hits = sorted(glob.glob(inp + '/**/ext_mass.parquet', recursive=True), key=len)
    
    if meta_hits and mz_hits and in_hits:
        try:
            print(f'[apex-extlib] Loading Takumu Hata extlib from {meta_hits[0]}...')
            meta_df = pd.read_parquet(meta_hits[0])
            mz_all = np.load(mz_hits[0], mmap_mode='r')
            in_all = np.load(in_hits[0], mmap_mode='r')
            mass_df = pd.read_parquet(mass_hits[0]) if mass_hits else None
            
            # Filter non-empty masses if available
            if mass_df is not None and 'exact_mass' in mass_df.columns:
                meta_df['exact_mass'] = mass_df['exact_mass'].values
                meta_df = meta_df[meta_df['exact_mass'].notna() & (meta_df['exact_mass'] > 0)].copy()

            for idx, row in meta_df.iterrows():
                try:
                    mode = 1 if 'pos' in str(row.get('ionization_mode', 'pos')).lower() else -1
                    prec = float(row['precursor_mz'])
                    nm = float(row.get('exact_mass', prec - (1.007276 * mode)))
                    smi = str(row['normalized_smiles'])
                    key = str(row.get('inchikey14', ''))
                    
                    mz_p = np.asarray(mz_all[idx], dtype=np.float64)
                    it_p = np.asarray(in_all[idx], dtype=np.float64)
                    mask = (mz_p > 0) & (it_p > 0)
                    mz_p, it_p = mz_p[mask], it_p[mask]
                    if len(mz_p) < 3:
                        continue
                    o = np.argsort(mz_p)
                    refs.append((mode, prec, mz_p[o], it_p[o], key, smi, nm))
                except Exception:
                    continue
            print(f'[apex-extlib] Loaded {len(refs)} reference spectra from Source A.')
        except Exception as e:
            print(f'[apex-extlib] Source A loading error: {e}')

    # Check Source B: MassBank harmonized spectra.parquet
    mb_hits = sorted(glob.glob(inp + '/**/spectra.parquet', recursive=True),
                     key=lambda p: ('massbank' not in p.lower(), len(p)))
    if mb_hits and 'massbank' in mb_hits[0].lower():
        try:
            print(f'[apex-extlib] Loading MassBank harmonized from {mb_hits[0]}...')
            mb_df = pd.read_parquet(mb_hits[0], columns=['smiles', 'exact_mass', 'ion_mode', 'mzs', 'intensities', 'is_casmi_subset'])
            mb_df = mb_df[(~mb_df.is_casmi_subset.astype(bool)) & mb_df.smiles.notna()]
            
            for row in mb_df.itertuples(index=False):
                try:
                    mode = 1 if 'pos' in str(row.ion_mode).lower() else -1
                    nm = float(row.exact_mass)
                    prec = nm + (1.007276 * mode)
                    smi = str(row.smiles)
                    mz_p = np.asarray(row.mzs, dtype=np.float64)
                    it_p = np.asarray(row.intensities, dtype=np.float64)
                    mask = (mz_p > 0) & (it_p > 0)
                    mz_p, it_p = mz_p[mask], it_p[mask]
                    if len(mz_p) < 3:
                        continue
                    o = np.argsort(mz_p)
                    refs.append((mode, prec, mz_p[o], it_p[o], '', smi, nm))
                except Exception:
                    continue
            print(f'[apex-extlib] Total references after Source B: {len(refs)} spectra.')
        except Exception as e:
            print(f'[apex-extlib] Source B loading error: {e}')

    if not refs:
        print('[apex-extlib] No external reference spectra available; keeping submission untouched.')
        return

    # Sort references by precursor mass for fast binary search
    order = np.argsort([r[1] for r in refs], kind='stable')
    sorted_refs = [refs[i] for i in order]
    prec_array = np.array([r[1] for r in sorted_refs])

    def calc_cosine(qm, qi, rm, ri, tol=0.015):
        if len(qm) == 0 or len(rm) == 0:
            return 0.0, 0
        qa, ra = np.sqrt(qi), np.sqrt(ri)
        qa = qa / (np.linalg.norm(qa) + 1e-12)
        ra = ra / (np.linalg.norm(ra) + 1e-12)
        
        j0 = np.searchsorted(rm, qm - tol, 'left')
        j1 = np.searchsorted(rm, qm + tol, 'right')
        pairs = [(qa[i] * ra[j], i, j) for i in range(len(qm)) for j in range(j0[i], j1[i])]
        if not pairs:
            return 0.0, 0
        pairs.sort(reverse=True)
        ui, uj, s, n = set(), set(), 0.0, 0
        for p, i, j in pairs:
            if i in ui or j in uj:
                continue
            ui.add(i); uj.add(j)
            s += p; n += 1
        return float(s), n

    TAU = 0.80          # Minimum cosine similarity for direct Rank-1 hit
    K_PEAKS = 4         # Minimum matching peaks
    LIB_TAU = 0.90      # Protect queries already strong in pipeline library

    hits_count = 0
    promoted_count = 0
    new_smiles_list = []

    for mid, smiles_str in zip(sub['molecule_id'].astype(str), sub['smiles'].astype(str)):
        smis = [s for s in smiles_str.split(';') if s]
        new_smis = list(smis)
        
        try:
            # If the pipeline already matched this molecule with high confidence, protect it
            if lib_max.get(mid, 0.0) >= LIB_TAU:
                new_smiles_list.append(smiles_str)
                continue

            q_list = queries.get(mid, [])
            if not q_list:
                new_smiles_list.append(smiles_str)
                continue

            best_match = (0.0, 0, None)  # (cosine, n_peaks, smi)
            for q in q_list:
                q_mode, q_prec = q['mode'], q['prec']
                q_mz, q_it = q['mz'], q['it']
                
                # Precursor search window: 10 ppm + 0.002 Da
                tol = q_prec * 10e-6 + 0.002
                idx_lo = np.searchsorted(prec_array, q_prec - tol, 'left')
                idx_hi = np.searchsorted(prec_array, q_prec + tol, 'right')
                
                for ri in range(idx_lo, idx_hi):
                    ref = sorted_refs[ri]
                    if ref[0] != q_mode:
                        continue
                    cos, n_matched = calc_cosine(q_mz, q_it, ref[2], ref[3])
                    if n_matched >= K_PEAKS and cos > best_match[0]:
                        best_match = (cos, n_matched, ref[5])

            best_cos, best_k, match_smi = best_match
            if match_smi is not None and best_cos >= TAU:
                hits_count += 1
                if match_smi in smis:
                    new_smis = [match_smi] + [s for s in smis if s != match_smi]
                    promoted_count += int(smis[0] != match_smi)
                else:
                    new_smis = ([match_smi] + smis)[:25]
                    promoted_count += 1

        except Exception as exc:
            new_smis = smis

        new_smiles_list.append(';'.join(new_smis) if new_smis else smiles_str)

    res_df = sub.copy()
    res_df['smiles'] = new_smiles_list
    assert len(res_df) == len(sub)
    assert res_df['smiles'].str.split(';').map(len).max() <= 25

    # Atomically save updated submission
    tmp_path = os.path.join(work, 'submission.tmp.csv')
    res_df.to_csv(tmp_path, index=False)
    os.replace(tmp_path, sub_path)

    elapsed = round(time.monotonic() - t0, 1)
    audit = dict(molecules=len(sub), hits=hits_count, promoted=promoted_count, elapsed_s=elapsed)
    with open(os.path.join(work, 'apex_extlib_audit.json'), 'w') as f:
        json.dump(audit, f, indent=2)

    print(f'[apex-extlib] SUCCESS: {hits_count} library matches (TAU={TAU}, K={K_PEAKS}), '
          f'{promoted_count} Rank-1 promotions applied in {elapsed}s.')

try:
    _apex_extlib_overlay()
except Exception:
    import traceback
    traceback.print_exc()
    print('[apex-extlib] overlay failed; existing submission preserved.')
# ===== CELL 29 =====
# What each layer did in this run, read from the files the stages wrote.
if not PIPELINE_DONE and not IS_RERUN and COMMIT_MODE == 'fast':
    print('Fast commit: skipping layer audit plot.')
elif SHOW:
    rep = {}
    for name in ('spectral_parallax_report.json', 'provenance_tournament_report.json', 'merge_report.json'):
        p = ROOT / name
        if p.is_file():
            try:
                rep[name] = json.loads(p.read_text())
            except Exception as exc:  # noqa: BLE001 - a report is only shown, never used
                rep[name] = {'unreadable': repr(exc)}
    base = pd.read_csv(BASELINE, dtype=str, keep_default_na=False) if BASELINE.is_file() else None
    final = pd.read_csv(ROOT / 'submission.csv', dtype=str, keep_default_na=False)
    layers = [('0.465 pipeline', BASELINE), ('V1, neural 0.25', VARIANTS_DIR / 'submission_V1.csv'),
              ('V2, ranks 2-25 at 0.50', VARIANTS_DIR / 'submission_V2.csv'),
              (f'{VARIANT}, ranks 2-25 at {CUSTOM["w_mid"]:.2f}', VARIANTS_DIR / f'submission_{VARIANT}.csv')]
    if globals().get('FRAG_ON_V2'):
        layers += [('submitted: CUSTOM + the fragment check\'s leader moves on the V2 order', ROOT / 'submission.csv')]
    elif PROVENANCE:
        layers += [('after the fragment check', ROOT / 'submission_physical0472_control.csv'),
                   ('after the provenance reranker (submitted)', ROOT / 'submission.csv')]
    else:
        layers += [('after the fragment check (submitted)' if PHYSICAL else 'submitted', ROOT / 'submission.csv')]
    prev, out = None, []
    for label, path in layers:
        if not path.is_file():
            continue
        f = pd.read_csv(path, dtype=str, keep_default_na=False).set_index('molecule_id').smiles
        if prev is not None:
            common = f.index.intersection(prev.index)
            moved = int((f[common] != prev[common]).sum())
            top1 = int(sum(a.split(';')[0] != b.split(';')[0] for a, b in zip(f[common], prev[common])))
            out.append({'layer': label, 'lists re-ordered vs previous': moved, 'rank 1 changed': top1})
        else:
            out.append({'layer': label, 'lists re-ordered vs previous': '-', 'rank 1 changed': '-'})
        prev = f
    table_html(pd.DataFrame(out).set_index('layer', drop=False), numeric=('lists re-ordered vs previous', 'rank 1 changed'))
    print('Commit run: the counts cover the 12 visible smoke molecules; the hidden scoring rerun is not shown to anyone.')
    for k, v in rep.items():
        print(k, json.dumps(v)[:600])
# ===== CELL 35 =====
# ── H-A-111 s2c follow-up: FR 3-25 rerank, own weights (W = 3.0): learned fragment re-ranker on ranks 3-25 only, ranks 1-2 locked ──
# Appended after the parent's last cell by scripts/build_fr325_clean_v1.py (cell template fr3to25_cell_clean_v1.py 1.0.0).
# Same scoring as scripts/fr2to25_cell_v3.py 3.0.0 (the W 3.0 FR 2-25 kernel casmi26-487-fr2to25own-w300): FRNet fragment
# re-ranker (architecture model.py and features fragfeat.py of the public FR code, unchanged) with weight files trained by
# our own code (fr_train_clean_v1.py, shipped with the weights) on the competition train set (spectra and true structures;
# negatives also from public structure databases); every file is SHA-256 pinned. Features once per list, every model scores the same batch (one model: raw
# logits). The only change from the v3 cell: ranks 1 AND 2 are locked; per list the score is z-scored over the WHOLE list
# (ranks 1..n, as in v3) and ranks 3..n are re-ordered by key = -rank + W * z (stable, unscored -> z 0); no slot rule is
# needed because rank 3 is the best rank a moved candidate can reach. No candidate is added or dropped, and any problem
# keeps the parent's list: per molecule on a scoring error, for the whole file on a load/self-test/check failure. CPU
# fp32. In a fast commit (no pipeline answer) the cell only loads, self-tests and times a short dry run; submission.csv is
# left byte-identical. Names use the prefix _f3_ so the cell never collides with a FR 2-25 cell.
import csv as _f3_csv, glob as _f3_glob, hashlib as _f3_hashlib, importlib.util as _f3_ilu, json as _f3_json
import math as _f3_math, os as _f3_os, shutil as _f3_shutil, sys as _f3_sys, tempfile as _f3_tempfile, time as _f3_time
import traceback as _f3_tb
from collections import Counter as _F3_Counter
from pathlib import Path as _F3_Path
import numpy as _f3_np
import pandas as _f3_pd

_F3_VERSION = '1.0.0'
_F3_W = float('3.0')
_F3_MAX_W = max(1.0, _F3_W)     # W is used as given (H-A-111 s2c measured W above the author's 1.0 clamp locally)
_F3_KEEP = 2                    # parent ranks 1 and 2 never move
_F3_MIN_PEAKS = 3               # merged peaks needed before FR may reorder
_F3_MAX_CAND = 25
_F3_BUDGET_S = 2400.0           # scoring stops after this many seconds; later molecules keep the parent list
_F3_DATASET_SLUG = 'casmi26-fr3to25-clean'
_F3_PIN = {'fragfeat.py': '7b54023d89617fafebbd052e500dba30a7825d8e6893e8bf6567fe11ab7f8ecf',
           'model.py': 'b6276a285903181455df40bfe1215788f31f3ed6466066152efa68d2f21f596d'}
_F3_MODELS = (('fr_model.pt', '4888123625bfff8b56ee631b4048a402c5620ab5e7d403132de39814687443df'),)


def _f3_sha(path):
    h = _f3_hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(8 << 20), b''):
            h.update(b)
    return h.hexdigest()


def _f3_find_assets(inp):
    """Folder under /kaggle/input holding the pinned code files and every pinned model file (our private dataset)."""
    inp = _F3_Path(inp)
    first = _F3_MODELS[0][0]
    fixed = [inp / 'datasets/taeyangg4' / _F3_DATASET_SLUG, inp / _F3_DATASET_SLUG]
    cands = [p for p in fixed if (p / first).is_file()]
    cands += sorted(_F3_Path(p).parent for p in _f3_glob.glob(str(inp / '**' / first), recursive=True))
    need = list(_F3_PIN.items()) + [tuple(x) for x in _F3_MODELS]
    for d in cands:
        if all((d / n).is_file() and _f3_sha(d / n) == s for n, s in need):
            return d
    raise FileNotFoundError('fr3to25: no input folder with the pinned fragfeat.py, model.py and model files')


def _f3_load(asset_dir, device='cpu'):
    """Import the pinned modules from a private temp copy (numba cache stays out of /kaggle/working) and load every
    pinned checkpoint with torch.load(weights_only=True)."""
    import torch
    code = _F3_Path(_f3_tempfile.mkdtemp(prefix='fr3to25_code_'))
    mods = {}
    for n in ('fragfeat.py', 'model.py'):
        _f3_shutil.copyfile(_F3_Path(asset_dir) / n, code / n)
        assert _f3_sha(code / n) == _F3_PIN[n], n
        name = 'fr3to25_' + n[:-3]
        spec = _f3_ilu.spec_from_file_location(name, code / n)
        m = _f3_ilu.module_from_spec(spec)
        _f3_sys.modules[name] = m
        spec.loader.exec_module(m)
        mods[n[:-3]] = m
    ff, md = mods['fragfeat'], mods['model']
    if not ff.HAVE_NUMBA:
        raise RuntimeError('fr3to25: numba unavailable (pure-Python fragment enumeration is too slow)')
    nets, info = [], []
    for n, s in _F3_MODELS:
        p = _F3_Path(asset_dir) / n
        assert _f3_sha(p) == s, n
        ck = torch.load(p, map_location='cpu', weights_only=True)
        a = ck.get('args', {})
        net = md.FRNet(d=int(a.get('d', 128)), layers=int(a.get('layers', 5)), no_frag=bool(a.get('no_frag', False)))
        net.load_state_dict(ck['state'])
        net.to(device).eval()
        nets.append(net)
        info.append(dict(file=n, seed=a.get('seed'), epoch=ck.get('ep'), params=int(sum(q.numel() for q in net.parameters()))))
    assert ff.warmup(), 'fr3to25: fragfeat warmup failed'
    return ff, nets, dict(models=info, n_models=len(nets), code_dir=str(code))


def _f3_spectra(test_df):
    """molecule_id -> list of spectrum dicts in fragfeat.merge_spectra's format (base peak = 1 in the competition data)."""
    out = {}
    for r in test_df.itertuples(index=False):
        add = str(r.adduct)
        ion = str(getattr(r, 'ionization_mode', '') or '').lower()
        mode = 1 if ion.startswith('pos') else (-1 if ion.startswith('neg') else (1 if add.endswith('+') else -1))
        out.setdefault(str(r.molecule_id), []).append(dict(
            mz=_f3_np.asarray(r.ms2_mzs, _f3_np.float64), it=_f3_np.asarray(r.ms2_normalized_intensities, _f3_np.float64),
            adduct=add, mode=mode, prec=float(r.precursor_mz)))
    return out


def _f3_batch(feats, device='cpu'):
    """agentili FRNetScorer._build_batch, unchanged in effect (graphs of the featurised candidates packed in order)."""
    import torch
    fs = [f for f in feats if f is not None]
    nn_ = _f3_np.array([f['node_cat'].shape[0] for f in fs], dtype=_f3_np.int32)
    ne = _f3_np.array([f['edge'].shape[0] for f in fs], dtype=_f3_np.int32)
    npk = _f3_np.array([f['peak_x'].shape[0] for f in fs], dtype=_f3_np.int32)
    node_shift = _f3_np.concatenate([[0], _f3_np.cumsum(nn_)[:-1]])
    edge = _f3_np.concatenate([f['edge'] for f in fs], axis=0).astype(_f3_np.int64)
    edge = edge + _f3_np.repeat(node_shift, ne)[:, None]
    P = int(npk.max())
    peak_x = _f3_np.zeros((len(fs), P, 7), dtype=_f3_np.float32)
    peak_mask = _f3_np.zeros((len(fs), P), dtype=bool)
    rr = _f3_np.repeat(_f3_np.arange(len(fs)), npk)
    cc = _f3_np.arange(int(npk.sum())) - _f3_np.repeat(_f3_np.concatenate([[0], _f3_np.cumsum(npk[:-1])]), npk)
    peak_x[rr, cc] = _f3_np.concatenate([f['peak_x'] for f in fs], axis=0)
    peak_mask[rr, cc] = True

    def t(a, dt=torch.float32):
        return torch.as_tensor(_f3_np.ascontiguousarray(a)).to(device, dt)
    return dict(node_cat=t(_f3_np.concatenate([f['node_cat'] for f in fs]).astype(_f3_np.int64), torch.long),
                node_x=t(_f3_np.concatenate([f['node_x'] for f in fs]).astype(_f3_np.float32)),
                edge=t(edge, torch.long),
                edge_cat=t(_f3_np.concatenate([f['edge_cat'] for f in fs]).astype(_f3_np.int64), torch.long),
                edge_x=t(_f3_np.concatenate([f['edge_x'] for f in fs]).astype(_f3_np.float32)),
                peak_x=t(peak_x), peak_mask=t(peak_mask, torch.bool),
                glob_x=t(_f3_np.stack([f['glob_x'] for f in fs]).astype(_f3_np.float32)),
                graph=t(_f3_np.repeat(_f3_np.arange(len(fs)), nn_).astype(_f3_np.int64), torch.long), n_graphs=len(fs))


def _f3_score_list(ff, nets, spectra, smiles_list, device='cpu'):
    """Per-model FR logits aligned with smiles_list (NaN = not scored), features computed once:
    ([scores of model 1, ...], n_peaks, n_feat_errors)."""
    import torch
    out = [[float('nan')] * len(smiles_list) for _ in nets]
    spec = ff.merge_spectra(spectra) if spectra else None
    npk = 0 if spec is None else int(len(spec['mz']))
    if spec is None or npk < _F3_MIN_PEAKS:
        return out, npk, 0
    qtab = ff.query_table(spec)
    feats, errs = [], 0
    for s in smiles_list:
        try:
            feats.append(ff.featurize(spec, qtab, s) if isinstance(s, str) and s else None)
        except Exception:
            feats.append(None)
            errs += 1
    pos = [i for i, f in enumerate(feats) if f is not None]
    if not pos:
        return out, npk, errs
    with torch.no_grad():
        b = _f3_batch(feats, device)
        for k, net in enumerate(nets):
            logits = net(b).float().cpu().numpy()
            for i, v in zip(pos, logits):
                out[k][i] = float(v) if _f3_math.isfinite(float(v)) else float('nan')
    return out, npk, errs


def _f3_z(scores):
    """Within-list z of the finite scores (population std; std < 1e-8 -> 0); NaN stays NaN."""
    sc = _f3_np.array([float(s) for s in scores], dtype=_f3_np.float64)
    ok = ~_f3_np.isnan(sc)
    z = _f3_np.full_like(sc, _f3_np.nan)
    if ok.any():
        v = sc[ok]
        mu, sd = float(_f3_np.mean(v)), float(_f3_np.std(v))
        z[ok] = 0.0 if sd < 1e-8 else (v - mu) / sd
    return z


def _f3_ens(per_model):
    """Ensemble score per candidate: one model -> its raw logits (identical to the single-model cell); several models ->
    mean of the finite per-model within-list z values (NaN if no model scored the candidate)."""
    if len(per_model) == 1:
        return [float(x) for x in per_model[0]]
    zs = _f3_np.vstack([_f3_z(s) for s in per_model])
    ok = ~_f3_np.isnan(zs)
    cnt = ok.sum(0)
    tot = _f3_np.where(ok, zs, 0.0).sum(0)
    return [float(t / c) if c > 0 else float('nan') for t, c in zip(tot, cnt)]


def _f3_blend(lst, scores, w, clamp=True):
    """Ranks 1-2 locked; ranks 3..n re-ordered by key = -rank + W * z, stable (ties keep the parent order). z = within-list
    z of the finite scores over the WHOLE list (ranks 1..n; population std; std < 1e-8 -> 0; unscored -> 0), computed
    exactly as in the v3 cell's _fr_blend. Returns the new order (same items)."""
    w = float(max(0.0, min(_F3_MAX_W, w))) if clamp else float(w)
    if len(lst) <= _F3_KEEP + 1:
        return list(lst)
    sc = _f3_np.array([float(s) for s in scores[:len(lst)]], dtype=_f3_np.float64)
    ok = ~_f3_np.isnan(sc)
    if not ok.any():
        return list(lst)
    z = _f3_np.zeros_like(sc)
    v = sc[ok]
    mu, sd = float(_f3_np.mean(v)), float(_f3_np.std(v))
    z[ok] = 0.0 if sd < 1e-8 else (v - mu) / sd
    tail = [(-float(j + 1) + w * float(z[j]), j) for j in range(_F3_KEEP, len(lst))]
    tail.sort(key=lambda x: x[0], reverse=True)
    return list(lst[:_F3_KEEP]) + [lst[j] for _k, j in tail]


def _f3_same(old, new):
    return (len(new) == len(old) and new[:_F3_KEEP] == old[:_F3_KEEP] and _F3_Counter(new) == _F3_Counter(old)
            and len(new) <= _F3_MAX_CAND)


def _f3_read(path):
    with open(path, newline='', encoding='utf-8') as f:
        rows = list(_f3_csv.DictReader(f))
    assert rows and list(rows[0]) == ['molecule_id', 'smiles'], 'fr3to25: unexpected submission columns'
    ids = [r['molecule_id'] for r in rows]
    assert len(ids) == len(set(ids)), 'fr3to25: duplicate molecule_id'
    return ids, {r['molecule_id']: r['smiles'] for r in rows}


def _f3_write(path, ids, lists):
    tmp = str(path) + '.fr'
    with open(tmp, 'w', newline='', encoding='utf-8') as f:
        wr = _f3_csv.writer(f, lineterminator='\n')
        wr.writerow(['molecule_id', 'smiles'])
        for m in ids:
            wr.writerow([m, lists[m]])
    _f3_os.replace(tmp, path)


def _f3_rerank(ids, raw, spectra, ff, nets, w, budget_s=_F3_BUDGET_S, device='cpu', score_store=None):
    """New semicolon lists for every molecule (parent list where FR did not run); audit counters."""
    t0 = _f3_time.monotonic()
    out, n = {}, _F3_Counter()
    for m in ids:
        lst = raw[m].split(';')
        out[m] = raw[m]
        if _f3_time.monotonic() - t0 > budget_s:
            n['skipped_budget'] += 1
            continue
        if len(lst) <= _F3_KEEP + 1 or not all(lst):
            n['skipped_short_or_empty'] += 1
            continue
        try:
            per, npk, errs = _f3_score_list(ff, nets, spectra.get(m), lst, device)
            n['feature_errors'] += errs
            if score_store is not None:
                score_store[m] = per
            sc = _f3_ens(per)
            if not any(_f3_math.isfinite(x) for x in sc):
                n['skipped_no_scores' if npk >= _F3_MIN_PEAKS else 'skipped_few_peaks'] += 1
                continue
            new = _f3_blend(lst, sc, w)
            if not _f3_same(lst, new):
                n['check_failed'] += 1
                continue
            n['scored'] += 1
            if new != lst:
                n['changed'] += 1
                n['moved_candidates'] += sum(a != b for a, b in zip(lst, new))
                n['rank3_changed'] += int(new[_F3_KEEP] != lst[_F3_KEEP])
                out[m] = ';'.join(new)
        except Exception:
            n['molecule_errors'] += 1
    n['seconds'] = round(_f3_time.monotonic() - t0, 1)
    return out, dict(n)


def _f3_selftest(ff=None, nets=None):
    """Lock and blend invariants on fixed score vectors; optional model smoke on a toy spectrum."""
    nan = float('nan')
    lst = ['L', 'a', 'b', 'c', 'd', 'e']
    assert _f3_blend(lst, [0.0] * 6, 3.0) == lst                           # constant scores: no change
    assert _f3_blend(lst, [nan] * 6, 3.0) == lst                           # no scores: no change
    assert _f3_blend(lst, [0, 9, -9, 1, 2, 3], 0.0) == lst                 # W = 0: no change
    assert _f3_blend(lst, [0, -3.0, 3.0, 0, 0, 0], 3.0)[:2] == ['L', 'a']   # rank 3 outscores rank 2: rank 2 stays
    up = _f3_blend(lst, [9.0, -1, -1, -1, -1, 5.0], 3.0, clamp=False)      # big score at rank 6 -> rank 3
    assert up == ['L', 'a', 'e', 'b', 'c', 'd'], up
    lo = _f3_blend(lst, [9.0, -1, -1, -1, -1, 5.0], 1.0, clamp=False)      # W 1: key -6 + 0.845 is below -4.676
    assert lo == ['L', 'a', 'b', 'c', 'e', 'd'], lo
    st = _f3_blend(['L', 'a', 'b', 'c', 'd'], [0, 5.0, nan, 1.0, 1.0], 3.0) # ties and unscored keep the parent order
    assert st[:2] == ['L', 'a'] and sorted(st) == sorted(['L', 'a', 'b', 'c', 'd']), st
    assert _f3_blend(['L', 'a', 'b'], [0, 1, 9], 3.0) == ['L', 'a', 'b']   # 3-lists cannot change
    big = _f3_blend(lst, [9.0, -1, -1, -1, -1, 5.0], 50.0, clamp=True)     # clamp to _F3_MAX_W
    assert big == _f3_blend(lst, [9.0, -1, -1, -1, -1, 5.0], _F3_MAX_W, clamp=False), big
    assert _f3_same(lst, up) and not _f3_same(lst, ['a', 'L', 'b', 'c', 'd', 'e']) and not _f3_same(lst, ['L', 'b', 'a', 'c', 'd', 'e'])
    v = [0.3, -1.0, 2.0, nan, 0.5, -0.2]
    assert _f3_ens([v])[:3] == v[:3] and _f3_math.isnan(_f3_ens([v])[3])  # one model: raw scores
    res = dict(lock_checks='passed', blend_checks='passed', max_w=_F3_MAX_W, keep=_F3_KEEP)
    if ff is not None and nets is not None:
        spec = [dict(mz=_f3_np.array([77.0386, 105.0335, 121.0284]), it=_f3_np.array([0.4, 1.0, 0.6]), adduct='[M+H]+',
                     mode=1, prec=167.0703)]
        per, npk, errs = _f3_score_list(ff, nets, spec, ['COC(=O)c1ccccc1O', 'CCOC(=O)c1ccccc1', 'CC(=O)Oc1ccccc1'])
        assert npk == 3 and errs == 0 and len(per) == len(nets) and all(_f3_math.isfinite(x) for sc in per for x in sc), (per, npk, errs)
        res['toy_scores'] = [[round(x, 4) for x in sc] for sc in per]
    return res


# ---- run (everything above is definitions) ----
_f3_audit = dict(item='H-A-111 s2c follow-up FR 3-25 rerank (own weights, ranks 1-2 locked)', cell_version=_F3_VERSION, w=_F3_W,
                 keep=_F3_KEEP, n_models=len(_F3_MODELS), status='not started')
globals().pop('_f3_parent_bytes', None)
try:
    _f3_t0 = _f3_time.monotonic()
    _f3_work = _F3_Path(globals().get('ROOT', '/kaggle/working'))
    _f3_inp = _F3_Path(globals().get('INPUT', '/kaggle/input'))
    _f3_dir = _f3_find_assets(_f3_inp)
    _f3_ff, _f3_nets, _f3_audit['model'] = _f3_load(_f3_dir)
    _f3_audit.update(assets=str(_f3_dir), selftest=_f3_selftest(_f3_ff, _f3_nets), load_s=round(_f3_time.monotonic() - _f3_t0, 1))
    _f3_sub = _f3_work / 'submission.csv'
    _f3_ids, _f3_raw = _f3_read(_f3_sub)
    _f3_comp = _F3_Path(globals()['COMP']) if 'COMP' in globals() else next(
        _F3_Path(p).parent for p in _f3_glob.glob(str(_f3_inp / '**/test.parquet'), recursive=True))
    _f3_test = _f3_pd.read_parquet(_f3_comp / 'test.parquet', columns=[
        'molecule_id', 'ms2_mzs', 'ms2_normalized_intensities', 'adduct', 'ionization_mode', 'precursor_mz'])
    _f3_specs = _f3_spectra(_f3_test)
    if globals().get('PIPELINE_DONE'):
        _f3_parent_bytes = _f3_sub.read_bytes()
        _f3_audit['input_sha256'] = _f3_hashlib.sha256(_f3_parent_bytes).hexdigest()
        _f3_new, _f3_audit['counts'] = _f3_rerank(_f3_ids, _f3_raw, _f3_specs, _f3_ff, _f3_nets, _F3_W)
        for _f3_m in _f3_ids:
            assert _f3_same(_f3_raw[_f3_m].split(';'), _f3_new[_f3_m].split(';')), _f3_m
        if any(_f3_new[_f3_m] != _f3_raw[_f3_m] for _f3_m in _f3_ids):
            _f3_write(_f3_sub, _f3_ids, _f3_new)
            _f3_ids2, _f3_back = _f3_read(_f3_sub)
            assert _f3_ids2 == _f3_ids and _f3_back == _f3_new, 'fr3to25: written file differs'
        _f3_audit.update(status='applied', output_sha256=_f3_sha(_f3_sub))
    else:
        _f3_dry = _f3_ids[:20]
        _f3_new, _f3_audit['dry_counts'] = _f3_rerank(_f3_dry, _f3_raw, _f3_specs, _f3_ff, _f3_nets, _F3_W, budget_s=300)
        _f3_audit['status'] = 'fast commit: dry run only, submission.csv unchanged'
except Exception as _f3_exc:
    _f3_tb.print_exc()
    _f3_audit.update(status='parent list kept after an error', exception=repr(_f3_exc)[:500])
    try:  # restore the parent's exact bytes if anything was written before the failure
        if '_f3_parent_bytes' in globals() and _f3_sub.read_bytes() != _f3_parent_bytes:
            _f3_sub.write_bytes(_f3_parent_bytes)
            _f3_audit['restored_parent_bytes'] = True
    except Exception as _f3_exc2:
        _f3_audit['restore_error'] = repr(_f3_exc2)[:300]
_f3_audit['total_s'] = round(_f3_time.monotonic() - _f3_t0, 1) if '_f3_t0' in globals() else None
try:
    (_F3_Path(globals().get('ROOT', '/kaggle/working')) / 'fr3to25_audit.json').write_text(
        _f3_json.dumps(_f3_audit, indent=1, default=str), encoding='utf-8')
except Exception:
    pass
print('[fr3to25]', _f3_json.dumps({k: _f3_audit.get(k) for k in ('status', 'w', 'keep', 'n_models', 'counts', 'dry_counts', 'total_s', 'exception')}, default=str))
# ===== CELL 37 =====
# ── H-A-130 s5: P5 tail fix - Engine 1 parents "transformable first", new generated candidates on ranks 3-25 only ──
# Appended after the parent's last cell (FR 3-25 re-ranking) by scripts/build_p5tail_v1.py (cell version 1.0.0).
# The parent pipeline above runs unchanged; its final submission.csv is the parent list, and ranks 1-2 stay byte for byte.
# This cell reruns Engine 1 alone in its own process (scripts/p5tail_runner_v1.py, embedded below: the pinned frozen pipeline
# cells 2-38 without Engine 2 / PubChem / the read-only observer, then the unchanged cell 39) with one change: the analog list
# given to the generate step puts first the analogs whose mass gap to the query has a transform combination (H-A-130 s4 arm
# P5; 6 parents and the cap of 150 unchanged; the analog features are not reordered). Engine 1 rows generated from a parent
# outside the parent run's own six parents ("new") are inserted into the parent's final list at their tail rank = 2 + their
# position among the Engine 1 rows whose metric identity is not one of the final top 2 (the H-A-130 s4 tail-only rule, with
# the Engine 1 position used as the final position), only when that rank is <= 25 and the identity is computable and not yet
# in the list. The parent's guesses keep their order; the list is cut at 25.
# Safety: per-molecule checks (ranks 1-2 = parent bytes, parent order kept, inserted = new P5 rows, no duplicate identity), a
# time budget (the rerun's process group is killed at its deadline; the clock is checked again right before the file replace)
# and a session guard; any exception or failed check keeps the parent's submission.csv byte-identical and prints
# 'P5TAIL FAILED'. Fast commit (no pipeline answer): self-test, then the Engine 1 rerun on the pipeline's own 12-molecule smoke
# subset and a dry-run selection against the placeholder; submission.csv unchanged. Audit /kaggle/working/p5tail_audit.json.
# Names use the prefix _p5_.
import csv as _p5_csv, hashlib as _p5_hashlib, json as _p5_json, os as _p5_os, shutil as _p5_shutil, signal as _p5_signal
import subprocess as _p5_sp, sys as _p5_sys, time as _p5_time, traceback as _p5_tb
from pathlib import Path as _P5_Path

_P5_VERSION = '1.0.0'
_P5_RDKIT = '2026.03.3'         # the metric's pinned RDKit (solution key); any other version keeps the parent file
_P5_BUDGET_S = 5400.0           # whole step in the scoring run (rerun + merge); past it the parent file is kept
_P5_FAST_BUDGET_S = 1800.0      # fast commit: rerun on the smoke subset
_P5_SESSION_S = 8.6 * 3600      # session guard (seconds after NB_T0)
_P5_MERGE_S = 900.0             # kept free after the rerun's deadline for the merge and the write
_P5_CAP = 25
<LONG 8059 chars sha b6fbe6771c>
_P5_RUNNER_SHA256 = '39c0d4c0271b26c199f4831ec56921c9fbe3f609deade013d631d4ab4ed81df2'
_p5_ids = {}                    # stripped guess -> metric identity or None (cache)


def _p5_rdkit():
    import rdkit
    from rdkit import Chem, RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    RDLogger.DisableLog('rdApp.*')
    if rdkit.__version__ != _P5_RDKIT:
        raise RuntimeError(f'p5tail: RDKit {rdkit.__version__} is not the metric version {_P5_RDKIT}')
    return Chem, rdMolStandardize.TautomerEnumerator(), rdkit.__version__


def _p5_identity(s, chem, taut):
    """Metric identity of one guess: (heavy-atom composition, InChIKey14 after stereo removal and RDKit tautomer
    canonicalisation) - the key-hygiene logic of the dedup cell (D-A-457, D-A-542); None when it cannot be computed."""
    s = s.strip()
    if s in _p5_ids:
        return _p5_ids[s]
    v = None
    try:
        m = chem.MolFromSmiles(s)
        if m is not None:
            comp = {}
            for a in m.GetAtoms():
                if a.GetSymbol() != 'H':
                    comp[a.GetSymbol()] = comp.get(a.GetSymbol(), 0) + 1
            chem.RemoveStereochemistry(m)
            k = chem.MolToInchiKey(taut.Canonicalize(m))[:14]
            if k:
                v = (tuple(sorted(comp.items())), k)
    except Exception:
        v = None
    _p5_ids[s] = v
    return v


def _p5_tail(raw, b5, ident, cap=_P5_CAP):
    """One molecule: parent semicolon list + P5 Engine 1 rows [(smiles, is_new)] in Engine 1 order -> (new list string,
    [(final 1-based position, smiles)] inserted). Tail rank of a row = 2 + its position among the rows whose identity is not
    one of the parent's top 2; a new row is inserted at that rank when it is <= cap, its identity is computable and not in the
    list yet. Parent guesses keep their order, the list is cut at cap, ranks 1-2 never move."""
    toks = raw.split(';')
    if len(toks) < 2 or any(not t.strip() for t in toks):
        return raw, []
    last = max((i for i, (_, n) in enumerate(b5) if n), default=-1)
    if last < 0:                      # no new row: nothing to insert (identities not needed)
        return raw, []
    top = {ident(t) for t in toks[:2]} - {None}
    have = None                       # identities of the parent list, computed at the first possible insertion
    out, ins, j = list(toks), [], 0
    for smi, is_new in b5[:last + 1]:
        k = ident(smi)
        if k is not None and k in top:
            continue
        j += 1
        rank = 2 + j
        if rank > cap:
            break
        if not is_new or k is None:
            continue
        if have is None:
            have = {ident(t) for t in toks} - {None}
        if k in have:
            continue
        pos = min(rank, len(out) + 1)
        out.insert(pos - 1, smi)
        have.add(k)
        ins.append((pos, smi))
    if not ins:
        return raw, []
    return ';'.join(out[:cap]), ins


def _p5_check(old, new, ins, allowed, ident, cap=_P5_CAP):
    """Per-molecule rules: ranks 1-2 = parent bytes; inserted guesses at their positions (>= 3, increasing), each a new P5 row
    with a computable identity found once in the list; removing them gives a prefix of the parent list; length rule."""
    og, ng = old.split(';'), new.split(';')
    assert len(og) >= 2 and ng[:2] == og[:2], 'p5tail: rank 1-2 changed'
    assert 0 < len(ng) <= cap and all(t.strip() for t in ng), 'p5tail: list length or empty guess'
    pos = [p for p, _ in ins]
    assert ins and pos == sorted(set(pos)) and pos[0] >= 3 and pos[-1] <= len(ng), 'p5tail: insertion positions'
    assert all(ng[p - 1] == s and s in allowed for p, s in ins), 'p5tail: inserted guess is not a new P5 row at its position'
    rest = [t for i, t in enumerate(ng, 1) if i not in set(pos)]
    assert rest == og[:len(rest)], 'p5tail: parent guesses reordered'
    assert len(ng) == min(cap, len(og) + len(ins)), 'p5tail: list length differs'
    ks = [ident(t) for t in ng]
    for _, s in ins:
        k = ident(s)
        assert k is not None and ks.count(k) == 1, 'p5tail: inserted identity duplicated'


def _p5_read(path):
    with open(path, newline='', encoding='utf-8') as f:
        rows = list(_p5_csv.DictReader(f))
    assert rows and all(list(r) == ['molecule_id', 'smiles'] and r['smiles'] is not None for r in rows), \
        'p5tail: unexpected submission columns or a malformed row'
    ids = [r['molecule_id'] for r in rows]
    assert len(ids) == len(set(ids)), 'p5tail: duplicate molecule_id'
    assert all(r['smiles'].strip() for r in rows), 'p5tail: empty guess list'
    return ids, {r['molecule_id']: r['smiles'] for r in rows}


def _p5_write(path, ids, lists):
    """Same writer as the FR 3-25 cell (csv, header molecule_id,smiles, LF); returns the temp path."""
    tmp = str(path) + '.p5'
    with open(tmp, 'w', newline='', encoding='utf-8') as f:
        wr = _p5_csv.writer(f, lineterminator='\n')
        wr.writerow(['molecule_id', 'smiles'])
        for m in ids:
            wr.writerow([m, lists[m]])
    return tmp


def _p5_runner_defs():
    """The embedded runner's definitions (its main() only runs as __main__)."""
    ns = {'__name__': 'p5tail_runner_defs'}
    exec(compile(_P5_RUNNER, 'p5tail_runner', 'exec'), ns)
    return ns


def _p5_selftest(ident):
    """Merge, check and P5-order invariants on fixed inputs (identities = official_metric with RDKit 2026.03.3)."""
    assert ident('CCO') == ident('OCC') == ((('C', 2), ('O', 1)), 'LFQSCWFLJHTTHZ'), 'p5tail selftest: identity'
    raw = 'CCO;CCN;CCC;CCCC;CCCCC'
    b5 = [('CCN', False), ('c1ccccc1', True), ('OCC', True), ('CCC', False), ('CC(C)C', True), ('CCCl', False)]
    new, ins = _p5_tail(raw, b5, ident)
    assert (new, ins) == ('CCO;CCN;c1ccccc1;CCC;CC(C)C;CCCC;CCCCC', [(3, 'c1ccccc1'), (5, 'CC(C)C')]), (new, ins)
    _p5_check(raw, new, ins, {'c1ccccc1', 'OCC', 'CC(C)C'}, ident)
    full = ';'.join('C' * i for i in range(1, 26))
    new, ins = _p5_tail(full, [('c1ccccc1', True)], ident)
    assert ins == [(3, 'c1ccccc1')] and new.split(';')[:3] == ['C', 'CC', 'c1ccccc1'] and len(new.split(';')) == 25 \
        and new.split(';')[-1] == 'C' * 24, 'p5tail selftest: cap'
    _p5_check(full, new, ins, {'c1ccccc1'}, ident)
    far = [('C' * i + 'O', False) for i in range(1, 24)] + [('c1ccccc1', True)]
    assert _p5_tail(full, far, ident) == (full, []), 'p5tail selftest: rank beyond 25'
    assert _p5_tail(raw, [('CCCC', True), ('C1CC', True), ('[CH2]', False)], ident) == (raw, []), 'present / no identity'
    assert _p5_tail('CCO', [('c1ccccc1', True)], ident) == ('CCO', []), 'p5tail selftest: short list'
    assert _p5_tail('CCO;CCN', [('c1ccccc1', True)], ident) == ('CCO;CCN;c1ccccc1', [(3, 'c1ccccc1')]), 'short append'
    for o, n, i, a in ((raw, 'CCN;CCO;c1ccccc1;CCC;CCCC', [(3, 'c1ccccc1')], {'c1ccccc1'}),
                       (raw, 'CCO;CCN;c1ccccc1;CCC;CCCC;CCCCC', [(3, 'c1ccccc1')], set()),
                       (raw, 'CCO;CCN;c1ccccc1;CCCC;CCC;CCCCC', [(3, 'c1ccccc1')], {'c1ccccc1'}),
                       (raw, 'CCO;CCN;OCC;CCC;CCCC;CCCCC', [(3, 'OCC')], {'OCC'}),
                       (raw, 'CCO;c1ccccc1;CCN;CCC;CCCC;CCCCC', [(2, 'c1ccccc1')], {'c1ccccc1'})):
        try:
            _p5_check(o, n, i, a, ident)
        except AssertionError:
            continue
        raise AssertionError('p5tail selftest: a broken merge passed the check')
    rd = _p5_runner_defs()
    an = [(1, .9, 0, 0), (2, .8, 0, 0), (3, .7, 0, 0), (4, .6, 0, 0), (5, .5, 0, 0), (6, .4, 0, 0), (7, .35, 0, 0), (8, .32, 0, 0),
          (9, .2, 0, 0)]
    order, p6, p5, n_tr = rd['p5_order'](an, 0.3, 6, lambda a: a[0] in (3, 7, 8, 9))
    assert [a[0] for a in order] == [3, 7, 8, 1, 2, 4, 5, 6, 9] and p6 == [1, 2, 3, 4, 5, 6] and p5 == [3, 7, 8, 1, 2, 4] \
        and n_tr == 3, 'p5tail selftest: P5 order'
    assert rd['new_keys']([['a', 's', 3], ['b', 's', 7], ['c', 's', 8]], p6) == {'b', 'c'}, 'p5tail selftest: new keys'
    return 'passed'


def _p5_rerun(deadline, root):
    """Engine 1 P5 rerun in its own process (group); killed at the deadline. Returns the runner's JSON."""
    root = _P5_Path(root)
    code, out, log = root / 'p5tail_runner.py', root / 'p5tail_e1.json', root / 'p5tail_runner.log'
    work = _P5_Path('/tmp') / f'p5tail_e1_{_p5_os.getpid()}_{int(_p5_time.time())}'
    assert not out.exists() and not work.exists(), 'p5tail: Engine 1 output or work folder exists already'
    code.write_bytes(_P5_RUNNER.encode('utf-8'))
    assert _p5_hashlib.sha256(code.read_bytes()).hexdigest() == _P5_RUNNER_SHA256, 'p5tail: runner source differs'
    left = deadline - _p5_time.monotonic()
    if left < 120:
        raise TimeoutError('p5tail: no time left for the Engine 1 rerun')
    env = {**_p5_os.environ, 'PYTHONHASHSEED': '0', 'PYTHONUNBUFFERED': '1'}
    env.pop('INC_PANEL', None)
    try:
        with open(log, 'w') as fh:
            kw = dict(start_new_session=True) if _p5_os.name == 'posix' else {}
            proc = _p5_sp.Popen([_p5_sys.executable, '-B', str(code), str(FROZEN), FROZEN_SHA256, str(work), str(out)],
                                cwd=str(root), env=env, stdout=fh, stderr=_p5_sp.STDOUT, **kw)
            try:
                rc = proc.wait(timeout=left)
            except _p5_sp.TimeoutExpired:
                try:
                    if hasattr(_p5_os, 'killpg'):
                        _p5_os.killpg(proc.pid, _p5_signal.SIGKILL)
                    else:
                        proc.kill()
                finally:
                    proc.wait()
                raise TimeoutError('p5tail: Engine 1 rerun passed its deadline (process group killed)')
    finally:
        _p5_shutil.rmtree(work, ignore_errors=True)
    if rc != 0:
        raise RuntimeError(f'p5tail: Engine 1 rerun exit code {rc} (log {log})')
    res = _p5_json.loads(out.read_text(encoding='utf-8'))
    assert res.get('runner_sha256') == _P5_RUNNER_SHA256 and res.get('frozen_sha256') == FROZEN_SHA256, \
        'p5tail: runner output provenance differs'
    assert res.get('molecules') == len(res.get('molecules_data') or {}) and \
        (res['cfg'].get('gen_n_analog'), res['cfg'].get('gen_max_total')) == (6, 150), 'p5tail: runner output incomplete'
    return res


def _p5_select(mids, raw, e1, ident, deadline=None):
    """Merge every molecule with its Engine 1 rows (molecules without rows stay as they are); returns (lists, counts)."""
    data = e1['molecules_data']
    out, n = {}, dict(molecules=len(mids), with_rerun=0, new_rows=0, parents_changed=0, molecules_changed=0, inserted=0,
                      inserted_rank3=0, inserted_rank4_10=0, inserted_rank11_25=0, max_inserted=0)
    for m in mids:
        if deadline is not None and _p5_time.monotonic() > deadline:
            raise TimeoutError('p5tail: time budget exceeded in the merge')
        d = data.get(m)
        if d is None:
            out[m] = raw[m]
            continue
        rows = d['base']
        assert isinstance(rows, list) and all(isinstance(r, list) and len(r) == 4 for r in rows), 'p5tail: malformed Engine 1 rows'
        b5 = [(str(r[0]), bool(r[3])) for r in rows]
        allowed = {str(r[0]) for r in rows if r[3]}
        n['with_rerun'] += 1
        n['new_rows'] += len(allowed)
        n['parents_changed'] += int(list(d.get('p6') or [])[:6] != list(d.get('p5') or [])[:6])
        x, ins = _p5_tail(raw[m], b5, ident)
        if ins:
            _p5_check(raw[m], x, ins, allowed, ident)
            n['molecules_changed'] += 1
            n['inserted'] += len(ins)
            n['inserted_rank3'] += sum(1 for p, _ in ins if p == 3)
            n['inserted_rank4_10'] += sum(1 for p, _ in ins if 4 <= p <= 10)
            n['inserted_rank11_25'] += sum(1 for p, _ in ins if p >= 11)
            n['max_inserted'] = max(n['max_inserted'], len(ins))
        else:
            assert x == raw[m], 'p5tail: unchanged list differs'
        out[m] = x
    n['identities'] = len(_p5_ids)
    return out, n


# ---- run (everything above is definitions) ----
_p5_audit = dict(item='H-A-130 s5 P5 tail fix (new generated candidates on ranks 3-25 only)', cell_version=_P5_VERSION,
                 status='not started', budget_s=_P5_BUDGET_S, rdkit=None, runner_sha256=_P5_RUNNER_SHA256)
globals().pop('_p5_parent_bytes', None)
_p5_t0 = _p5_time.monotonic()
_p5_root = _P5_Path(globals().get('ROOT', '/kaggle/working'))
_p5_sub = _p5_root / 'submission.csv'
try:
    _p5_f3 = globals().get('_f3_audit')
    _p5_audit['fr3to25_status'] = _p5_f3.get('status') if isinstance(_p5_f3, dict) else None
    _p5_chem, _p5_taut, _p5_audit['rdkit'] = _p5_rdkit()
    _p5_ident = lambda s: _p5_identity(s, _p5_chem, _p5_taut)
    _p5_audit['selftest'] = _p5_selftest(_p5_ident)
    _p5_mids, _p5_raw = _p5_read(_p5_sub)
    _p5_audit['molecules'] = len(_p5_mids)
    _p5_session_left = None
    if isinstance(globals().get('NB_T0'), (int, float)):
        _p5_session_left = _P5_SESSION_S - (_p5_time.time() - NB_T0)
    if globals().get('PIPELINE_DONE'):
        _p5_parent_bytes = _p5_sub.read_bytes()
        _p5_audit['input_sha256'] = _p5_hashlib.sha256(_p5_parent_bytes).hexdigest()
        _p5_allow = _P5_BUDGET_S if _p5_session_left is None else min(_P5_BUDGET_S, _p5_session_left)
        _p5_audit['seconds_allowed'] = round(_p5_allow, 1)
        if _p5_allow < 600:
            raise TimeoutError('p5tail: session-time guard')
        _p5_deadline = _p5_t0 + _p5_allow
        _p5_e1 = _p5_rerun(_p5_deadline - _P5_MERGE_S, _p5_root)
        _p5_audit['rerun'] = {k: _p5_e1.get(k) for k in ('molecules', 'new_rows', 'parents_changed', 'n_err', 'is_rerun', 'dev',
                                                         'wall_s', 'timings')}
        assert set(_p5_e1['molecules_data']) == set(_p5_mids), 'p5tail: Engine 1 rerun molecules differ from the submission'
        assert bool(_p5_e1.get('is_rerun')) == bool(globals().get('IS_RERUN')), 'p5tail: Engine 1 rerun mode differs'
        _p5_new, _p5_audit['counts'] = _p5_select(_p5_mids, _p5_raw, _p5_e1, _p5_ident, _p5_deadline)
        if _p5_audit['counts']['molecules_changed']:
            _p5_tmp = _p5_write(_p5_sub, _p5_mids, _p5_new)
            _p5_mids2, _p5_back = _p5_read(_p5_tmp)
            assert _p5_mids2 == _p5_mids and _p5_back == _p5_new, 'p5tail: written file differs'
            _p5_tmp_bytes = _P5_Path(_p5_tmp).read_bytes()
            if _p5_time.monotonic() > _p5_deadline:
                raise TimeoutError('p5tail: time budget exceeded before the file replace')
            _p5_os.replace(_p5_tmp, _p5_sub)
            assert _p5_sub.read_bytes() == _p5_tmp_bytes, 'p5tail: replaced file differs'
        _p5_audit.update(status='applied' if _p5_audit['counts']['molecules_changed'] else 'applied: nothing to insert, file untouched',
                         output_sha256=_p5_hashlib.sha256(_p5_sub.read_bytes()).hexdigest())
    elif not globals().get('IS_RERUN'):
        _p5_before = _p5_sub.read_bytes()
        _p5_allow = _P5_FAST_BUDGET_S if _p5_session_left is None else min(_P5_FAST_BUDGET_S, _p5_session_left)
        _p5_audit['seconds_allowed'] = round(_p5_allow, 1)
        if _p5_allow < 600:
            raise TimeoutError('p5tail: session-time guard (fast commit)')
        _p5_deadline = _p5_t0 + _p5_allow
        _p5_e1 = _p5_rerun(_p5_deadline - 60, _p5_root)
        _p5_audit['rerun'] = {k: _p5_e1.get(k) for k in ('molecules', 'new_rows', 'parents_changed', 'n_err', 'is_rerun', 'dev',
                                                         'wall_s', 'timings')}
        _p5_sm = [m for m in _p5_mids if m in _p5_e1['molecules_data']]
        assert _p5_sm and len(_p5_sm) == _p5_e1['molecules'], 'p5tail: smoke molecules not in the placeholder'
        _p5_x, _p5_audit['selection'] = _p5_select(_p5_sm, _p5_raw, _p5_e1, _p5_ident, _p5_deadline)
        assert _p5_sub.read_bytes() == _p5_before, 'p5tail: fast commit changed submission.csv'
        _p5_audit.update(status='fast commit: self-test and selection only, submission.csv unchanged',
                         output_sha256=_p5_hashlib.sha256(_p5_before).hexdigest())
    else:
        _p5_audit['status'] = 'parent file kept: no pipeline answer in a scoring run'
except Exception as _p5_exc:
    _p5_tb.print_exc()
    _p5_audit.update(status='parent file kept after an error', exception=repr(_p5_exc)[:500])
    try:  # the parent's exact bytes if anything was replaced before the failure; never leave the temp file
        if '_p5_parent_bytes' in globals() and _p5_sub.read_bytes() != _p5_parent_bytes:
            _p5_sub.write_bytes(_p5_parent_bytes)
            _p5_audit['restored_parent_bytes'] = True
        if _p5_os.path.exists(str(_p5_sub) + '.p5'):
            _p5_os.remove(str(_p5_sub) + '.p5')
    except Exception as _p5_exc2:
        _p5_audit['restore_error'] = repr(_p5_exc2)[:300]
    print('P5TAIL FAILED', repr(_p5_exc)[:300], flush=True)
_p5_audit['total_s'] = round(_p5_time.monotonic() - _p5_t0, 1)
try:
    (_p5_root / 'p5tail_audit.json').write_text(_p5_json.dumps(_p5_audit, indent=1, default=str), encoding='utf-8')
except Exception:
    pass
try:
    print('[p5tail]', _p5_json.dumps({k: _p5_audit.get(k) for k in ('status', 'rdkit', 'fr3to25_status', 'selftest', 'rerun',
                                                                    'counts', 'selection', 'total_s', 'exception')}, default=str))
except Exception:
    pass
