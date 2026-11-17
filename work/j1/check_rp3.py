"""Judge on the rp3 replay (80 labelled molecules, real pipeline final lists): MRR before/after per margin."""
import sys, numpy as np, pandas as pd, lightgbm as lgb, json
sys.path.insert(0, "work/j1"); import judge_core as JC, fp0
from rdkit import Chem, RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize
RDLogger.DisableLog("rdApp.*"); TE = rdMolStandardize.TautomerEnumerator()
R = "experiment/runs/rp3/"; S = "/private/tmp/claude-501/-Users-md-hamidhosen-Documents-Kaggle-Enveda-CASMI-2026---Molecule-ID-From-Mass-Spectra/30233604-5999-4bd4-82ec-fee60f8b91f8/scratchpad/j1v/"
_k = {}
def ik14(s):
    if s not in _k:
        m = Chem.MolFromSmiles(s); _k[s] = Chem.MolToInchiKey(m)[:14] if m is not None else None
    return _k[s]
def mkey(s):
    m = Chem.MolFromSmiles(s)
    if m is None: return None
    Chem.RemoveStereochemistry(m); return Chem.MolToInchiKey(TE.Canonicalize(m))[:14]
sub = pd.read_csv(R + sys.argv[1] if len(sys.argv) > 1 else R + "submission.csv")
lists = {str(m): s.split(";") for m, s in zip(sub.molecule_id, sub.smiles)}
nn = {}
for f in ("neural_public", "neural_ours"):
    x = pd.read_parquet(R + f + ".parquet")
    for m, g in x.groupby("molecule_id"):
        v = g.neural_score.astype(float); z = (v - v.mean()) / (v.std() + 1e-9)
        for s, zz in zip(g.smiles, z):
            nn.setdefault(str(m), {}).setdefault(s, 0.0); nn[str(m)][s] += 0.5 * zz
ev = pd.read_parquet(R + "frozen_candidate_evidence.parquet", columns=["molecule_id", "library_max"])
lib = {str(m): float(v) for m, v in ev.groupby("molecule_id").library_max.max().items()}
Lg = np.load(S + "rp3_fold0_logits.npz"); logits = {str(k): Lg["fold0"][i] for i, k in enumerate(Lg["keys"])}
pop = pd.read_csv("external/datasets/dmitriigluzdov__casmi26-pubchem-popularity-prior/pool_popularity.csv", usecols=["inchikey14"] + JC.POPC).drop_duplicates("inchikey14").set_index("inchikey14")
bst = lgb.Booster(model_file="work/j1/judge_v2.txt"); FN = json.load(open("work/j1/judge_v2_feats.json"))
bits = np.load("external/datasets/dmitriigluzdov__casmi26-fold-safe-fpnet/fp_bits.npy")
truth = pd.read_parquet("work/rp/out/truth_r3.parquet").set_index("molecule_id").key
def score(L):
    rr = []
    for m, l in L.items():
        ks = [mkey(s) for s in l[:25]]; t = truth.get(m)
        rr.append(1 / (ks.index(t) + 1) if t in ks else 0.0)
    return np.array(rr)
b = score(lists); print("pipeline MRR", round(b.mean(), 4), "lib>=0.9 lists", sum(v >= 0.9 for v in lib.values()))
for K in (5, 10):
    for mg in (0.0, 1.0, 2.0, 3.0, 4.0):
        new, a = JC.judge(lists, nn, logits, lib, pop, bst, FN, fp0.raw_fp, bits, ik14, K=K, MARGIN=mg)
        r = score(new); d = r - b
        print(f"K{K} margin {mg}: MRR {r.mean():.4f} ({d.mean():+.4f})  improved {int((d>0).sum())} worse {int((d<0).sum())}  {a}")
