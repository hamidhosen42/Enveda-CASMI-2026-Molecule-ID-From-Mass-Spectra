"""Re-implementation (no downloaded code executed) of the v4b raw fingerprint + fold-safe FPNet candidate score:
score(c) = raw_fingerprint(c)[fp_bits] . logits(spectrum)."""
import numpy as np
from rdkit import Chem, RDLogger
from rdkit.Chem import rdFingerprintGenerator as G, MACCSkeys
RDLogger.DisableLog("rdApp.*")
_GENS = None


def gens():
    global _GENS
    if _GENS is None:
        _GENS = [G.GetMorganGenerator(radius=2, fpSize=4096), G.GetMorganGenerator(radius=3, fpSize=4096),
                 G.GetMorganGenerator(radius=2, fpSize=2048, atomInvariantsGenerator=G.GetMorganFeatureAtomInvGen()),
                 G.GetRDKitFPGenerator(fpSize=2048, maxPath=6), G.GetAtomPairGenerator(fpSize=2048),
                 G.GetTopologicalTorsionGenerator(fpSize=2048)]
    return _GENS


def raw_fp(smi):
    m = Chem.MolFromSmiles(smi)
    if m is None:
        return None
    try:
        parts = [g.GetFingerprintAsNumPy(m).astype(np.uint8) for g in gens()]
        parts.append(np.array(list(MACCSkeys.GenMACCSKeys(m)), dtype=np.uint8))
        return np.concatenate(parts)
    except Exception:
        return None
