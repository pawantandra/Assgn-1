#!/usr/bin/env python3
"""
run_pipeline.py
7006SCN Machine Learning and Big Data — End-to-end pipeline runner.

Usage:
    python run_pipeline.py [--stage ingestion|features|training|evaluation|all]
    python run_pipeline.py --stage all
"""

import subprocess
import sys
import time
import argparse
from pathlib import Path


def run_notebook(notebook_path: str, output_path: str = None) -> bool:
    """Execute a Jupyter notebook via nbconvert and return success status."""
    output = output_path or notebook_path.replace(".ipynb", "_executed.ipynb")
    cmd = [
        "jupyter", "nbconvert",
        "--to", "notebook",
        "--execute",
        "--ExecutePreprocessor.timeout=3600",   # 1 hour timeout
        "--ExecutePreprocessor.kernel_name=python3",
        "--output", output,
        notebook_path,
    ]
    print(f"\n{'='*60}")
    print(f"Running: {notebook_path}")
    print(f"{'='*60}")
    t0 = time.time()
    result = subprocess.run(cmd, capture_output=True, text=True)
    elapsed = time.time() - t0
    if result.returncode == 0:
        print(f"  SUCCESS in {elapsed:.1f}s")
        return True
    else:
        print(f"  FAILED  in {elapsed:.1f}s")
        print(f"  stderr: {result.stderr[-500:]}")
        return False


NOTEBOOKS = {
    "ingestion":   "notebooks/1_data_ingestion.ipynb",
    "features":    "notebooks/2_feature_engineering.ipynb",
    "training":    "notebooks/3_model_training.ipynb",
    "evaluation":  "notebooks/4_evaluation.ipynb",
}


def main():
    parser = argparse.ArgumentParser(description="7006SCN Pipeline Runner")
    parser.add_argument(
        "--stage",
        choices=list(NOTEBOOKS.keys()) + ["all"],
        default="all",
        help="Pipeline stage to run"
    )
    args = parser.parse_args()

    stages = list(NOTEBOOKS.keys()) if args.stage == "all" else [args.stage]

    pipeline_start = time.time()
    failed = []

    for stage in stages:
        nb_path = NOTEBOOKS[stage]
        if not Path(nb_path).exists():
            print(f"WARNING: {nb_path} not found — skipping")
            continue
        success = run_notebook(nb_path)
        if not success:
            failed.append(stage)
            print(f"Stopping pipeline at failed stage: {stage}")
            break

    total_time = time.time() - pipeline_start
    print(f"\n{'='*60}")
    print(f"Pipeline complete in {total_time:.1f}s")
    if failed:
        print(f"Failed stages: {failed}")
        sys.exit(1)
    else:
        print("All stages completed successfully.")


if __name__ == "__main__":
    main()
