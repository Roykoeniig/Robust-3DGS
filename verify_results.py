"""Check the published 3DGS tables without training or changing tracked files."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPERIMENTS = ROOT / "experiments"
V4 = EXPERIMENTS / "wp4-v4-pilot"
FINAL = ROOT / "wp4_final_results"
TABLES = [
    "wp1-tum-baseline/analysis/results_tables.py",
    "wp2-pose-jitter/analysis/results_tables.py",
    "wp2-v2-degradations/analysis/s11_results_tables.py",
    "wp2-replica/analysis/s06_results_tables.py",
    "wp2-replica/analysis/s06_compare_v2.py",
    "wp2-replica/analysis/s15_fine_tables.py",
]


def check_tables():
    count = 0
    for name in TABLES:
        script = EXPERIMENTS / name
        document = script.parents[1] / "docs/results.md"
        saved = set(document.read_text(encoding="utf-8").splitlines())
        output = subprocess.check_output(
            [sys.executable, "-B", str(script)], cwd=EXPERIMENTS, encoding="utf-8"
        )
        rows = [line for line in output.splitlines() if line.startswith("|")]
        if not rows:
            raise ValueError(f"{name} did not print any table rows")
        for row in rows:
            if row not in saved:
                raise ValueError(f"{name} produced an unrecognised row: {row}")
        count += len(rows)
    print(f"WP1 / WP2: {count} generated table lines found in the results documents.")


def check_bundles():
    manifests = sorted(EXPERIMENTS.glob("wp4-*/code/*/MANIFEST.sha256"))
    if len(manifests) != 8:
        raise ValueError(f"Expected 8 code manifests, found {len(manifests)}")
    count = 0
    for path in manifests:
        for row in path.read_text(encoding="utf-8").splitlines():
            digest, name = row.split("  ", 1)
            file = path.parent / name
            if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Checksum mismatch: {file.relative_to(ROOT)}")
            count += 1
    print(f"WP4: {count} file checks passed across {len(manifests)} code manifests.")


def check_reports():
    # Run the original generators against a small copy of their inputs.
    inputs = [
        "final_v23/final_v23.json", "final_v23/final_v23_test.json",
        "final_v23/final_times.json", "diagnostics/orb_levels.json",
        "diagnostics/orb_placement.json", "diagnostics/orb_levels_test.json",
    ]
    figures = [stem + ext for stem in ("wp4_results_compact", "wp4_examples_column")
               for ext in (".pdf", ".png")]
    outputs = ["README.md", "APPENDIX.md", "scores_per_seed.csv", "scores_median.csv",
               "appendix_scores_per_seed.csv", "appendix_scores_median.csv", "times_s.csv"]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for src in [*(V4 / "outputs" / name for name in inputs),
                    *(ROOT / "report_wp4/figures" / name for name in figures),
                    *FINAL.glob("*.template.md"), *FINAL.glob("make_*.py")]:
            dst = root / src.relative_to(ROOT)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        work = root / FINAL.name
        for script in ["make_final_results.py", "make_appendix_results.py"]:
            subprocess.run([sys.executable, "-B", script], cwd=work,
                           stdout=subprocess.DEVNULL, check=True)
        for name in outputs + figures:
            if (work / name).read_bytes() != (FINAL / name).read_bytes():
                raise ValueError(f"WP4 report mismatch: {name}")
    print("WP4: 7 regenerated files and 4 copied figures match byte for byte.")


def check_views():
    # The original checker expects more runs than the repository contains.
    # Reuse its metric definitions and tolerances on the archived subset.
    sys.path.insert(0, str(V4 / "code/checks"))
    import check_collected_v23 as check

    metrics = json.loads((check.D / "final_v23.json").read_text(encoding="utf-8"))["metrics"]
    missing, cache = set(), {}
    entries = 0
    for key, row in metrics.items():
        scene = key.split("|")[2]
        run = check.D / "runs" / scene / row["run"]
        if not run.exists():
            missing.add(run)
            continue
        pair = run, row["score"]
        if pair not in cache:
            cache[pair] = {**check.view_means(*pair), **check.trajectory(run, scene)}
        for metric, tolerance in check.TOL.items():
            if not abs(cache[pair][metric] - row[metric]) <= tolerance:
                raise ValueError(f"WP4 mismatch at {key}: {metric}")
        entries += 1
    runs = len({run for run, _ in cache})
    print(f"WP4 validation only: {entries}/{len(metrics)} entries checked from {runs} runs. "
          f"{len(missing)} runs have no archived directory.")
    if runs < 452 or entries < 609:
        raise ValueError("Fewer validation records than in the imported snapshot")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--views", action="store_true",
                        help="also check available WP4 validation views and poses (requires NumPy)")
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    check_tables()
    check_bundles()
    check_reports()
    if args.views:
        check_views()
