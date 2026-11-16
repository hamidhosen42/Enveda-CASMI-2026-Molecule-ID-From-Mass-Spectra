"""C3 step B: where does a network-delta generated truth rank, and what does insertion cost Class 1/2?

For each networked C2 identity m: G_m = products of 1-2 step biotransformations of every neighbour's truth at m's mass
(gen_feas.generate). Scorer = leak-free NN1 ep16 + ep48 (twins of the deployed sanpier v1 / v80 halves), 0.5/0.5 z
over pool decoys + G_m together. Reports:
  * rank of the truth inside G_m (Class-3 scenario: truth exists only as a generated candidate)
  * Class-3 MRR when the top-k generated candidates are inserted at rank r into the pool list (truth absent from pool)
  * Class-2 cost of the same insertion (truth in pool, base order = neural over pool only)
usage: python gen_rank.py
"""
import os, sys, time, pickle, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(PROJ, "work", "c2"))
import gen_feas as G  # noqa: E402
import eval_c2 as EC  # noqa: E402
import torch  # noqa: E402
from rdkit import Chem  # noqa: E402

NN = os.path.join(PROJ, "experiment/runs/nn1/nn1_out")
CK = [os.path.join(NN, "model_ep016.pt"), os.path.join(NN, "model_ep048.pt")]
CFG = os.path.join(NN, "config_used.json")


def load_models():
    cfg = json.load(open(CFG)); cfg = {k: v for k, v in cfg.items() if k != "result"}; cfg.setdefault("fp_score_weight", 2.0)
    ms = []
    for c in CK:
        m = EC.make_model(cfg); o = torch.load(c, map_location="cpu", weights_only=True)
        m.load_state_dict(o["state_dict"] if "state_dict" in o else o); m.eval(); ms.append(m)
    return cfg, ms


def spec_enc(cfg, ms, g):
    rec = []
    for r in g.itertuples():
        p, n = EC.peaks(r.ms2_mzs, r.ms2_normalized_intensities, r.precursor_mz, cfg["max_peaks"])
        if p is None or n < 3:
            continue
        mt, a = EC.metadata(r.precursor_mz, r.adduct, r.ionization_mode, r.collision_energy_ev); rec.append((p, n, mt, a))
    if not rec:
        return None
    t = [torch.as_tensor(np.array([x[j] for x in rec])) for j in range(4)]
    out = []
    with torch.inference_mode():
        for m in ms:
            z, pr = m.encode_spectra(t[0].float(), t[1].long(), t[2].float(), t[3].long()); out.append((z.mean(0), pr.mean(0)))
    return out


def score(cfg, ms, enc, smis):
    fps = [EC.fingerprint(s) for s in smis]
    ok = [i for i, f in enumerate(fps) if f is not None]
    fp = torch.as_tensor(np.stack([fps[i] for i in ok]), dtype=torch.float32)
    tot = np.full(len(smis), -1e9)
    acc = np.zeros(len(ok))
    with torch.inference_mode():
        for m, (z, pr) in zip(ms, enc):
            s = ((m.encode_molecules(fp) @ z) / cfg["temperature"] + cfg["fp_score_weight"] * (fp @ pr) / cfg["fp_bits"]).numpy()
            acc += 0.5 * (s - s.mean()) / (s.std() + 1e-9)
    tot[ok] = acc
    return tot


def ik(s):
    m = Chem.MolFromSmiles(s)
    return G.ik14(m) if m is not None else None


def main():
    t0 = time.time()
    cfg, ms = load_models()
    SP = G.N.spectra({"[M+H]+", "[M-H]-"}); E = G.N.edges(SP); B = G.N.BENCH; Q = G.N.Q
    rec = {}
    cache = os.path.join(HERE, "out_gen_rank.pkl")
    if os.path.exists(cache):
        rec = pickle.load(open(cache, "rb"))
    for m in sorted(E):
        if m in rec:
            continue
        tm = B[m]["truth_mass"]; tk = ik(B[m]["truth_smiles"])
        gen = {}
        for b, w in E[m]:
            for s, pth in G.generate(B[b]["truth_smiles"], tm).items():
                k = ik(s)
                if k and k not in gen:
                    gen[k] = (s, pth, b, w)
        enc = spec_enc(cfg, ms, Q[Q.inchikey14 == m])
        if enc is None:
            continue
        pool = list(B[m]["cand_smiles"]); pool_k = list(B[m]["cand_keys"])
        gk = [k for k in gen]
        gsm = [gen[k][0] for k in gk]
        allsm = [B[m]["truth_smiles"]] + pool + gsm
        sc = score(cfg, ms, enc, allsm)
        rec[m] = dict(tk=tk, truth_sc=sc[0], pool_sc=sc[1:1 + len(pool)], pool_k=pool_k, gen_k=gk, gen_sc=sc[1 + len(pool):],
                      gen_w=[gen[k][3] for k in gk], gen_path=[gen[k][1] for k in gk], truth_in_gen=tk in gen)
        print(f"{m} pool {len(pool):3d} gen {len(gk):4d} truth_in_gen {tk in gen}  {time.time()-t0:.0f}s", flush=True)
        pickle.dump(rec, open(cache, "wb"))
    report(rec)


def rr(pos):
    return 1.0 / pos if pos and pos <= 25 else 0.0


def report(rec):
    ids = sorted(rec)
    hit = [m for m in ids if rec[m]["truth_in_gen"]]
    print(f"\nnetworked ids scored {len(ids)}, truth generated {len(hit)}")
    # rank of truth inside generated set (truth score = its generated copy = same smiles score)
    rk = []
    for m in hit:
        r = rec[m]; ts = r["gen_sc"][r["gen_k"].index(r["tk"])]
        rk.append(1 + int(np.sum(np.delete(r["gen_sc"], r["gen_k"].index(r["tk"])) > ts)))
    rk = np.array(rk)
    print("truth rank within generated: ", {k: int(np.sum(rk == k)) for k in range(1, 6)}, ">5:", int(np.sum(rk > 5)))
    # rank of truth vs pool decoys + generated (all merged, neural only)
    mr = []
    for m in hit:
        r = rec[m]; ts = r["gen_sc"][r["gen_k"].index(r["tk"])]
        others = np.concatenate([r["pool_sc"], np.delete(r["gen_sc"], r["gen_k"].index(r["tk"]))])
        mr.append(1 + int(np.sum(others > ts)))
    print("truth rank merged with pool (neural only): median", np.median(mr), "top1", int(np.sum(np.array(mr) == 1)),
          "top5", int(np.sum(np.array(mr) <= 5)), "MRR(hit ids)", round(float(np.mean([rr(x) for x in mr])), 3))
    # insertion policy: top-k generated (by neural) inserted at rank R in a pool list
    print("\npolicy          C3-MRR(all networked)  C2-cost(all networked, truth in pool)")
    for R in (1, 2, 3, 5):
        for K in (1, 2, 3):
            c3, c2 = [], []
            for m in ids:
                r = rec[m]; go = np.argsort(-r["gen_sc"])[:K]; topg = [r["gen_k"][i] for i in go]
                # Class 3: base list = pool order (truth absent) -> truth only via insertion
                c3.append(1.0 / (R + topg.index(r["tk"])) if r["tk"] in topg else 0.0)
                # Class 2: truth in pool, base rank = neural over pool + truth
                base = 1 + int(np.sum(r["pool_sc"] > r["truth_sc"]))
                if r["tk"] in topg:  # inserted copy of the truth itself
                    new = min(base, R + topg.index(r["tk"]))
                else:
                    new = base + (len(topg) if base >= R else 0)
                c2.append(rr(new) - rr(base))
            print(f"insert top{K} at rank {R}:  {np.mean(c3):.4f}               {np.mean(c2):+.4f}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "report":
        report(pickle.load(open(os.path.join(HERE, "out_gen_rank.pkl"), "rb")))
    else:
        main()
