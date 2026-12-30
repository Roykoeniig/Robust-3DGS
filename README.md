# Robust 3D Gaussian Splatting under mobile sensing errors

[中文说明](README.zh.md) · [Test results](wp4_final_results/README.md) · [Ablations](wp4_final_results/APPENDIX.md) · [Reproduction guide](REPRODUCING.md) · [Original experiment notes](https://github.com/Roykoeniig/Robust-3DGS/blob/1ae9013a2ee1028f3b51aa2e27473990dfc87f4e/README.md)

A map can render a sharp image from the wrong camera position. This VAMR project measures how camera pose errors and image degradation affect 3D Gaussian Splatting (3DGS) and tests whether correcting the trajectory **before training** improves rendering from known viewpoints.

![A desk view and enlarged crops comparing the camera image, Frozen, Method A, ORB-SLAM3 and Method B](report_wp4/figures/wp4_examples_final.png)

*One view from TUM RGB-D fr1/desk. The crosshairs mark the same pixel in each crop. Compare the position of the red object as well as its sharpness. The scores in the image refer to this view only.*

## What changed after pose correction?

**Frozen** trains with the supplied poses. **Method A** adjusts them during training. **Method B** (`b6`) uses RGB-D matches to estimate corrections and checks them against revisits to the same place that were left out of the fit. If the revisits provide too little evidence, it keeps the input poses. The resulting poses stay fixed during training.

| Training input | Desk · Frozen → B | Office · Frozen → B | Paired gain · desk / office |
|---|---:|---:|---:|
| Clean | 22.10 → 22.10 | 23.65 → 23.65 | 0.00 / 0.00 |
| Rotation jitter L5 | 12.82 → 16.26 | 14.32 → 19.86 | +3.33 / +5.29 |
| Translation jitter L5 | 15.34 → 18.62 | 15.03 → 19.25 | +3.28 / +4.51 |
| Mixed jitter L5 | 11.79 → 15.97 | 13.38 → 17.50 | +3.97 / +4.43 |
| Yaw drift L5 | 13.48 → 21.27 | 13.84 → 21.73 | +7.78 / +7.91 |
| Translation drift L5 | 12.09 → 17.88 | 12.91 → 18.90 | +5.65 / +5.88 |

**Test PSNR in dB** (higher is better), rendered at the supplied test poses without alignment. Desk and office refer to TUM `fr1/desk` and `fr3/long_office_household`. L5 is a high perturbation level. Each score is the median of seeds 4, 5 and 6. Gains are computed within each seed before taking the median, so they can differ from subtracting the displayed columns.

[Median scores](wp4_final_results/scores_median.csv) · [Individual seeds](wp4_final_results/scores_per_seed.csv) · [Timings](wp4_final_results/times_s.csv) · [Method diagram](report_wp4/figures/wp4_pipeline_final.png)

**Limits.** These results cover two TUM scenes. Method B left isolated scale drift unchanged. Refining each evaluation pose before scoring changes the ranking in favour of some Method A variants. The [appendix](wp4_final_results/APPENDIX.md) separates these tests, and the [validation decisions](experiments/wp4-v4-pilot/MAIN_TEXT_VERDICTS.md) can be compared with the [held-out results](experiments/wp4-v4-pilot/MAIN_TEXT_TEST_SCORES.md).

## Experiment guide

| Stage | Question | Code and evidence |
|---|---|---|
| Reproduction | How do two implementations compare on the same truck views? | [Official 3DGS](experiments/3dgs-reproduce/README.md) · [Nerfstudio](experiments/nerfstudio-reproduce/README.md) |
| WP1 · Baseline | What does sensor depth add to an RGB map? | [Setup](experiments/wp1-tum-baseline/README.md) · [TUM results](experiments/wp1-tum-baseline/docs/results.md) |
| WP2 · Perturbations | When do pose and image errors degrade the map? | [Pilot](experiments/wp2-pose-jitter/README.md) · [TUM study](experiments/wp2-v2-degradations/README.md) · [Replica](experiments/wp2-replica/README.md) |
| WP3 · Failure analysis | Which failures persist across scenes and scoring rules? | [TUM measurements](experiments/wp2-v2-degradations/docs/results.md) · [Limitations](experiments/wp2-v2-degradations/docs/discussion.md) · [Replica measurements](experiments/wp2-replica/docs/results.md) |
| WP4 · Earlier rounds | How much gain comes from alignment and exposure? | [1 · Joint correction](experiments/wp4-correction/README.md) · [2 · Pose refinement](experiments/wp4-v2-pose/README.md) · [3 · Direct rendering](experiments/wp4-v3-direct/README.md) |
| WP4 · Final study | When should the system keep the supplied poses? | [4 · Experiment](experiments/wp4-v4-pilot/README.md) · [Correction](experiments/wp4-v4-pilot/scripts/real_errors_v6.py) · [Decision rule](experiments/wp4-v4-pilot/scripts/heldout_decide.py) |

WP3 uses the WP2 run records. The [report figures](report_wp4/figures/), [literature reviews](reports/), [research notes](research_notes/) and [offline websites](sites/) retain their original paths. For the main and appendix results use the **29 December 2026** [report tables](wp4_final_results/), which supersede interim drift and ORB-SLAM3 scores in the historical notes.

## Check the archive

From a clone, run the following with Python 3.10 or newer. The default check uses the standard library and a temporary directory.

```bash
python3 verify_results.py
```

The check covers WP1–WP2 table lines, eight WP4 code manifests and regeneration of the WP4 report tables from the recorded scores. With NumPy installed, `python3 verify_results.py --views` also checks the archived WP4 validation views and trajectories. **452 of 1,021 validation runs** have the necessary records. The [guide](REPRODUCING.md) describes the coverage and GPU requirements.

## Source history and credits

This repository keeps both original histories on one line of development. [Towards-Robuster-3DGS/scripts-and-results](https://github.com/Towards-Robuster-3DGS/scripts-and-results/commit/781c14fa8adad1b22e126b6d8358bfc60f257830) ends at `781c14f`, an ancestor of [TCZ1007/tcz-scripts-and-results-wp4](https://github.com/TCZ1007/tcz-scripts-and-results-wp4/commit/1ae9013a2ee1028f3b51aa2e27473990dfc87f4e) at `1ae9013`. All 246 original commits and their authors are retained. See [data and software credits](REPRODUCING.md#data-and-software-credits) before reusing assets.
