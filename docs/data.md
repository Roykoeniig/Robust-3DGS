# Data preparation and training

[Project](../README.md) · [Experiment index](../experiments/README.md) · [Reproducing the numbers](reproduction.md)

For a first run, use [the CPU example](../demo.py). The steps below describe how to work with RGB-D sequences, which supply a colour image and a distance measurement for each pixel. Full datasets and trained checkpoints are external to the repository.

## Choose a sequence

| Benchmark | Role | Preparation and protocol |
|---|---|---|
| [TUM RGB-D](https://cvg.cit.tum.de/data/datasets/rgbd-dataset) | `fr1/desk` and `fr3/long_office_household` for the main perturbation and correction experiments | [Data and split](../experiments/wp2-v2-degradations/docs/data.md) · [Preprocessing](../experiments/wp2-v2-degradations/scripts/s03_10_prepare_scene.py) |
| Replica | `room0` and `office0` for a synthetic check of degradation sensitivity | [Source and terms](../experiments/wp2-replica/docs/data.md) · [Adapter](../experiments/wp2-replica/scripts/s03_10_prepare_replica.py) |
| Tanks and Temples | `truck` for the initial implementation comparison | [Official 3DGS setup](../experiments/3dgs-reproduce/README.md) · [Nerfstudio setup](../experiments/nerfstudio-reproduce/README.md) |

Keep the archive's split files. The main TUM experiment uses 215 training, 36 validation and 36 test views on desk, and 186, 31 and 32 respectively on office. The desk images are undistorted. TUM depth samples have 5,000 units per metre. The [protocol](../robust3dgs/v3/proto.py) specifies camera conventions and expected counts. Read [data credits](reproduction.md#data-and-software-credits) before redistribution.

## Run the mapping stages

The four commands below print the interfaces from the repository root. They can be inspected with the CPU dependencies. Real runs require the prepared frame pool, scene manifests, appropriate cameras, caches and the original GPU software stack.

```bash
python -m robust3dgs.v3.package --help
python -m robust3dgs.v3.psolve solve --help
python -m robust3dgs.v3.train_v3 --help
python -m robust3dgs.v3.score_v3 run --help
```

1. **Prepare inputs.** Follow the [TUM workflow](../experiments/wp2-v2-degradations/README.md) and the [condition generator](../experiments/wp2-v2-degradations/scripts/s03_60_make_condition.py). Keep the reference poses and evaluation views outside the optimiser. [Package creation](../robust3dgs/v3/package.py) stores the training poses in `X.npz`.
2. **Estimate poses.** For Method B, compute neighbouring matches and loop matches, then choose `--mode b6` in [psolve](../robust3dgs/v3/psolve.py). [The solver](../robust3dgs/v4p/solve_v4p.py) writes `Y.npz` and the corresponding point cloud. Use the `ypkg` step to package the corrected trajectory.
3. **Train.** [Method settings](../configs/wp4v3/methods.yaml) connect `frozen` and `nf` to the original pose package, and `b6` to the corrected one. Compare the same scene, perturbation and seed. The main experiments use 30,000 iterations. See the [experiment specification](../experiments/wp4-v4-pilot/code/v23_spec.py) and [runner](../experiments/wp4-v4-pilot/code/final_v23.py).
4. **Evaluate.** The main comparison renders at supplied evaluation poses. Keep per-view pose refinement separate. The [final scorer](../experiments/wp4-v4-pilot/code/score_v23.py) combines pose, rendering and exposure results. The [report generator](../results/make_final_results.py) reads the resulting summaries.

## Prepare the training environment

The original WP2 lock records Python 3.8.20. The top-level Python package requires 3.10 or newer. Use the [historical WP2 environment](../experiments/wp2-v2-degradations/docs/environment.md) for those runs and a separate environment for WP4. The [round 4 environment](../experiments/wp4-v4-pilot/code/overlay/formal_v4p/env.sh) assumes Python 3.11, CUDA, Nerfstudio, a built gsplat extension and Linux or WSL. For an existing compatible environment with all dependencies installed, the Nerfstudio plug-in can be registered with `python -m pip install --no-deps -e .`.

The GPU runner expects a directory containing the generator, code, environment settings and a manifest. From a clean Linux checkout, choose a new directory outside the repository. The [assembly script](../scripts/prepare_bundle.sh) checks the original base against its manifest, applies the archived updates and writes a read-only bundle. It refuses to overwrite an existing directory.

```bash
bundle="$HOME/wp4v4p/code/wp4v4p_bundle_release"
bash scripts/prepare_bundle.sh "$bundle"
(cd "$bundle" && sha256sum --check --quiet MANIFEST.sha256)
```

Review the paths in `formal_v4p/env.sh` before sourcing it. The original jobs use specific locations for the frame pool, packages, caches, output directories and Conda environment. Run the historical modules from `$bundle/Towards_Robuster_3DGS` with the correct paths set for the machine. See the [training notes](../experiments/wp2-v2-degradations/docs/training.md) and [WP4 rules](../experiments/wp4-v4-pilot/FROZEN_RULES_v4_pose.md) for the isolation and evaluation requirements. Preparing a bundle does not install the GPU stack or download the datasets.
