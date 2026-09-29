"""PubChem-only candidate channel + gated merge (after the v3/v4f public design, rebuilt on public data).

For each molecule: take the prvsiyan PubChem NP-formula mass index window (+-PPM around the target neutral
mass), score every structure by f.z with the same FPNet logits the engine already computed, drop anything the
engine's candidate pool already contains, and keep the top K by f.z. The merge then inserts these into fixed
slots of the engine's list, but only when the library evidence for the molecule is weak.
"""
import os, glob, time
import numpy as np

PPM = 10.0
WINCAP = 6000          # max PubChem structures scored per molecule (even subsample beyond this)
K = 25

_S = {}


def open_store(roots):
    for root in roots:
        hits = sorted(glob.glob(os.path.join(root, "**", "mass_sorted.npy"), recursive=True), key=len)
        if hits:
            d = os.path.dirname(hits[0])
            _S.update(ms=np.load(d + "/mass_sorted.npy", mmap_mode="r"), order=np.load(d + "/order.npy", mmap_mode="r"),
                      off=np.load(d + "/off.npy", mmap_mode="r"), ln=np.load(d + "/len.npy", mmap_mode="r"),
                      path=d + "/smiles.txt")
            return len(_S["ms"])
    return 0


def window_smiles(target, ppm=PPM, cap=WINCAP):
    lo = int(np.searchsorted(_S["ms"], target * (1 - ppm / 1e6), "left"))
    hi = int(np.searchsorted(_S["ms"], target * (1 + ppm / 1e6), "right"))
    idx = np.asarray(_S["order"][lo:hi])
    if len(idx) > cap:
        idx = idx[np.linspace(0, len(idx) - 1, cap).astype(np.int64)]
    out = []
    with open(_S["path"], "rb") as fh:
        for a, b in zip(np.asarray(_S["off"][idx]), np.asarray(_S["ln"][idx])):
            fh.seek(int(a)); out.append(fh.read(int(b)).decode("ascii", "ignore"))
    return out


def fp_key(smi):
    """(packed engine fingerprint, plain InChIKey14) — the same fingerprint the engine uses for its pool."""
    import casmi_engine as E
    from rdkit import Chem
    r = E.fp_and_mass(smi)
    if r is None:
        return None
    m = Chem.MolFromSmiles(smi)
    try:
        k = Chem.MolToInchiKey(m)[:14]
    except Exception:
        return None
    return r[0], k


def score_window(smis, feats, zlog, pool_keys, nbits, k=K):
    """feats: list of (packed fp, ik14) or None aligned with smis. Returns top-k (smiles, fz, ik14) not in pool."""
    keep = [(s, f) for s, f in zip(smis, feats) if f is not None and f[1] not in pool_keys]
    if not keep:
        return [], [], []
    F = np.unpackbits(np.stack([f[0] for _, f in keep]), axis=1)[:, :nbits].astype(np.float32)
    fz = F @ np.asarray(zlog, np.float32)
    order = np.argsort(-fz, kind="stable")
    out, ofz, oks, seen = [], [], [], set()
    for i in order:
        s, (_, key) = keep[i]
        if key in seen:
            continue
        seen.add(key); out.append(s); ofz.append(float(fz[i])); oks.append(key)
        if len(out) >= k:
            break
    return out, ofz, oks


def merge(base, base_keys, pc, pc_keys, slots, n=25):
    bk = set(base_keys)
    pcs = [s for s, k in zip(pc, pc_keys) if k not in bk]
    out, bi, pj = [], 0, 0
    for pos in range(1, n + 1):
        if pos in slots and pj < len(pcs):
            out.append(pcs[pj]); pj += 1
        elif bi < len(base):
            out.append(base[bi]); bi += 1
        elif pj < len(pcs):
            out.append(pcs[pj]); pj += 1
    return out


def gated(base, base_keys, lib_max, pc, pc_fz, pc_keys, best_pool_fz, lib_tau, rel_th, slots_agg, slots_gentle):
    if not pc or lib_max >= lib_tau:
        return base, "untouched" if pc else "no_pc"
    rel = pc_fz[0] - best_pool_fz if np.isfinite(best_pool_fz) else 1e9
    agg = rel > rel_th
    return merge(base, base_keys, pc, pc_keys, slots_agg if agg else slots_gentle), ("aggressive" if agg else "gentle")
