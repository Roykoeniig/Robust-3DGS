# Experiment index

[Project](../README.md) · [Setup](../docs/data.md) · [Final tables](../results/README.md) · [Reproduction](../docs/reproduction.md)

The ten directories below preserve the training and evaluation records. WP3 analyses the WP2 runs, so both stages use the same measurements.

| Stage | Question | Code and evidence |
|---|---|---|
| Reproduction | How do two implementations compare on the same truck views? | [Official 3DGS](3dgs-reproduce/README.md) · [Nerfstudio](nerfstudio-reproduce/README.md) |
| WP1 · Baseline | What does sensor depth add to an RGB map? | [Setup](wp1-tum-baseline/README.md) · [TUM results](wp1-tum-baseline/docs/results.md) |
| WP2 · Perturbations | When do pose and image errors degrade the map? | [Pilot](wp2-pose-jitter/README.md) · [TUM study](wp2-v2-degradations/README.md) · [Replica](wp2-replica/README.md) |
| WP3 · Failure analysis | Which failures persist across scenes and scoring rules? | [TUM measurements](wp2-v2-degradations/docs/results.md) · [Limitations](wp2-v2-degradations/docs/discussion.md) · [Replica measurements](wp2-replica/docs/results.md) |
| WP4 · Earlier rounds | How much gain comes from alignment and exposure? | [1 · Joint correction](wp4-correction/README.md) · [2 · Pose refinement](wp4-v2-pose/README.md) · [3 · Direct rendering](wp4-v3-direct/README.md) |
| WP4 · Final study | When should the system keep the supplied poses? | [4 · Experiment](wp4-v4-pilot/README.md) · [Correction](../robust3dgs/v4p/real_errors_v6.py) · [Decision rule](../robust3dgs/v4p/heldout_decide.py) |

## Choosing a score

The early rounds investigate whether allowing a map or each held-out view to move can mask a reconstruction error. The main round 4 results use supplied camera poses without alignment. For final drift numbers and ORB-SLAM3 placement, use the [December 29 results](../results/) and [appendix](../results/APPENDIX.md). Do not combine the early rounds into a single leaderboard.

## Provenance

The [team snapshot](https://github.com/Roykoeniig/Robust-3DGS/tree/781c14fa8adad1b22e126b6d8358bfc60f257830) and the [WP4 extension](https://github.com/TCZ1007/tcz-scripts-and-results-wp4/tree/1ae9013a2ee1028f3b51aa2e27473990dfc87f4e) share a history. This repository retains the 246 original commits. See the [earlier English notes](https://github.com/Roykoeniig/Robust-3DGS/blob/1ae9013a2ee1028f3b51aa2e27473990dfc87f4e/README.md), [literature reviews](../docs/reports/), [research notes](../docs/research_notes/) and [local presentations](../docs/sites/) for the intermediate decisions.
