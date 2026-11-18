# ===== EA2 (hosen42): learned isomer reranker on ranks 2-25; rank 1 fixed; train-set structures frozen; error -> unchanged =====
# LightGBM lambdarank trained by our code (work/ea2) on 1,500 fold-0-hold natural products vs their 30 hardest same-formula
# pool isomers (pipeline-like proxy z(FPNet fold0) + 0.25 pop). Features: MetFrag-lite fragment explanation (fr_*), RDKit
# descriptors (ds_*), fold-safe FPNet fold0 score z (fp_z), PubChem popularity (pop, pop_z), list position (prank).
# Offline: panel CV rank-1-fixed +0.022 [+0.017,+0.028]; rp3 replay (real pipeline lists, 38 lists) alpha 1: +0.006 (5 up, 1 down).
def _ea2(work='/kaggle/working', inp='/kaggle/input', ALPHA=1.0, LIB_TAU=0.9, TLIM=2400, test_path=None, train_path=None,
         ckpt=None, code_dir=None, bits_path=None, pop_path=None):
    import os, sys, glob, json, time, base64, zlib, shutil, numpy as np, pandas as pd
    t0 = time.time()
    def find(p):
        h = sorted(glob.glob(inp + '/**/' + p, recursive=True), key=len); return h[0] if h else None
    sp = os.path.join(work, 'submission.csv'); ev = os.path.join(work, 'frozen_candidate_evidence.parquet')
    if not os.path.exists(sp) or not os.path.exists(ev):
        print('[ea2] no submission or evidence (commit run) -> unchanged', flush=True); return
    shutil.copy(sp, os.path.join(work, 'submission_pre_ea2.csv'))
    os.makedirs(os.path.join(work, 'ea2_code'), exist_ok=True)
    shutil.copy(find('ea2_frag_rescore.py'), os.path.join(work, 'ea2_code', 'frag_rescore.py'))
    sys.path.insert(0, os.path.join(work, 'ea2_code'))
    import frag_rescore as F
    import lightgbm as lgb
    from rdkit import Chem, RDLogger
    from rdkit.Chem import Descriptors, rdMolDescriptors as RM, rdFingerprintGenerator as G, MACCSkeys
    RDLogger.DisableLog('rdApp.*')
    booster = lgb.Booster(model_file=find('ea2_model.txt')); FE = json.load(open(find('ea2_feats.json')))
    # ---- inputs ----
    test_path = test_path or sorted(glob.glob(inp + '/**/test.parquet', recursive=True), key=lambda p: ('mass-spectra' not in p.lower(), len(p)))[0]
    train_path = train_path or sorted(glob.glob(inp + '/**/train.parquet', recursive=True), key=lambda p: ('mass-spectra' not in p.lower(), len(p)))[0]
    te = pd.read_parquet(test_path); te['molecule_id'] = te.molecule_id.astype(str)
    sub = pd.read_csv(sp, dtype=str, keep_default_na=False)
    lists = {str(m): [x for x in s.split(';') if x] for m, s in zip(sub.molecule_id, sub.smiles)}
    lib = {str(m): float(v) for m, v in pd.read_parquet(ev, columns=['molecule_id', 'library_max']).groupby('molecule_id').library_max.max().items()}
    trk = set(pd.read_parquet(train_path, columns=['inchikey14']).inchikey14.astype(str))
    pop = pd.read_csv(pop_path or find('pool_popularity.csv'), usecols=['inchikey14', 'pop']).drop_duplicates('inchikey14').set_index('inchikey14')['pop']
    bits = np.load(bits_path or find('casmi26-fold-safe-fpnet/fp_bits.npy') or find('fp_bits.npy'))
    # ---- fold-safe FPNet fold0 logits per molecule (mean over polarities, <= 8 merged [M+H]+/[M-H]- spectra each) ----
    import torch
    cd = code_dir or os.path.dirname(os.path.dirname(find('casmi/fpnet.py')))
    if cd not in sys.path: sys.path.insert(0, cd)
    from casmi import fpnet, chem, spectra as CS
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    model = fpnet.load_model(ckpt or find('fpnet_fold0.pt'), dev)
    T2 = te[te.adduct.isin(['[M+H]+', '[M-H]-'])]
    elig = [m for m, L in lists.items() if lib.get(m, 0.0) < LIB_TAU and len(L) >= 3]
    logit, specs = {}, {}
    for m, g in T2[T2.molecule_id.isin(set(elig))].groupby('molecule_id'):
        outs = []
        for mode, gg in g.groupby('ionization_mode'):
            gg = gg.head(8)
            pairs = [(np.asarray(a, float), np.asarray(b, float)) for a, b in zip(gg.ms2_mzs, gg.ms2_normalized_intensities)]
            mz, it = pairs[0] if len(pairs) == 1 else CS.merge_spectra(pairs)
            ce = pd.to_numeric(gg.collision_energy_ev.map(lambda x: np.nanmean(np.asarray(x, float)) if x is not None and len(x) else np.nan), errors='coerce').dropna()
            pm, pi = fpnet.prep_peaks(mz, it, float(gg.precursor_mz.iloc[0]))
            item = dict(mz=pm, it=pi, prec=float(gg.precursor_mz.iloc[0]), adduct_ix=chem.adduct_index(str(gg.adduct.iloc[0])),
                        ce=float(ce.mean()) if len(ce) else 0.0, ce_known=1.0 if len(ce) else 0.0, n_merged=min(len(gg), 8),
                        mode=1.0 if str(mode).lower().startswith('pos') else -1.0)
            with torch.no_grad():
                outs.append(model(*fpnet.collate([item], dev))[0][0].float().cpu().numpy())
        logit[m] = np.mean(outs, 0)
        specs[m] = [dict(mz=np.asarray(r.ms2_mzs, np.float64), it=np.asarray(r.ms2_normalized_intensities, np.float64), adduct=r.adduct,
                         prec=float(r.precursor_mz), mode=1 if str(r.ionization_mode).startswith('pos') else -1) for r in g.head(8).itertuples()]
    del model
    # ---- features (same code as work/ea/features.py frag_job / desc_job and work/j1/fp0.py) ----
    GENS = [G.GetMorganGenerator(radius=2, fpSize=4096), G.GetMorganGenerator(radius=3, fpSize=4096),
            G.GetMorganGenerator(radius=2, fpSize=2048, atomInvariantsGenerator=G.GetMorganFeatureAtomInvGen()),
            G.GetRDKitFPGenerator(fpSize=2048, maxPath=6), G.GetAtomPairGenerator(fpSize=2048), G.GetTopologicalTorsionGenerator(fpSize=2048)]
    def raw_fp(s):
        mm = Chem.MolFromSmiles(s)
        if mm is None: return None
        try:
            return np.concatenate([g.GetFingerprintAsNumPy(mm).astype(np.uint8) for g in GENS] + [np.array(list(MACCSkeys.GenMACCSKeys(mm)), np.uint8)])
        except Exception: return None
    CFGS = {"def": {}, "base": dict(w2=1.0, intensity="sqrt", tol=0.01, h_shifts=tuple(range(-2, 3))), "sqrt5": dict(intensity="sqrt"),
            "lin10": dict(tol=0.01), "mz1": dict(mz_power=1.0)}
    SM = {"glyco": "[OX2;R]C1OC(CO)C(O)C(O)C1O", "methoxy": "[CH3][OX2][c,C]", "phenol": "c[OH]", "carboxyl": "C(=O)[OH]",
          "ester": "C(=O)O[#6]", "amide": "C(=O)N", "prenyl": "CC(C)=CC"}
    def frag(spec, smiles, cache):
        feats = {"fr_" + n: F.score_molecule(spec, smiles, c, cache) for n, c in CFGS.items()}
        c = F.resolve_cfg({}); preps = [p for p in (F._prep_spectrum(s, c) for s in spec) if p is not None]
        lv_cols = {k: [] for k in ("fr_l0", "fr_l1", "fr_l2", "fr_top10", "fr_nfrag")}
        for smi in smiles:
            lv = F._levels_cached(smi, c, cache)
            if lv is None or not preps:
                for k in lv_cols: lv_cols[k].append(np.nan)
                continue
            for j, k in enumerate(("fr_l0", "fr_l1", "fr_l2")):
                w = [0.0, 0.0, 0.0]; w[j] = 1.0
                lv_cols[k].append(float(np.mean([F._score_spectrum(lv, w, p, c["tol"]) for p in preps])))
            tops = []
            for p in preps:
                iw, q, ns, npk = p; top = np.argsort(-iw)[:10]; hit = np.zeros(npk, bool)
                for arr in lv:
                    if len(arr):
                        a = np.searchsorted(arr, q - c["tol"]); b = np.searchsorted(arr, q + c["tol"], "right"); hit |= (b > a).reshape(ns, npk).any(0)
                tops.append(hit[top].mean())
            lv_cols["fr_top10"].append(float(np.mean(tops))); lv_cols["fr_nfrag"].append(float(sum(len(a) for a in lv)))
        feats.update(lv_cols); return feats
    def desc(s):
        mm = Chem.MolFromSmiles(s)
        if mm is None: return {}
        d = dict(ds_rings=RM.CalcNumRings(mm), ds_arom=RM.CalcNumAromaticRings(mm), ds_fsp3=RM.CalcFractionCSP3(mm), ds_hbd=RM.CalcNumHBD(mm),
                 ds_hba=RM.CalcNumHBA(mm), ds_rot=RM.CalcNumRotatableBonds(mm), ds_logp=Descriptors.MolLogP(mm), ds_tpsa=RM.CalcTPSA(mm),
                 ds_stereo=len(Chem.FindMolChiralCenters(mm, includeUnassigned=True)), ds_bridge=RM.CalcNumBridgeheadAtoms(mm), ds_spiro=RM.CalcNumSpiroAtoms(mm))
        for k, s2 in SM.items(): d["ds_" + k] = len(mm.GetSubstructMatches(Chem.MolFromSmarts(s2)))
        return d
    def ik(s):
        mm = Chem.MolFromSmiles(s); return Chem.MolToInchiKey(mm)[:14] if mm is not None else None
    cache, st = {}, dict(eligible=0, changed=0, skipped_time=0)
    out = dict(lists)
    for m in elig:
        if time.time() - t0 > TLIM: st['skipped_time'] += 1; continue
        if m not in logit or m not in specs: continue
        L = lists[m][:25]
        try:
            rows = []
            for pos, s in enumerate(L):
                f = raw_fp(s); k = ik(s)
                rows.append(dict(smiles=s, pos=pos, prank=pos + 1, frozen=int(k in trk),
                                 fp=float(f[bits].astype(np.float32) @ logit[m]) if f is not None else np.nan, pop=float(pop.get(k, 0.0))))
            D = pd.DataFrame(rows); fr = frag(specs[m], D.smiles.tolist(), cache)
            for c, v in fr.items(): D[c] = np.asarray(v, float)
            D = pd.concat([D, pd.DataFrame([desc(s) for s in D.smiles])], axis=1)
            for c in ["fp", "pop"] + [c for c in D.columns if c.startswith("fr_")]:
                D[c + "_z"] = (D[c] - D[c].mean()) / (D[c].std() + 1e-9)
            for c in FE:
                if c not in D: D[c] = np.nan
            D["ms"] = booster.predict(D[FE].values.astype(float))
            st['eligible'] += 1
            mov = D[(D.pos > 0) & (D.frozen == 0)]
            if len(mov) < 2: continue
            zp = -np.log(mov.pos.values + 1.0); zp = (zp - zp.mean()) / (zp.std() + 1e-9)
            zm = (mov.ms.values - mov.ms.mean()) / (mov.ms.std() + 1e-9)
            order = mov.smiles.values[np.argsort(-(zp + ALPHA * zm), kind='stable')]
            NL = list(L)
            for sl, s in zip(mov.pos.values, order): NL[sl] = s
            if NL != L: st['changed'] += 1
            out[m] = NL + lists[m][25:]
        except Exception as e:
            print('[ea2] list skipped', m, repr(e)[:120], flush=True)
    new = [';'.join(out[str(m)][:25]) for m in sub.molecule_id]
    assert all(a.split(';')[0] == b.split(';')[0] for a, b in zip(sub.smiles, new)), 'rank 1 changed'
    assert all(sorted(a.split(';')[:25]) == sorted(b.split(';')) for a, b in zip(sub.smiles, new)), 'members changed'
    sub['smiles'] = new; sub.to_csv(sp + '.tmp', index=False); os.replace(sp + '.tmp', sp)
    print(f"[ea2] done {st} alpha {ALPHA} {time.time() - t0:.0f}s", flush=True)
try:
    _ea2()
except Exception:
    import traceback, os, shutil; traceback.print_exc()
    if os.path.exists('/kaggle/working/submission_pre_ea2.csv'):
        shutil.copy('/kaggle/working/submission_pre_ea2.csv', '/kaggle/working/submission.csv')
    print('[ea2] FAILED -> submission unchanged', flush=True)
