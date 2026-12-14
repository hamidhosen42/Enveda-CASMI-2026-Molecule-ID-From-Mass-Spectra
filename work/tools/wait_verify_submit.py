"""GPU fast commit -> verify -> submit, for a notebook the user has approved for submission.
usage: python wait_verify_submit.py <ipynb> <owner/slug> <title> <sources.json> "<description>"|--commit-only <out_dir> <max_tries> <existing_version>
(--commit-only: stop after step 2, nothing is submitted)
1. push via push_when_free.py (waits for a free GPU session slot); if Kaggle cancels the queued run or it errors, push again
   (at most max_tries pushes);
2. verify the committed version: its code cells equal the local notebook's, GPU on, internet off, data sources = sources.json;
3. run_validate_submit.py on that version (format check, submit, wait for the public score).
Stops without submitting on any failed check."""
import json, os, re, subprocess, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kaggle_auth import AUTH_HEADER
H = {'Authorization': AUTH_HEADER}
nb, ref, title, srcf, desc, out = sys.argv[1:7]
tries = int(sys.argv[7]) if len(sys.argv) > 7 else 4
owner, slug = ref.split('/')
TOOLS = os.path.dirname(os.path.abspath(__file__))
os.makedirs(out, exist_ok=True)


def log(*a):
    print(time.strftime('%m-%d %H:%M'), *a, flush=True)


def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=120))


def code_cells(d):
    return [''.join(c['source']) if isinstance(c['source'], list) else c['source'] for c in d['cells'] if c.get('cell_type') == 'code']


# wait_verify_submit: first wait for an ALREADY PUSHED version (argv[8]); if that run ends without completing, fall back to the
# commit_then_submit loop (push when a GPU slot is free, up to `tries` pushes).
existing = int(sys.argv[8]) if len(sys.argv) > 8 else None
version = None
if existing is not None:
    log(f'waiting for already pushed version {existing}')
    while True:
        try:
            st = get(f'https://www.kaggle.com/api/v1/kernels/status?userName={owner}&kernelSlug={slug}')
            cur = get(f'https://www.kaggle.com/api/v1/kernels/pull?userName={owner}&kernelSlug={slug}')['metadata'].get('currentVersionNumber')
        except Exception as e:
            log('status error', str(e)[:80]); time.sleep(60); continue
        s = st.get('status')
        if cur != existing:
            log('another version appeared:', cur, '-> stop (no submission)'); sys.exit(1)
        if s not in ('queued', 'running'):
            break
        time.sleep(60)
    log(f'version {existing}: run {s}', st.get('failureMessage') or '')
    if s == 'complete':
        version = existing
if version is None:
    for t in range(1, tries + 1):
        r = subprocess.run([sys.executable, os.path.join(TOOLS, 'push_when_free.py'), nb, ref, title, srcf], capture_output=True, text=True)
        m = re.search(r'PUSHED \S+ version (\d+)', r.stdout)
        if not m:
            log('push failed:', (r.stdout + r.stderr)[-300:]); sys.exit(1)
        version = int(m.group(1)); log(f'try {t}: pushed version {version}')
        time.sleep(60)
        while True:
            try:
                st = get(f'https://www.kaggle.com/api/v1/kernels/status?userName={owner}&kernelSlug={slug}')
            except Exception as e:
                log('status error', str(e)[:80]); time.sleep(60); continue
            s = st.get('status')
            if s not in ('queued', 'running'):
                break
            time.sleep(60)
        log(f'try {t}: run {s}', st.get('failureMessage') or '')
        if s == 'complete':
            break
        version = None
if version is None:
    log('NOT SUBMITTED: no completed commit'); sys.exit(1)

# verify the committed version against the local notebook and the sources file
p = get(f'https://www.kaggle.com/api/v1/kernels/pull?userName={owner}&kernelSlug={slug}')
md = p['metadata']; S = json.load(open(srcf))
checks = {
    'version': md.get('currentVersionNumber') == version,
    'code cells identical': code_cells(json.loads(p['blob']['source'])) == code_cells(json.load(open(nb))),
    'gpu on': bool(md.get('enableGpu')),
    'internet off': not md.get('enableInternet'),
    'datasets': sorted(md.get('datasetDataSources') or []) == sorted(S['datasetDataSources']),
    'kernels': sorted(md.get('kernelDataSources') or []) == sorted(S.get('kernelDataSources') or []),
    'competition': sorted(md.get('competitionDataSources') or []) == sorted(S['competitionDataSources']),
}
log('verify', checks)
if not all(checks.values()):
    log('NOT SUBMITTED: committed version differs from the local notebook / sources'); sys.exit(1)
open(os.path.join(out, 'version.txt'), 'w').write(str(version))
if desc == '--commit-only':                                  # commit verified; submission needs the user's separate yes
    log('COMMIT OK (not submitted), version', version); sys.exit(0)

# validate + submit + wait for the score
r = subprocess.run([sys.executable, os.path.join(TOOLS, 'run_validate_submit.py'), owner, slug, str(version), desc, out])
sys.exit(r.returncode)
