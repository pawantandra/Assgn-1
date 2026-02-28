#!/usr/bin/env python3
"""
performance_profiler.py
7006SCN Machine Learning and Big Data — Spark performance profiling tool.

Collects metrics from Spark UI REST API and saves to CSV for Tableau analysis.

Usage:
    python performance_profiler.py --spark-ui http://localhost:4040 --output ../data/samples/spark_metrics.csv
"""

import argparse
import json
import time
import csv
from datetime import datetime
import urllib.request
import urllib.error


def fetch_spark_metrics(spark_ui_url: str) -> dict:
    """Fetch key metrics from Spark UI REST API."""
    metrics = {}

    endpoints = {
        "jobs":   "/api/v1/applications/app/jobs",
        "stages": "/api/v1/applications/app/stages",
        "execs":  "/api/v1/applications/app/executors",
        "env":    "/api/v1/applications/app/environment",
    }

    for key, endpoint in endpoints.items():
        url = spark_ui_url.rstrip("/") + endpoint
        try:
            with urllib.request.urlopen(url, timeout=5) as resp:
                metrics[key] = json.loads(resp.read())
        except (urllib.error.URLError, Exception) as e:
            metrics[key] = []
            print(f"  Warning: Could not fetch {key} from {url}: {e}")

    return metrics


def parse_stage_metrics(stages: list) -> list:
    """Extract key stage-level metrics for Tableau."""
    rows = []
    for s in stages:
        rows.append({
            "stage_id":          s.get("stageId"),
            "name":              s.get("name", "")[:80],
            "status":            s.get("status"),
            "num_tasks":         s.get("numTasks", 0),
            "input_bytes":       s.get("inputBytes", 0),
            "output_bytes":      s.get("outputBytes", 0),
            "shuffle_read_bytes": s.get("shuffleReadBytes", 0),
            "shuffle_write_bytes": s.get("shuffleWriteBytes", 0),
            "executor_cpu_time_ms": s.get("executorCpuTime", 0),
            "duration_ms":       s.get("completionTime", 0) - s.get("submissionTime", 0)
                                 if s.get("completionTime") else -1,
            "gc_time_ms":        s.get("jvmGcTime", 0),
            "peak_mem_bytes":    s.get("peakExecutionMemory", 0),
        })
    return rows


def parse_executor_metrics(execs: list) -> list:
    """Extract executor-level metrics."""
    rows = []
    for e in execs:
        rows.append({
            "executor_id":        e.get("id"),
            "host":               e.get("hostPort", ""),
            "cores":              e.get("totalCores", 0),
            "active_tasks":       e.get("activeTasks", 0),
            "completed_tasks":    e.get("completedTasks", 0),
            "failed_tasks":       e.get("failedTasks", 0),
            "total_input_bytes":  e.get("totalInputBytes", 0),
            "total_shuffle_read": e.get("totalShuffleRead", 0),
            "total_shuffle_write": e.get("totalShuffleWrite", 0),
            "max_memory":         e.get("maxMemory", 0),
            "mem_used":           e.get("memoryUsed", 0),
            "disk_used":          e.get("diskUsed", 0),
        })
    return rows


def save_to_csv(data: list, output_path: str, label: str):
    if not data:
        print(f"  No {label} data to save.")
        return
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f"  Saved {len(data)} {label} rows → {output_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--spark-ui", default="http://localhost:4040")
    parser.add_argument("--output-dir", default="../data/samples")
    parser.add_argument("--interval", type=int, default=30,
                        help="Polling interval in seconds (0 = single snapshot)")
    args = parser.parse_args()

    print(f"Profiling Spark UI at: {args.spark_ui}")
    print(f"Output directory    : {args.output_dir}")

    metrics = fetch_spark_metrics(args.spark_ui)

    stage_rows = parse_stage_metrics(metrics.get("stages", []))
    exec_rows  = parse_executor_metrics(metrics.get("execs", []))

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    save_to_csv(stage_rows, f"{args.output_dir}/spark_stages_{ts}.csv",   "stage")
    save_to_csv(exec_rows,  f"{args.output_dir}/spark_executors_{ts}.csv","executor")

    # Summary
    total_shuffle = sum(r["shuffle_read_bytes"] + r["shuffle_write_bytes"] for r in stage_rows)
    total_cpu_ms  = sum(r["executor_cpu_time_ms"] for r in stage_rows)
    total_gc_ms   = sum(r["gc_time_ms"] for r in stage_rows)
    print(f"\nPerformance Summary:")
    print(f"  Stages profiled      : {len(stage_rows)}")
    print(f"  Total shuffle I/O    : {total_shuffle/1e9:.2f} GB")
    print(f"  Total executor CPU   : {total_cpu_ms/1000:.1f}s")
    print(f"  Total GC time        : {total_gc_ms/1000:.1f}s")
    if total_cpu_ms > 0:
        gc_ratio = total_gc_ms / total_cpu_ms * 100
        print(f"  GC/CPU ratio         : {gc_ratio:.1f}% {'(HIGH — consider tuning heap)' if gc_ratio > 10 else '(OK)'}")


if __name__ == "__main__":
    main()
