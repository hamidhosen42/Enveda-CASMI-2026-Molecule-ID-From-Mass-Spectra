"""E-C calibration: how often does a strong library hit name the right structure (timsTOF queries vs other instruments)?

Queries: the 250 enveda-np-examples structures (timsTOF NPs, their np-examples spectra) and a sample of enveda-180
structures (timsTOF). Matcher (also used at deploy, see match.py): same ion mode, precursor within 10 ppm + 0.002 Da,
sqrt-intensity cosine with greedy one-to-one peak pairing at 0.01 Da; molecule score = best over its spectra.
  class-1 setting: refs as they are -> precision of the best hit (hit key == truth) above (TAU, K)
  class-2 setting: the truth's reference spectra removed -> rate of (wrong) hits above (TAU, K) = false overrides
usage: python calibrate.py [n_enveda180] -> work/ec/out/calib.parquet + printed grid
"""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd, pyarrow.dataset as ds

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
from match import RefIndex, prep_query  # noqa: E402

N180 = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
TEST_ADDUCTS = ["[M+H]+", "[M+NH4]+", "[M-H2O+H]+", "[M-2H2O+H]+", "[M+Na]+", "[M+K]+", "[M-H]-", "[M-H2O-H]-", "[M+CH2O2-H]-", "[M+Cl]-"]
IDX = None


def init():
    global IDX
    IDX = RefIndex(pd.read_parquet(os.path.join(OUT, "refs.parquet")))


def job(args):
    key, spectra = args
    a = IDX.best(spectra, exclude_key=None)
    b = IDX.best(spectra, exclude_key=key)
    return dict(key=key, c1_cos=a[0], c1_n=a[1], c1_key=a[2], c2_cos=b[0], c2_n=b[1], c2_key=b[2])


if __name__ == "__main__":
    st = pd.read_parquet(os.path.join(PROJ, "work/validation/out/structures.parquet"), columns=["ik14", "metric_key", "libs"])
    npp = pd.read_csv(os.path.join(PROJ, "work/validation/out/np_panel.csv"))
    e180 = st[st.libs.astype(str) == "enveda-180"].sample(N180, random_state=0)
    t = ds.dataset(os.path.join(PROJ, "data/train.parquet"))
    cols = ["inchikey14", "ingest_lib", "adduct", "ionization_mode", "precursor_mz", "ms2_mzs", "ms2_normalized_intensities"]
    S = t.to_table(columns=cols, filter=ds.field("inchikey14").isin(list(set(npp.ik14) | set(e180.ik14)))
                   & ds.field("ingest_lib").isin(["enveda-np-examples", "enveda-180"])).to_pandas()
    S = S[S.adduct.isin(TEST_ADDUCTS)]
    k_of = dict(zip(st.ik14, st.metric_key))
    jobs, panel = [], {}
    for ik, g in S.groupby("inchikey14"):
        sub = g[g.ingest_lib == ("enveda-np-examples" if ik in set(npp.ik14) else "enveda-180")]
        if len(sub) == 0:
            continue
        sp = [prep_query(r.ms2_mzs, r.ms2_normalized_intensities, r.precursor_mz, r.ionization_mode) for r in sub.itertuples(index=False)]
        jobs.append((k_of.get(ik, ik), [x for x in sp if x is not None]))
        panel[k_of.get(ik, ik)] = "NP" if ik in set(npp.ik14) else "E180"
    print("queries", pd.Series(panel).value_counts().to_dict(), flush=True)
    with Pool(os.cpu_count() - 1, initializer=init) as pool:
        res = pd.DataFrame(pool.map(job, jobs, chunksize=8))
    res["panel"] = res.key.map(panel)
    res.to_parquet(os.path.join(OUT, "calib.parquet"), index=False)
    print("\nclass-1 setting: precision = right key among hits | class-2 setting: false-hit rate (truth removed)")
    for pn, g in res.groupby("panel"):
        print(f"\n== {pn}: {len(g)} molecules, truth has ref spectra: {(g.c1_key == g.key).sum()} found as best hit at any cosine ==")
        print(" TAU   K | c1 hits  precision recall | c2 false-hit rate")
        for tau in (0.6, 0.7, 0.75, 0.8, 0.85, 0.9):
            for k in (3, 5, 7):
                h1 = (g.c1_cos >= tau) & (g.c1_n >= k)
                prec = (g.c1_key[h1] == g.key[h1]).mean() if h1.any() else float("nan")
                h2 = (g.c2_cos >= tau) & (g.c2_n >= k)
                print(f" {tau:.2f} {k:2d} | {h1.sum():6d}  {prec:8.3f} {((g.c1_key == g.key) & h1).mean():6.3f} | {h2.mean():.4f}")
