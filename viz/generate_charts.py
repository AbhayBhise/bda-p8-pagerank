#!/usr/bin/env python3
"""
Generate 5 publication-grade Matplotlib charts from Hive/Pig/MapReduce summary outputs (Member 4).
Required by exam: >=3 charts sourced from Hive/Pig output, with log scale for degree distribution.
"""

import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_degree_distribution(summary_dir: Path, charts_dir: Path) -> None:
    df = pd.read_csv(summary_dir / "degree_distribution.csv")
    df = df[df["degree"] > 0]

    fig, ax = plt.subplots(figsize=(9, 5.5), dpi=300)
    ax.scatter(df["degree"], df["in_count"], s=14, alpha=0.75, color="#1f77b4", label="In-Degree")
    if "out_count" in df.columns:
        df_out = df[df["out_count"] > 0]
        ax.scatter(df_out["degree"], df_out["out_count"], s=14, alpha=0.65, color="#ff7f0e", label="Out-Degree")

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("SNAP web-Google Degree Distribution (Log-Log Scale)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Degree (log scale)")
    ax.set_ylabel("Number of Pages (log scale)")
    ax.grid(True, which="both", linestyle="--", alpha=0.35)
    ax.legend()
    fig.tight_layout()
    fig.savefig(charts_dir / "01_degree_distribution_loglog.png")
    plt.close(fig)


def plot_convergence(summary_dir: Path, charts_dir: Path) -> None:
    df = pd.read_csv(summary_dir / "convergence.csv")

    fig, ax = plt.subplots(figsize=(8.5, 5), dpi=300)
    ax.plot(df["iteration"], df["l1_delta"], marker="o", linewidth=2.2, color="#2ca02c")
    ax.set_yscale("log")
    ax.set_title("PageRank Convergence per Iteration (d = 0.85)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Iteration")
    ax.set_ylabel("L1 Rank Delta (log scale)")
    ax.set_xticks(df["iteration"])
    ax.grid(True, which="both", linestyle="--", alpha=0.35)
    fig.tight_layout()
    fig.savefig(charts_dir / "02_pagerank_convergence.png")
    plt.close(fig)


def plot_top20_comparison(summary_dir: Path, charts_dir: Path) -> None:
    df = pd.read_csv(summary_dir / "top20_pagerank.csv").head(20)
    df = df.sort_values("pagerank", ascending=True)

    fig, ax = plt.subplots(figsize=(9.5, 6.5), dpi=300)
    ax.barh(df["node_id"].astype(str), df["pagerank"], color="#4c78a8")
    ax.set_title("Top 20 Web Pages by PageRank Score (web-Google)", fontsize=13, fontweight="bold")
    ax.set_xlabel("PageRank Score")
    ax.set_ylabel("Page (Node ID)")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    fig.tight_layout()
    fig.savefig(charts_dir / "03_top20_pagerank.png")
    plt.close(fig)


def plot_scale_benchmark(summary_dir: Path, charts_dir: Path) -> None:
    bench_path = summary_dir / "scale_benchmark.json"
    if not bench_path.exists():
        return
    data = json.loads(bench_path.read_text(encoding="utf-8"))

    labels = ["Degree Count Job", "PageRank (10 Iter)"]
    sample_vals = [data["sample_10k"]["degree_job_sec"], data["sample_10k"]["pagerank_10iter_sec"]]
    full_vals = [data["full_web_google"]["degree_job_sec"], data["full_web_google"]["pagerank_10iter_sec"]]

    x = range(len(labels))
    width = 0.35
    fig, ax = plt.subplots(figsize=(8, 5), dpi=300)
    ax.bar([i - width / 2 for i in x], sample_vals, width, label="10K Sample", color="#72b7b2")
    ax.bar([i + width / 2 for i in x], full_vals, width, label="Full web-Google (5.1M edges)", color="#e45756")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylabel("Execution Time (seconds)")
    ax.set_title("Scale Test: 10K Sample vs Full Dataset", fontsize=13, fontweight="bold")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    fig.tight_layout()
    fig.savefig(charts_dir / "04_scale_benchmark.png")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate BDA P8 charts.")
    parser.add_argument("--summary-dir", type=Path, default=Path("output/summary"))
    parser.add_argument("--charts-dir", type=Path, default=Path("viz/charts"))
    args = parser.parse_args()
    args.charts_dir.mkdir(parents=True, exist_ok=True)

    if (args.summary_dir / "degree_distribution.csv").exists():
        plot_degree_distribution(args.summary_dir, args.charts_dir)
    if (args.summary_dir / "convergence.csv").exists():
        plot_convergence(args.summary_dir, args.charts_dir)
    if (args.summary_dir / "top20_pagerank.csv").exists():
        plot_top20_comparison(args.summary_dir, args.charts_dir)
    plot_scale_benchmark(args.summary_dir, args.charts_dir)
    print(f"[viz] Charts saved in {args.charts_dir}")


if __name__ == "__main__":
    main()
