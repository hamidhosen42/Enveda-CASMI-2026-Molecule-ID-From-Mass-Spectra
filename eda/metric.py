"""Local re-implementation of the CASMI26 metric: MRR@25 on tautomer-canonical InChIKey14."""
from functools import lru_cache
from rdkit import Chem, RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize
RDLogger.DisableLog('rdApp.*')
_te = rdMolStandardize.TautomerEnumerator()


@lru_cache(maxsize=2_000_000)
def ik14(smiles: str):
    m = Chem.MolFromSmiles(smiles)
    if m is None:
        return None
    try:
        m = _te.Canonicalize(m)
    except Exception:
        pass
    k = Chem.MolToInchiKey(m)
    return k[:14] if k else None


def rr(pred_smiles: str, true_smiles: str, k: int = 25) -> float:
    truth = ik14(true_smiles)
    for pos, s in enumerate(pred_smiles.split(';')[:k], 1):  # position-based rank (conservative)
        if ik14(s.strip()) == truth:
            return 1.0 / pos
    return 0.0


def mrr(preds: dict, truth: dict, k: int = 25) -> float:
    return sum(rr(preds.get(m, ''), truth[m], k) for m in truth) / len(truth)
