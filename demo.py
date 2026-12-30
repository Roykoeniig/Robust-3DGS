"""Run Method B on a synthetic trajectory with and without translation drift.

This CPU demo reproduces the 60-pose TestB6 example. It simulates noisy relative
pose measurements in place of image matching. It does not train a 3DGS model.
"""

import argparse
import csv
from pathlib import Path

import numpy as np

from robust3dgs.v4p import backend, fastpg, real_errors_v6


def trajectory():
    """Return camera-to-world transforms with distances in metres."""
    t = np.arange(60)
    poses = np.tile(np.eye(4), (len(t), 1, 1))
    steps = np.column_stack((np.full(len(t), 0.02), 0.005 * np.sin(t / 7), np.full(len(t), 0.003)))
    poses[:, :3, 3] = steps.cumsum(axis=0) + np.random.default_rng(0).normal(0, 0.0005, steps.shape)
    for i in t:
        poses[i, :3, :3] = fastpg.so3_exp(np.array([0.0, 0.01 * i, 0.002 * i]))
    return poses


def measure(poses, gaps, seed):
    """Simulate relative transforms from camera i to j with 3 mm and 0.2° RMS noise."""
    rng = np.random.default_rng(seed)
    edges = []
    for gap in gaps:
        for i in range(len(poses) - gap):
            j = i + gap
            noise = np.eye(4)
            noise[:3, :3] = fastpg.so3_exp(np.deg2rad(0.2) * rng.standard_normal(3) / np.sqrt(3))
            noise[:3, 3] = 0.003 * rng.standard_normal(3) / np.sqrt(3)
            relative = fastpg.inv(poses[j]) @ poses[i]
            edges.append((i, j, noise @ relative))
    return edges


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, metavar="CSV", help="write camera centres in metres for both cases")
    args = parser.parse_args()

    reference = trajectory()
    neighbours = measure(reference, (1, 3, 10), seed=5)
    loops = measure(reference, (15, 25, 40), seed=6)
    # All synthetic loops are inliers. Use a nominal point at 2 m and a
    # constant image measurement noise model (centimetres, then degrees).
    points = {(i, j): np.array([0.0, 0.0, 200.0]) for i, j, _ in neighbours + loops}
    law = [{"still": 0.3, "view": [0.0, 0.0]}, {"still": 0.2, "view": [0.0, 0.0]}]
    drifted = reference.copy()
    drifted[:, :3, 3] += np.outer(backend.path_s(reference), [0.15, -0.10, 0.05])

    print(f"Synthetic trajectory | {len(reference)} poses | {len(neighbours)} neighbour edges | {len(loops)} loops")
    print("Camera centre RMSE in cm, without alignment")
    rows = []
    for case, poses in (("clean", reference), ("drift", drifted)):
        _, _, estimate, info = real_errors_v6.decide(
            poses.copy(), neighbours, loops, [1.0] * len(loops), points, law
        )
        before = fastpg.metrics(poses, reference)[0]
        after = fastpg.metrics(estimate, reference)[0]
        if not info["scope"] or not np.isfinite(estimate).all():
            raise RuntimeError(f"{case}: invalid solution or insufficient measurements")
        if case == "clean" and (info["used"] or not np.array_equal(estimate, reference)):
            raise RuntimeError("The clean trajectory changed")
        if case == "drift" and not (info["used"] and after < 0.4 * before):
            raise RuntimeError("The drift correction failed the synthetic regression check")
        action = "corrected drift" if info["used"] else "kept input"
        print(f"  {case:5}  {before:7.3f} -> {after:7.3f}  {action}")
        for i in range(len(poses)):
            rows.append([case, i, *reference[i, :3, 3], *poses[i, :3, 3], *estimate[i, :3, 3]])

    if args.output:
        columns = [f"{name}_{axis}_m" for name in ("reference", "input", "estimated") for axis in "xyz"]
        with args.output.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["case", "frame", *columns])
            writer.writerows(rows)
        print(f"Wrote {len(rows)} rows to {args.output}")


if __name__ == "__main__":
    main()
