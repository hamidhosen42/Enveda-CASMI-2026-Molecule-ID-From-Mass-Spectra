"""build_gx.py IN.ipynb OUT.ipynb [--scope nonweak|all] [--ra 1.5] [--rb 2.0] [--no-a] [--b]
Adds the GX cell right after the C2 neural rank-1 swap cell (last writer of submission.csv). Every other cell byte-identical."""
import argparse, ast, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_cell import make_cell
p = argparse.ArgumentParser(); p.add_argument('inp'); p.add_argument('out'); p.add_argument('--scope', default='nonweak'); p.add_argument('--ra', type=float, default=1.5)
p.add_argument('--rb', type=float, default=2.0); p.add_argument('--no-a', action='store_true'); p.add_argument('--b', action='store_true')
a = p.parse_args(); nb = json.load(open(a.inp)); before = [''.join(c['source']) for c in nb['cells']]
ix = [i for i, s in enumerate(before) if 'C2_START_MAX_H' in s and 'NEURAL RANK-1 SWAP' in s]; assert len(ix) == 1, ix
cell = make_cell(a.scope, a.ra, a.rb, a.b, not a.no_a); ast.parse(cell)
nb['cells'].insert(ix[0] + 1, {'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': cell})
after = [''.join(c['source']) for c in nb['cells']]; assert after[:ix[0] + 1] + after[ix[0] + 2:] == before
json.dump(nb, open(a.out, 'w'), indent=1); print('wrote', a.out, len(after), 'cells; GX at', ix[0] + 1, os.path.getsize(a.out))
