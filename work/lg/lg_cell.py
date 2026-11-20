# ===== hosen42 LG: library-neighbour generation for Class-3 molecules (appended after the P5 tail) =====
# For each test molecule: the K train-library spectra closest by modified cosine (the D-L1 network cell's own functions,
# library from competition train.parquet) are parents; 1-2 step natural-product biotransformations (36 SMARTS, hosen42
# work/c3/gen_feas.py) give products at the list's neutral mass. Products and list candidates are scored by the fold-safe
# FPNet fold0 (dmitriigluzdov/casmi26-fold-safe-fpnet, architecture from the attached v4g assets):
# score = raw_fp(c)[fp_bits] . logits(spectra). The best new product goes to rank POS when it beats the candidate there by
# MARGIN (z over the list); rank 1 is never changed when POS >= 2. Molecules with a near-exact library match (cos >= 0.9,
# same precursor) are skipped. Any error, the time budget or a failed check keeps the input bytes.
# In a fast commit (no pipeline answer) the cell runs the whole machinery on 12 molecules as a dry run and writes nothing.
_LG_VERSION = 'LG-1.0.0'
_LG_ON = True
_LG_K = __K__                 # library parents per molecule
_LG_TAU = 0.5                 # modified-cosine threshold for a library neighbour
_LG_POS = __POS__             # insert position (1-based)
_LG_MARGIN = __MARGIN__       # required z advantage over the candidate at POS (z over list + products)
_LG_MAXINS = __MAXINS__       # products inserted per molecule (consecutive from POS)
_LG_BUDGET_S = 3600.0         # generation stops after this; remaining molecules keep their list
_LG_SESSION_CAP_H = 8.3       # never start work after this many hours since NB_T0
_LG_ANCHOR_COS = 0.9          # skip molecules whose library neighbour is this close at the same precursor

_LG_GEN_SRC = r'''__GENCODE__'''


def _lg_work_fn(j):
    """Module-level (picklable by reference) generation job for the fork pool."""
    m, r, ps, tm, cos = j
    try:
        hits = _LG_GS['generate'](ps, tm, 2)
    except Exception:
        hits = {}
    return [(m, r, cos, s) for s in hits]


def _lg_main():
    import os, sys, glob, json, time, csv, io, uuid, itertools
    from pathlib import Path
    import numpy as np, pandas as pd
    t0 = time.monotonic()
    work = Path(str(globals().get('ROOT', '/kaggle/working'))); inp = Path(str(globals().get('INPUT', '/kaggle/input')))
    audit = dict(version=_LG_VERSION, k=_LG_K, pos=_LG_POS, margin=_LG_MARGIN, maxins=_LG_MAXINS, status='started')
    done = bool(globals().get('PIPELINE_DONE'))
    nb_t0 = globals().get('NB_T0')
    if nb_t0 is not None and (time.time() - nb_t0) / 3600 > _LG_SESSION_CAP_H:
        audit['status'] = 'skipped: session time cap'; return audit
    deadline = t0 + _LG_BUDGET_S + 900.0      # library + logits on top of the generation budget

    def find(p):
        h = sorted(glob.glob(str(inp / '**' / p), recursive=True), key=len); return Path(h[0]) if h else None
    # --- generator (hosen42 rules) ---
    GS = {}; exec(_LG_GEN_SRC, GS)
    # --- FPNet fold0 ---
    import torch
    code = find('casmi/fpnet.py'); ck = find('fpnet_fold0.pt'); bits_p = find('fp_bits.npy')
    if code is None or ck is None or bits_p is None:
        raise FileNotFoundError('LG: fpnet code / fold0 checkpoint / fp_bits missing')
    sys.path.insert(0, str(code.parent.parent))
    from casmi import fpnet, chem, spectra as cspec
    model = fpnet.load_model(str(ck), 'cpu'); BITS = np.load(bits_p)
    from rdkit import Chem, RDLogger
    from rdkit.Chem import rdFingerprintGenerator as G, MACCSkeys, Descriptors
    RDLogger.DisableLog('rdApp.*')
    gens = [G.GetMorganGenerator(radius=2, fpSize=4096), G.GetMorganGenerator(radius=3, fpSize=4096),
            G.GetMorganGenerator(radius=2, fpSize=2048, atomInvariantsGenerator=G.GetMorganFeatureAtomInvGen()),
            G.GetRDKitFPGenerator(fpSize=2048, maxPath=6), G.GetAtomPairGenerator(fpSize=2048),
            G.GetTopologicalTorsionGenerator(fpSize=2048)]

    def raw_fp(s):
        m = Chem.MolFromSmiles(s)
        if m is None: return None
        try:
            parts = [g.GetFingerprintAsNumPy(m).astype(np.uint8) for g in gens]
            parts.append(np.array(list(MACCSkeys.GenMACCSKeys(m)), dtype=np.uint8))
            return np.concatenate(parts)[BITS].astype(np.float32)
        except Exception:
            return None

    def ik14(s):
        m = Chem.MolFromSmiles(s)
        try: return Chem.MolToInchiKey(m)[:14] if m is not None else None
        except Exception: return None

    def logits(g):
        outs = []
        for mode, gg in g.groupby('ionization_mode'):
            gg = gg.head(8)
            pairs = [(np.asarray(a, float), np.asarray(b, float)) for a, b in zip(gg.ms2_mzs, gg.ms2_normalized_intensities)]
            mz, it = pairs[0] if len(pairs) == 1 else cspec.merge_spectra(pairs)
            ce = pd.to_numeric(gg.collision_energy_ev, errors='coerce').dropna()
            pm, pi = fpnet.prep_peaks(mz, it, float(gg.precursor_mz.iloc[0]))
            item = dict(mz=pm, it=pi, prec=float(gg.precursor_mz.iloc[0]), adduct_ix=chem.adduct_index(str(gg.adduct.iloc[0])),
                        ce=float(ce.mean()) if len(ce) else 0.0, ce_known=1.0 if len(ce) else 0.0, n_merged=min(len(gg), 8),
                        mode=1.0 if str(mode).lower().startswith('pos') else -1.0)
            with torch.no_grad():
                outs.append(model(*fpnet.collate([item], 'cpu'))[0][0].numpy())
        return np.mean(outs, 0).astype(np.float32)

    # --- inputs ---
    sub = work / 'submission.csv'; before = sub.read_bytes()
    rows = list(csv.reader(io.StringIO(before.decode('utf-8'), newline='')))
    assert rows[0] == ['molecule_id', 'smiles']
    lists = {r[0]: r[1].split(';') for r in rows[1:]}
    tp = sorted(inp.rglob('test.parquet'), key=lambda p: ('mass-spectra' not in str(p).lower(), len(str(p))))[0]
    test = pd.read_parquet(tp); test['molecule_id'] = test['molecule_id'].astype(str)
    mids = list(lists) if done else list(lists)[:12]
    spectra = build_spectra(test, set(mids))                       # D-L1 cell function
    TR = sorted(inp.rglob('train.parquet'), key=lambda p: ('mass-spectra' not in str(p).lower(), len(str(p))))[0]
    library, structures = load_library(TR)                         # D-L1 cell function
    audit['library_s'] = round(time.monotonic() - t0, 1)
    raw = library_raw_edges(spectra, library, None, tau=_LG_TAU)   # D-L1 cell function
    nbr = {}
    for q, ik, ad, cos, mt, qp, lp, *_r in raw:
        b = nbr.setdefault(q, {})
        if ik not in b or cos > b[ik][0]: b[ik] = (cos, abs(qp - lp))
    H = 1.007276
    jobs, skip_anchor, target = [], 0, {}
    for m in mids:
        if m not in nbr: continue
        nb = sorted(nbr[m].items(), key=lambda kv: -kv[1][0])
        if nb and nb[0][1][0] >= _LG_ANCHOR_COS and nb[0][1][1] < 0.01:
            skip_anchor += 1; continue
        sp = spectra.get(m, {})
        prec_mass = None
        if '[M+H]+' in sp: prec_mass = sp['[M+H]+'][2] - H
        elif '[M-H]-' in sp: prec_mass = sp['[M-H]-'][2] + H
        l1 = lists[m][0] if lists[m] else ''
        mm = Chem.MolFromSmiles(l1) if l1 else None
        lm = Descriptors.ExactMolWt(mm) if mm is not None else None
        tm = lm if (lm is not None and prec_mass is not None and abs(lm - prec_mass) / prec_mass < 2e-5) else prec_mass
        if tm is None: continue
        target[m] = tm
        for r, (ik, (cos, dm)) in enumerate(nb[:_LG_K]):
            if structures.get(ik): jobs.append((m, r + 1, structures[ik], tm, cos))
    jobs.sort(key=lambda j: j[1])                      # every molecule's closest parent first (budget cuts drop far parents)
    audit.update(molecules=len(mids), with_neighbours=len(nbr), skipped_anchor=skip_anchor, parents=len(jobs))

    global _LG_GS
    _LG_GS = GS
    work_fn = _lg_work_fn
    prods = {}
    import multiprocessing as mp
    gstart = time.monotonic(); n_done = 0
    with mp.get_context('fork').Pool(4) as pool:
        pend = [pool.apply_async(work_fn, (j,)) for j in jobs]
        while pend:
            if time.monotonic() - gstart > _LG_BUDGET_S:
                audit['generation'] = 'budget reached'; pool.terminate(); break
            rest = []
            for a in pend:
                if a.ready():
                    n_done += 1
                    try:
                        for m, r, cos, s in a.get():
                            prods.setdefault(m, {}).setdefault(s, (r, cos))
                    except Exception:
                        pass
                else:
                    rest.append(a)
            pend = rest
            if pend:
                time.sleep(2)
    audit.update(parents_done=n_done, gen_s=round(time.monotonic() - gstart, 1), molecules_with_products=len(prods))
    # --- score and insert ---
    out = {m: list(l) for m, l in lists.items()}
    nins = 0; dry = []
    for m, P in prods.items():
        if time.monotonic() > deadline: audit['scoring'] = 'deadline'; break
        L = lists[m]; lkeys = [ik14(s) for s in L]; have = set(k for k in lkeys if k)
        newp = {}
        for s, v in P.items():
            k = ik14(s)
            if k and k not in have and k not in newp: newp[k] = s
        if not newp or len(L) < max(1, _LG_POS - 1): continue
        z = logits(test[test.molecule_id == m])
        lf = [raw_fp(s) for s in L]; pf = {k: raw_fp(s) for k, s in newp.items()}
        ls = np.array([float(f @ z) if f is not None else np.nan for f in lf])
        ps = {k: float(f @ z) for k, f in pf.items() if f is not None}
        if not ps: continue
        allv = np.concatenate([ls[~np.isnan(ls)], np.array(list(ps.values()))])
        mu, sd = allv.mean(), allv.std() + 1e-9
        best = sorted(ps.items(), key=lambda kv: -kv[1])[:_LG_MAXINS]
        at = _LG_POS - 1
        ref = ls[at] if at < len(ls) and not np.isnan(ls[at]) else -np.inf
        ins = [newp[k] for k, v in best if (v - mu) / sd >= (ref - mu) / sd + _LG_MARGIN]
        if not ins: continue
        new = (L[:at] + ins + L[at:])[:25]
        if _LG_POS >= 2: assert new[0] == L[0]
        out[m] = new; nins += 1
        dry.append(dict(mid=m, n_new=len(newp), ins=len(ins)))
    audit.update(inserted_molecules=nins)
    if not done:
        audit['status'] = 'fast commit: dry run on %d molecules, submission.csv unchanged' % len(mids)
        return audit
    if nins:
        st = io.StringIO(newline=''); w = csv.writer(st, lineterminator='\n'); w.writerow(['molecule_id', 'smiles'])
        for m in lists:
            assert len(out[m]) == len(set(out[m])) and 1 <= len(out[m]) <= 25 and all(x.strip() for x in out[m])
            w.writerow([m, ';'.join(out[m])])
        after = st.getvalue().encode('utf-8')
        if sub.read_bytes() != before: raise RuntimeError('LG: submission changed concurrently')
        tmp = sub.with_name('submission.csv.lg_' + uuid.uuid4().hex); tmp.write_bytes(after)
        (work / 'submission_pre_lg.csv').write_bytes(before); os.replace(tmp, sub)
    audit['status'] = 'applied'
    return audit


try:
    _lg_audit = _lg_main() if _LG_ON else dict(version=_LG_VERSION, status='disabled')
except Exception as _lg_exc:
    import traceback as _lg_tb
    _lg_tb.print_exc()
    _lg_audit = dict(version=_LG_VERSION, status='failed closed: input bytes kept', exception=repr(_lg_exc)[:400])
try:
    import json as _lg_json
    from pathlib import Path as _LG_Path
    (_LG_Path(str(globals().get('ROOT', '/kaggle/working'))) / 'lg_audit.json').write_text(_lg_json.dumps(_lg_audit, indent=1, default=str))
except Exception:
    pass
print('[lg]', _lg_audit, flush=True)
