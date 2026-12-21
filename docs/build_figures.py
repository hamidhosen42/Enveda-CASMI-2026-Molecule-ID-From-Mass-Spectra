"""Draw docs/assets/architecture.svg and docs/assets/score_progression.svg (standard library only).
usage: python docs/build_figures.py"""
import csv, datetime as dt, pathlib
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).parent
INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, ORANGE = "#257de0", "#f47230"
FONT = "Helvetica, Arial, sans-serif"


def text(x, y, s, size=14, fill=INK, weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>'


# ---------- icons: 40 x 40 line drawings ----------
def icon(name, x, y, c):
    d = {
        "spectrum": '<path d="M4 36H37M8 36V24M14 36V12M20 36V28M26 36V5M32 36V20"/>',
        "search": '<circle cx="17" cy="17" r="11"/><path d="M25 25L36 36"/>',
        "database": '<ellipse cx="20" cy="9" rx="14" ry="5"/><path d="M6 9V31C6 34 12 36 20 36S34 34 34 31V9M6 20C6 23 12 25 20 25S34 23 34 20"/>',
        "molecule": '<path d="M14 8L24 14V26L14 32L4 26V14ZM24 14L33 8M24 26L33 32M14 13L20 17V23"/><circle cx="35" cy="7" r="3"/><circle cx="35" cy="33" r="3"/>',
        "network": '<circle cx="8" cy="9" r="4"/><circle cx="8" cy="31" r="4"/><circle cx="21" cy="20" r="4"/><circle cx="34" cy="9" r="4"/><circle cx="34" cy="31" r="4"/><path d="M11 12L18 17M11 28L18 23M24 17L31 12M24 23L31 28"/>',
        "votes": '<path d="M5 9L8 12L13 6M5 21L8 24L13 18M5 33L8 36L13 30M19 9H36M19 21H36M19 33H36"/>',
        "swap": '<path d="M12 34V7M5 14L12 7L19 14M28 6V33M21 26L28 33L35 26"/>',
        "wave": '<path d="M3 20C7 4 11 4 15 20S23 36 27 20S34 8 37 18"/>',
        "trophy": '<path d="M12 5H28V17C28 23 25 26 20 26S12 23 12 17ZM12 9H5C5 16 8 18 12 18M28 9H35C35 16 32 18 28 18M20 26V32M12 36H28"/>',
    }[name]
    return f'<g transform="translate({x},{y})" fill="none" stroke="{c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">{d}</g>'


def box(x, y, w, h, ic, title, lines, ours=False, tag=None):
    c = BLUE if ours else MUTED
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{"#eef5fd" if ours else "#ffffff"}" stroke="{c}" stroke-width="{2 if ours else 1.4}"/>',
         icon(ic, x + 16, y + 16, c), text(x + 68, y + 42, title, 17, INK, 700)]
    o += [text(x + 16, y + 82 + 20 * i, s, 14, MUTED if not ours else INK) for i, s in enumerate(lines)]
    if tag:
        o += [f'<circle cx="{x + 21}" cy="{y + h - 18}" r="5" fill="{BLUE}"/>', text(x + 33, y + h - 13, tag, 13, INK, 700)]
    return "".join(o)


def arrow(pts):
    p = " ".join(f"{a},{b}" for a, b in pts)
    return f'<polyline points="{p}" fill="none" stroke="{INK}" stroke-width="2" marker-end="url(#a)"/>'


def architecture():
    W, H = 1360, 800
    w, h, g, x0 = 294, 170, 48, 20
    X = [x0 + i * (w + g) for i in range(4)]
    y1, y2, y3 = 108, 338, 598
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}" role="img" aria-label="Pipeline of the final submission">',
         '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#191919"/></marker></defs>',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         text(x0, 38, "Final submission (XFU): from spectra to 25 ranked structures", 24, INK, 700),
         f'<rect x="{x0}" y="58" width="18" height="18" rx="4" fill="#fff" stroke="{MUTED}" stroke-width="1.4"/>', text(x0 + 27, 72, "Public community pipeline", 14, MUTED),
         f'<rect x="{x0 + 220}" y="58" width="18" height="18" rx="4" fill="#eef5fd" stroke="{BLUE}" stroke-width="2"/>', text(x0 + 247, 72, "Added by our team", 14, MUTED)]
    # row 1: left to right
    s += [box(X[0], y1, w, h, "spectrum", "MS/MS spectra", ["About 400 hidden molecules", "Positive and negative adducts,", "several collision energies"]),
          box(X[1], y1, w, h, "search", "Candidate search", ["Two engines: fingerprint models,", "LightGBM rankers, PubChem"]),
          box(X[2], y1, w, h, "database", "Library matching", ["Experimental reference spectra", "and a molecular network"]),
          box(X[3], y1, w, h, "molecule", "New structures", ["Virtual natural products and", "analogs of similar spectra"], tag="Analog ranker retrained by us")]
    s += [arrow([(X[i] + w, y1 + h / 2), (X[i + 1] - 3, y1 + h / 2)]) for i in range(3)]
    # row 2: right to left
    s += [box(X[3], y2, w, h, "network", "Isomer reranking", ["ICEBERG, GLACIER and four", "neural scorers (V7, V9, V10, V11)"], tag="Fusion weights doubled"),
          box(X[2], y2, w, h, "swap", "Neural rank-1 swap", ["Up to 15 lists, when all four", "scorers prefer another isomer"]),
          box(X[1], y2, w, h, "wave", "ISDB rule", ["Predicted library spectrum:", "cosine at least 0.30, and 0.10", "above the leader. Up to 30 lists"], ours=True),
          box(X[0], y2, w, h, "votes", "FIORA rules", ["Predicts spectra per candidate.", "1. Margin 0.10, ranks 2-3, 30 lists", "2. Any margin, rank 2, 40 lists"], ours=True)]
    s += [arrow([(X[3] + w / 2, y1 + h), (X[3] + w / 2, y2 - 3)])]
    s += [arrow([(X[i], y2 + h / 2), (X[i - 1] + w + 3, y2 + h / 2)]) for i in (3, 2, 1)]
    # row 3: shared gate note + output
    s += [f'<rect x="{X[1]}" y="{y3}" width="{X[3] + w - X[1]}" height="{h}" rx="10" fill="#ffffff" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 5"/>',
          text(X[1] + 20, y3 + 34, "Every ISDB and FIORA swap must pass the same checks", 17, INK, 700)]
    s += [text(X[1] + 20, y3 + 64 + 24 * i, t, 14, INK) for i, t in enumerate([
        "•  Same molecular formula as the current leader, but a different structure",
        "•  All four neural scorers prefer the challenger",
        "•  The spectrum model (ISDB or FIORA) agrees; the old leader moves to rank 2",
        "•  Any error or timeout leaves the list unchanged"])]
    s += [box(X[0], y3, w, h, "trophy", "25 ranked SMILES", ["Public MRR@25: 0.535", "Private MRR@25: 0.376", "591st of 7,275 (bronze)"]),
          arrow([(X[0] + w / 2, y2 + h), (X[0] + w / 2, y3 - 3)]),
          f'<path d="M{X[1] + w / 2} {y3}V{y2 + h}M{X[1] + 20} {y3}V{y2 + h + 45}H{X[0] + w - 40}V{y2 + h}" fill="none" stroke="{BLUE}" stroke-width="1.6" stroke-dasharray="6 5"/>',
          "</svg>"]
    return "".join(s)


def progression():
    rows = [r for r in csv.DictReader(open(HERE / "submissions.csv")) if r["public"] and r["private"]]
    best, pts = -1, []
    for r in rows:
        if float(r["public"]) > best:
            best = float(r["public"])
            pts.append((dt.date.fromisoformat(r["date_utc"]), best, float(r["private"])))
    pts = list({q[0]: q for q in pts}.values())  # one point per day: the day's last new best
    W, H, L, R, T, B = 1000, 520, 60, 160, 96, 56
    d0, d1 = dt.date(2026, 9, 15), dt.date(2026, 12, 15)
    lo, hi = 0.15, 0.55
    px = lambda d: L + (d - d0).days / (d1 - d0).days * (W - L - R)
    py = lambda v: T + (hi - v) / (hi - lo) * (H - T - B)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}" role="img" aria-label="Best public score over time and the private score of the same submission">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         text(L, 34, "After mid-October, public gains barely reached the private score", 21, INK, 700),
         text(L, 58, "Our best public score so far, and the private score of that same submission (MRR@25)", 14, MUTED)]
    for i in range(5):
        v = lo + 0.1 * i
        s += [f'<path d="M{L} {py(v):.1f}H{W - R}" stroke="{AXIS if i == 0 else GRID}"/>', text(L - 10, round(py(v) + 5, 1), f"{v:.2f}", 13, MUTED, anchor="end")]
    for m, n in ((9, "Sep 15"), (10, "Oct 1"), (11, "Nov 1"), (12, "Dec 1")):
        d = dt.date(2026, m, 15 if m == 9 else 1)
        s.append(text(round(px(d), 1), H - B + 24, n, 13, MUTED, anchor="middle"))
    for k, c, name in ((1, BLUE, "Public"), (2, ORANGE, "Private")):
        p = f"M{px(pts[0][0]):.1f} {py(pts[0][k]):.1f}"
        for q in pts[1:]:
            p += f"H{px(q[0]):.1f}V{py(q[k]):.1f}"
        xe, ye = px(d1), py(pts[-1][k])
        s += [f'<path d="{p}H{xe:.1f}" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>',
              f'<circle cx="{xe:.1f}" cy="{ye:.1f}" r="5" fill="{c}" stroke="#fff" stroke-width="2"/>',
              text(round(xe + 12, 1), round(ye + 5, 1), f"{name} {pts[-1][k]:.3f}", 15, INK, 700)]
    s.append("</svg>")
    return "".join(s)


for name, svg in (("architecture", architecture()), ("score_progression", progression())):
    (HERE / "assets" / f"{name}.svg").write_text(svg)
    print("wrote", name)
