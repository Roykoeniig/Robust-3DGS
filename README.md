<div align="center">

# Towards Robust 3D Gaussian Splatting for Robotic Mapping

**[Rongshun Wang](https://github.com/Roykoeniig) · [Tiancheng Zheng](https://github.com/TCZ1007) · [Yiwei Wang](https://github.com/RyanYiwei)**

ETH Zürich · Vision Algorithms for Mobile Robotics · 2026

[Quick start](#quick-start) · [Method](#method) · [Results](#results) · [Data and training](docs/data.md) · [Citation](#citation) · [中文](docs/README.zh.md)

</div>

![Desk view under strong rotation jitter. The camera image and four renderings are shown above enlarged crops at the same pixel location.](assets/figures/wp4_examples_final.png)

*Where is the red object? The crosshairs mark the same pixel in every crop. A rendering can look sharp while the object is displaced. This [validation example](assets/data/renders_final/index.json) uses TUM fr1/desk, rotation jitter L5 and seed 6.*

## Overview

Robots use camera poses to place observations in a common map. When those poses are noisy, a 3D Gaussian Splatting model can produce convincing images from the wrong viewpoints. We study how errors in pose and image quality affect RGB-D mapping, then compare two ways to correct poses before evaluating the map at **fixed, held-out viewpoints**.

On the two TUM test sequences, correcting strong yaw drift before training improved PSNR by **7.78 dB on desk** and **7.91 dB on office** over training with fixed input poses. With clean inputs, the method left both trajectories unchanged.

## Quick start

Try the pose correction stage on CPU with Python 3.10 or newer. The example generates 60 camera poses and noisy relative measurements locally.

```bash
git clone --depth 1 https://github.com/Roykoeniig/Robust-3DGS.git
cd Robust-3DGS
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python demo.py --output trajectory.csv
```

In this **synthetic example**, the clean trajectory stays unchanged. With drift, the camera centre error drops from about 10.83 cm to 0.11 cm. The CSV contains reference, input and corrected positions in metres. The example does not train a Gaussian map.

For the RGB-D experiments, see [data preparation and training](docs/data.md). To check the published tables without training, run `python scripts/verify_results.py`.

## Method

![The two correction strategies share the same mapping pipeline. Method A updates poses during optimisation. Method B checks a geometric correction before training.](assets/figures/wp4_pipeline_final.png)

- **Frozen** keeps the supplied training poses fixed.
- **Method A** (`nf`) optimises poses together with the Gaussian map.
- **Method B** (`b6`) estimates a correction from neighbouring RGB-D frames and loop closures, which link frames that revisit the same place. It checks the correction on matches held out of the fit. With insufficient evidence, it keeps the input poses. The selected trajectory stays fixed during training.

[Solver](robust3dgs/v4p/solve_v4p.py) · [Pose correction](robust3dgs/v4p/real_errors_v6.py) · [Drift estimation](robust3dgs/v4p/drift_law.py) · [Method settings](configs/wp4v3/methods.yaml)

## Results

**Test PSNR in dB ↑** on TUM RGB-D. Each cell gives **desk / office** for `fr1/desk` and `fr3/long_office_household`. L5 denotes strong perturbations. The best score for each scene is in bold.

| Training input | Frozen | Method A | ORB-SLAM3 | Method B |
|:--|--:|--:|--:|--:|
| Clean | **22.10 / 23.65** | 16.82 / 18.59 | 15.45 / 20.30 | **22.10 / 23.65** |
| Rotation jitter L5 | 12.82 / 14.32 | 13.39 / 16.46 | 13.40 / **20.15** | **16.26** / 19.86 |
| Translation jitter L5 | 15.34 / 15.03 | 15.00 / 16.00 | 15.58 / 18.74 | **18.62 / 19.25** |
| Mixed jitter L5 | 11.79 / 13.38 | 13.14 / 14.29 | 15.22 / **18.65** | **15.97** / 17.50 |
| Yaw drift L5 | 13.48 / 13.84 | — | 15.04 / 21.34 | **21.27 / 21.73** |
| Translation drift L5 | 12.09 / 12.91 | — | 13.70 / **20.16** | **17.88** / 18.90 |

We report the median of seeds 4, 5 and 6. Paired gains are computed within each seed before taking the median. A dash means the main export has no score for that combination. ORB-SLAM3 supplies the trajectory for the external comparison.

**Limits.** ORB-SLAM3 gives higher office scores in three rows. Method B leaves isolated scale drift unchanged. Optimising each evaluation pose before scoring can also change the ranking. The [appendix](results/APPENDIX.md) reports these comparisons. Replica provides a separate sensitivity study.

[All scores](results/scores_median.csv) · [Individual seeds](results/scores_per_seed.csv) · [Ablations](results/appendix_scores_median.csv) · [Timings](results/times_s.csv) · [Validation curves](assets/figures/wp4_results_compact.png)

## Repository guide

| Directory | Contents |
|---|---|
| [robust3dgs](robust3dgs/) · [configs](configs/) | Mapping, pose correction, training and evaluation code with method settings |
| [scripts](scripts/) · [tests](tests/) | Bundle preparation, table verification and CPU regression tests |
| [results](results/) · [assets](assets/) | Main and appendix tables, figures and source renderings |
| [experiments](experiments/README.md) | The ten original experiment folders, from baseline reproduction to WP4 |
| [docs](docs/README.md) | Setup, reproduction instructions, technical notes and earlier presentations |

```bash
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests
python scripts/verify_results.py --views
```

The report tables can be regenerated from the stored scores. Per-view validation covers 452 of 1,021 training runs. See the [reproduction guide](docs/reproduction.md) for exact coverage, including the remaining 569 runs.

## Citation

Use the following entry to cite the **software and experiment archive**. GitHub citation metadata is available in [CITATION.cff](CITATION.cff).

```bibtex
@software{wang2026robust3dgs,
  author = {Wang, Rongshun and Zheng, Tiancheng and Wang, Yiwei},
  title  = {{Robust-3DGS}: Towards Robust {3D Gaussian Splatting} for Robotic Mapping},
  year   = {2026},
  url    = {https://github.com/Roykoeniig/Robust-3DGS}
}
```

## Acknowledgements

The course project report credits Rongshun Wang, Tiancheng Zheng, Yiwei Wang and Xiangtian Shi. The repository preserves the [original experiment history](experiments/README.md#provenance). The project builds on Graphdeco 3DGS, Nerfstudio, gsplat, ORB-SLAM3 and the TUM RGB-D, Replica and Tanks and Temples benchmarks. See [data and software credits](docs/reproduction.md#data-and-software-credits) and [image attribution](assets/README.md#credits) for terms and sources.
