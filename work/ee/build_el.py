"""EL: probes on EH2 (v589 + N-1c LAM 0.40, public 0.490, team best). Nothing is submitted here.

EL1_budget   the pipeline's GPU simulators and fragment check run under fixed time budgets (frozen pipeline: ICEBERG 5400 s,
             GLACIER 4000 s, N1 1200 s; fragment check PHYSICAL_POST_SECONDS 1500 s). Molecules not reached keep the order
             without that evidence. Budgets x1.5 (8100 / 6000 / 1800 / 2500 s); the frozen notebook is re-encoded and its
             SHA-256 pin updated with it (runner.py checks the same constant). Worst case +1.6 h on a ~4.5 h run (guards 7.5 h).
EL2_n1c_tail N-1c leader from LAM 0.40 (as EH2), ranks 2-25 ordered by LAM 0.80 (LB: LAM 0.80 overall = 0.473, so the
             leader flips are what hurt; this keeps every EH2 leader).
EL3_lam50    N-1c LAM 0.40 -> 0.50.
Add 'S' (e.g. EL1S_budget) for a smoke build: COMMIT_MODE 'smoke' (12 visible molecules, all stages asserted).
usage: python build_el.py <EH2 notebook .ipynb> <EH2 sources .json> NAME [NAME ...]
"""
import base64, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
BASE, SRC, NAMES = sys.argv[1], sys.argv[2], sys.argv[3:]

FROZEN_EDITS = [("TOPN, ICE_LAM, ICE_BUDGET, ICE_PC = 60, 1.0, 5400, True", "TOPN, ICE_LAM, ICE_BUDGET, ICE_PC = 60, 1.0, 8100, True"),
                ("GL_LAM, GL_BUDGET = {}, dict(molecules=0, changed_vs_ice_top25=0, changed_vs_ice_top1=0), 1.0, 4000",
                 "GL_LAM, GL_BUDGET = {}, dict(molecules=0, changed_vs_ice_top25=0, changed_vs_ice_top1=0), 1.0, 6000"),
                ("N1_BUDGET = 1200.0 if IS_RERUN else 600.0", "N1_BUDGET = 1800.0 if IS_RERUN else 600.0")]
N1C_OLD = "            o = np.argsort(-(z(base) + LAM * z(N)), kind='stable'); nl = [lst[i] for i in o]\n"
N1C_TAIL = ("            o = np.argsort(-(z(base) + LAM * z(N)), kind='stable'); nl = [lst[i] for i in o]\n"
            "            o2 = np.argsort(-(z(base) + 0.8 * z(N)), kind='stable'); lead = nl[0]   # EL2: leader from LAM, rest from 0.8\n"
            "            nl = [lead] + [lst[i] for i in o2 if lst[i] != lead]\n")


def one(code, old, new):
    assert code.count(old) == 1, (old[:80], code.count(old))
    return code.replace(old, new)


def build(name):
    smoke = name.split("_")[0].endswith("S")
    kind = name.split("_", 1)[1]
    nb = json.load(open(BASE)); cells = nb["cells"]
    src = lambda i: "".join(cells[i]["source"])
    put = lambda i, s: cells[i].__setitem__("source", s.splitlines(keepends=True))
    i_cfg = [i for i, c in enumerate(cells) if c["cell_type"] == "code" and "PHYSICAL_POST_SECONDS = 1500" in src(i)]
    i_pin = [i for i, c in enumerate(cells) if c["cell_type"] == "code" and "FROZEN_B64 = '" in src(i)]
    i_n1c = [i for i, c in enumerate(cells) if c["cell_type"] == "code" and "def _n1c(" in src(i)]
    assert len(i_cfg) == len(i_pin) == len(i_n1c) == 1
    what = []
    if kind == "budget":
        s = src(i_pin[0])
        b64_old = s.split("FROZEN_B64 = '", 1)[1].split("'", 1)[0]
        sha_old = s.split("FROZEN_SHA256 = '", 1)[1].split("'", 1)[0]
        raw = base64.b64decode(b64_old); assert hashlib.sha256(raw).hexdigest() == sha_old
        txt = raw.decode("utf-8")
        for o, n in FROZEN_EDITS:          # byte-minimal edit of the JSON text (the strings carry no JSON escapes)
            txt = one(txt, o, n)
        fz = json.loads(txt)
        code = "".join("".join(c["source"]) for c in fz["cells"] if c["cell_type"] == "code")
        for o, n in FROZEN_EDITS:
            assert code.count(n) == 1 and o not in code, n
        raw2 = txt.encode("utf-8"); sha_new = hashlib.sha256(raw2).hexdigest()
        s = one(s, b64_old, base64.b64encode(raw2).decode("ascii")); s = one(s, sha_old, sha_new); put(i_pin[0], s)
        put(i_cfg[0], one(src(i_cfg[0]), "PHYSICAL_POST_SECONDS = 1500", "PHYSICAL_POST_SECONDS = 2500"))
        what.append(f"budgets x1.5: ICEBERG 5400->8100 s, GLACIER 4000->6000 s, N1 1200->1800 s, fragment check 1500->2500 s "
                    f"(frozen pin {sha_old[:12]} -> {sha_new[:12]})")
    elif kind == "n1c_tail":
        put(i_n1c[0], one(src(i_n1c[0]), N1C_OLD, N1C_TAIL)); what.append("N-1c leader from LAM 0.40, ranks 2-25 by LAM 0.80")
    elif kind == "lam35":
        put(i_n1c[0], one(src(i_n1c[0]), "LAM=0.4, TAU=0.6", "LAM=0.35, TAU=0.6")); what.append("N-1c LAM 0.40 -> 0.35")
    elif kind == "lam50":
        put(i_n1c[0], one(src(i_n1c[0]), "LAM=0.4, TAU=0.6", "LAM=0.5, TAU=0.6")); what.append("N-1c LAM 0.40 -> 0.50")
    else:
        raise SystemExit("unknown variant " + name)
    if smoke:
        put(i_cfg[0], one(src(i_cfg[0]), "COMMIT_MODE = 'fast'", "COMMIT_MODE = 'smoke'")); what.append("SMOKE commit (12 molecules)")
    for i, c in enumerate(cells):
        if c["cell_type"] == "code":
            compile("".join(c["source"]), f"{name}_cell{i}", "exec")
    cells[0]["source"] = [f"# {name} · hosen42 probe on EH2 (team best 0.490)\n\n",
                          f"Base: {os.path.basename(BASE)} (v589 + N-1c LAM 0.40). Change: {'; '.join(what)}.\n"]
    json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1, ensure_ascii=False)
    json.dump(json.load(open(SRC)), open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
    print("wrote", name, "|", "; ".join(what))


for n in NAMES:
    build(n)
