# XR5 eligibility audit (12-11, CPU only, interim)

Scope: experiment/XR5.ipynb (LB 0.532, ref 59632576) and its 22 dataset sources plus 1 kernel source (experiment/sources_XR5.json).
Method: Kaggle API metadata and file lists for every source (work/elig/sources_meta.json); the whole notebook expanded to text,
including the lzma/zlib-embedded code (work/elig/xr5_fulltext.txt); every file name of every source searched in that text.

Host rules used (from research_notes/CASMI26 path past 0554/kaggle_intel_and_our_history.md, discussion links there):
public checkpoints are allowed if their training code and permitted data are available; intermediate artifacts without
generation code are "at your own risk"; NIST is not permitted; NC licences are allowed; ICEBERG/GLACIER, MassSpecGym,
GNPS-NIST14-MATCHES allowed; one disqualified final does not disqualify the other.

## Known risky artifacts: absent from XR5
analog_ranker3 (replaced by our R4 since XR4), bgunshui scorer-v2 (removed in XR5), megayak simulated ranker rows,
fpnet_full1, prvsiyan rank_train.npz, cosmorin neon checkpoints: 0 references in the expanded XR5 text.

## Artifacts XR5 loads

| Source | What XR5 uses | Licence | Training / build code | Verdict |
|---|---|---|---|---|
| sanpier/casmi-spectrum-model-v1 | final_model.pt, model.py, features.py | Apache-2.0 | train.py, prepare.py in dataset | OK |
| popwenman/casmi26-scorer-train-v80 (kernel) | v80 final_model.pt | kernel = training run | public kernel, sanpier kit, epochs 80 | OK |
| ishankarnick/casmi-scorer-x1full | final_model.pt, config_used.json | CC BY-NC-SA | trained with sanpier kit; bgunshui's training notebook since removed; config + history in dataset | LOW-MEDIUM: reproducible with the Apache kit + config_used.json |
| jnliang/casmi26-scorer-v7-xinst | v7_g_xinst_final/final_model.pt | CC0 | kit = architecture only (inherits v6 kits); no training loop, no description, no public training notebook among jnliang's 27 kernels | MEDIUM |
| jnliang/casmi26-scorer-v10-fwdfrag, -v9-fwdfrag, -v7-crossphys, -v11-isomercross | final/best .pt (C2 6P fusion + rank-1 swap) | CC0 | kits hold the model, the loss and a one-batch forward/backward self-test; no optimiser, data loader, epochs or training config; v11 docstring says trained on competition train.parquet only | MEDIUM |
| ahmedberatozer/casmi26-iceberg, -glacier | ms-pred checkpoints, runner code | other | ms-pred upstream; host allows ICEBERG/GLACIER | OK (open NIST-CE question on 761105 applies to everyone) |
| dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets | casmi26-v3-models fpnet_0/1.pt, ranker_0.pkl, code; v2-pool; v4b code chem.py | CC BY-NC-SA (folders per SOURCE-LICENSES.md) | v3-models ships code/casmi/traindata.py, ranker.py; host permitted ahmedberatozer/casmi26-training-code | OK-LOW |
| dmitriigluzdov/casmi26-fold-safe-fpnet | fpnet_fold0.pt, fp_bits.npy | other | train_fpnet.py, train_fivefold.py, make_split.py | OK |
| taeyangg4/casmi26-fr3to25-clean | fr_model.pt | CC BY-NC-SA | fr_train_clean_v1.py + provenance | OK |
| taeyangg4/casmi26-extlib-gnps-full | ext_meta/mz/in | CC BY-NC-SA | BUILD.json, per-row source + licence; 117 GNPS-NIST14-MATCHES rows (allowed), no NIST library rows | OK |
| samartalwar/...massbankharmonized | spectra.parquet | CC BY-NC-SA | MassBank upstream; NC allowed by host | OK |
| ishankarnick/casmi26-vt0, -vtlp, -vtpid | vt_mass, vt_tfmask, vt_lp_e1, vt_pid | CC BY-NC-SA | ishankarnick/casmi26-vt-training-code (build_tier.py, lprior.py, make_e1.py, export_pid.py, logs) | OK |
| dmitriigluzdov NP knowledge table, NP panel benchmark, PubChem popularity prior | natural_products, lotus genus, panel_logits, pool_popularity, pubchemlite annotations | other | build_np.py, scripts/build_*.py, eval scripts | OK |
| sanpier/catalogue-experiment-saner | attached for the 0.531 lineage; no file of it found loaded | CC0 | learned.py, ranking.py | OK |
| metric/rdkit-2026-3-3-wheel | RDKit wheel | unknown (RDKit BSD) | n/a | OK |
| ours: R4 analog ranker (embedded, analog_ranker_r4.txt + r4_calib.json) | cell 32 | ours | training code in our repo (work/), not public | OK if we can hand it over; consider publishing |

## Open item
The five jnliang scorers are the only artifacts with no training code found. They sit in the public 0.524-0.532 lineage
(e160, sanpier 0.531, cosmorin 0.532) that most of the silver band uses. Whether the *_kit.py files contain the training
loop can only be settled by reading them (5 small .py files, ~150 KB), which needs a download.

If they were ruled ineligible, XR5 would lose the C2 6P fusion, the neural rank-1 swap and the v7-xinst ensemble member;
the public LB of such a variant has not been measured. Every public-lineage team would be hit the same way.

## Kit read (12-11, user-approved download of the 5 kit .py files to external/jnliang_kits/, read only, not executed)
All five kits define the model and (v9, v10, v11) the loss; their `__main__` blocks are synthetic one-batch self-tests.
No file has an optimiser, a data pipeline, epochs, hyper-parameters or a split. No NIST mention; v11 says it was trained
on train.parquet only. So the "training code" is partial: architecture + loss are public, the training loop and config are not.
Host rule: "released checkpoints are allowed if their training code and permitted data are available". Verdict MEDIUM:
a reviewer could accept architecture + loss as reproducible, or reject the checkpoints. The same risk sits under every
public-lineage 0.524-0.532 notebook (e160, sanpier 0.531, cosmorin 0.532).

## Hedge
All our 0.525+ candidates (XR5, XR4, XK3, XK5, XR5N, XR5N-J, X531, J1) carry the jnliang scorers, so their eligibility
risk is perfectly correlated. Our best scored jnliang-free run is S3 (C1 + own R4, LB 0.520, ref 59354822), but it loads
bgunshui/casmi26-scorer-v2-model (licence "unknown", no description, training notebook removed). A clean hedge would be
S3 with scorer-v2 removed (the same edit as XR4 -> XR5); not built or scored yet.

## S3C (12-11)
Built: experiment/S3C.ipynb = S3 with scorer-v2 removed (work/xr5/build_xr5.py) + XR5's fast-commit cell (work/s3c/add_fastcommit.py);
sources experiment/sources_S3C.json (15 datasets, no bgunshui/jnliang/cosmorin/ahmedberatozer ICE-GL datasets).
Kaggle CPU smoke hosen42/casmi26-s3c-smoke PASS: model discovery v80 then x1full; VT glob -> x1full; no forbidden inputs.
Inventory vs XR5: no external artifact beyond XR5's audited set; extra names are runtime outputs; large blobs = public 0.464
baseline notebook + VT channel code; AS355 = GL input policy in code.
GPT review (ChatGPT project "Enveda CASMI 2026", chat "Eligibility Hedge Review", brief work/s3c/gpt_brief.md): AGREE to run +
submit S3C once; finals XR5 + S3C. GPT rates the jnliang risk MEDIUM-HIGH; x1full is a shared residual risk (both finals);
S3C is "lower-risk, not certified". GPT decision bands (its own heuristics): >=0.520 accept hedge; 0.515-0.519 keep if eligible;
<0.510 check for broken inference.
Pushed hosen42/casmi26-s3c v1 at 10:00 local 12-11 (work/s3c/run_s3c.sh).
Commit done 10:04; validated (400 rows, 25/25); submitted ref 59684297. Public LB score (17:05 local 12-11): **0.521**
(same as S3 0.520 / C1 0.521 band; GPT accept-hedge band). Finals plan: XR5 (0.532) + S3C (0.521).

## Update 12-11 evening: jnliang training code IS public (found via forum disclosures)
`jnliang/casmi26-scorers-training-code` (Kaggle dataset, CC0, last updated 2026-12-08, 32 files, 1.36 MB): original training scripts
for V7 XInst (G/X), V7 CrossPhys, V9 FwdFrag, V10 FwdFrag, V11 IsomerCross, data prep scripts, model kits, `checkpoint_configs.json`
(sha256, epoch, seed, cfg of all 12 published .pt), reproduction commands, and the held-out split CSVs (`timnp_cv500_inchikey14.csv`,
`val1000_inchikey14.csv`, `cv_excluded_train_inchikey14.csv`). README (saved: work/elig/jnliang_training_code_README.md): spectra come
only from `train.parquet`; the `pool_meta` structures (train + COCONUT) are decoys / hard negatives only (SMILES, no external spectra).
My morning audit read only the 5 kit files in the checkpoint datasets and missed this dataset.
Effect: the jnliang scorers now meet the host wording "training code and permitted data are available" -> risk for XR5 drops from
MEDIUM(-HIGH) to LOW-MEDIUM (not yet done: read the scripts, compare checkpoint sha256 with `checkpoint_configs.json`).
Also: each checkpoint dataset ships Stage-1 CV checkpoints (`best_validation_*`) that never saw TimNP-CV-500 (500 Enveda timsTOF NPs)
or val1000 -> a leak-free offline test bed for rank-1 swap rules now exists.
Still open: `bgunshui/casmi26-scorer-train-public` (training notebook named in two disclosures for scorer-v2 / x1full architecture)
returns 403 for us (private or removed).
