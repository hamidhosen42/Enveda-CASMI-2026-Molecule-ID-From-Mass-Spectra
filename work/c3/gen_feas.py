"""C3 feasibility: can network-delta biotransformation of a known neighbour regenerate a Class-3 truth?

On the C2 bench (234 enveda np-examples, timsTOF NPs) the test-set molecular network (same edges as deployed N-1c) links
identities. For each identity m with a neighbour b whose structure is assumed known (a Class-1 anchor in the real test),
apply 1- and 2-step NP biotransformations to b, keep products within PPM of m's neutral mass, and check whether m's
truth (InChIKey first block) is among them. Reports hit rate and how many same-mass products compete with the truth.
usage: python gen_feas.py
"""
import os, sys, time, pickle, itertools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(PROJ, "work", "ee"))
os.environ.setdefault("ONLY", "V1")
import n1c_offline as N  # noqa: E402  (bench, spectra, network edges)
from rdkit import Chem, RDLogger  # noqa: E402
from rdkit.Chem import AllChem, Descriptors, rdMolDescriptors  # noqa: E402
RDLogger.DisableLog("rdApp.*")
PPM = 10.0

RULES = {  # name: forward SMARTS (applied to the parent); reverse rules are listed separately
    "hydroxyl_C": "[C;!$(C=*);H1,H2,H3:1]>>[C:1]O",
    "hydroxyl_ar": "[cH:1]>>[c:1]O",
    "O_methyl": "[OX2H1:1][#6:2]>>[#6:2][O:1]C",
    "N_methyl": "[NX3;H1,H2;!$(NC=O):1]>>[N:1]C",
    "O_demethyl": "[#6:2][OX2:1][CH3]>>[#6:2][O:1]",
    "N_demethyl": "[N:1][CH3]>>[N:1]",
    "dehydroxyl": "[#6:1][OX2H1]>>[#6:1]",
    "hydrogenate": "[C:1]=[C:2]>>[C:1][C:2]",
    "dehydrogenate": "[C;H1,H2;!R:1]-[C;H1,H2;!R:2]>>[C:1]=[C:2]",
    "dehydrogenate_r": "[C;H1,H2;R:1]-[C;H1,H2;R:2]>>[C:1]=[C:2]",
    "keto_red": "[C:1]=[O:2]>>[C:1][O:2]",
    "alc_ox": "[C;H1,H2:1][OX2H1:2]>>[C:1]=[O:2]",
    "hexose": "[OX2H1:1][#6:2]>>[#6:2][O:1]C1OC(CO)C(O)C(O)C1O",
    "dehexose": "[#6:2][O:1]C1OC(CO)C(O)C(O)C1O>>[#6:2][O:1]",
    "deoxyhexose": "[OX2H1:1][#6:2]>>[#6:2][O:1]C1OC(C)C(O)C(O)C1O",
    "dedeoxyhexose": "[#6:2][O:1]C1OC(C)C(O)C(O)C1O>>[#6:2][O:1]",
    "pentose": "[OX2H1:1][#6:2]>>[#6:2][O:1]C1OCC(O)C(O)C1O",
    "depentose": "[#6:2][O:1]C1OCC(O)C(O)C1O>>[#6:2][O:1]",
    "glucuronide": "[OX2H1:1][#6:2]>>[#6:2][O:1]C1OC(C(=O)O)C(O)C(O)C1O",
    "acetyl": "[OX2H1:1][#6:2]>>[#6:2][O:1]C(C)=O",
    "deacetyl": "[#6:2][O:1]C(=O)[CH3]>>[#6:2][O:1]",
    "malonyl": "[OX2H1:1][#6:2]>>[#6:2][O:1]C(=O)CC(=O)O",
    "demalonyl": "[#6:2][O:1]C(=O)CC(=O)[OH]>>[#6:2][O:1]",
    "methoxy_ar": "[cH:1]>>[c:1]OC",
    "sulfate": "[OX2H1:1][#6:2]>>[#6:2][O:1]S(=O)(=O)O",
    "prenyl_ar": "[cH:1]>>[c:1]CC=C(C)C",
    "deprenyl": "[c:1][CH2]C=C(C)C>>[c:1]",
    "coumaroyl": "[OX2H1:1][#6:2]>>[#6:2][O:1]C(=O)C=Cc1ccc(O)cc1",
    "caffeoyl": "[OX2H1:1][#6:2]>>[#6:2][O:1]C(=O)C=Cc1ccc(O)c(O)c1",
    "feruloyl": "[OX2H1:1][#6:2]>>[#6:2][O:1]C(=O)C=Cc1ccc(O)c(OC)c1",
    "galloyl": "[OX2H1:1][#6:2]>>[#6:2][O:1]C(=O)c1cc(O)c(O)c(O)c1",
    "decinnamoyl": "[#6:2][O:1]C(=O)C=Cc1ccccc1>>[#6:2][O:1]",
    "methylenedioxy": "[c:1]([OX2H1])[c:2][OX2][CH3]>>[c:1]1[c:2]OCO1",
    "ester_hydrolysis": "[C:1](=O)[O:2][#6:3]>>[C:1](=O)O.[O:2][#6:3]",
    "amide_hydrolysis": "[C:1](=O)[N:2]>>[C:1](=O)O.[N:2]",
    "epoxide": "[C;!a:1]=[C;!a:2]>>[C:1]1O[C:2]1",
}
RX = {}
for k, s in RULES.items():
    try:
        RX[k] = AllChem.ReactionFromSmarts(s)
    except Exception as e:
        print("bad rule", k, e)


def ik14(m):
    try:
        return Chem.MolToInchiKey(m)[:14]
    except Exception:
        return None


def apply_all(mol, cap=400):
    out = {}
    for k, rx in RX.items():
        try:
            ps = rx.RunReactants((mol,), maxProducts=60)
        except Exception:
            continue
        for tup in ps:
            for p in tup:  # hydrolysis gives two pieces: keep each
                try:
                    p = Chem.Mol(p); Chem.SanitizeMol(p)
                    smi = Chem.MolToSmiles(p)
                except Exception:
                    continue
                if smi not in out:
                    out[smi] = k
        if len(out) > cap:
            break
    return out


def neutral_mass(smi):
    m = Chem.MolFromSmiles(smi)
    return Descriptors.ExactMolWt(m) if m is not None else None


def generate(parent_smi, target_mass, steps=2):
    m0 = Chem.MolFromSmiles(parent_smi)
    if m0 is None:
        return {}
    Chem.RemoveStereochemistry(m0)
    hits = {}
    frontier = {Chem.MolToSmiles(m0): "parent"}
    seen = set(frontier)
    for st in range(steps):
        nxt = {}
        for smi, path in frontier.items():
            m = Chem.MolFromSmiles(smi)
            if m is None:
                continue
            for p, rule in apply_all(m).items():
                if p in seen:
                    continue
                seen.add(p); pth = path + ">" + rule
                mm = neutral_mass(p)
                if mm is None:
                    continue
                if abs(mm - target_mass) / target_mass * 1e6 <= PPM:
                    hits[p] = pth
                elif st + 1 < steps:
                    nxt[p] = pth
        frontier = nxt
        if len(frontier) > 3000:
            frontier = dict(itertools.islice(frontier.items(), 3000))
    return hits


def main():
    t0 = time.time()
    SP = N.spectra({"[M+H]+", "[M-H]-"}); E = N.edges(SP)
    B = N.BENCH
    print(f"network nodes {len(E)} edges {sum(map(len, E.values()))//2}  {time.time()-t0:.0f}s", flush=True)
    rows = []
    for m in sorted(E):
        tm = B[m]["truth_mass"]; tk = ik14(Chem.MolFromSmiles(B[m]["truth_smiles"]))
        allhits = {}; hit_from = None; same_mass_nb = 0
        for b, w in sorted(E[m], key=lambda x: -x[1]):
            pm = B[b]["truth_mass"]
            if abs(pm - tm) < 0.003:
                same_mass_nb += 1
            h = generate(B[b]["truth_smiles"], tm)
            for s, pth in h.items():
                allhits.setdefault(s, pth)
            keys = {ik14(Chem.MolFromSmiles(s)): s for s in h}
            if tk in keys and hit_from is None:
                hit_from = (b, round(w, 2), h[keys[tk]], round(tm - pm, 3))
        nk = len({ik14(Chem.MolFromSmiles(s)) for s in allhits})
        rows.append((m, len(E[m]), same_mass_nb, nk, hit_from))
        print(f"{m} nb {len(E[m]):2d} sameMassNb {same_mass_nb} gen@mass {nk:4d} hit {hit_from}  {time.time()-t0:.0f}s", flush=True)
    n = len(rows); h = sum(r[4] is not None for r in rows)
    sm = sum(r[2] > 0 for r in rows)
    print(f"\nnetworked ids {n}/{len(B)}  truth generated {h} ({h/n:.1%} of networked, {h/len(B):.1%} of all)")
    print(f"ids with an isomer neighbour (delta 0) {sm}")
    g = [r[3] for r in rows if r[4] is not None]
    if g:
        print(f"products at target mass when hit: median {np.median(g):.0f}, mean {np.mean(g):.0f}")
    pickle.dump(rows, open(os.path.join(HERE, "out_gen_feas.pkl"), "wb"))


if __name__ == "__main__":
    main()
