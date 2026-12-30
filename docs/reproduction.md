# Reproducing the results

[Overview](../README.md) · [中文说明](README.zh.md) · [Verification script](../scripts/verify_results.py)

## Run the code

The top-level [Python package](../robust3dgs/) combines the [round 3 base](../experiments/wp4-v3-direct/code/wp4v3_bundle_20261216d/Towards_Robuster_3DGS/) with the [round 4 updates](../experiments/wp4-v4-pilot/code/overlay/Towards_Robuster_3DGS/). The [method configuration](../configs/wp4v3/methods.yaml) uses `b6` for Method B. Historical bundles stay in the experiment folders with their checksums. The release code closes trajectory files after reading them.

Run these commands at the repository root on Linux with Python 3.10 or newer. The demo and unit tests use synthetic data. No GPU or dataset download is needed.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export OPENBLAS_NUM_THREADS=1
python demo.py --output trajectory.csv
python -m unittest discover -s tests
```

The optional CSV has 60 rows for each of two cases. Coordinates are in metres and errors printed by the demo are in centimetres. The 62 tests include deliberate invalid inputs to the experiment access checker. Its expected refusal messages can precede a successful `OK`.

## Check a clone on CPU

Run these commands from the root of a full checkout with Python 3.10 or later. A Linux checkout with original line endings is recommended for byte comparisons.

```bash
python3 scripts/verify_results.py
```

No external packages, datasets or GPU are needed for this command. It checks the following evidence and exits with an error on a mismatch.

| Evidence | Check at the imported revision |
|---|---|
| WP1 and WP2 | Six table generators emit 930 Markdown lines starting with a vertical bar, including headers and separators. Each line occurs in its experiment's results document. |
| WP4 source bundles | Eight SHA-256 manifests cover 977 entries across four rounds. Some files recur in multiple bundles. |
| WP4 main and appendix | Both generators run in a temporary folder. The two Markdown documents and five CSV files match the stored files byte for byte. Four figures are copied and checked against their report versions. |

To include **archived validation views and pose errors**, run the following after activating the environment above.

```bash
python scripts/verify_results.py --views
```

The optional check uses the [original metric functions and tolerances](../experiments/wp4-v4-pilot/code/checks/check_collected_v23.py). It compares PSNR, SSIM, LPIPS, depth MAE, camera centre RMSE, aligned trajectory error and rotation RMS error.

**Coverage at import.** The [validation summary](../experiments/wp4-v4-pilot/outputs/final_v23/final_v23.json) has 1,386 entries from 1,021 distinct training runs. Several configurations reuse a trained map. The archived [run directories](../experiments/wp4-v4-pilot/outputs/final_v23/runs/) cover 609 entries from 452 runs. All seven metrics agree within the original tolerances for this subset. The remaining 777 entries require 569 additional run directories. The original full checker expects those files and stops when they are missing. The [test summary](../experiments/wp4-v4-pilot/outputs/final_v23/final_v23_test.json) supports rebuilding the published tables. The archive lacks per-view test records for this check.

## Trace a result

1. In the [main median table](../results/scores_median.csv), filter `split=test`, `condition=yaw5`, `method=Method B` and `scene=desk`. The reported PSNR is 21.2694 dB.
2. In the [per-seed table](../results/scores_per_seed.csv), compare Method B with Frozen separately for seeds 4, 5 and 6. Their median paired gain is about 7.78 dB. Use unrounded source values for exact reproduction.
3. The [main generator](../results/make_final_results.py) obtains these results from keys such as `yaw5|b6|fr1|4` in the test summary. It also loads ORB-SLAM3 comparison records from [diagnostics](../experiments/wp4-v4-pilot/outputs/diagnostics/).
4. The [appendix generator](../results/make_appendix_results.py) adds variants and ablations. Some rows appear in both exports. Keep the two tables separate when counting trials. Empty cells denote unrecorded measurements.

To regenerate the documents **in place** on a disposable checkout, use the following commands. They overwrite the tracked exports. The optional final command shows any changes.

```bash
python3 results/make_final_results.py
python3 results/make_appendix_results.py
git diff -- results
```

## Earlier experiments

The following additional CPU comparisons were run in a separate copy during consolidation. All 47 regenerated files matched their stored counterparts. The default check above omits these more extensive re-scoring steps.

| Stage | Entry point | Output compared |
|---|---|---|
| WP2 TUM | [s04_60_report.py](../experiments/wp2-v2-degradations/scripts/s04_60_report.py) | Validation and test for fr1 and fr3, 30 files |
| WP2 Replica | [s13_50_report_v2.py](../experiments/wp2-replica/scripts/s13_50_report_v2.py) | Test for room0 and office0, 14 files |
| WP4 round 1 | [analyze.py](../experiments/wp4-correction/code/wp4_bundle_20261212/formal/analyze.py) | 224 runs in 17 comparison cells, three files |

For exact legacy commands, figure generation and site builds, see the [original instructions at the imported revision](https://github.com/Roykoeniig/Robust-3DGS/blob/1ae9013a2ee1028f3b51aa2e27473990dfc87f4e/README.md#reproducing-without-a-gpu). Use a copy for commands that write output directories. For WP4 round 4, use the coverage information above.

## Training on GPU

Start with the [data preparation and training guide](data.md) for split definitions, entry points and the GPU environment.

Training was not repeated during consolidation. Full datasets, trained checkpoints, rendered test sequences and generated perturbations must be obtained or rebuilt separately. Some scripts retain absolute paths from the original GPU machines. Review the workspace settings and environment files before running them.

- Start with the [WP1 setup](../experiments/wp1-tum-baseline/README.md), [TUM environment](../experiments/wp2-v2-degradations/docs/environment.md) and [training protocol](../experiments/wp2-v2-degradations/docs/training.md). The main experiments use Nerfstudio 1.1.5 with Splatfacto. Check each experiment's `logs/env/` for the original package versions where available.
- Use the [TUM data protocol](../experiments/wp2-v2-degradations/docs/data.md) and [Replica adapter](../experiments/wp2-replica/docs/data.md) to reproduce the splits, normalisation and degradations. Keep training, validation and test views separate.
- Follow the [round 4 rules](../experiments/wp4-v4-pilot/FROZEN_RULES_v4_pose.md), [run specifications](../experiments/wp4-v4-pilot/code/v23_spec.py) and [experiment log](../experiments/wp4-v4-pilot/EXPERIMENTS.md). The main tables use `b6`. Older `e1h` drift estimates are retained for ablations. Rule 23.46 describes follow-up Method A drift runs and is outside the 29 December exports.
- To browse the earlier presentations offline, open [technical site](sites/technical-site/index.html), [project summary](sites/report-site/index.html) or [WP4 rounds 1–3](sites/wp4-report-site/index.html) from a local checkout. Their historical summaries predate the final tables.

## Data and software credits

- The project uses [Graphdeco 3DGS](https://github.com/graphdeco-inria/gaussian-splatting) under its own research terms, together with [Nerfstudio](https://github.com/nerfstudio-project/nerfstudio) and [gsplat](https://github.com/nerfstudio-project/gsplat). See the upstream projects for their respective licences.
- TUM RGB-D benchmark, Sturm et al., IROS 2012, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This archive includes selected training depths for the pose graph, with undistortion for fr1/desk, and example images in figures.
- Replica, Straub et al. (2019), rendered sequences distributed with NICE-SLAM, Zhu et al. (2022), following iMAP, Sucar et al. (2021). The [Replica data notes](../experiments/wp2-replica/docs/data.md) specify non-commercial research use. The truck reproduction uses Tanks and Temples under its own terms.
- Authors and source revisions are preserved in the Git history. This consolidation adds no blanket licence for the combined material.
