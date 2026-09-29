"""Local smoke test of the built notebook's PubChem stage: engine on N decoy-test molecules, then the notebook's
own stage-cell source executed verbatim (only the /kaggle/input root is swapped for the local dataset path).

usage: python smoke_nb.py <notebook.ipynb> <n_molecules>
"""
import os, sys, json, time, glob, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
import exp_np
sys.path.insert(0, HERE)

if __name__ == "__main__":
    import numpy as np, pandas as pd
    import casmi_engine as E
    nb_path, n = sys.argv[1], int(sys.argv[2])
    PROJ = exp_np.PROJ
    COMP = os.path.join(PROJ, "data")
    T_START = time.time()
    nb = json.load(open(nb_path))
    stage = "".join(nb["cells"][-1]["source"])
    pc_cell = "".join(nb["cells"][-2]["source"])
    assert pc_cell.startswith("%%writefile pc_channel.py") and "PCC.gated" in stage
    assert pc_cell.split("\n", 1)[1] == open(os.path.join(HERE, "pc_channel.py")).read(), "notebook pc_channel differs from local"
    fp_models = sorted(glob.glob(os.path.join(PROJ, "external", "datasets", "prvsiyan__casmi26-fp-models-v2", "fp_*.pt")))
    ids = sorted(pd.read_parquet(os.path.join(COMP, "test.parquet"), columns=["molecule_id"]).molecule_id.unique())[:n]
    samp_n = os.path.join(HERE, "out", "_sample_smoke.csv")
    pd.DataFrame({"molecule_id": ids, "smiles": "CCO"}).to_csv(samp_n, index=False)
    subs, recs = E.main(os.path.join(COMP, "test.parquet"), os.path.join(COMP, "train.parquet"),
                        samp_n, E.find("sim_rank_rows_nofp.npz"), E.find("rank_train.npz"),
                        fp_models, workers=10, limit=n, w_pv=0.88)
    work = tempfile.mkdtemp(prefix="casmi_smoke_"); os.chdir(work)
    subs["blend"].to_csv("submission.csv", index=False)
    base_sub = subs["blend"].copy()
    stage = stage.replace("PCC.open_store(['/kaggle/input'])",
                          "PCC.open_store([os.path.join(PROJ, 'external', 'datasets', 'prvsiyan__pubchem-npformula-massindex')])")
    if os.environ.get("SMOKE_FORCE_PC") == "1":
        assert "LIB_TAU, REL_TH = 0.9," in stage
        stage = stage.replace("LIB_TAU, REL_TH = 0.9,", "LIB_TAU, REL_TH = 1.01,")
    exec(compile(stage, "notebook_stage", "exec"))
    out = pd.read_csv("submission.csv")
    print("\n=== smoke checks ===")
    samp = pd.read_csv(os.path.join(COMP, "sample_submission.csv"))
    print("rows", len(out), "== sample", len(samp), "| unique ids", out.molecule_id.is_unique,
          "| nulls", int(out.smiles.isna().sum()), "| max guesses", out.smiles.str.split(";").map(len).max())
    from rdkit import Chem
    ran = set(sorted(pd.read_parquet(os.path.join(COMP, "test.parquet"), columns=["molecule_id"]).molecule_id.unique())[:n])
    part = out[out.molecule_id.isin(ran)]
    bad = sum(Chem.MolFromSmiles(s) is None for row in part.smiles for s in row.split(";"))
    print("molecules run", len(part), "| unparseable SMILES", bad,
          "| rows changed by PubChem merge", int((part.set_index("molecule_id").smiles != base_sub.set_index("molecule_id").smiles.reindex(part.molecule_id)).sum()))
    print("smoke workdir", work, f"| {time.time()-T_START:.0f}s")
