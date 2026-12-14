# ICEBERG provenance and eligibility audit (12-14, read-only)

Scope: the timsTOF ICEBERG used by XT3 / XTU (dataset hjyact/casmi26-timstof-iceberg), and the MassSpecGym ICEBERG / GLACIER that every
XR5-lineage notebook (XF3, XFU, XT3, XTU) loads. No code was executed. No GPU job, no submission, no change to the final selections.

Evidence files in this folder:
- `ice_ft.py.txt`: ice_tree/kag/ice_ft.py downloaded from https://www.kaggle.com/datasets/hjyact/casmi26-timstof-iceberg with the user's yes; 7,556 bytes;
  sha256 6ce391caf59503f301005c844da6b463e8ee8d76f5716a1a8ee3b93fc496eb8e.
- `761105.json`, `745134.json`: forum threads as returned by the Kaggle API (GetForumTopicById), fetched 12-14.
- Dataset file list (148 files) and dataset descriptions were read through the Kaggle API (datasets/list, datasets/metadata).

## Findings

1. **Fine-tuning data and training sources.**
   - The dataset description says tims_ft3 / tims_ft2 are ICEBERG intensity models fine-tuned on the competition training spectra recorded on timsTOF instruments. The structures of the authors' validation rulers were removed first.
   - ice_ft.py is **scoring code, not the fine-tune**:
     - `ice_ft.py.txt` L1-4 (docstring): "ICEBERG matched-peak cosine with the timsTOF fine-tuned intensity model".
     - L12-93 define `score()`, which only predicts and compares spectra (`IM.predict_mol`, L34). It contains no optimiser and no training loop.
   - **Result:** permitted data (competition train) per the description, but the exact data selection is not verifiable.
2. **Base checkpoint.**
   - **hjyact:** `ice_ckpt/msg_all/gen/best.ckpt` is "ICEBERG fragment generator (MassSpecGym msg_all, unchanged)" (dataset description).
     - No version number or hash is published.
     - The starting checkpoint of the fine-tuned intensity model is not stated.
   - **ahmedberatozer/casmi26-iceberg:** "ICEBERG 2.1 (ms-pred, MassSpecGym msg_all checkpoint)".
   - **ahmedberatozer/casmi26-glacier:** "GLACIER (ms-pred, MassSpecGym checkpoint, MIT)".
   - Checkpoint files were not downloaded or opened. They are pickles, so loading them would mean executing untrusted code.
3. **NIST dependencies.**
   - ice_ft.py has no NIST reference.
   - Indirect dependency: the claim that MassSpecGym collision-energy labels were imputed with a NIST'20-trained ICEBERG. This was raised in 761105 and was not checked independently here. **The host answered it** (see 8).
   - The XR5 library overlay drops NIST rows: XF3 cell 18 (decoded block) L264-267, `EXTLIB_NIST_CLEAN`.
4. **Collision-energy labels.**
   - **At inference:** energies come from the query metadata, not from a model.
     - `_ces()` parses `collision_energy_orig`, with a default of 40 eV when the field is missing: ice_ft.py L10-11, read at L13, built at L18, used at L21 and L34 (`collision_eng=[ce]`).
   - **Fine-tune labels:** the competition train metadata (by the description). The fine-tune code is absent, so this is not verifiable.
   - **MassSpecGym base:** see 3 and 8.
5. **Training code completeness.**
   - The dataset (148 files) contains:
     - ms-pred source, MIT, including the generic `src/ms_pred/iceberg/train_inten.py` and `train_gen.py`;
     - `main/prep_spectra.py`;
     - scoring code (`kag/ice_ft.py`, `ice_rerank.py`, `ice_shim.py`, `run_ice.py`).
   - It has **no fine-tune script, configuration, hyper-parameters or ruler list** for tims_ft2 / tims_ft3.
   - The author's only public notebook is titled "Private Score : 0.939" (Kaggle API kernels list). It is not a fine-tune notebook.
   - **Result:** UNRESOLVED.
6. **Licences.**
   - hjyact dataset: MIT (API metadata). Its description: "Code and checkpoints: MIT. ICEBERG and ms-pred by Samuel Goldman et al. (MIT). Fine-tuning data: the competition training file (competition data terms apply)." The dataset ships the `ice_tree/sota/ms-pred/LICENSE` file.
   - ahmedberatozer iceberg / glacier: licence "other", with ms-pred MIT and a LICENSE-NOTICE.txt (descriptions).
   - **Result:** no licence conflict found.
7. **Leakage.**
   - No hidden-test label is used anywhere: ICE scores test spectra at inference only (`tice_block.py` L106-113).
   - The fine-tune may have seen cohort molecules that have timsTOF train spectra (177 of 516), so the cohort evidence is reported separately on no-tims molecules:
     - ICE pairwise accuracy: no-tims 0.862 vs tims 0.823.
     - XT3 cell ICE fires on no-tims molecules: 9 up / 1 down.
   - **Result:** no leakage found.
8. **Host ruling, 761105** (https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/761105).
   - Marie Killian, authorType HOST, 2026-11-23: "MassSpecGym-trained models, including the ICEBERG and GLACIER checkpoints, are allowed."
   - Our research note said this question was unanswered. That note was wrong.
   - Related host rulings:
     - 2026-11-22, 750330: "You may use a publicly shared checkpoint, but you remain responsible for ensuring that the training code and permitted data are available and that the model and final solution are reproducible".
     - 2026-11-11, 753662: "If we can't reproduce it because parts of the generating code is missing, the solution is open to being disqualified."
     - October, 745072: artifacts without training code were called "not eligible".
     - 748882: "One submission being disqualified does not automatically disqualify the other."
9. **XF3 and XFU also depend on MassSpecGym ICEBERG and GLACIER.**
   - The notebook loads the pinned frozen pipeline:
     - XF3 cell 8 (decoded block) L71-73 writes `frozen_0465.ipynb` from `FROZEN_B64` and checks sha256 d1e757c2b71b46e6e8a5777f14302a4737d0fdbcd56d8365093c039b93c5fd88.
     - L107 runs it.
   - In that frozen notebook, cell 41:
     - L59: `ICE_PKG = os.path.dirname(find('casmi26-iceberg/**/ice_runner.py'))`;
     - L116: `GL_PKG = os.path.dirname(find('casmi26-glacier/**/gl_runner.py'))`;
     - L9: `BASE_ICE = False` (base-list ICEBERG fusion off; the post-ranker isomer re-scoring stays on).
   - Data sources: `experiment/sources_XF3.json` L20-21 and `experiment/sources_XFU.json` L20-21.
   - The statement in our 11:30 report, "XFU has no ICE, so no NIST-CE risk", was wrong about the dependency. Under the 761105 host ruling, that dependency is allowed.

## Classification (ICEBERG / NIST / reproducibility axis)

| Candidate | ICEBERG dependencies | Class | Reason |
|---|---|---|---|
| XF3 | MassSpecGym ICEBERG 2.1 + GLACIER (frozen cell 41) | VERIFIED | allowed by the host (761105); no NIST data found |
| XFU | same as XF3 | VERIFIED | same |
| XT3 | same + hjyact tims_ft3 / tims_ft2 | UNRESOLVED | permitted data and MIT licence, but no fine-tune code is published (host rulings 750330 / 753662 / 745072) |
| XTU | same as XT3 | UNRESOLVED | same |
| XT3N, XTUN | same as XT3 | UNRESOLVED | same, and already rejected on evidence |

- No RULE VIOLATION was found.
- A pre-existing risk is shared by all candidates and is unchanged today: the XR5 neural scorer kits ship no optimiser or data loader (`work/elig/AUDIT.md` L23-24, MEDIUM).
- Selection logic: the host says one disqualified final does not disqualify the other (748882). With XF3 as pick 1, XT3 or XTU as pick 2 risks only the second pick. XFU is the VERIFIED alternative for pick 2.
