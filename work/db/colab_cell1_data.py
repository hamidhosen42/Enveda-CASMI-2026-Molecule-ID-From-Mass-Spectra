# Cell 1: data for DB1 on Colab. Reads the KAGGLE_API_TOKEN Colab secret (never printed) and downloads
# competition train.parquet + taeyangg4/casmi26-extlib-gnps-full into /content/casmi.
import os, subprocess, pathlib, zipfile, urllib.request, urllib.error
from google.colab import userdata
TOKEN = userdata.get('KAGGLE_API_TOKEN')
BASE = pathlib.Path('/content/casmi'); (BASE / 'data').mkdir(parents=True, exist_ok=True)
class _NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
def signed(url):
    try:
        urllib.request.build_opener(_NoRedir).open(urllib.request.Request(url, headers={'Authorization': 'Bearer ' + TOKEN}), timeout=120)
    except urllib.error.HTTPError as e:
        if e.code in (301, 302, 303, 307, 308): return e.headers['Location']
        raise RuntimeError(f'{url.split("/api/v1/")[1]} -> HTTP {e.code}')
    raise RuntimeError('no redirect for ' + url)
def fetch(url, dest):
    tmp = dest.with_name(dest.name + '.dl')          # a zip may hold a file with the same name as dest
    subprocess.run(['curl', '-sSL', '--retry', '5', '-o', str(tmp), signed(url)], check=True)
    print(dest.name, round(tmp.stat().st_size / 1e6, 1), 'MB', flush=True)
    if zipfile.is_zipfile(tmp):
        with zipfile.ZipFile(tmp) as z: z.extractall(dest.parent)
        tmp.unlink(); print('  unzipped ->', sorted(p.name for p in dest.parent.iterdir()), flush=True)
    else:
        tmp.rename(dest)
COMP = 'enveda-CASMI26-molecule-id-mass-spectra'
if not (BASE / 'data' / 'train.parquet').exists():
    fetch(f'https://www.kaggle.com/api/v1/competitions/data/download/{COMP}/train.parquet', BASE / 'data' / 'train.parquet')
(BASE / 'extlib').mkdir(exist_ok=True)
if not list((BASE / 'extlib').glob('ext_meta.parquet')):
    fetch('https://www.kaggle.com/api/v1/datasets/download/taeyangg4/casmi26-extlib-gnps-full', BASE / 'extlib' / 'extlib')
subprocess.run('nvidia-smi --query-gpu=name,memory.total --format=csv; free -g | head -2; df -h /content | tail -1', shell=True)
