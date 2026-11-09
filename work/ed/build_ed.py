"""Single-knob probes on EB2 (LB 0.481): one constant in the configuration cell changes, nothing else.
usage: python build_ed.py <name> "<old line>" "<new line>" "<one-line note>"  -> experiment/<name>.ipynb
"""
import json, os, sys
PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
name, old, new, note = sys.argv[1:5]
nb = json.load(open(os.path.join(PROJ, "experiment", "EB2_0480_massprior_c04.ipynb")))
s = "".join(nb["cells"][4]["source"]); assert s.count(old) == 1, old
nb["cells"][4]["source"] = s.replace(old, new + "    # " + name + ": was " + old).splitlines(keepends=True)
nb["cells"][0]["source"] = (f"# {name} · EB2 single-knob probe\n\n**hosen42 experiment.** EB2 (LB 0.481) with one change: `{old}` -> `{new}`. "
                            f"{note}\n\n---\n\n") + "".join(nb["cells"][0]["source"])
json.dump(nb, open(os.path.join(PROJ, "experiment", name + ".ipynb"), "w"), indent=1, ensure_ascii=False)
print("wrote", name)
