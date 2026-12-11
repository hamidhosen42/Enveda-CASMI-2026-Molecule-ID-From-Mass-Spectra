"""HNT (own experiment, 12-12): hard-negative listwise fine-tune of jnliang's public V10 forward model, with a leak-free check.
Loss = softmax cross-entropy over [truth + same-formula train-molecule negatives] of the EXACT V10 cosine-0.75 score
(score_forward_v10_multi_metric made differentiable: the greedy peak matching depends only on m/z, so it is precomputed;
predicted intensities carry the gradient) / tau, plus lam * the original V10 spectral loss on the truth.
MODE cv  : start from the Stage-1 CV checkpoint (best_validation_v10_fwdfrag.pt), train on cv anchors only (hn_data.pkl from
           HNP: no cv_excluded molecule as anchor or negative), then score the 516-molecule ABCV2 cohort (cv_excluded & FPNet
           fold-0 holdout) with the e160 V10 scoring loop, for the original and the tuned checkpoint (paired, same spectra).
MODE full: start from final_v10_fwdfrag.pt, train on all anchors for a fixed number of steps (deployable; no leak-free number).
Outputs: hn_v10_<mode>_s<step>.pt (same format as jnliang's checkpoints), hnt_eval.json. Not a submission.
usage: .venv/bin/python work/hn/build_hnt.py  -> experiment/HNT_cv.ipynb, HNTS_smoke.ipynb, sources_HNT.json, sources_HNTS.json"""
import ast, base64, json, lzma, os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ab = json.load(open('experiment/runs/ABCV2/abcv2_scores.json'))['scores']
COH = {k: dict(truth=v['truth'], keys=v['keys'], smiles=v['smiles'], formulas=v['formulas'], group=v['group']) for k, v in sorted(ab.items())}
B85 = base64.b85encode(lzma.compress(json.dumps(COH).encode())).decode()
CODE = r'''
# HNT: hard-negative listwise fine-tune of V10 (own experiment) + leak-free paired eval on the ABCV2 cohort. Not a submission.
import base64, glob, hashlib, json, lzma, math, os, pickle, subprocess, sys, time
from collections import defaultdict
T0 = time.time()
def log(*a): print(f'[hnt {time.time() - T0:7.0f}s]', *a, flush=True)
def find(pat): return sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
SMOKE = __SMOKE__; MODE = '__MODE__'
CFG = dict(lr=4e-5, wd=1e-4, warm=150, tau=0.05, lam_spec=1.0, B=12, epochs=2, train_min=__TRAIN_MIN__, clip=1.0, seed=20261212,
           edge_drop=0.05, n_evals=__N_EVALS__, max_steps=__MAX_STEPS__, workers=3)
CFG.update(__OVR__)   # variant overrides
if SMOKE: CFG.update(B=2, train_min=3, max_steps=6, n_evals=1, workers=0)
try:
    import rdkit
except ImportError:
    tag = f'cp{sys.version_info.major}{sys.version_info.minor}'
    whl = [w for w in find('rdkit-2026.3.3-*.whl') if tag in w]
    assert whl, 'no rdkit wheel for ' + tag
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
import numpy as np, pandas as pd, torch, torch.nn.functional as F, rdkit
from rdkit import Chem, RDLogger
RDLogger.DisableLog('rdApp.*')
def pick(name, pref):
    hits = find(name); assert hits, name
    return ([h for h in hits if pref in h] or hits)[0]
for _n in ('magma_v2_kit.py', 'v6_phys_kit.py', 'v10_fwdfrag_kit.py'):
    _d = os.path.dirname(pick(_n, 'v10-fwdfrag'))
    if _d not in sys.path: sys.path.insert(0, _d)
import magma_v2_kit as mk, v6_phys_kit as kit6, v10_fwdfrag_kit as kit10
dev = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
cap = torch.cuda.get_device_capability(0) if dev.type == 'cuda' else (0, 0)
TRAIN_DT = torch.bfloat16 if cap[0] >= 8 else torch.float16
INF_DT = torch.bfloat16 if (dev.type == 'cuda' and torch.cuda.is_bf16_supported()) else torch.float16   # the e160 inference choice
log('python', sys.version.split()[0], 'torch', torch.__version__, 'rdkit', rdkit.__version__, 'dev', dev,
    torch.cuda.get_device_name(0) if dev.type == 'cuda' else '', 'cap', cap, 'train dtype', TRAIN_DT, 'eval dtype', INF_DT, 'mode', MODE, CFG)
torch.manual_seed(CFG['seed']); np.random.seed(CFG['seed'])

CK = {'cv': pick('best_validation_v10_fwdfrag.pt', 'v10-fwdfrag'), 'full': pick('final_v10_fwdfrag.pt', 'v10-fwdfrag')}[MODE]
ck0 = torch.load(CK, map_location='cpu', weights_only=False)
log('start checkpoint', CK, 'epoch', ck0.get('epoch'), 'sha256', hashlib.sha256(open(CK, 'rb').read()).hexdigest()[:12])
def new_net():
    n = kit10.V10TimsFwdFragGPS(ck0['cfg']); n.load_state_dict(ck0['state_dict'], strict=True); return n.to(dev)

# ---------------- cohort (ABCV2 lists) and its spectra, selected like ABCV2 (stable sort here) ----------------
COH = json.loads(lzma.decompress(base64.b85decode('__B85__')).decode())
EK = sorted(COH)[:3] if SMOKE else sorted(COH)
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
tr = pd.read_parquet(TR[0], filters=[('inchikey14', 'in', EK)])
tr = tr[(tr.ionization_mode == 'positive') & tr.adduct.isin(['[M+H]+', '[M+Na]+']) & (tr.ingest_lib != 'enveda-180')]
tr = tr.sort_values('base_peak_intensity', ascending=False, kind='stable').groupby('inchikey14').head(4)
ROWS = {k: d.to_dict('records') for k, d in tr.groupby('inchikey14')}
EK = [k for k in EK if k in ROWS]
log('cohort', len(EK), 'spectra', sum(len(ROWS[k]) for k in EK))
def ework(s):
    try:
        fi = mk.enumerate_cleavage_v2(str(s), return_masks=True)
        if fi is not None and len(fi['mass']) > 255: fi = mk.enumerate_cleavage_v2(str(s), max_frags_out=255, return_masks=True)
        mol = Chem.MolFromSmiles(str(s))
        el = np.array([kit6.ELEM_MAP.get(a.GetAtomicNum(), 0) for a in mol.GetAtoms()][:int(fi['n_atoms'])], dtype=np.uint8) \
            if (fi is not None and mol is not None) else np.zeros(1, dtype=np.uint8)
        return s, (fi, el, kit6.smiles_to_graph(str(s), max_atoms=96))
    except Exception:
        return s, (None, np.zeros(1, dtype=np.uint8), None)
import multiprocessing as mp
EU = sorted({s for k in EK for s in COH[k]['smiles'][:25]})
with mp.get_context('fork').Pool(os.cpu_count() or 4) as p:
    EC = dict(p.map(ework, EU, chunksize=16))
DUMMY = kit6.smiles_to_graph('C', max_atoms=96)
log('cohort candidates prepared', len(EC))

@torch.inference_mode()
def evaluate(net):
    """The e160 V10 scoring loop (XR5 cell 37, step 3A) for one checkpoint: mean cosine-0.75 over a molecule's spectra."""
    net.eval(); out = {}
    for k in EK:
        cs = COH[k]['smiles'][:25]; rows = ROWS.get(k, [])[:32]
        gs, vg = [], []
        for s in cs:
            g = EC[s][2]
            gs.append(DUMMY if g is None else g); vg.append(g is not None)
        if sum(vg) < 2: continue
        K = len(cs); gb = kit6.collate_graphs(gs, dev)
        with torch.autocast(device_type='cuda', dtype=INF_DT, enabled=dev.type == 'cuda'):
            H, av, gm, adj, ae = net.encode_graphs(gb, edge_drop=0.0)
        Ag = H.shape[1]
        mr_l, ff_l, fm_l, el_l, fn_l = [], [], [], [], []
        for s in cs:
            mr, ff, fm, fn = kit10.build_frag_tensors_v10(EC[s][0], max_atoms=Ag, max_frags=256)
            mr_l.append(mr); ff_l.append(ff); fm_l.append(fm); el_l.append(EC[s][1]); fn_l.append(fn)
        mk_ = max(max(fn_l), 1)
        mret = torch.zeros((K, mk_, Ag), dtype=torch.float32, device=dev); fft = torch.zeros((K, mk_, 11), dtype=torch.float32, device=dev)
        fvt = torch.zeros((K, mk_), dtype=torch.bool, device=dev)
        for i in range(K):
            if fn_l[i] > 0:
                mret[i, :fn_l[i], :Ag] = torch.from_numpy(mr_l[i][:, :Ag]).to(dev); fft[i, :fn_l[i]] = torch.from_numpy(ff_l[i]).to(dev); fvt[i, :fn_l[i]] = True
        cg = defaultdict(list)
        for r in rows:
            try:
                prec = float(r['precursor_mz'])
                if not np.isfinite(prec) or prec <= 0: continue
                mz = kit6.array_value(r['ms2_mzs']).astype(np.float64); it = kit6.array_value(r['ms2_normalized_intensities']).astype(np.float64)
                if len(mz) != len(it) or len(mz) < 2: continue
                ad = str(r.get('adduct') or ''); aid = kit6.adduct_to_index(ad)
                pol = 1 if kit6.parse_pol(r.get('ionization_mode', ''), ad) >= 0.0 else -1
                cev, cek = kit6.parse_ce(r.get('collision_energy_ev', None))
                cg[(ad, aid, round(float(cev) / 5.0) * 5.0, int(cek > 0.5), pol, round(prec, 1))].append((mz, it, prec))
            except Exception:
                continue
        sc = np.zeros(K, dtype=np.float64); nsp = 0
        for (ad, aid, cer, cki, pol, prr), spl in cg.items():
            _, ch = kit10.get_ion_channel_offsets_v10(ad, pol)
            with torch.autocast(device_type='cuda', dtype=INF_DT, enabled=dev.type == 'cuda'):
                c = net.encode_condition(torch.full((K,), aid, dtype=torch.long, device=dev), torch.full((K,), float(cer), device=dev),
                                         torch.full((K,), float(cki), device=dev), torch.full((K,), float(pol), device=dev),
                                         torch.ones((K,), device=dev), torch.full((K,), float(prr), device=dev))
                pr = net.predict_from_graph_tokens(H, av, gm, adj, ae, mret, fft, fvt, c, torch.from_numpy(ch).to(dev).unsqueeze(0).expand(K, -1))
            pn = pr.float().cpu().numpy()
            fg = [kit10.compute_frag_channel_gate(mr_l[i], el_l[i], ch)[0] if fn_l[i] > 0 else None for i in range(K)]
            for mz, it, prec in spl:
                for i in range(K):
                    if fn_l[i] == 0: continue
                    sc[i] += kit10.score_forward_v10_multi_metric(mz, it, prec, pol, ad, fm_l[i], fg[i], pn[i, :fn_l[i], :],
                                                                  ppm_tol=15.0, merge_da=0.003, obs_min_rel=0.002)[1]
                nsp += 1
        if nsp: out[k] = [float(sc[i] / nsp) if vg[i] else None for i in range(K)]
    return out
def metrics(sc):
    rr, t1, iso = [], [], []
    for k in EK:
        c = COH[k]; v = sc.get(k)
        if v is None or c['truth'] not in c['keys'][:25]: rr.append(0.0); t1.append(0.0); continue
        ti = c['keys'].index(c['truth']); s = np.array([-1e9 if x is None else x for x in v])
        rk = 1 + int(np.sum(s > s[ti])); rr.append(1.0 / rk if rk <= 25 else 0.0); t1.append(float(rk == 1))
        same = [j for j in range(len(s)) if j != ti and c['formulas'][j] == c['formulas'][ti]]
        if same: iso.append(float(s[ti] > max(s[j] for j in same)))
    return dict(n=len(EK), mrr=round(float(np.mean(rr)), 5), top1=round(float(np.mean(t1)), 4), iso_win=round(float(np.mean(iso)) if iso else 0.0, 4), n_iso=len(iso))
EVAL, MET = {}, {}
def run_eval(tag, net):
    t1_ = time.time(); EVAL[tag] = evaluate(net); MET[tag] = metrics(EVAL[tag]); log('eval', tag, MET[tag], f'{time.time() - t1_:.0f}s')
if MODE == 'cv' or SMOKE:
    run_eval('orig', new_net())

# ---------------- training data (HNP output) ----------------
D = pickle.load(open(find('hn_data.pkl')[0], 'rb'))
REC = D['rec']; ANC = [a for a in D['anchors'] if a['cv'] or MODE == 'full']
items = [(ai, j) for ai, a in enumerate(ANC) for j in range(len(a['specs']))]
log('anchors', len(ANC), 'samples', len(items), 'molecules', len(REC), 'mode', MODE)
assert MODE == 'full' or all(a['cv'] for a in ANC)

def match_pairs(pm, tol, bmz, o, wo):
    """Greedy one-to-one observed-peak / predicted-bin matching, enumerated and sorted exactly as score_forward_v10_multi_metric."""
    if len(bmz) == 0: return np.zeros(0, np.int64), np.zeros(0, np.float32)
    lo = np.searchsorted(bmz, pm - tol, side='left'); hi = np.searchsorted(bmz, pm + tol, side='right')
    pe, po, pb = [], [], []
    for oi in range(len(pm)):
        for b in range(int(lo[oi]), int(hi[oi])):
            pe.append(abs(bmz[b] - pm[oi])); po.append(oi); pb.append(b)
    if not pe: return np.zeros(0, np.int64), np.zeros(0, np.float32)
    uo = np.zeros(len(pm), bool); ub = np.zeros(len(bmz), bool); ko, kb = [], []
    for k in np.argsort(pe):
        a, b = po[k], pb[k]
        if not uo[a] and not ub[b]: uo[a] = True; ub[b] = True; ko.append(a); kb.append(b)
    ko = np.array(ko, np.int64)
    return np.array(kb, np.int64), (wo[ko] * np.sqrt(o[ko])).astype(np.float32)

class DS(torch.utils.data.Dataset):
    def __init__(self, debug=False): self.debug = debug
    def __len__(self): return len(items)
    def __getitem__(self, i):
        ai, j = items[i]; A = ANC[ai]; sp = A['specs'][j]
        ad, pol, prec = sp['adduct'], int(sp['pol']), float(sp['prec'])
        _, ch = kit10.get_ion_channel_offsets_v10(ad, pol)
        pm, pi = kit10._merge_obs_peaks(sp['mz'].astype(np.float64), sp['it'].astype(np.float64), merge_da=0.003)
        o = pi / pi.sum(); wo = np.power(pm / 100.0, 0.375); den_o = float(np.sum(wo * wo * o)); tol = np.maximum(0.005, pm * 15e-6)
        is_t = 0.5 if (not self.debug and np.random.random() < 0.10) else float(sp['tims'])
        recs, dbg = [], []
        for ci, m in enumerate([A['m']] + list(A['negs'])):
            fi, g, el = REC[m]
            mr, ff, fm, fn = kit10.build_frag_tensors_v10(fi, max_atoms=g[0].shape[0], max_frags=256)
            fg, _ = kit10.compute_frag_channel_gate(mr, el, ch)
            s2b, sir, bmz, U = kit10.build_coalesced_bins_v10(fm, fg, ad, pol, prec, merge_da=0.003)
            pb, pc = match_pairs(pm, tol, bmz, o, wo)
            tgt = kit10.match_spectrum_to_coalesced_bins(sp['mz'].astype(np.float64), sp['it'].astype(np.float64), prec, bmz,
                                                         ppm_tol=15.0, obs_min_rel=0.002)[0] if (ci == 0 and U > 0) else np.zeros(U, np.float32)
            recs.append((g, mr, ff, fn, s2b, sir, bmz, U, pb, pc, tgt)); dbg.append((fm, fg))
        d = dict(recs=recs, den_o=den_o, aid=int(sp['aid']), ce=float(sp['ce']), ck=float(sp['ck']), pol=float(pol), tims=is_t, prec=prec, ch=ch)
        if self.debug: d.update(dbg=dbg, sp=sp)
        return d

def collate(batch):
    flat = [(bi, ci, r) for bi, it in enumerate(batch) for ci, r in enumerate(it['recs'])]
    N = len(flat); Kf = max(max(r[3] for _, _, r in flat), 1); Am = max(r[1].shape[1] for _, _, r in flat)
    Um = max(max(r[7] for _, _, r in flat), 1); Pm = max(max(len(r[8]) for _, _, r in flat), 1)
    o = dict(m_ret=np.zeros((N, Kf, Am), np.float32), f_feat=np.zeros((N, Kf, 11), np.float32), f_val=np.zeros((N, Kf), bool),
             s2b=np.zeros((N, Kf, 14), np.int64), sir=np.zeros((N, Kf, 14), bool), wbin=np.zeros((N, Um), np.float32),
             bval=np.zeros((N, Um), bool), bmz=np.full((N, Um), 100.0, np.float32), tgt=np.zeros((N, Um), np.float32),
             pb=np.zeros((N, Pm), np.int64), pc=np.zeros((N, Pm), np.float32), pv=np.zeros((N, Pm), bool),
             samp=np.zeros(N, np.int64), cidx=np.zeros(N, np.int64), den_o=np.zeros(N, np.float32), aid=np.zeros(N, np.int64),
             ce=np.zeros(N, np.float32), ck=np.zeros(N, np.float32), pol=np.zeros(N, np.float32), tims=np.zeros(N, np.float32),
             prec=np.zeros(N, np.float32), ch=np.zeros((N, 14), bool))
    graphs = []
    for n, (bi, ci, r) in enumerate(flat):
        g, mr, ff, fn, s2b, sir, bmz, U, pb, pc, tgt = r; it = batch[bi]; graphs.append(g)
        if fn > 0:
            o['m_ret'][n, :fn, :mr.shape[1]] = mr; o['f_feat'][n, :fn] = ff; o['f_val'][n, :fn] = True
            o['s2b'][n, :fn] = s2b; o['sir'][n, :fn] = sir
        if U > 0:
            o['wbin'][n, :U] = np.power(bmz / 100.0, 0.375); o['bval'][n, :U] = True; o['bmz'][n, :U] = bmz; o['tgt'][n, :U] = tgt
        if len(pb):
            o['pb'][n, :len(pb)] = pb; o['pc'][n, :len(pb)] = pc; o['pv'][n, :len(pb)] = True
        o['samp'][n] = bi; o['cidx'][n] = ci; o['den_o'][n] = it['den_o']; o['aid'][n] = it['aid']; o['ce'][n] = it['ce']
        o['ck'][n] = it['ck']; o['pol'][n] = it['pol']; o['tims'][n] = it['tims']; o['prec'][n] = it['prec']; o['ch'][n] = it['ch']
    return graphs, {k: torch.from_numpy(v) for k, v in o.items()}, len(batch)

def c75_torch(pred, b):
    N, Um = b['wbin'].shape
    pis = (pred.float() ** 2) * b['sir'].float()
    p_int = torch.zeros((N, Um), device=pred.device).scatter_add_(1, b['s2b'].reshape(N, -1), pis.reshape(N, -1)) * b['bval'].float()
    p_norm = p_int / p_int.sum(1, keepdim=True).clamp_min(1e-12)
    den_p = (b['wbin'] * b['wbin'] * p_norm).sum(1)
    num = (b['pc'] * b['wbin'].gather(1, b['pb']) * torch.sqrt(p_norm.gather(1, b['pb']).clamp_min(1e-10)) * b['pv'].float()).sum(1)
    return num / torch.sqrt((b['den_o'] * den_p).clamp_min(1e-12))
def forward(net, graphs, b, edge_drop):
    gb = kit6.collate_graphs(graphs, dev)
    return net(gb, b['m_ret'], b['f_feat'], b['f_val'], b['aid'], b['ce'], b['ck'], b['pol'], b['tims'], b['prec'], b['ch'], edge_drop=edge_drop)

# parity: the differentiable score must equal the numpy scorer used at inference, on identical predictions (fp32, eval mode)
net = new_net(); net.eval(); dsd = DS(debug=True)
pidx = np.random.default_rng(1).choice(len(items), 6, replace=False)
batch = [dsd[int(i)] for i in pidx]; graphs, b, nb = collate(batch); b = {k: v.to(dev) for k, v in b.items()}
with torch.no_grad():
    pred = forward(net, graphs, b, 0.0).float(); ct = c75_torch(pred, b).cpu().numpy()
pn = pred.cpu().numpy(); n = 0; diffs = []
for it in batch:
    sp = it['sp']
    for ci, (fm, fg) in enumerate(it['dbg']):
        fn = len(fm)
        ref = kit10.score_forward_v10_multi_metric(sp['mz'].astype(np.float64), sp['it'].astype(np.float64), float(sp['prec']), int(sp['pol']),
                                                   sp['adduct'], fm, fg, pn[n, :fn, :], ppm_tol=15.0, merge_da=0.003, obs_min_rel=0.002)[1]
        diffs.append(abs(ref - float(ct[n]))); n += 1
log('parity differentiable c75 vs scorer: candidates', len(diffs), 'max abs diff', float(max(diffs)), 'mean', float(np.mean(diffs)))
assert max(diffs) < 2e-3, 'differentiable c75 does not match the scorer'
del net, pred

# ---------------- training ----------------
net = new_net(); net.train()
opt = torch.optim.AdamW(net.parameters(), lr=CFG['lr'], weight_decay=CFG['wd'])
scaler = torch.amp.GradScaler('cuda', enabled=(dev.type == 'cuda' and TRAIN_DT == torch.float16))
spe = len(items) // CFG['B']; total = None; step = 0; hist = []; n_skip = 0; eval_at = set()
def lr_at(s, tot):
    if s < CFG['warm']: return CFG['lr'] * (s + 1) / CFG['warm']
    pr = min(1.0, (s - CFG['warm']) / max(1, tot - CFG['warm']))
    return CFG['lr'] * (0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * pr)))
def save(tag):
    sd = {k: (v.half().cpu() if v.is_floating_point() else v.cpu()) for k, v in net.state_dict().items()}
    p = f'/kaggle/working/hn_v10_{MODE}_{tag}.pt'
    torch.save({'cfg': net.cfg, 'state_dict': sd, 'epoch': ck0.get('epoch'), 'val': MET.get(tag), 'hn': dict(CFG, step=step, mode=MODE, start=CK)}, p)
    log('saved', p, round(os.path.getsize(p) / 1e6, 1), 'MB')
t_tr = time.time(); t_data = 0.0; ep = 0; done = False
while not done and ep < CFG['epochs']:
    g = torch.Generator(); g.manual_seed(CFG['seed'] + ep)
    dl = torch.utils.data.DataLoader(DS(), batch_size=CFG['B'], shuffle=True, generator=g, num_workers=CFG['workers'], collate_fn=collate,
                                     drop_last=True, worker_init_fn=lambda w: np.random.seed(CFG['seed'] + 101 * ep + w))
    t_d = time.time()
    for graphs, b, nb in dl:
        t_data += time.time() - t_d
        b = {k: v.to(dev, non_blocking=True) for k, v in b.items()}
        for pg in opt.param_groups: pg['lr'] = lr_at(step, total or 10 ** 9)
        opt.zero_grad(set_to_none=True)
        with torch.autocast(device_type='cuda', dtype=TRAIN_DT, enabled=dev.type == 'cuda'):
            pred = forward(net, graphs, b, CFG['edge_drop'])
        pred = pred.float(); c = c75_torch(pred, b)
        S = torch.full((nb, int(b['cidx'].max().item()) + 1), -1e4, device=dev)
        S = S.index_put((b['samp'], b['cidx']), c / CFG['tau'])
        l_rank = F.cross_entropy(S, torch.zeros(nb, dtype=torch.long, device=dev))
        tm_ = b['cidx'] == 0
        l_spec = kit10.coalesced_spectral_loss_v10(pred[tm_], b['sir'][tm_], b['s2b'][tm_], b['tgt'][tm_], b['bmz'][tm_], b['bval'][tm_])[0]
        loss = l_rank + CFG['lam_spec'] * l_spec
        if not torch.isfinite(loss):
            n_skip += 1; t_d = time.time(); continue
        scaler.scale(loss).backward(); scaler.unscale_(opt); torch.nn.utils.clip_grad_norm_(net.parameters(), CFG['clip'])
        scaler.step(opt); scaler.update(); step += 1
        with torch.no_grad():
            srt = S.detach().clone(); acc = float((srt.argmax(1) == 0).float().mean())
            srt[:, 0] = -1e4; marg = float((S.detach()[:, 0] - srt.max(1).values).mean() * CFG['tau'])
        hist.append((float(l_rank), float(l_spec), acc, marg))
        if total is None and (step == 40 or (CFG['max_steps'] and step >= CFG['max_steps'])):
            sps = (time.time() - t_tr) / step
            total = min(CFG['epochs'] * spe, int(CFG['train_min'] * 60 / sps)) if not CFG['max_steps'] else CFG['max_steps']
            total = max(total, step)
            eval_at = {int(round(total * (i + 1) / CFG['n_evals'])) for i in range(CFG['n_evals'])} if CFG['n_evals'] else {total}
            log('timing', round(sps, 3), 's/step', 'data wait share', round(t_data / (time.time() - t_tr), 3), 'steps/epoch', spe,
                'total steps', total, 'eval/save at', sorted(eval_at))
        if step % 100 == 0:
            h = np.array(hist[-100:]); log('step', step, 'lr', f'{lr_at(step, total or 10 ** 9):.2e}', 'l_rank', round(h[:, 0].mean(), 4),
                                         'l_spec', round(h[:, 1].mean(), 4), 'batch top1', round(h[:, 2].mean(), 3), 'margin', round(h[:, 3].mean(), 4),
                                         'skipped', n_skip, 'scale', scaler.get_scale() if scaler.is_enabled() else 1)
        if total is not None and step in eval_at:
            tag = f's{step}'
            if MODE == 'cv' or SMOKE: run_eval(tag, net); net.train()
            save(tag)
        if total is not None and step >= total: done = True; break
        t_d = time.time()
    ep += 1
if not eval_at or step not in eval_at:
    tag = f's{step}'
    if MODE == 'cv' or SMOKE: run_eval(tag, net)
    save(tag)
json.dump(dict(cfg=CFG, mode=MODE, start=CK, steps=step, met=MET, eval=EVAL, cohort=EK,
               hist=[[round(x, 5) for x in h] for h in hist[::10]]), open('/kaggle/working/hnt_eval.json', 'w'))
log('metrics', json.dumps(MET)); log('HNT DONE', MODE, 'steps', step)
'''
VARIANTS = {'A': {}, 'B': dict(lr=8e-5, tau=0.03, lam_spec=0.5)}
def make(smoke, mode, train_min, n_evals, max_steps, var='A'):
    code = (CODE.replace('__SMOKE__', str(smoke)).replace('__MODE__', mode).replace('__TRAIN_MIN__', str(train_min)).replace('__OVR__', repr(dict(VARIANTS[var], variant=var)))
            .replace('__N_EVALS__', str(n_evals)).replace('__MAX_STEPS__', str(max_steps)).replace('__B85__', B85))
    ast.parse(code)
    return {"nbformat": 4, "nbformat_minor": 5, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}},
            "cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": code}]}
json.dump(make(1, 'cv', 3, 1, 6), open('experiment/HNTS_smoke.ipynb', 'w'))
json.dump(make(0, 'cv', 45, 3, 0, 'A'), open('experiment/HNT_cv.ipynb', 'w'))
json.dump(make(0, 'cv', 45, 3, 0, 'B'), open('experiment/HNT_cvB.ipynb', 'w'))
if len(sys.argv) > 1 and sys.argv[1] == 'full':   # full refit: python build_hnt.py full <steps> <A|B>
    json.dump(make(0, 'full', 600, 0, int(sys.argv[2]), sys.argv[3]), open('experiment/HNT_full.ipynb', 'w'))
base = {"datasetDataSources": ["jnliang/casmi26-scorers-training-code", "jnliang/casmi26-scorer-v10-fwdfrag", "metric/rdkit-2026-3-3-wheel"],
        "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"]}
json.dump(dict(base, kernelDataSources=["hosen42/casmi26-hnps-smoke"]), open('experiment/sources_HNTS.json', 'w'))
json.dump(dict(base, kernelDataSources=["hosen42/casmi26-hnp"]), open('experiment/sources_HNT.json', 'w'))
print('ok hnt', os.path.getsize('experiment/HNT_cv.ipynb'))
