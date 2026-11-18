"""TP-N: the public 0.495 notebook (taeyangg4, byte-identical code) with ONE change in its P5 tail runner: Engine 1's
generate step gets N parents (gen_n_analog N, gen_max_total M) instead of 6/150 during the rerun. 'New' rows are still
those generated from a parent outside the original first-6 eligible analogs, inserted at ranks 3-25 only.
usage: python build_tp.py N M"""
import json, os, sys, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
N, M = int(sys.argv[1]), int(sys.argv[2]); name = f"TP{N}_p5par{N}"
nb = json.load(open(os.path.join(HERE, "t0.ipynb")))
ci = [i for i, c in enumerate(nb["cells"]) if "".join(c["source"]).startswith("# ── H-A-130 s5: P5 tail fix")]; assert len(ci) == 1
s = "".join(nb["cells"][ci[0]]["source"])
j = s.index("_P5_RUNNER = '"); j2 = s.index("'\n", j + 20); r = eval(s[j + len("_P5_RUNNER = "):j2 + 1])
old_sha = hashlib.sha256(r.encode()).hexdigest(); assert old_sha in s
OLD = """        new, p6, p5, n_tr = p5_order(analogs, ecfg.gen_min_sim, ecfg.gen_n_analog, transformable)
        res = orig_generate(new, target, exclude_keys)
"""
NEW = f"""        new, p6, p5, n_tr = p5_order(analogs, ecfg.gen_min_sim, 6, transformable)   # p6 = the original 6 parents
        p5 = [int(a[0]) for a in new if a[1] >= ecfg.gen_min_sim][:{N}]
        _o = (ecfg.gen_n_analog, ecfg.gen_max_total)
        object.__setattr__(ecfg, 'gen_n_analog', {N}); object.__setattr__(ecfg, 'gen_max_total', {M})   # TP (hosen42): more parents
        try:
            res = orig_generate(new, target, exclude_keys)
        finally:
            object.__setattr__(ecfg, 'gen_n_analog', _o[0]); object.__setattr__(ecfg, 'gen_max_total', _o[1])
"""
assert r.count(OLD) == 1
r2 = r.replace(OLD, NEW).replace("VERSION = '1.0.0'", f"VERSION = '1.0.0-tp{N}'")
new_sha = hashlib.sha256(r2.encode()).hexdigest()
s2 = s[:j] + "_P5_RUNNER = " + repr(r2) + s[j2 + 1:]
s2 = s2.replace(old_sha, new_sha)
compile(s2, "p5cell", "exec"); compile(r2, "runner", "exec")
nb["cells"][ci[0]]["source"] = s2.splitlines(True)
nb["cells"].insert(0, dict(cell_type="markdown", metadata={}, source=[f"# {name} · hosen42 probe on the public 0.495 notebook (taeyangg4)\n",
    f"Only change: the P5 tail Engine-1 rerun generates from {N} parents (cap {M}) instead of 6 (cap 150); inserts stay at ranks 3-25.\n"]))
json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1)
m = json.load(open(os.path.join(HERE, "t0.meta.json")))
json.dump({k: m[k] for k in ("datasetDataSources", "kernelDataSources", "competitionDataSources", "machineShape")},
          open(os.path.join(PROJ, "experiment", "sources_" + name + ".json"), "w"), indent=1)
print("built", name, "runner sha", new_sha[:12])
