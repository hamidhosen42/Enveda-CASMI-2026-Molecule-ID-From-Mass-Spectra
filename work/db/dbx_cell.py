# ===== hosen42: DBX - DreaMS spectral-identity evidence on ranks 2-25 (ssl backbone, host-allowed; own contrastive head) =====
# For every candidate that has reference spectra in the DB1 library (train.parquet libraries + NIST-clean extlib), the
# evidence is the best cosine, in the learned 256-d head space, between the molecule's test spectra and the candidate's
# reference spectra of the same polarity. A candidate without references gets no evidence (0). Ranks 2-25 are reordered
# by  -GAMMA ln(rank) + LAM * clip(sim - TAU, -CLIP, CLIP)  (stable); rank 1 is never moved. Runs last. Fails closed.
_DBX_ON = True
_DBX_LAM, _DBX_GAMMA, _DBX_TAU, _DBX_CLIP = 4.0, 1.5, 0.50, 0.30   # lam*clip = 1.2: a full match lifts ~2.2x in rank
_DBX_CAP_S = 1500.0
_DBX_VERSION = "1.0.0"


def dbx_find_db1(inp):
    from pathlib import Path
    hits = sorted(Path(inp).rglob("db1_ref_meta.parquet"), key=lambda p: len(str(p)))
    if not hits:
        raise FileNotFoundError("DB1 outputs not attached")
    return hits[0].parent


def dbx_load_model(db1, device):
    """TorchScript backbone if present (torch only); else the repo class from DreaMS_src with optional deps stubbed."""
    import torch, json, sys, types, importlib.abc, importlib.machinery
    ts = db1 / "dreams_ssl_ts_fp32.pt"
    head_sd = torch.load(db1 / "db1_head.pt", map_location="cpu", weights_only=True)
    d_in = head_sd["skip.weight"].shape[1]
    head = torch.nn.Module()
    head.net = torch.nn.Sequential(torch.nn.Linear(d_in, 1024), torch.nn.GELU(), torch.nn.LayerNorm(1024),
                                   torch.nn.Linear(1024, head_sd["net.3.weight"].shape[0]))
    head.skip = torch.nn.Linear(d_in, head_sd["skip.weight"].shape[0], bias=False)
    head.load_state_dict(head_sd)
    head = head.to(device).eval()
    if ts.exists():
        backbone = torch.jit.load(str(ts), map_location=device).eval()
        return (lambda x: backbone(x)), head, "torchscript"
    model = dbx_build_dreams(db1)
    model = model.to(device).eval()
    charge = bool(getattr(model, "charge_feature", False))
    def backbone(x):
        h = model(x, torch.ones(len(x), device=x.device)) if charge else model(x, None)
        return h[:, 0, :].half().float()        # DB1 stored fp16 embeddings and trained the head on them
    return backbone, head, "repo-class"


def dbx_build_dreams(db1):
    """Same loader as DB1 (work/db/db1_colab.py): repo class from DreaMS_src, optional deps stubbed, the public ssl
    checkpoint read with weights_only=True and a growing allow-list limited to argparse/pathlib/collections/dreams."""
    import importlib, importlib.abc, importlib.machinery, re, subprocess, sys, types, pickle, torch
    src, ckpt = db1 / "DreaMS_src", db1 / "ssl_model.ckpt"
    if not (src / "dreams").is_dir() or not ckpt.exists():
        raise FileNotFoundError("DreaMS_src or ssl_model.ckpt missing from the DB1 dataset")
    for mod, whl in (("pytorch_lightning", "pytorch_lightning"), ("lightning_utilities", "lightning_utilities"),
                     ("torchmetrics", "torchmetrics")):
        try:
            importlib.import_module(mod)
        except Exception:
            wheels = sorted((db1 / "wheels").glob(whl + "-*.whl"))
            if not wheels:
                raise
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "--no-index", str(wheels[0])], check=True)
    stub_roots = {"ase", "igraph", "matchms", "pandarallel", "pynndescent", "pyopenms", "pyteomics", "umap", "wandb",
                  "molplotly", "fire", "click"}
    force = {"umap", "wandb", "pynndescent"}

    class _Any:
        def __init__(self, *a, **k): pass
        def __call__(self, *a, **k): return _Any()
        def __getattr__(self, n):
            if n.startswith("__") and n.endswith("__"):
                raise AttributeError(n)
            return _Any()
        def __iter__(self): return iter(())
        def __mro_entries__(self, bases): return (object,)

    def _stub_attr(n):
        if n.startswith("__") and n.endswith("__"):
            raise AttributeError(n)
        return _Any()

    class _Loader(importlib.abc.Loader):
        def create_module(self, spec):
            m = types.ModuleType(spec.name); m.__path__ = []; m.__file__ = None; m.__getattr__ = _stub_attr; return m
        def exec_module(self, module): pass

    class _Finder(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path, target=None):
            root = name.split(".")[0]
            if root not in stub_roots:
                return None
            if root not in force:
                for f in sys.meta_path:
                    if f is self:
                        continue
                    try:
                        s = f.find_spec(name, path, target)
                    except Exception:
                        s = None
                    if s is not None:
                        return None
            return importlib.machinery.ModuleSpec(name, _Loader(), is_package=True)

    finder = _Finder()
    sys.meta_path.insert(0, finder)
    sys.path.insert(0, str(src))
    try:
        for _ in range(30):
            try:
                from dreams.models.dreams.dreams import DreaMS as DreaMSModel
                break
            except ModuleNotFoundError as e:
                root = str(e.name or "").split(".")[0]
                if not root or root.startswith("dreams") or root in stub_roots or root in ("torch", "numpy", "pandas"):
                    raise
                stub_roots.add(root)
                for m in [m for m in sys.modules if m == "dreams" or m.startswith("dreams.")]:
                    del sys.modules[m]
        allowed = []
        for _ in range(40):
            try:
                with torch.serialization.safe_globals(allowed):
                    ck = torch.load(ckpt, map_location="cpu", weights_only=True)
                break
            except pickle.UnpicklingError as e:
                m = re.search(r"GLOBAL ([\w\.]+)\.(\w+) was not an allowed global", str(e))
                if not m:
                    raise
                mod, name = m.group(1), m.group(2)
                if not (mod.startswith("dreams") or mod.startswith("msml.") or mod in ("argparse", "pathlib", "collections")
                        or mod.startswith("numpy") or mod.startswith("torch")):
                    raise RuntimeError("refusing to unpickle " + mod + "." + name)
                real = "dreams." + mod[len("msml."):] if mod.startswith("msml.") else mod
                obj, full = getattr(importlib.import_module(real), name), mod + "." + name
                if any(isinstance(a, tuple) and a[1] == full for a in allowed):
                    raise RuntimeError("allow-list had no effect for " + full)
                allowed.append((obj, full))
        else:
            raise RuntimeError("too many globals")
        model = DreaMSModel(**ck["hyper_parameters"])
        miss, unexp = model.load_state_dict(ck["state_dict"], strict=False)
        if miss:
            raise RuntimeError("DreaMS state_dict missing keys: %s" % miss[:5])
        for attr in ("ff_out", "mz_masking_loss", "ro_out"):
            if hasattr(model, attr):
                delattr(model, attr)
        del ck
        return model
    finally:
        if finder in sys.meta_path:
            sys.meta_path.remove(finder)


def dbx_prep(mz, it, prec, n_peaks=100, prec_int=1.1):
    import numpy as np
    mz = np.asarray(mz, np.float64); it = np.asarray(it, np.float64)
    ok = (mz > 0) & (it > 0) & np.isfinite(mz) & np.isfinite(it)
    mz, it = mz[ok], it[ok]
    out = np.zeros((n_peaks + 1, 2), np.float32)
    out[0] = (prec, prec_int)
    if len(mz):
        if len(mz) > n_peaks:
            keep = np.sort(np.argsort(it)[-n_peaks:]); mz, it = mz[keep], it[keep]
        o = np.argsort(mz); mz, it = mz[o], it[o]
        out[1:1 + len(mz), 0] = mz; out[1:1 + len(mz), 1] = it / it.max()
    return out


def dbx_reorder(cands, ev, lam=_DBX_LAM, gamma=_DBX_GAMMA):
    """ev: evidence per candidate (0 = none). Rank 1 fixed; ranks 2.. stable-sorted by -gamma ln(rank) + lam*ev."""
    import math
    if len(cands) < 3:
        return list(cands)
    rest = sorted(range(1, len(cands)), key=lambda i: (-(-gamma * math.log(i + 1) + lam * ev[i]), i))
    return [cands[0]] + [cands[i] for i in rest]


def dbx_scores(work, inp, test_path, deadline):
    """Returns ({molecule_id: {ik14: sim}}, info)."""
    import time, numpy as np, pandas as pd, torch
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog("rdApp.*")
    db1 = dbx_find_db1(inp)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    backbone, head, how = dbx_load_model(db1, dev)
    meta = pd.read_parquet(db1 / "db1_ref_meta.parquet", columns=["key", "mode"])
    ref = np.load(db1 / "db1_ref_head256.npy", mmap_mode="r")
    by_key = {}
    for i, (k, m) in enumerate(zip(meta["key"].values, meta["mode"].values)):
        by_key.setdefault((k, int(m)), []).append(i)
    te = pd.read_parquet(test_path, columns=["molecule_id", "ionization_mode", "precursor_mz", "ms2_mzs",
                                             "ms2_normalized_intensities"])
    specs = np.stack([dbx_prep(a, b, p) for a, b, p in zip(te.ms2_mzs, te.ms2_normalized_intensities, te.precursor_mz)])
    embs = []
    with torch.inference_mode():
        for i in range(0, len(specs), 256):
            x = torch.from_numpy(specs[i:i + 256]).to(dev)
            z = backbone(x)
            h = head.net(z) + head.skip(z)
            embs.append(torch.nn.functional.normalize(h, dim=-1).float().cpu().numpy())
    Q = np.concatenate(embs)
    te["_mode"] = [1 if "pos" in str(m).lower() else -1 for m in te.ionization_mode]
    q_by_mol = {}
    for j, (mid, md) in enumerate(zip(te.molecule_id.astype(str), te["_mode"])):
        q_by_mol.setdefault(mid, []).append((j, md))
    info = dict(how=how, refs=int(len(meta)), test_spectra=int(len(te)), molecules=len(q_by_mol))
    return Q, q_by_mol, by_key, ref, info


def dbx_run(work, inp, pipeline_done, enabled=True, cap_s=_DBX_CAP_S):
    import csv, io, json, os, time, uuid
    import numpy as np
    from pathlib import Path
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog("rdApp.*")
    started = time.monotonic()
    audit = dict(version=_DBX_VERSION, status="started", lam=_DBX_LAM, tau=_DBX_TAU, gamma=_DBX_GAMMA)
    target = Path(work) / "submission.csv"
    try:
        if not enabled:
            audit["status"] = "disabled"
        else:
            deadline = started + float(cap_s)
            test_path = sorted(Path(inp).rglob("test.parquet"), key=lambda p: ("mass-spectra" not in str(p).lower(), len(str(p))))[0]
            Q, q_by_mol, by_key, ref, info = dbx_scores(work, inp, test_path, deadline)
            audit.update(info)
            before = target.read_bytes()
            rows = list(csv.reader(io.StringIO(before.decode("utf-8"), newline="")))
            if not rows or rows[0] != ["molecule_id", "smiles"]:
                raise ValueError("invalid submission header")
            lists = {r[0]: r[1].split(";") for r in rows[1:]}
            kc = {}
            def key(s):
                if s not in kc:
                    try:
                        m = Chem.MolFromSmiles(s); kc[s] = Chem.MolToInchiKey(m)[:14] if m is not None else None
                    except Exception:
                        kc[s] = None
                return kc[s]
            output, n_ev, sims_all = {}, 0, []
            for mid, cands in lists.items():
                if time.monotonic() > deadline:
                    raise TimeoutError("DBX budget exhausted")
                qs = q_by_mol.get(mid, [])
                ev = []
                for s in cands:
                    k = key(s); best = None
                    for j, md in qs:
                        idx = by_key.get((k, md))
                        if idx:
                            v = float(np.max(np.asarray(ref[idx], np.float32) @ Q[j]))
                            best = v if best is None else max(best, v)
                    if best is None:
                        ev.append(0.0)
                    else:
                        n_ev += 1; sims_all.append(best)
                        ev.append(max(-_DBX_CLIP, min(_DBX_CLIP, best - _DBX_TAU)))
                output[mid] = dbx_reorder(cands, ev)
            changed = sum(output[m] != lists[m] for m in lists)
            audit.update(molecules_scored=len(lists), candidates_with_refs=n_ev, changed_lists=changed,
                         top1_changed=sum(output[m][0] != lists[m][0] for m in lists),
                         sim_quantiles=[round(float(x), 3) for x in np.quantile(sims_all, [0.1, 0.5, 0.9])] if sims_all else None)
            if not pipeline_done:
                audit["status"] = "commit dry run: submission.csv not touched"
            elif changed:
                stream = io.StringIO(newline="")
                w = csv.writer(stream, lineterminator="\n"); w.writerow(["molecule_id", "smiles"])
                w.writerows((m, ";".join(output[m])) for m in lists)
                after = stream.getvalue().encode("utf-8")
                check = {r[0]: r[1].split(";") for r in list(csv.reader(io.StringIO(after.decode("utf-8"), newline="")))[1:]}
                if list(check) != list(lists) or any(sorted(check[m]) != sorted(lists[m]) or check[m][0] != lists[m][0] for m in lists):
                    raise ValueError("permutation / rank-1 check failed")
                if target.read_bytes() != before:
                    raise RuntimeError("submission changed concurrently")
                (Path(work) / "submission_pre_dbx.csv").write_bytes(before)
                tmp = target.with_name("submission.csv.dbx_" + uuid.uuid4().hex)
                with tmp.open("xb") as h:
                    h.write(after); h.flush(); os.fsync(h.fileno())
                os.replace(tmp, target)
                audit["status"] = "applied"
            else:
                audit["status"] = "applied (no change)"
    except Exception as error:
        audit.update(status="failed closed: original bytes kept", exception=repr(error)[:500])
    audit["elapsed_s"] = round(time.monotonic() - started, 1)
    try:
        (Path(work) / "dbx_audit.json").write_text(json.dumps(audit, indent=2, default=str) + "\n")
    except Exception:
        pass
    return audit


if "ROOT" in globals():
    import time as _dbx_t, json as _dbx_json
    assert dbx_reorder(list("abcd"), [0.3, -0.3, 0, 0]) == list("acdb")      # rank 1 fixed; a refuted rank 2 drops
    assert dbx_reorder(list("abcd"), [0, 0, 0, 0.3]) == list("adbc")        # a strong match at rank 4 rises to rank 2
    _dbx_left = 8.85 * 3600 - (_dbx_t.time() - float(globals().get("NB_T0", _dbx_t.time())))
    if _dbx_left < 300:
        print("[dbx] skipped: session time guard, %.0f s left" % _dbx_left, flush=True)
    else:
        _dbx_audit = dbx_run(str(ROOT), str(INPUT), bool(globals().get("PIPELINE_DONE")), enabled=_DBX_ON,
                             cap_s=min(_DBX_CAP_S, _dbx_left - 180))
        print("[dbx]", _dbx_json.dumps(_dbx_audit), flush=True)
