"""Diff every downloaded >=0.490 notebook against the 0.495 fork (work/tp/t0.ipynb), line-level, ignoring long base64
lines. Writes work/top1121/diff_index.csv and work/top1121/diffs/<file>.diff (only changed lines, truncated).
usage: python -I diff_vs_fork.py <notebook_dir>"""
import csv, difflib, hashlib, json, os, re, sys
D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(HERE, 'diffs'); os.makedirs(OUT, exist_ok=True)

def lines(path):
    raw = open(path, encoding='utf-8', errors='replace').read()
    if path.endswith('.ipynb'):
        try:
            nb = json.loads(raw); src = []
            for c in nb.get('cells', []):
                if c.get('cell_type') == 'code':
                    s = c.get('source', ''); src += (''.join(s) if isinstance(s, list) else s).splitlines() + ['# <cell>']
        except Exception:
            src = raw.splitlines()
    else:
        src = raw.splitlines()
    out = []
    for l in src:
        if len(l) > 400: l = '<LONG %d sha %s>' % (len(l), hashlib.sha1(l.encode()).hexdigest()[:10])
        out.append(re.sub(r'[^\x00-\x7f]', '', l).rstrip())
    return out

base = lines(os.path.join(PROJ, 'work/tp/t0.ipynb'))
srcs = {}
p = os.path.join(D, '_sources.csv')
if os.path.exists(p):
    for r in csv.DictReader(open(p)): srcs[r['file']] = r
rows = []
for f in sorted(os.listdir(D), reverse=True):
    if f.startswith('_'): continue
    L = lines(os.path.join(D, f))
    sm = difflib.SequenceMatcher(None, base, L, autojunk=False)
    add = rem = 0; chunks = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        rem += i2 - i1; add += j2 - j1
        chunks.append(f'@@ fork {i1}-{i2} | nb {j1}-{j2}\n' + '\n'.join('- ' + x for x in base[i1:i2][:40]) + '\n' + '\n'.join('+ ' + x for x in L[j1:j2][:40]))
    h = hashlib.sha1('\n'.join(L).encode()).hexdigest()[:10]
    open(os.path.join(OUT, f + '.diff'), 'w').write('\n'.join(chunks)[:60000])
    s = srcs.get(f, {})
    rows.append(dict(file=f, score=f.split('__')[0], content_sha=h, lines=len(L), added=add, removed=rem, ratio=round(sm.ratio(), 3),
                     title=s.get('title', ''), data_sources=s.get('data_sources', '')))
with open(os.path.join(HERE, 'diff_index.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r['score'], r['ratio'], f"+{r['added']}/-{r['removed']}", r['content_sha'], r['file'][:80])
