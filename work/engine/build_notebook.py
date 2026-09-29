"""Build the submission notebook: the 0.341 engine notebook + gated PubChem-only channel.

usage: python build_notebook.py <out.ipynb> <lib_tau> <rel_th> <slots_agg,comma> <slots_gentle,comma>
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(PROJ, "external", "notebooks", "0.341__llccqq624__casmi26-next-direct-w088.ipynb")


def code(src):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": src.splitlines(True)}


def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src.splitlines(True)}


def main(out, lib_tau, rel_th, slots_agg, slots_gentle):
    nb = json.load(open(SRC))
    cells = [c for c in nb["cells"] if c["cell_type"] == "code"]
    # drop the illustrative matplotlib dashboard (first code cell); keep setup, module cells and the run cell
    assert "Diagnostic Visual Dashboard" in "".join(cells[0]["source"])
    cells = cells[1:]
    run_i = next(i for i, c in enumerate(cells) if "subs, recs = E.main(" in "".join(c["source"]))
    pc_src = open(os.path.join(HERE, "pc_channel.py")).read()
    stage = f'''# PubChem-only channel + gated merge. Any failure or time overrun keeps the base submission already written.
import time, numpy as np, pandas as pd
from multiprocessing import Pool as MPool
LIB_TAU, REL_TH = {lib_tau}, {rel_th}
SLOTS_AGG, SLOTS_GENTLE = {slots_agg}, {slots_gentle}
BUDGET_S = 7.6 * 3600
try:
    import pc_channel as PCC
    n_pc = PCC.open_store(['/kaggle/input'])
    print('PubChem store', f'{{n_pc:,}}')
    if not n_pc:
        raise RuntimeError('pubchem-npformula-massindex not attached')
    base = subs['blend'].set_index('molecule_id').smiles.to_dict()
    pool_keys = set(E.POOL['keys'].tolist())
    info = {{}}
    for r in recs:
        if len(r['cand']) and r.get('zlog') is not None:
            z = r['zlog']
            info[r['mid']] = dict(target=r['target'], zlog=z, lib_max=float(r['lib'].max()) if len(r['lib']) else 0.0,
                                  best=float((E.pool_fps(r['cand']).astype(np.float32) @ z).max()))
    gate = {{m: v for m, v in info.items() if v['lib_max'] < LIB_TAU}}
    print(f'molecules with FPNet logits {{len(info)}}; below library gate {{len(gate)}}')
    PC = {{}}
    with MPool(os.cpu_count()) as mp:
        for i, (mid, v) in enumerate(gate.items()):
            if time.time() - T_START > BUDGET_S:
                print('time budget reached, stopping PubChem stage at', i); break
            smis = PCC.window_smiles(v['target'])
            feats = mp.map(PCC.fp_key, smis, chunksize=64)
            PC[mid] = PCC.score_window(smis, feats, v['zlog'], pool_keys, 6930)
            if (i + 1) % 50 == 0:
                print(f'  pubchem {{i+1}}/{{len(gate)}}  {{(time.time()-T_START)/60:.1f}} min', flush=True)
        flat = sorted({{s for m in PC for s in PC[m][0]}} | {{s for m in PC for s in base[m].split(';')}})
        ck = dict(zip(flat, mp.map(E.canon_key, flat, chunksize=64)))
    stats = {{}}
    rows = []
    for mid, smis in base.items():
        lst = smis.split(';')
        if mid in PC and PC[mid][0]:
            pcs, pfz, _ = PC[mid]
            lst, st = PCC.gated(lst, [ck.get(s) for s in lst], info[mid]['lib_max'], pcs, pfz, [ck.get(s) for s in pcs],
                                info[mid]['best'], LIB_TAU, REL_TH, SLOTS_AGG, SLOTS_GENTLE)
        else:
            st = 'untouched'
        stats[st] = stats.get(st, 0) + 1
        rows.append((mid, ';'.join(lst[:25])))
    print('merge stats', stats)
    out = pd.DataFrame(rows, columns=['molecule_id', 'smiles'])
    samp = pd.read_csv(os.path.join(COMP, 'sample_submission.csv'))
    out = samp[['molecule_id']].merge(out, on='molecule_id', how='left')
    out['smiles'] = out['smiles'].fillna('CCO')
    assert len(out) == len(samp) and out.molecule_id.is_unique and out.smiles.notna().all()
    assert out.smiles.map(lambda s: len(s.split(';'))).max() <= 25
    out.to_csv('submission.csv', index=False)
    print('submission.csv written with PubChem merge', out.shape)
except Exception as e:
    import traceback; traceback.print_exc()
    print('PubChem stage failed -> keeping base submission.csv:', repr(e))
print('total %.0f min' % ((time.time() - T_START) / 60))
'''
    new = cells[:run_i + 1] + [code("%%writefile pc_channel.py\n" + pc_src), code(stage)]
    header = md("# CASMI26 engine + gated PubChem-only channel\n\n"
                "Base: the public two-ranker engine (library entropy search, analogs, MetFrag-lite, FPNet, two HGB rankers; "
                "candidate pool = train ∪ COCONUT). Added: a PubChem-only channel over the public "
                "`prvsiyan/pubchem-npformula-massindex` store, scored by the same FPNet f·z and inserted into fixed slots only "
                "when the library evidence is weak (gate tuned on enveda-np-examples simulations).\n")
    nb["cells"] = [header] + new
    json.dump(nb, open(out, "w"), indent=1)
    print("wrote", out, "cells", len(nb["cells"]))


if __name__ == "__main__":
    a = sys.argv
    main(a[1], float(a[2]), float(a[3]), [int(x) for x in a[4].split(",")], [int(x) for x in a[5].split(",")])
