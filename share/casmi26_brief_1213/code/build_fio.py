"""Build the FIORA cohort-scoring kernel (FIO1).

FIORA OS v1.0.0 (BAMeScience/fiora, MIT; weights trained on MSnLib v7, CC BY 4.0; no competition data, no NIST)
predicts an MS/MS spectrum for each candidate. We score the XIW3-ordered top-K candidates of the 516 cohort-C
molecules against their real train spectra (entropy similarity), to test offline whether FIORA adds signal for
rank-1 swaps / rank 2-5 reordering. Because FIORA never saw competition train data, this evaluation is leak-free
with respect to FIORA itself.

Inference glue follows ahmedberatozer/casmi26-fiora-os-v1 scorer/fiora_score.py (MIT notice in that dataset):
same Metabolite setup, eV conditioning and weighted entropy similarity. Changes: only pure-python wheels are
installed (the cp312 torch_scatter / fastobo wheels do not install on the Python 3.13 image and FIORA does not
import them), CPU or GPU device, query selection identical to the XIW3I smoke (timsTOF rows first, up to 8).

usage: python work/fiora/build_fio.py <n_mol|all> <topk> <out_ipynb>
"""
import json, sys

n_mol = sys.argv[1]; topk = int(sys.argv[2]); out = sys.argv[3]
E = json.load(open('work/isdbw/ins_expected.json'))['order']
ORDER = {m: v[:topk] for m, v in E.items()}

code = f'''import glob, json, os, subprocess, sys, time, warnings
import numpy as np, pandas as pd
T0 = time.time()
def log(*a): print(f'[fio {{time.time() - T0:6.0f}}s]', *a, flush=True)
find = lambda pat: sorted(glob.glob('/kaggle/input/**/' + pat, recursive=True), key=len)
whl = find('rdkit-2026.3.3-*cp313*.whl')
try:
    import rdkit
except ImportError:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', whl[0]], check=True)
import rdkit, torch
log('python', sys.version.split()[0], 'rdkit', rdkit.__version__, 'torch', torch.__version__, 'cuda', torch.cuda.is_available())
N_MOL = {json.dumps(n_mol)}; TOPK = {topk}
ORDER = json.loads({json.dumps(json.dumps(ORDER))})

# ---------------- FIORA runtime: pure-python wheels only, into an isolated target
root = [r for r in find('casmi26-fiora-os-v1') if os.path.isdir(r)]
root = root[0] if root else os.path.dirname(os.path.dirname(find('fiora_OS_v1.0.0_state.pt')[0]))
log('fiora root', root)
whls = [w for w in sorted(glob.glob(os.path.join(root, '**', '*.whl'), recursive=True)) if 'none-any' in w]
site = '/tmp/fiora_site'; os.makedirs(site, exist_ok=True)
try:
    import torch_geometric
    log('torch_geometric preinstalled', torch_geometric.__version__)
    whls = [w for w in whls if 'torch_geometric' not in w]
except ImportError:
    pass
r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', '--target', site] + whls, capture_output=True, text=True)
log('wheels', [os.path.basename(w) for w in whls], 'rc', r.returncode, r.stderr[-300:])
assert r.returncode == 0
sys.path.append(site)
src = os.path.dirname(os.path.dirname(os.path.dirname(glob.glob(os.path.join(root, '**', 'fiora', 'GNN', 'FioraModel.py'), recursive=True)[0])))
sys.path.insert(0, src)
sc = glob.glob(os.path.join(root, '**', 'scorer', 'fiora_score.py'), recursive=True)[0]
sys.path.insert(0, os.path.dirname(sc))
warnings.filterwarnings('ignore')
import types
# fastobo (cp312-only wheel) is imported by spectrum_utils.proforma, which FIORA pulls in only through its plotting
# module (fiora.visualization); scoring never calls it, so an empty stub module is enough
if 'fastobo' not in sys.modules:
    try:
        import fastobo
    except ImportError:
        sys.modules['fastobo'] = types.ModuleType('fastobo')
import torch_geometric
log('torch_geometric', torch_geometric.__version__)
import fiora_score as fs
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
# same model setup as fiora_score.setup(), minus its install of every wheel (the cp312 ones fail on Python 3.13)
from rdkit import RDLogger
RDLogger.DisableLog('rdApp.*')
from fiora.GNN.FioraModel import FioraModel
from fiora.MS.SimulationFramework import SimulationFramework
from fiora.GNN.AtomFeatureEncoder import AtomFeatureEncoder
from fiora.GNN.BondFeatureEncoder import BondFeatureEncoder
from fiora.GNN.CovariateFeatureEncoder import CovariateFeatureEncoder
from fiora.MOL.Metabolite import Metabolite
state = glob.glob(os.path.join(root, '**', 'fiora_OS_v1.0.0_state.pt'), recursive=True)[0]
model = FioraModel.load_from_state_dict(state.replace('_state.pt', '.pt')).eval().to(DEV)
params = model.model_params
assert params.get('version') == 'FIORA OS v1.0.0' and params.get('training_library') == 'MSnLib v7', params
sets = params.get('setup_features_categorical_set')
setup_enc = CovariateFeatureEncoder(feature_list=['collision_energy', 'molecular_weight', 'precursor_mode', 'instrument', 'element_composition'], sets_overwrite=sets)
rt_enc = CovariateFeatureEncoder(feature_list=['molecular_weight', 'precursor_mode', 'instrument'], sets_overwrite=sets)
setup_enc.normalize_features['collision_energy']['max'] = 100.0
setup_enc.normalize_features['molecular_weight']['max'] = 1000.0
rt_enc.normalize_features['molecular_weight']['max'] = 1000.0
fs._S.update(torch=torch, model=model, sim=SimulationFramework(None, dev=DEV), Metabolite=Metabolite,
             node=AtomFeatureEncoder(feature_list=['symbol', 'num_hydrogen', 'ring_type']),
             bond=BondFeatureEncoder(feature_list=['bond_type', 'ring_type']), setup_enc=setup_enc, rt_enc=rt_enc)
log('FIORA ready', params.get('version'), 'on', DEV)
torch.set_num_threads(max(1, os.cpu_count() or 1))
FALLBACK_EV = 35.0                       # rows without a usable energy get one fixed condition instead of being dropped
_energy_ev = fs.energy_ev
fs.energy_ev = lambda v: _energy_ev(v) or FALLBACK_EV

# ---------------- cohort queries (same selection as the XIW3I smoke) + candidates
AB = json.load(open(find('abcv2_scores.json')[0]))['scores']
mols = sorted(ORDER)
if N_MOL != 'all':
    mols = mols[::max(1, len(mols) // int(N_MOL))][:int(N_MOL)]
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
cols = ['inchikey14', 'ingest_lib', 'instrument_type', 'adduct', 'precursor_mz', 'collision_energy_ev', 'ms2_mzs', 'ms2_normalized_intensities']
coh = pd.read_parquet(TR[0], columns=cols, filters=[('inchikey14', 'in', mols)])
coh = coh[coh.ingest_lib != 'enveda-180']
log('cohort rows', len(coh), 'molecules', coh.inchikey14.nunique(), 'of', len(mols))
rows = []
for m, d in coh.groupby('inchikey14'):
    best = None
    for a in ('[M+H]+', '[M-H]-'):
        da = d[d.adduct == a]
        if not len(da): continue
        dt = da[da.instrument_type == 'timsTOF']; use = dt if len(dt) else da
        k = (int(len(dt) > 0), min(len(use), 8))
        if best is None or k > best[0]: best = (k, a, use)
    if best is None: continue
    _, a, use = best
    for rr in use.head(8).itertuples():
        rows.append(dict(molecule_id=m, adduct=a, precursor_mz=float(rr.precursor_mz), collision_energy_ev=rr.collision_energy_ev,
                         instrument_type=rr.instrument_type, ms2_mzs=rr.ms2_mzs, ms2_normalized_intensities=rr.ms2_normalized_intensities))
Q = pd.DataFrame(rows)
_ev = [_energy_ev(v) for v in Q.collision_energy_ev]; _evv = [v for v in _ev if v is not None]
log('query rows', len(Q), 'ce_ev usable', len(_evv), 'rejected', len(_ev) - len(_evv), 'range', (min(_evv), max(_evv)) if _evv else None)
cands = {{}}
for m in mols:
    k2s = dict(zip(AB[m]['keys'], AB[m]['smiles']))
    cands[m] = [k2s[k] for k in ORDER[m] if k in k2s]
log('candidates', sum(map(len, cands.values())))
os.makedirs('/kaggle/working/fio', exist_ok=True)
outp = '/kaggle/working/fio/fiora_cohort.json'
res = fs.score_candidates(Q, cands, max_cands=TOPK, log_every=10, deadline=T0 + 11.0 * 3600, checkpoint_path=outp)
st = fs.score_candidates.last_stats
json.dump(dict(order=ORDER, keys={{m: [k for k in ORDER[m] if k in dict(zip(AB[m]['keys'], AB[m]['smiles']))] for m in mols}}, stats=st, device=DEV),
          open('/kaggle/working/fio/fiora_meta.json', 'w'), default=str)
# truth-rank sanity: where does the truth sit by FIORA score among its scored list
tr = []
for m in mols:
    s = res.get(m) or {{}}
    k2s = dict(zip(AB[m]['keys'], AB[m]['smiles'])); t = k2s.get(m)
    vals = [v for v in s.values() if v is not None]
    if t in s and s[t] is not None and vals:
        tr.append(1 + sum(v > s[t] for v in vals))
log('truth scored for', len(tr), 'molecules; FIORA-only top1', round(np.mean([x == 1 for x in tr]), 3) if tr else None,
    'MRR', round(np.mean([1 / x for x in tr]), 3) if tr else None)
log('FIO DONE', json.dumps({{k: st.get(k) for k in ('predictions', 'candidates', 'valid_scores', 'unsupported_rows', 'energy_rejected_rows', 'empty_spectra_rows', 'timed_out', 'finished_molecules', 'seconds')}}),
    'errors', st.get('errors', [])[:3])
'''
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': code}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}, 'nbformat': 4, 'nbformat_minor': 4}
json.dump(nb, open(out, 'w'))
json.dump({"datasetDataSources": ["metric/rdkit-2026-3-3-wheel", "ahmedberatozer/casmi26-fiora-os-v1"],
           "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"],
           "kernelDataSources": ["hosen42/casmi26-abcv2"]}, open('experiment/sources_FIO1.json', 'w'))
print('wrote', out, 'mols', n_mol, 'topk', topk, 'code chars', len(code))
