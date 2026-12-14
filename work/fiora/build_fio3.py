"""Build the FIORA raw-prediction kernel (FIO3) for XCE / XRATIO / XFRAG offline tests (derived from build_fio2.py / FIO1).

FIORA OS v1.0.0 (BAMeScience/fiora, MIT; weights trained on MSnLib v7, CC BY 4.0; no competition data, no NIST)
predicts an MS/MS spectrum for each candidate. We score the XIW3-ordered top-K candidates of the 516 cohort-C
molecules against their real train spectra (entropy similarity), to test offline whether FIORA adds signal for
rank-1 swaps / rank 2-5 reordering. Because FIORA never saw competition train data, this evaluation is leak-free
with respect to FIORA itself.

Inference glue follows ahmedberatozer/casmi26-fiora-os-v1 scorer/fiora_score.py (MIT notice in that dataset):
same Metabolite setup, eV conditioning and weighted entropy similarity. Changes: only pure-python wheels are
installed (the cp312 torch_scatter / fastobo wheels do not install on the Python 3.13 image and FIORA does not
import them), CPU or GPU device, query selection identical to the XIW3I smoke (timsTOF rows first, up to 8).

FIO3: for each cohort molecule, adduct [M+H]+/[M-H]-, every distinct measured energy (all instruments, up to 24 rows per adduct):
save the observed spectra and the RAW FIORA predicted peaks (mz, intensity, fragment annotation) of the XIW3 top-K candidates
at every measured energy of that adduct. No scoring here; analysis is offline (work/xce/analyze_xce.py).
usage: python work/fiora/build_fio3.py <n_mol|all> <topk> <out_ipynb>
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

# ---------------- FIO3: raw predictions at every measured energy
AB = json.load(open(find('abcv2_scores.json')[0]))['scores']
mols = sorted(ORDER)
if N_MOL != 'all':
    mols = mols[::max(1, len(mols) // int(N_MOL))][:int(N_MOL)]
TR = [t for t in find('train.parquet') if 'enveda' in t.lower() or 'competition' in t.lower()] or find('train.parquet')
cols = ['inchikey14', 'ingest_lib', 'instrument_type', 'adduct', 'precursor_mz', 'collision_energy_ev', 'ms2_mzs', 'ms2_normalized_intensities']
coh = pd.read_parquet(TR[0], columns=cols, filters=[('inchikey14', 'in', mols)])
coh = coh[coh.ingest_lib != 'enveda-180']
log('cohort rows', len(coh), 'molecules', coh.inchikey14.nunique(), 'of', len(mols))
r4 = lambda a: [round(float(x), 4) for x in a]
OUT = {{}}; npred = 0; nerr = 0; T1 = time.time()
for mi, (m, d) in enumerate(coh.groupby('inchikey14')):
    k2s = dict(zip(AB[m]['keys'], AB[m]['smiles']))
    ck = [k for k in ORDER[m] if k in k2s]
    rec = dict(cands=ck, obs=[], pred={{}})
    for a in ('[M+H]+', '[M-H]-'):
        da = d[d.adduct == a]
        if not len(da): continue
        da = pd.concat([da[da.instrument_type == 'timsTOF'], da[da.instrument_type != 'timsTOF']]).head(24)
        evs = set()
        for rr in da.itertuples():
            ev = _energy_ev(rr.collision_energy_ev)
            if ev is None: continue
            ev = round(ev, 1); evs.add(ev)
            mz = np.asarray(rr.ms2_mzs, float); it = np.asarray(rr.ms2_normalized_intensities, float)
            rec['obs'].append(dict(adduct=a, ev=ev, inst=rr.instrument_type, prec=float(rr.precursor_mz), mz=r4(mz), it=r4(it)))
        for k in ck:
            met = fs.make_metabolite(k2s[k], a, 35.0)
            if met is None: nerr += 1; continue
            for ev in sorted(evs):
                try:
                    met.add_metadata(fs._meta(a, ev), fs._S['setup_enc'], fs._S['rt_enc'])
                    with torch.no_grad():
                        o = fs._S['sim'].simulate_and_score(met, fs._S['model'], 'compiled_probsALL', query_peaks=None)
                    sp = o['sim_peaks']
                    rec['pred'][k + '|' + a + '|' + str(ev)] = dict(mz=r4(sp['mz']), it=[float('%.4g' % x) for x in sp['intensity']], ann=list(sp.get('annotation', [])))
                    npred += 1
                except Exception as e:
                    nerr += 1
    OUT[m] = rec
    if mi % 25 == 0: log('mol', mi, 'preds', npred, 'errors', nerr, 'sec/pred', round((time.time() - T1) / max(1, npred), 3))
    if time.time() - T0 > 10.5 * 3600: log('time guard'); break
os.makedirs('/kaggle/working/fio3', exist_ok=True)
json.dump(OUT, open('/kaggle/working/fio3/fio3_raw.json', 'w'))
json.dump(dict(molecules=len(OUT), predictions=npred, errors=nerr, seconds=round(time.time() - T0), device=DEV, topk=TOPK), open('/kaggle/working/fio3/fio3_meta.json', 'w'))
log('FIO3 DONE molecules', len(OUT), 'predictions', npred, 'errors', nerr)
'''
nb = {'cells': [{'cell_type': 'code', 'execution_count': None, 'metadata': {}, 'outputs': [], 'source': code}],
      'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}}, 'nbformat': 4, 'nbformat_minor': 4}
json.dump(nb, open(out, 'w'))
json.dump({"datasetDataSources": ["metric/rdkit-2026-3-3-wheel", "ahmedberatozer/casmi26-fiora-os-v1"],
           "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"],
           "kernelDataSources": ["hosen42/casmi26-abcv2"]}, open('experiment/sources_FIO3.json', 'w'))
print('wrote', out, 'mols', n_mol, 'topk', topk, 'code chars', len(code))
