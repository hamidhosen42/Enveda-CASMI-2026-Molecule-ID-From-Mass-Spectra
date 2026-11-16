# ===== C3 (hosen42): network-delta analog generation for Class-3 molecules; rank 1 never changes; error -> unchanged =====
# A test molecule without a strong library match (library_max < 0.9) that is linked in the test-set molecular network
# (same edge rule as N-1c) to an anchor (library_max >= 0.9) gets its anchor's rank-1 structure transformed by 1-2 natural
# product biotransformations (hydroxylation, (de)methylation, (de)glycosylation, acylation, ...); products within PPM of
# its neutral mass that are not already in its list are inserted at rank 2 (at most KMAX). Offline (C2, 120 networked
# timsTOF NPs): the truth is generated for 34% of them; with 30% anchors the inserted copy adds ~0.03 MRR per networked
# Class-3 molecule.
def _c3gen(work='/kaggle/working', inp='/kaggle/input', TAU=0.6, PPM=10.0, ANCHOR=0.9, KMAX=2, POS=2, TLIM=900, NBMIN=None):
    import glob, os, shutil, time, itertools, numpy as np, pandas as pd
    from rdkit import Chem, RDLogger
    from rdkit.Chem import AllChem, Descriptors
    RDLogger.DisableLog('rdApp.*')
    t0 = time.time(); sp = os.path.join(work, 'submission.csv')
    if not os.path.exists(sp): print('[c3gen] no submission.csv'); return
    ev = os.path.join(work, 'frozen_candidate_evidence.parquet')
    if not os.path.exists(ev): print('[c3gen] no frozen_candidate_evidence.parquet (commit run) -> unchanged'); return
    LIB = {str(m): float(v) for m, v in pd.read_parquet(ev, columns=['molecule_id', 'library_max']).groupby('molecule_id').library_max.max().items()}
    shutil.copy(sp, os.path.join(work, 'submission_pre_c3gen.csv'))
    tp = sorted(glob.glob(inp + '/**/test.parquet', recursive=True), key=lambda p: ('mass-spectra' not in p.lower(), len(p)))
    te = pd.read_parquet(tp[0]); sub = pd.read_csv(sp, dtype=str, keep_default_na=False)
    L = {m: [x for x in s.split(';') if x] for m, s in zip(sub.molecule_id.astype(str), sub.smiles)}
    SP = {}
    for (m, ad), g in te.assign(_m=te.molecule_id.astype(str)).groupby(['_m', 'adduct']):
        if str(ad) not in ('[M+H]+', '[M-H]-') or m not in L: continue
        pr = float(np.median(pd.to_numeric(g.precursor_mz, errors='coerce')))
        mz = np.concatenate([np.asarray(x, float) for x in g.ms2_mzs]); it = np.concatenate([np.asarray(x, float) / max(float(np.max(x)) if len(x) else 1.0, 1e-9) for x in g.ms2_normalized_intensities])
        k = mz < pr - 1.5; mz, it = mz[k], it[k]
        if not len(mz): continue
        kb = np.round(mz, 2); u, inv = np.unique(kb, return_inverse=True); w = np.zeros(len(u)); np.maximum.at(w, inv, it)
        o = np.argsort(-w)[:120]; u, w = u[o], np.sqrt(w[o]); oo = np.argsort(u)
        SP.setdefault(m, {})[str(ad)] = (u[oo], (w / max(np.linalg.norm(w), 1e-12))[oo], pr)
    def mcos(a, b):
        (ma, ia_, pa), (mb, ib, pb) = a, b; sh = pa - pb; cand = []
        for i in range(len(ma)):
            for off in (0.0, sh):
                lo, hi = np.searchsorted(mb, ma[i] - off - 0.0101), np.searchsorted(mb, ma[i] - off + 0.0101, 'right')
                for j in range(lo, hi): cand.append((ia_[i] * ib[j], i, j))
        cand.sort(reverse=True); ui, uj, s, n = set(), set(), 0.0, 0
        for v, i, j in cand:
            if i in ui or j in uj: continue
            ui.add(i); uj.add(j); s += v; n += 1
        return s, n
    K = sorted(SP); E = {}
    for x in range(len(K)):
        for y in range(x + 1, len(K)):
            best = None
            for ad in set(SP[K[x]]) & set(SP[K[y]]):
                s, n = mcos(SP[K[x]][ad], SP[K[y]][ad])
                if n >= 6 and s >= TAU and (best is None or s > best): best = s
            if best is not None: E.setdefault(K[x], []).append((K[y], best)); E.setdefault(K[y], []).append((K[x], best))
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
    for k_, s_ in RULES.items():
        try: RX[k_] = AllChem.ReactionFromSmarts(s_)
        except Exception: pass
    def ik(m):
        try: return Chem.MolToInchiKey(m)[:14]
        except Exception: return None
    def apply_all(mol, cap=400):
        out = {}
        for k_, rx in RX.items():
            try: ps = rx.RunReactants((mol,), maxProducts=60)
            except Exception: continue
            for tup in ps:
                for p in tup:
                    try: p = Chem.Mol(p); Chem.SanitizeMol(p); smi = Chem.MolToSmiles(p)
                    except Exception: continue
                    out.setdefault(smi, k_)
            if len(out) > cap: break
        return out
    def generate(parent, target):
        m0 = Chem.MolFromSmiles(parent)
        if m0 is None: return {}
        Chem.RemoveStereochemistry(m0); hits = {}; frontier = {Chem.MolToSmiles(m0): 0}; seen = set(frontier)
        for st in range(2):
            nxt = {}
            for smi, d in frontier.items():
                m = Chem.MolFromSmiles(smi)
                if m is None: continue
                for p in apply_all(m):
                    if p in seen: continue
                    seen.add(p); pm = Chem.MolFromSmiles(p)
                    if pm is None or '.' in p or any(a.GetFormalCharge() for a in pm.GetAtoms()): continue
                    if abs(Descriptors.ExactMolWt(pm) - target) / target * 1e6 <= PPM: hits[p] = d + 1
                    elif st == 0: nxt[p] = d + 1
            frontier = dict(itertools.islice(nxt.items(), 3000))
        return hits
    AD = {'[M+H]+': 1.007276, '[M-H]-': -1.007276}
    nmod = nins = nanc = 0; out = []
    for m, s in zip(sub.molecule_id.astype(str), sub.smiles):
        lst = L[m][:25]; nb_ = [(b, w) for b, w in E.get(m, []) if LIB.get(b, 0.0) >= (ANCHOR if NBMIN is None else NBMIN) and L.get(b)]
        if time.time() - t0 > TLIM or not nb_ or LIB.get(m, 0.0) >= ANCHOR or not lst or m not in SP:
            out.append(s); continue
        nanc += 1
        ad, (_, _, pr) = next(iter(SP[m].items())); target = pr - AD[ad]
        have = set()
        for c in lst:
            cm = Chem.MolFromSmiles(c)
            if cm is not None: have.add(ik(cm))
        cand = {}
        for b, w in sorted(nb_, key=lambda x: -x[1]):
            for p, d in generate(L[b][0], target).items():
                k_ = ik(Chem.MolFromSmiles(p))
                if k_ and k_ not in have and (k_ not in cand or (d, -w) < cand[k_][1]): cand[k_] = (p, (d, -w))
        add = [v[0] for v in sorted(cand.values(), key=lambda v: v[1])][:KMAX]
        if add:
            nmod += 1; nins += len(add); out.append(';'.join((lst[:POS - 1] + add + lst[POS - 1:])[:25]))
        else: out.append(s)
    sub['smiles'] = out
    assert sub.smiles.str.split(';').map(len).max() <= 25
    sub.to_csv(sp + '.tmp', index=False); os.replace(sp + '.tmp', sp)
    print(f'[c3gen] networked {len(E)}, non-anchor with anchor neighbour {nanc}, lists changed {nmod}, inserted {nins}, {time.time() - t0:.0f}s', flush=True)
try:
    _c3gen()
except Exception:
    import traceback; traceback.print_exc(); print('[c3gen] FAILED -> submission unchanged', flush=True)
