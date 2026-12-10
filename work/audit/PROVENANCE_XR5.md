# XR5 provenance (checked 2026-12-10 through the Kaggle API; code existence was checked, nothing was retrained)
| Part of XR5 | Asset | Training / build code | Open point |
|---|---|---|---|
| Analog ranker | ours, R4 | work/analog_r4/train_r4.py (Kaggle run casmi26-r4-analog-full) | score calibration table was fitted to the old ranker's scale |
| Forward scorers V7, V9, V10, V11 | jnliang/casmi26-scorer-* | jnliang/casmi26-scorers-training-code (CC0, 2026-12-08) | none found |
| Virtual products vt0, vtlp, vtpid | ishankarnick | ishankarnick/casmi26-vt-training-code (MIT) | none found |
| VT scorer x1full | ishankarnick/casmi-scorer-x1full | sanpier kit (Apache-2.0) + shipped config | author's own run notebook not public |
| Scorer v1 / v80 | sanpier / popwenman | train.py / public notebook | none found |
| FPNet, rankers v3, v4b, full1 | via dmitriigluzdov v4g assets | ahmedberatozer/casmi26-training-code (MIT) | author lists unlogged seeds and commands |
| Engine-2 fingerprint models, ranker rows | prvsiyan | public GitHub sources | historical input versions not kept |
| Simulated ranker rows | megayak/casmi26-simulated-ranker-rows (CC0) | no generator found | weakest item left |
| ICEBERG, GLACIER | ms-pred, MIT | upstream | trained on MassSpecGym |
Removed on purpose: analog_ranker3 (code in an inaccessible dataset), bgunshui scorer-v2 (licence unknown).
Host, 2026-12-07 (topic 762314): no per-asset approval; code and permitted data must reproduce the result within a reasonable delta.
