# ===== hosen42 R1: candidate-recall audit for the virtual-NP tier (CPU only, no hidden labels) =====
# Question: when the true structure is NOT in the candidate pool (class 2/3), how often can the pool reach it
#   (a) with one step of the 45 derive.py transforms (= what casmi26-vt0 already holds),
#   (b) with one step of a new, extended transform list (EXT),
#   (c) with two steps of the 45, or two steps of 45 + EXT,
# and how many extra candidates each option would put into a molecule's mass window (the precision cost).
# Probe sets (all structures we know, none from the hidden test):
#   NP    the enveda-np-examples structures of train.parquet (host's own examples of the test distribution), left out of the pool
#   E180T enveda-180 structures of train.parquet (same instrument campaign), left out of the pool
#   E180X enveda-180 Zenodo structures that are not in train (aryanawasthiteykik/casmi26-e180-not-in-train), as they are
# Leave-out means: a probe's own metric key never counts as a parent. Reach is verified forward (parent -> probe).
import os, sys, json, time, glob, random, subprocess
from pathlib import Path
T0 = time.time()
LOCAL = os.environ.get('R1_LOCAL')
IN = Path(os.environ.get('R1_IN', '/kaggle/input')); W = Path(os.environ.get('R1_OUT', '/kaggle/working')); W.mkdir(parents=True, exist_ok=True)
N_NP, N_E180T, N_E180X = (int(x) for x in os.environ.get('R1_N', '400,500,800').split(','))
NPROC = int(os.environ.get('R1_NPROC', os.cpu_count() or 4))
PROBE_BUDGET_S = float(os.environ.get('R1_PROBE_S', 25))
def log(*a): print(f'[r1 {time.time() - T0:6.0f}s]', *a, flush=True)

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

# ---- transform tables ----
T45 = {  # derive.py, verbatim SMARTS (the tier casmi26-vt0 is these 45 applied once to every pool structure)
    'hydroxyl_arom': '[c;H1:1]>>[c:1]O', 'hydroxyl_aliph': '[C;H2,H3;!$(C=O):1]>>[C:1]O', 'hydroxyl_ch': '[C;H1;!$(C=O):1]>>[C:1]O',
    'methyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C', 'methyl_N': '[N;H1,H2:1]>>[N:1]C', 'methyl_c': '[c;H1:1]>>[c:1]C',
    'methoxy_arom': '[c;H1:1]>>[c:1]OC', 'acetyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(C)=O', 'acetyl_N': '[N;H1,H2;!$(NC=O):1]>>[N:1]C(C)=O',
    'malonyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)CC(=O)O', 'hexose_O': '[O;H1;!$(OC=O):1]>>[O:1]C1OC(CO)C(O)C(O)C1O',
    'pentose_O': '[O;H1;!$(OC=O):1]>>[O:1]C1OCC(O)C(O)C1O', 'deoxyhexose_O': '[O;H1;!$(OC=O):1]>>[O:1]C1OC(C)C(O)C(O)C1O',
    'glucuronyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C1OC(C(=O)O)C(O)C(O)C1O', 'hexose_C': '[c;H1:1]>>[c:1]C1OC(CO)C(O)C(O)C1O',
    'sulfate_O': '[O;H1;!$(OC=O):1]>>[O:1]S(=O)(=O)O', 'prenyl_c': '[c;H1:1]>>[c:1]CC=C(C)C', 'prenyl_O': '[O;H1;!$(OC=O):1]>>[O:1]CC=C(C)C',
    'ethyl_O': '[O;H1;!$(OC=O):1]>>[O:1]CC', 'hydrogenate_CC': '[C:1]=[C:2]>>[C:1][C:2]', 'hydrogenate_CO': '[C:1]=[O:2]>>[C:1][O:2]',
    'dehydrogenate': '[C;H1,H2:1][C;H1,H2:2]>>[C:1]=[C:2]', 'oxidize_CHOH': '[C;H1:1][O;H1:2]>>[C:1]=[O:2]',
    'carboxyl_c': '[c;H1:1]>>[c:1]C(=O)O', 'carboxyl_CH3': '[C;H3:1]>>[C:1](=O)O', 'amine_c': '[c;H1:1]>>[c:1]N', 'chloro_c': '[c;H1:1]>>[c:1]Cl',
    'coumaroyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C=Cc1ccc(O)cc1', 'feruloyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C=Cc1ccc(O)c(OC)c1',
    'caffeoyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C=Cc1ccc(O)c(O)c1', 'galloyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)c1cc(O)c(O)c(O)c1',
    'benzoyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)c1ccccc1',
    'demethyl_O': '[O:1][CH3]>>[O:1]', 'demethyl_N': '[N:1][CH3]>>[N:1]', 'dehydroxyl_arom': '[c:1][OH]>>[c:1]',
    'dehydroxyl_aliph': '[C;!$(C=O):1][OH]>>[C:1]', 'deacetyl_O': '[O:1]C(=O)[CH3]>>[O:1]', 'dehexose': '[O:1]C1OC(CO)C(O)C(O)C1O>>[O:1]',
    'depentose': '[O:1]C1OCC(O)C(O)C1O>>[O:1]', 'dedeoxyhexose': '[O:1]C1OC(C)C(O)C(O)C1O>>[O:1]', 'demalonyl': '[O:1]C(=O)CC(=O)O>>[O:1]',
    'desulfate': '[O:1]S(=O)(=O)O>>[O:1]', 'deprenyl': '[c:1]CC=C(C)C>>[c:1]', 'decarboxyl': '[C,c:1]C(=O)[OH]>>[C,c:1]', 'demethoxy': '[c:1]O[CH3]>>[c:1]',
}
# inverses of the one-way T45 entries: used only to PROPOSE parents of a probe; every parent is then verified with T45 forward
INV_EXTRA = {
    'x_demethyl_c': '[c:1][CH3]>>[c:1]', 'x_deprenyl_O': '[O:1][CH2][CH]=C([CH3])[CH3]>>[O:1]', 'x_deethyl_O': '[O:1][CH2][CH3]>>[O:1]',
    'x_deacetyl_N': '[N:1]C(=O)[CH3]>>[N:1]', 'x_deglucuronyl': '[O:1]C1OC(C(=O)O)C(O)C(O)C1O>>[O:1]', 'x_dehexose_C': '[c:1]C1OC(CO)C(O)C(O)C1O>>[c:1]',
    'x_decoumaroyl': '[O:1]C(=O)C=Cc1ccc(O)cc1>>[O:1]', 'x_deferuloyl': '[O:1]C(=O)C=Cc1ccc(O)c(OC)c1>>[O:1]',
    'x_decaffeoyl': '[O:1]C(=O)C=Cc1ccc(O)c(O)c1>>[O:1]', 'x_degalloyl': '[O:1]C(=O)c1cc(O)c(O)c(O)c1>>[O:1]', 'x_debenzoyl': '[O:1]C(=O)c1ccccc1>>[O:1]',
    'x_deamine_c': '[c:1][NH2]>>[c:1]', 'x_dechloro_c': '[c:1]Cl>>[c:1]', 'x_carboxyl_to_CH3': '[C;!$(C=O);!$(C-a):1]C(=O)[OH]>>[C:1]C',
}
# extended list: natural-product chemistry the 45 do not cover. Each entry is used in both roles (proposal and forward check);
# additions and their removals are listed separately, so a parent may sit on either side.
_SUG = 'C1OC(CO)C(O)C(O)C1O'
EXT = {
    # disaccharide / sugar-chain glycosides on O-H (rutinoside, neohesperidoside, sophoroside, hexosyl-pentoside)
    'e_rutinose_O': '[O;H1;!$(OC=O):1]>>[O:1]C1OC(COC2OC(C)C(O)C(O)C2O)C(O)C(O)C1O',
    'e_dihexose_O': '[O;H1;!$(OC=O):1]>>[O:1]C1OC(CO)C(O)C(O)C1OC1OC(CO)C(O)C(O)C1O',
    'e_hexpent_O': '[O;H1;!$(OC=O):1]>>[O:1]C1OC(CO)C(O)C(O)C1OC1OCC(O)C(O)C1O',
    'e_derutinose': '[O:1]C1OC(COC2OC(C)C(O)C(O)C2O)C(O)C(O)C1O>>[O:1]',
    'e_dedihexose': '[O:1]C1OC(CO)C(O)C(O)C1OC1OC(CO)C(O)C(O)C1O>>[O:1]',
    # sugar on a sugar (extends an existing glycoside by one unit) and its removal
    'e_sugar_on_sugar_hex': '[O;H1;$(OC1OC(CO)C(O)C(O)C1O),$(OCC1OC(O*)C(O)C(O)C1O):1]>>[O:1]' + _SUG,
    'e_acylsugar_ester': '[C:1](=O)[OH]>>[C:1](=O)O' + _SUG,
    'e_de_acylsugar_ester': '[C:1](=O)O' + _SUG + '>>[C:1](=O)O',
    # acyl esters common in plants
    'e_sinapoyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C=Cc1cc(OC)c(O)c(OC)c1', 'e_desinapoyl': '[O:1]C(=O)C=Cc1cc(OC)c(O)c(OC)c1>>[O:1]',
    'e_cinnamoyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C=Cc1ccccc1', 'e_decinnamoyl': '[O:1]C(=O)C=Cc1ccccc1>>[O:1]',
    'e_hbenzoyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)c1ccc(O)cc1', 'e_dehbenzoyl': '[O:1]C(=O)c1ccc(O)cc1>>[O:1]',
    'e_vanilloyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)c1ccc(O)c(OC)c1', 'e_devanilloyl': '[O:1]C(=O)c1ccc(O)c(OC)c1>>[O:1]',
    'e_angeloyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C(C)=CC', 'e_deangeloyl': '[O:1]C(=O)C(C)=CC>>[O:1]',
    'e_isobutyryl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C(C)C', 'e_deisobutyryl': '[O:1]C(=O)C(C)C>>[O:1]',
    'e_methylbutyryl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)C(C)CC', 'e_demethylbutyryl': '[O:1]C(=O)C(C)CC>>[O:1]',
    'e_propionyl_O': '[O;H1;!$(OC=O):1]>>[O:1]C(=O)CC', 'e_depropionyl': '[O:1]C(=O)CC>>[O:1]',
    'e_quinoyl_ester': '[C:1](=O)[OH]>>[C:1](=O)OC1CC(O)(C(=O)O)CC(O)C1O', 'e_dequinoyl': '[C:1](=O)OC1CC(O)(C(=O)O)CC(O)C1O>>[C:1](=O)O',
    # methyl ester / acid, amino-acid conjugates
    'e_methylester': '[C:1](=[O:2])[OH]>>[C:1](=[O:2])OC', 'e_demethylester': '[C:1](=[O:2])O[CH3]>>[C:1](=[O:2])O',
    'e_glycine_amide': '[C:1](=[O:2])[OH]>>[C:1](=[O:2])NCC(=O)O',
    # ring and redox chemistry
    'e_methylenedioxy': '[c:1]([OH1]):[c:2][OH1]>>[c:1]1:[c:2]OCO1', 'e_open_methylenedioxy': '[c:1]1:[c:2]O[CH2]O1>>[c:1](O):[c:2]O',
    'e_epoxide': '[C;!$(C=O):1]=[C;!$(C=O):2]>>[C:1]1O[C:2]1', 'e_deepoxide': '[C:1]1O[C:2]1>>[C:1]=[C:2]',
    'e_hydration': '[C;H1,H2:1]=[C;!$(C-[O,N]):2]>>[C:1][C:2]O', 'e_dehydration': '[C;H1,H2:1][C;!$(C=O):2][OH]>>[C:1]=[C:2]',
    'e_n_oxide': '[N;X3;H0;!$(N-C=[O,N,S]);!$(N-a);!$(N-[N,O,S]):1]>>[N+:1][O-]', 'e_de_n_oxide': '[N+:1][O-]>>[N:1]',
    'e_c_methyl_aliph': '[C;H2;!$(C=O);!$(C-[O,N]):1]>>[C:1]C',
    'e_geranyl_O': '[O;H1;!$(OC=O):1]>>[O:1]CC=C(C)CCC=C(C)C', 'e_degeranyl_O': '[O:1][CH2]C=C(C)CCC=C(C)C>>[O:1]',
    'e_geranyl_c': '[c;H1:1]>>[c:1]CC=C(C)CCC=C(C)C', 'e_degeranyl_c': '[c:1][CH2]C=C(C)CCC=C(C)C>>[c:1]',
    'e_sulfate_N': '[N;H1,H2;!$(NC=O):1]>>[N:1]S(=O)(=O)O',
    'e_bromo_c': '[c;H1:1]>>[c:1]Br', 'e_debromo_c': '[c:1]Br>>[c:1]',
}
_RX = {}
def rx(name, smarts):
    if name not in _RX:
        _RX[name] = AllChem.ReactionFromSmarts(smarts)
    return _RX[name]


def raw14(mol):
    try:
        ik = Chem.MolToInchiKey(mol)
        return ik[:14] if ik else None
    except Exception:
        return None


def metric_key(smi):
    try:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            return None
        ik = Chem.MolToInchiKey(_TAUT.Canonicalize(m))
        return ik[:14] if ik else None
    except Exception:
        return None


def products(mol, table, cap=24):
    """{raw inchikey14: (mol, transform)} of every single-site product of every transform in table."""
    out = {}
    for name, sm in table.items():
        try:
            ps = rx(name, sm).RunReactants((mol,), cap)
        except Exception:
            continue
        for p in ps:
            m = p[0]
            try:
                Chem.SanitizeMol(m)
            except Exception:
                continue
            k = raw14(m)
            if k and k not in out:
                out[k] = (m, name)
    return out


# ---- shared state (built in the parent, inherited by forked workers) ----
G = {}


def load_pool():
    pm = sorted(IN.rglob('pool_meta.parquet'), key=lambda p: len(str(p)))[0]
    P = pd.read_parquet(pm, columns=['key', 'smiles', 'mass', 'src'])
    log('pool', pm, P.shape, 'src counts', P.src.value_counts().to_dict())
    return P


def _raw_of_smiles(smis):
    out = []
    for s in smis:
        m = Chem.MolFromSmiles(s)
        out.append(raw14(m) if m is not None else None)
    return out


def chunks(a, n):
    k = max(1, len(a) // n + 1)
    return [a[i:i + k] for i in range(0, len(a), k)]


def reach(task):
    """One probe. Returns reach flags and the transforms that reached it."""
    set_, smi, own = task
    t0 = time.time()
    res = dict(set=set_, key=own, ok=False)
    mol = Chem.MolFromSmiles(smi)
    if mol is None:
        return res
    k0 = raw14(mol)
    PR, PK = G['pool_raw'], G['pool_key']          # raw inchikey14 -> pool row ; metric keys of the pool
    res['in_pool'] = own in G['pool_keyset']
    res['heavy'] = mol.GetNumHeavyAtoms()
    PROP45 = {**T45, **INV_EXTRA}
    ALL = {**T45, **EXT}

    def parents(cands, fwd_table, target_raw):
        hits = []
        for k, (m, name) in cands.items():
            j = PR.get(k)
            if j is None or PK[j] == own:
                continue
            pm = Chem.MolFromSmiles(G['pool_smiles'][j])
            if pm is None:
                continue
            if target_raw in products(pm, fwd_table, cap=48):
                hits.append((G['pool_smiles'][j], name))
        return hits

    # (a) one T45 step from the pool
    c1 = products(mol, PROP45)
    h1 = parents(c1, T45, k0)
    res['vt1'] = bool(h1); res['vt1_tf'] = sorted({n for _, n in h1})[:6]
    # (b) one EXT step from the pool
    ce = products(mol, EXT)
    he = parents(ce, EXT, k0)
    res['ext1'] = bool(he); res['ext1_tf'] = sorted({n for _, n in he})[:6]
    # (c) two steps: intermediates q (one step from the probe, verified forward q -> probe), then pool parents of q
    res['two45'] = res['two_all'] = False
    if not (h1 or he):
        call = {**c1, **ce}
        inter = []
        for k, (m, name) in list(call.items())[:160]:
            if time.time() - t0 > PROBE_BUDGET_S:
                res['timeout'] = True; break
            tab = T45 if name in PROP45 else EXT
            if k0 in products(m, ALL, cap=24):
                inter.append((m, name in PROP45))
        for m, is45 in inter:
            if time.time() - t0 > PROBE_BUDGET_S:
                res['timeout'] = True; break
            mk = raw14(m)
            c2 = products(m, {**PROP45, **EXT}, cap=16)
            for k, (pm_, name) in c2.items():
                j = PR.get(k)
                if j is None or PK[j] == own:
                    continue
                pmol = Chem.MolFromSmiles(G['pool_smiles'][j])
                if pmol is None:
                    continue
                if is45 and name in PROP45 and mk in products(pmol, T45, cap=48):
                    res['two45'] = True
                if mk in products(pmol, ALL, cap=48):
                    res['two_all'] = True
                if res['two45']:
                    break
            if res['two45']:
                break
    res['ok'] = True; res['sec'] = round(time.time() - t0, 2)
    return res


def window_counts(masses, arr):
    lo = np.searchsorted(arr, masses * (1 - 5e-6)); hi = np.searchsorted(arr, masses * (1 + 5e-6))
    return hi - lo


def tier_size(sample_smiles, table):
    """Average number of new (not-in-pool) products per pool structure, and their masses."""
    n, masses = 0, []
    for s in sample_smiles:
        m = Chem.MolFromSmiles(s)
        if m is None:
            continue
        n += 1
        for k, (pm, name) in products(m, table, cap=32).items():
            if k in G['pool_raw']:
                continue
            masses.append(Descriptors.ExactMolWt(pm))
    return n, masses


def _tier_job(args):
    smis, which = args
    return tier_size(smis, T45 if which == 't45' else EXT)


if __name__ == '__main__':
    import multiprocessing as mp
    P = load_pool()
    G['pool_smiles'] = P.smiles.values; G['pool_key'] = P.key.values; G['pool_keyset'] = set(P.key.values)
    pool_mass = np.sort(P.mass.values.astype(np.float64))
    # raw inchikey14 of every pool structure (the metric key is tautomer-canonical; products are looked up by raw key, cheaper)
    with mp.get_context('fork').Pool(NPROC) as pool:
        raws = sum(pool.map(_raw_of_smiles, chunks(list(P.smiles.values), NPROC * 8)), [])
    G['pool_raw'] = {k: i for i, k in enumerate(raws) if k}
    log('pool raw keys', len(G['pool_raw']), 'of', len(P))

    # ---- probes ----
    comp = sorted(IN.rglob('train.parquet'), key=lambda p: ('mass-spectra' not in str(p).lower(), len(str(p))))[0]
    import pyarrow.parquet as pq
    cols = pq.read_schema(comp).names; log('train columns', cols)
    libc = next(c for c in ('ingest_lib', 'source_library', 'library', 'source') if c in cols)
    tr = pd.read_parquet(comp, columns=['normalized_smiles', libc]).rename(columns={libc: 'source_library'})
    log('train', tr.shape, 'libraries', tr.source_library.value_counts().head(12).to_dict())
    rng = random.Random(0)
    def pick(df, n):
        s = list(dict.fromkeys(df.normalized_smiles.dropna())); rng.shuffle(s); return s[:n]
    np_lib = [l for l in tr.source_library.unique() if 'np' in str(l).lower() and 'example' in str(l).lower()]
    probes = [('NP', s) for s in pick(tr[tr.source_library.isin(np_lib)], N_NP)]
    probes += [('E180T', s) for s in pick(tr[tr.source_library == 'enveda-180'], N_E180T)]
    ex = sorted(IN.rglob('e180_not_in_train.parquet'))
    if ex:
        e = pd.read_parquet(ex[0], columns=['smiles']).rename(columns={'smiles': 'normalized_smiles'})
        probes += [('E180X', s) for s in pick(e, N_E180X)]
    del tr
    tasks = []
    for st, s in probes:
        k = metric_key(s)
        if k:
            tasks.append((st, s, k))
    log('probes', pd.Series([t[0] for t in tasks]).value_counts().to_dict(), 'np libraries', np_lib)

    with mp.get_context('fork').Pool(NPROC) as pool:
        R = []
        for i, r in enumerate(pool.imap_unordered(reach, tasks, chunksize=2)):
            R.append(r)
            if (i + 1) % 200 == 0:
                log('probes done', i + 1, '/', len(tasks))
    R = pd.DataFrame(R)
    R.to_parquet(W / 'r1_probes.parquet', index=False)

    # ---- precision cost: window sizes now (pool, vt0) and the size of each extension ----
    vtm = sorted(IN.rglob('vt_mass.npy'))
    vt_mass = np.load(vtm[0], mmap_mode='r') if vtm else None
    pm = np.array([Descriptors.ExactMolWt(Chem.MolFromSmiles(s)) for _, s, _ in tasks])
    R['w_pool'] = window_counts(pm, pool_mass)
    if vt_mass is not None:
        R['w_vt'] = window_counts(pm, np.asarray(vt_mass))
    samp = list(P.smiles.sample(4000, random_state=0).values)
    with mp.get_context('fork').Pool(NPROC) as pool:
        out45 = pool.map(_tier_job, [(c, 't45') for c in chunks(samp, NPROC)])
        outE = pool.map(_tier_job, [(c, 'ext') for c in chunks(samp, NPROC)])
    def agg(out):
        n = sum(o[0] for o in out); ms = np.sort(np.concatenate([np.asarray(o[1]) for o in out]))
        return n, ms
    n45, m45 = agg(out45); nE, mE = agg(outE)
    scale45, scaleE = len(P) / max(n45, 1), len(P) / max(nE, 1)
    R['w_t45_est'] = window_counts(pm, m45) * scale45      # one-step tier rebuilt from this sample (cross-check of w_vt)
    R['w_ext_est'] = window_counts(pm, mE) * scaleE        # extra rows an EXT tier would add per window (before dedup)

    summ = {'elapsed_s': round(time.time() - T0), 'pool': int(len(P)), 'vt0_rows': int(len(vt_mass)) if vt_mass is not None else None,
            'tier_t45_rows_est': int(len(m45) * scale45), 'tier_ext_rows_est': int(len(mE) * scaleE), 'sets': {}}
    for st, g in R[R.ok].groupby('set'):
        d = dict(n=int(len(g)), in_pool=round(float(g.in_pool.mean()), 3), vt1=round(float(g.vt1.mean()), 3),
                 ext1=round(float(g.ext1.mean()), 3), ext1_not_vt1=round(float((g.ext1 & ~g.vt1).mean()), 3),
                 two45_not1=round(float(g.two45.mean()), 3), two_all_not1=round(float(g.two_all.mean()), 3),
                 none=round(float((~g.vt1 & ~g.ext1 & ~g.two_all).mean()), 3),
                 timeouts=int(g.get('timeout', pd.Series(False, index=g.index)).fillna(False).sum()),
                 med_w_pool=float(g.w_pool.median()), med_w_vt=float(g.w_vt.median()) if 'w_vt' in g else None,
                 med_w_t45_est=float(g.w_t45_est.median()), med_w_ext_est=float(g.w_ext_est.median()),
                 top_vt1_tf=pd.Series([t for l in g.vt1_tf for t in l]).value_counts().head(8).to_dict(),
                 top_ext1_tf=pd.Series([t for l in g[~g.vt1].ext1_tf for t in l]).value_counts().head(10).to_dict())
        # the E180X set is the only one whose structures are outside train; its 'not in pool' part is the class-2/3 analogue
        if st == 'E180X':
            o = g[~g.in_pool]
            d['outside_pool'] = dict(n=int(len(o)), vt1=round(float(o.vt1.mean()), 3), ext1_not_vt1=round(float((o.ext1 & ~o.vt1).mean()), 3),
                                     two_all_not1=round(float(o.two_all.mean()), 3))
        summ['sets'][st] = d
    print('[r1]', json.dumps(summ, default=str), flush=True)
    json.dump(summ, open(W / 'r1_summary.json', 'w'), indent=1, default=str)
