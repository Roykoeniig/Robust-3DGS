# Figures and renderings

[Project](../README.md) · [Test results](../results/scores_median.csv) · [Validation summary](../experiments/wp4-v4-pilot/outputs/final_v23/final_v23.json)

| Figure | What it shows | Export |
|---|---|---|
| [Desk crop](figures/wp4_examples_final.png) | One validation view under L5 rotation jitter, seed 6. [Source views and image scores](data/renders_final/index.json) | [PDF](figures/wp4_examples_final.pdf) |
| [Pipeline](figures/wp4_pipeline_final.png) | Pose correction before mapping and joint pose optimisation | [PDF](figures/wp4_pipeline_final.pdf) |
| [Validation curves](figures/wp4_results_compact.png) | Performance by perturbation and level | [PDF](figures/wp4_results_compact.pdf) |

The earlier figures are kept for comparison. Use the [main figure script](figures/make_wp4_main.py) for the final method. The plotted scores refer to validation views. The test results are in the CSV tables.

## Redraw the figures

Run from the root in a disposable copy. These commands write to the figure directory. Rendering can vary by Matplotlib version.

```bash
python -m pip install numpy matplotlib pillow
python assets/figures/make_wp4_main.py
python assets/figures/make_wp4_pipeline_final.py
```

## Credits


The two camera images (`data/renders/*_image.jpg`, also in `wp4_examples.pdf`) are from the
[TUM RGB-D benchmark](https://cvg.cit.tum.de/data/datasets/rgbd-dataset) (J. Sturm, N. Engelhard, F. Endres, W. Burgard and
D. Cremers, "A Benchmark for the Evaluation of RGB-D SLAM Systems", IROS 2012), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The one of the desk scene was undistorted first, both were saved
again as JPEG, and `wp4_examples.pdf` also shows enlarged parts of them. The other images are renderings of maps that were trained on the same recordings.
