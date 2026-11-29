# ===== hosen42 R2: if recall grows, does the true structure actually rank? (CPU, the pipeline's own vt_runner) =====
# Probes = R1's NP / E180X structures with their own spectra, run through vt_runner.py exactly as the VT cell runs it
# (3 FPNets + route prior W_LP 0.25 + 3 neural scorers v2/x1full/v80, K 50).
# Class-2/3 simulation: the probe's own key is masked in the pool key list, and the probe is added as a row of an extra tier,
# so it competes with the real vt0 window. Two runs:
#   A  vt0 + probe rows                         (= the tier we would have if the probe were reachable)
#   B  vt0 + probe rows + EXT background rows    (= the cost of a bigger tier: every EXT product of a pool parent in the window)
# Reported per probe set and R1 reach class: truth rank in the VT list (1 = would be the tier's insert candidate;
# 1-8 = reaches the final list through fill [3,8]), and how often B pushes a truth out compared with A.
# Leakage note: NP probes are train structures, so the FPNets / scorers have seen them (optimistic). E180X probes are not in train.
import os, sys, json, time, glob, base64, subprocess, shutil, random
from pathlib import Path
T0 = time.time()
IN = Path(os.environ.get('R2_IN', '/kaggle/input')); W = Path(os.environ.get('R2_OUT', '/kaggle/working')); W.mkdir(parents=True, exist_ok=True)
MAXSPEC = 4
def log(*a): print(f'[r2 {time.time() - T0:6.0f}s]', *a, flush=True)
def find(pat):
    h = sorted(glob.glob(str(IN / '**' / pat), recursive=True), key=len)
    if not h:
        raise FileNotFoundError(pat)
    return h[0]

try:
    import rdkit
except ImportError:
    tag = f'cp{sys.version_info.major}{sys.version_info.minor}'
    whl = [w for w in sorted(glob.glob(str(IN / '**/rdkit*.whl'), recursive=True)) if tag in w]
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--no-index', '--no-deps', whl[0]], check=True)
import numpy as np, pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem, Descriptors
from rdkit.Chem.MolStandardize import rdMolStandardize
RDLogger.DisableLog('rdApp.*')
_TAUT = rdMolStandardize.TautomerEnumerator()
def metric_key(smi):
    try:
        m = Chem.MolFromSmiles(smi); return Chem.MolToInchiKey(_TAUT.Canonicalize(m))[:14] if m is not None else None
    except Exception:
        return None

# ---- vt channel files (byte-identical to the K1V notebook's embedded copies) ----
VDIR = W / 'vt_channel'; VDIR.mkdir(exist_ok=True)
for name, b64 in VT_FILES.items():
    (VDIR / name).write_bytes(base64.b64decode(b64))
v3code = os.path.dirname(os.path.dirname(find('casmi26-v3-models/**/casmi/engine.py')))
v3mod = os.path.dirname(find('casmi26-v3-models/**/ranker_0.pkl'))
pool_meta = find('casmi26-v2-pool/pool_meta.parquet'); pool_dir = os.path.dirname(pool_meta)
fold0 = find('fpnet_fold0.pt'); vt = os.path.dirname(find('vt_tfmask.npy')); lp_path = find('vt_lp_e1.npy')
NEURAL = [[find('casmi26-scorer-v2-model/**/final_model.pt'), 0.125], [find('casmi-scorer-x1full/**/final_model.pt'), 0.375],
          [find('casmi26-scorer-train-v80/**/final_model.pt'), 0.15]]
log('code', v3code, 'pool', pool_dir, 'vt', vt, 'scorers', [p for p, _ in NEURAL])
sys.path.insert(0, v3code)
from casmi import chem

# ---- probes ----
R1 = pd.read_parquet(find('r1_probes.parquet'))
R1 = R1[R1.ok & R1.set.isin(['NP', 'E180X'])].copy()
comp = sorted(IN.rglob('train.parquet'), key=lambda p: ('mass-spectra' not in str(p).lower(), len(str(p))))[0]
te_cols = pd.read_parquet(comp.parent / 'test.parquet').columns.tolist()
import pyarrow.parquet as pq
tr_cols = pq.read_schema(comp).names
log('test columns', te_cols, 'train columns', tr_cols)
libc = next(c for c in ('ingest_lib', 'source_library', 'library', 'source') if c in tr_cols)
need = ['ms2_mzs', 'ms2_normalized_intensities', 'precursor_mz', 'adduct', 'ionization_mode', 'collision_energy_ev']
tr = pd.read_parquet(comp, columns=['normalized_smiles', libc] + [c for c in need if c in tr_cols])
tr = tr[tr[libc].astype(str).str.contains('np', case=False) & tr[libc].astype(str).str.contains('example', case=False)]
rows = []
np_keys = {}
for s, g in tr.groupby('normalized_smiles'):
    k = metric_key(s)
    if k is None or k not in set(R1[R1.set == 'NP'].key):
        continue
    np_keys[k] = s
    for r in g.head(MAXSPEC).itertuples():
        rows.append(dict(molecule_id=f'NP_{k}', smiles_true=s, ms2_mzs=np.asarray(r.ms2_mzs, np.float64),
                         ms2_normalized_intensities=np.asarray(r.ms2_normalized_intensities, np.float64), precursor_mz=float(r.precursor_mz),
                         adduct=r.adduct, ionization_mode=r.ionization_mode, collision_energy_ev=getattr(r, 'collision_energy_ev', None)))
del tr
ex = pd.read_parquet(find('e180_not_in_train.parquet'))
ex_set = R1[(R1.set == 'E180X') & ~R1.in_pool]
ok_adducts = {'[M+H]+', '[M-H]-', '[M+Na]+', '[M+NH4]+', '[M+K]+', '[M+Cl]-'}
ex = ex[ex.adduct.isin(ok_adducts)]
ex['key'] = ex.smiles.map(metric_key)
for k, g in ex[ex.key.isin(set(ex_set.key))].groupby('key'):
    for r in g.head(MAXSPEC).itertuples():
        mz = np.asarray(r.mzs, np.float64); it = np.asarray(r.intensities, np.float64)
        rows.append(dict(molecule_id=f'EX_{k}', smiles_true=r.smiles, ms2_mzs=mz, ms2_normalized_intensities=it / max(it.max(), 1e-9),
                         precursor_mz=float(r.precursor_mz), adduct=r.adduct, ionization_mode=r.mode, collision_energy_ev=None))
Q = pd.DataFrame(rows)
Q['ionization_mode'] = Q.ionization_mode.astype(str).str.lower().map(lambda x: 'positive' if x.startswith('pos') else 'negative')
log('probe molecules', Q.molecule_id.str[:2].value_counts().to_dict() if len(Q) else {}, 'spectra', len(Q))
truth = Q.groupby('molecule_id').smiles_true.first().to_dict()
tkey = {m: m.split('_', 1)[1] for m in truth}
Q.drop(columns=['smiles_true']).to_parquet(W / 'r2_queries.parquet', index=False)

# ---- pool copy with the probes' keys masked (rows unchanged, so pool_fp stays aligned) ----
PD = W / 'pool_masked'; PD.mkdir(exist_ok=True)
for f in ('fp_bits.npy', 'pool_fp.npy'):
    if not (PD / f).exists():
        os.symlink(os.path.join(pool_dir, f), PD / f)
pm = pd.read_parquet(pool_meta)
mask = set(tkey.values())
pm['key'] = [('MASKED%08d' % i if k in mask else k) for i, k in enumerate(pm.key.values)]
pm.to_parquet(PD / 'pool_meta.parquet', index=False)
log('masked pool keys', int(pm.key.str.startswith('MASKED').sum()))

# ---- extra tiers ----
def write_tier(path_prefix, smiles, lp_value):
    smis = []; ms = []
    for s in smiles:
        m = Chem.MolFromSmiles(s)
        if m is None:
            continue
        smis.append(Chem.MolToSmiles(m)); ms.append(Descriptors.ExactMolWt(m))
    o = np.argsort(ms); smis = [smis[i] for i in o]; ms = np.asarray(ms, np.float64)[o]
    enc = [s.encode('ascii') for s in smis]; off = np.zeros(len(enc) + 1, np.int64); off[1:] = np.cumsum([len(e) for e in enc])
    np.save(f'{path_prefix}mass.npy', ms); np.save(f'{path_prefix}off.npy', off)
    np.save(f'{path_prefix}smiles.npy', np.frombuffer(b''.join(enc), np.uint8)); np.save(f'{path_prefix}pc.npy', np.zeros(len(enc), np.int8))
    np.save(f'{path_prefix}lp.npy', np.full(len(enc), lp_value, np.float16))
    return len(enc)

lp_all = np.load(lp_path, mmap_mode='r'); lp_med = float(np.median(np.asarray(lp_all[::997]).astype(np.float64)))
log('vt0 route prior median (given to every extra row)', round(lp_med, 3))
TD = W / 'tiers'; TD.mkdir(exist_ok=True)
nA = write_tier(str(TD / 'probe_'), list(truth.values()), lp_med)

# EXT background: every EXT product of a pool parent whose product mass lands in a probe window
sys.path.insert(0, str(W)); from r1_tables import EXT          # same EXT table as R1
pool_mass = pm.mass.values.astype(np.float64); order = np.argsort(pool_mass); pms = pool_mass[order]
deltas = {}
for name, sm in EXT.items():
    rxn = AllChem.ReactionFromSmarts(sm)
    deltas[name] = (rxn, None)
def tf_delta(name):
    """mass change of one transform, measured on the first pool parent it applies to"""
    rxn = deltas[name][0]
    for j in range(0, len(pm), 997):
        m = Chem.MolFromSmiles(pm.smiles.values[j])
        if m is None:
            continue
        ps = rxn.RunReactants((m,), 1)
        for p in ps:
            try:
                Chem.SanitizeMol(p[0]); return Descriptors.ExactMolWt(p[0]) - Descriptors.ExactMolWt(m)
            except Exception:
                continue
    return None
dm = {n: tf_delta(n) for n in EXT}
log('EXT deltas', {n: (round(d, 4) if d is not None else None) for n, d in dm.items()})
targets = Q.groupby('molecule_id').apply(lambda g: float(np.median(chem.neutral_mass(g.precursor_mz.values.astype(np.float64), g.adduct.values)))).to_dict()
pool_keyset = set(pm.key.values)
bg = set()
for mid, t in targets.items():
    if not np.isfinite(t):
        continue
    for n, d in dm.items():
        if d is None:
            continue
        a = np.searchsorted(pms, t - d - t * 6e-6); b = np.searchsorted(pms, t - d + t * 6e-6)
        for j in order[a:b][:400]:
            m = Chem.MolFromSmiles(pm.smiles.values[j])
            if m is None:
                continue
            for p in deltas[n][0].RunReactants((m,), 24):
                try:
                    Chem.SanitizeMol(p[0])
                except Exception:
                    continue
                if abs(Descriptors.ExactMolWt(p[0]) - t) / t * 1e6 <= 6:
                    bg.add(Chem.MolToSmiles(p[0]))
    if time.time() - T0 > 3.5 * 3600:
        log('EXT background stopped early (time)'); break
bg -= set(truth.values())
nB = write_tier(str(TD / 'ext_'), sorted(bg), lp_med)
log('extra tier rows: probes', nA, 'EXT background', nB)

# ---- vt_runner, twice ----
def run(tag, extra):
    out = W / f'r2_vt_{tag}.json'
    cfg = {'W_TF': 0, 'W_NP': 0, 'W_LP': 0.25, 'LP_PATH': lp_path, 'NEURAL': NEURAL, 'EXTRA': extra, 'BUDGET_S': 4 * 3600}
    cmd = [sys.executable, str(VDIR / 'vt_runner.py'), v3code, v3mod, str(PD), vt, fold0, str(W / 'r2_queries.parquet'), str(out),
           str(os.cpu_count() or 4), json.dumps(cfg), '-']
    p = subprocess.run(cmd, capture_output=True, text=True)
    tail = (p.stdout + p.stderr).strip().splitlines()
    log(f'run {tag} rc {p.returncode}', tail[-6:])
    return json.load(open(out)) if p.returncode == 0 and out.exists() else {}
RA = run('A', [[str(TD / 'probe_mass.npy'), str(TD / 'probe_lp.npy')]])
RB = run('B', [[str(TD / 'probe_mass.npy'), str(TD / 'probe_lp.npy')], [str(TD / 'ext_mass.npy'), str(TD / 'ext_lp.npy')]])

# ---- truth ranks ----
cls = {}
for r in R1.itertuples():
    c = 'vt1' if r.vt1 else 'ext1' if r.ext1 else 'two45' if r.two45 else 'two_all' if r.two_all else 'none'
    cls[r.key] = c
recs = []
for m in truth:
    k = tkey[m]
    rec = dict(mol=m, set=m[:2], cls=cls.get(k, '?'))
    for tag, R in (('A', RA), ('B', RB)):
        d = R.get(m)
        if d is None:
            rec[f'rank_{tag}'] = None; continue
        ks = d.get('keys') or []
        rec[f'rank_{tag}'] = ks.index(k) + 1 if k in ks else 99
        rec[f'win_{tag}'] = d.get('n_window')
    recs.append(rec)
D = pd.DataFrame(recs); D.to_parquet(W / 'r2_ranks.parquet', index=False)
summ = {'elapsed_s': round(time.time() - T0), 'probes': int(len(D)), 'ext_bg_rows': nB, 'groups': {}}
for (st, c), g in D.groupby(['set', 'cls']):
    e = dict(n=int(len(g)))
    for tag in ('A', 'B'):
        r = g[f'rank_{tag}'].dropna()
        if len(r):
            e[tag] = dict(scored=int(len(r)), top1=round(float((r == 1).mean()), 3), top8=round(float((r <= 8).mean()), 3),
                          in_list=round(float((r <= 50).mean()), 3), mrr_list=round(float(np.where(r <= 50, 1 / r, 0).mean()), 3),
                          med_window=float(g[f'win_{tag}'].median()))
    summ['groups'][f'{st}/{c}'] = e
print('[r2]', json.dumps(summ), flush=True)
json.dump(summ, open(W / 'r2_summary.json', 'w'), indent=1)
