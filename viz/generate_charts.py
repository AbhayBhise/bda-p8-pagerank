#!/usr/bin/env python3
"""
Generate 5 publication-grade (300 DPI) Matplotlib charts from Hive/Pig/MapReduce
summary outputs for BDA P8 (Member 4).

Charts produced in viz/charts/ when corresponding inputs exist in output/summary/:
  1. 01_degree_distribution_loglog.png  (from degree_distribution.csv)
  2. 02_pagerank_convergence.png        (from convergence.csv)
  3. 03_top20_pagerank.png              (from top20_pagerank.csv + optional top20_indegree.csv)
  4. 04_scale_benchmark.png             (from scale_benchmark.json)
  5. 05_networkx_validation.png         (from networkx_validation.json)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd


def _configure_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "axes.edgecolor": "#cbd5e1",
        "axes.linewidth": 0.8,
        "xtick.color": "#334155",
        "ytick.color": "#334155",
        "text.color": "#0f172a",
        "figure.facecolor": "#ffffff",
        "axes.facecolor": "#ffffff",
        "savefig.dpi": 300,
        "savefig.facecolor": "#ffffff",
    })


def plot_degree_distribution(summary_dir: Path, charts_dir: Path) -> bool:
    csv_path = summary_dir / "degree_distribution.csv"
    if not csv_path.exists():
        print(f"[viz] Skipping 01_degree_distribution_loglog.png (missing {csv_path})")
        return False

    df = pd.read_csv(csv_path)
    total_nodes = int(df["in_count"].sum())
    total_edges = int((df["degree"] * df["out_count"]).sum()) if "out_count" in df.columns else int((df["degree"] * df["in_count"]).sum())
    zero_in = int(df.loc[df["degree"] == 0, "in_count"].sum())
    zero_out = int(df.loc[df["degree"] == 0, "out_count"].sum()) if "out_count" in df.columns else 0
    max_in = int(df.loc[df["in_count"] > 0, "degree"].max())
    max_out = int(df.loc[df["out_count"] > 0, "degree"].max()) if "out_count" in df.columns else 0

    df_pos = df[df["degree"] > 0].copy()
    df_in = df_pos[df_pos["in_count"] > 0]

    fig, ax = plt.subplots(figsize=(9.5, 5.8), dpi=300)
    ax.scatter(
        df_in["degree"], df_in["in_count"],
        s=18, alpha=0.8, color="#0284c7", edgecolors="none", label="In-Degree Distribution"
    )

    if "out_count" in df_pos.columns:
        df_out = df_pos[df_pos["out_count"] > 0]
        ax.scatter(
            df_out["degree"], df_out["out_count"],
            s=18, alpha=0.72, color="#ea580c", marker="^", edgecolors="none", label="Out-Degree Distribution"
        )

    # Power-law visual reference fit on in-degree (k >= 2)
    fit_df = df_in[df_in["degree"] >= 2]
    if len(fit_df) >= 5:
        log_x = np.log10(fit_df["degree"].to_numpy(dtype=float))
        log_y = np.log10(fit_df["in_count"].to_numpy(dtype=float))
        slope, intercept = np.polyfit(log_x, log_y, 1)
        x_line = np.logspace(np.log10(2), np.log10(fit_df["degree"].max()), 100)
        y_line = (10 ** intercept) * (x_line ** slope)
        ax.plot(
            x_line, y_line,
            linestyle="--", linewidth=1.4, color="#0f172a", alpha=0.75,
            label=f"In-Degree Power-Law Fit (slope = {slope:.2f})"
        )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("SNAP web-Google Degree Distribution (Log-Log Scale)", pad=12)
    ax.set_xlabel("Node Degree k (log10 scale)")
    ax.set_ylabel("Number of Pages P(k) (log10 scale)")
    ax.grid(True, which="major", linestyle="-", alpha=0.28, color="#94a3b8")
    ax.grid(True, which="minor", linestyle=":", alpha=0.22, color="#cbd5e1")
    ax.legend(frameon=True, facecolor="#f8fafc", edgecolor="#cbd5e1", loc="upper right")

    dangling_pct = (100.0 * zero_out / total_nodes) if total_nodes else 0.0
    stats_text = (
        f"Nodes: {total_nodes:,}  |  Edges: {total_edges:,}\n"
        f"In-Degree = 0: {zero_in:,} ({100.0 * zero_in / total_nodes:.2f}%)\n"
        f"Dangling (Out = 0): {zero_out:,} ({dangling_pct:.2f}%)\n"
        f"Max In-Degree: {max_in:,}  |  Max Out-Degree: {max_out:,}"
    )
    ax.text(
        0.02, 0.04, stats_text,
        transform=ax.transAxes, fontsize=8.5, verticalalignment="bottom",
        bbox=dict(boxstyle="round,pad=0.45", facecolor="#f8fafc", edgecolor="#cbd5e1", alpha=0.95)
    )

    fig.tight_layout()
    fig.savefig(charts_dir / "01_degree_distribution_loglog.png", dpi=300)
    plt.close(fig)
    print("[viz] Generated 01_degree_distribution_loglog.png")
    return True


def plot_convergence(summary_dir: Path, charts_dir: Path) -> bool:
    csv_path = summary_dir / "convergence.csv"
    if not csv_path.exists():
        print(f"[viz] Skipping 02_pagerank_convergence.png (missing {csv_path})")
        return False

    df = pd.read_csv(csv_path)
    if df.empty:
        print(f"[viz] Skipping 02_pagerank_convergence.png (empty {csv_path})")
        return False

    has_extra = "dangling_mass" in df.columns and "duration_sec" in df.columns
    if has_extra:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=300)
    else:
        fig, ax1 = plt.subplots(figsize=(8.8, 5.0), dpi=300)
        ax2 = None

    ax1.plot(
        df["iteration"], df["l1_delta"],
        marker="o", markersize=6, linewidth=2.2, color="#059669", label="L1 Rank Delta"
    )
    for _, row in df.iterrows():
        ax1.annotate(
            f"{row['l1_delta']:.2e}",
            (row["iteration"], row["l1_delta"]),
            textcoords="offset points", xytext=(5, 6), ha="left", fontsize=7.5, color="#065f46"
        )
    ax1.set_yscale("log")
    ax1.set_ylim(df["l1_delta"].min() * 0.65, df["l1_delta"].max() * 1.75)
    ax1.set_title("PageRank L1 Convergence per Iteration (d = 0.85)")
    ax1.set_xlabel("Iteration")
    ax1.set_ylabel("L1 Rank Delta (log scale)")
    ax1.set_xticks(df["iteration"])
    ax1.grid(True, which="both", linestyle="--", alpha=0.35)

    if ax2 is not None:
        bars = ax2.bar(
            df["iteration"], df["duration_sec"],
            color="#38bdf8", edgecolor="#0284c7", alpha=0.85, label="Iteration Duration (s)"
        )
        ax2.set_title("Per-Iteration Runtime & Dangling Mass")
        ax2.set_xlabel("Iteration")
        ax2.set_ylabel("Duration (seconds)", color="#0369a1")
        ax2.set_xticks(df["iteration"])
        ax2.grid(axis="y", linestyle="--", alpha=0.35)

        ax2_r = ax2.twinx()
        ax2_r.plot(
            df["iteration"], df["dangling_mass"],
            marker="s", markersize=5, linewidth=1.8, color="#ea580c", label="Dangling Mass"
        )
        ax2_r.set_ylabel("Dangling Mass Redistributed", color="#c2410c")
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h, f"{h:.1f}s", ha="center", va="bottom", fontsize=7.5)

    fig.tight_layout()
    fig.savefig(charts_dir / "02_pagerank_convergence.png", dpi=300)
    plt.close(fig)
    print("[viz] Generated 02_pagerank_convergence.png")
    return True


def plot_top20_comparison(summary_dir: Path, charts_dir: Path) -> bool:
    pr_path = summary_dir / "top20_pagerank.csv"
    if not pr_path.exists():
        print(f"[viz] Skipping 03_top20_pagerank.png (missing {pr_path})")
        return False

    df_pr = pd.read_csv(pr_path).head(20).copy()
    if df_pr.empty:
        print(f"[viz] Skipping 03_top20_pagerank.png (empty {pr_path})")
        return False

    in_path = summary_dir / "top20_indegree.csv"
    top20_in_ids: set[str] = set()
    df_in = pd.DataFrame()
    if in_path.exists():
        df_in = pd.read_csv(in_path).head(20).copy()
        top20_in_ids = set(df_in["node_id"].astype(str))

    df_plot = df_pr.sort_values("pagerank", ascending=True).copy()
    df_plot["node_str"] = df_plot["node_id"].astype(str)
    colors = [
        "#0284c7" if (not top20_in_ids or nid in top20_in_ids) else "#f59e0b"
        for nid in df_plot["node_str"]
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 6.8), dpi=300, gridspec_kw={"width_ratios": [1.2, 1.0]})

    bars = ax1.barh(df_plot["node_str"], df_plot["pagerank"], color=colors, edgecolor="none")
    ax1.set_title("Top 20 Web Pages by PageRank Score")
    ax1.set_xlabel("PageRank Score")
    ax1.set_ylabel("Page (Node ID)")
    ax1.xaxis.set_major_formatter(ticker.FormatStrFormatter("%.2e"))
    ax1.grid(axis="x", linestyle="--", alpha=0.35)

    for bar, (_, row) in zip(bars, df_plot.iterrows()):
        in_deg = int(row["in_degree"]) if "in_degree" in row and pd.notna(row["in_degree"]) else None
        lbl = f" in={in_deg:,}" if in_deg is not None else ""
        ax1.text(
            bar.get_width(), bar.get_y() + bar.get_height() / 2, lbl,
            va="center", ha="left", fontsize=7.5, color="#334155"
        )
    ax1.set_xlim(0, df_plot["pagerank"].max() * 1.18)

    if top20_in_ids:
        from matplotlib.patches import Patch
        overlap_count = len(set(df_plot["node_str"]) & top20_in_ids)
        ax1.legend(
            handles=[
                Patch(facecolor="#0284c7", label=f"Both Top-20 PR & In-Deg ({overlap_count}/20)"),
                Patch(facecolor="#f59e0b", label=f"Top-20 PR Only ({20 - overlap_count}/20)"),
            ],
            loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=2,
            fontsize=8, frameon=True, facecolor="#f8fafc"
        )

    # Right panel: PageRank vs In-Degree scatter comparing Top-20 PageRank vs Top-20 In-Degree
    if "in_degree" in df_pr.columns:
        pr_only = df_pr[~df_pr["node_id"].astype(str).isin(top20_in_ids)] if top20_in_ids else df_pr
        both = df_pr[df_pr["node_id"].astype(str).isin(top20_in_ids)] if top20_in_ids else pd.DataFrame()

        if not both.empty:
            ax2.scatter(both["in_degree"], both["pagerank"], s=65, color="#0284c7", label="Both Top-20 PR & In-Deg", zorder=3)
        if not pr_only.empty:
            ax2.scatter(pr_only["in_degree"], pr_only["pagerank"], s=65, color="#f59e0b", marker="D", label="Top-20 PR Only", zorder=3)

        if not df_in.empty and "pagerank" in df_in.columns:
            in_only = df_in[~df_in["node_id"].astype(str).isin(set(df_pr["node_id"].astype(str)))]
            in_only = in_only[pd.to_numeric(in_only["pagerank"], errors="coerce").notna()].copy()
            in_only["pagerank"] = in_only["pagerank"].astype(float)
            if not in_only.empty:
                ax2.scatter(in_only["in_degree"], in_only["pagerank"], s=55, color="#dc2626", marker="^", label="Top-20 In-Deg Only", zorder=3)

        ax2.set_xscale("log")
        ax2.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2e"))
        ax2.set_title("PageRank Score vs In-Degree (Q1 Comparison)")
        ax2.set_xlabel("In-Degree (log scale)")
        ax2.set_ylabel("PageRank Score")
        ax2.grid(True, which="both", linestyle="--", alpha=0.35)
        ax2.legend(loc="best", fontsize=8, frameon=True, facecolor="#f8fafc")

    fig.tight_layout()
    fig.savefig(charts_dir / "03_top20_pagerank.png", dpi=300)
    plt.close(fig)
    print("[viz] Generated 03_top20_pagerank.png")
    return True


def _extract_scale_block(data: dict, keys: tuple[str, ...]) -> dict | None:
    for k in keys:
        if k in data and isinstance(data[k], dict):
            return data[k]
    return None


def plot_scale_benchmark(summary_dir: Path, charts_dir: Path) -> bool:
    bench_path = summary_dir / "scale_benchmark.json"
    if not bench_path.exists():
        print(f"[viz] Skipping 04_scale_benchmark.png (missing {bench_path})")
        return False

    data = json.loads(bench_path.read_text(encoding="utf-8"))
    sample_blk = _extract_scale_block(data, ("sample_10k", "sample"))
    full_blk = _extract_scale_block(data, ("full_web_google", "full"))
    if not sample_blk or not full_blk:
        print(f"[viz] Skipping 04_scale_benchmark.png (unexpected schema in {bench_path})")
        return False

    labels = ["Degree Count Job", "PageRank (10 Iter)", "Total Pipeline"]
    sample_vals = [
        float(sample_blk.get("degree_job_sec", 0)),
        float(sample_blk.get("pagerank_10iter_sec", 0)),
        float(sample_blk.get("total_sec", float(sample_blk.get("degree_job_sec", 0)) + float(sample_blk.get("pagerank_10iter_sec", 0)))),
    ]
    full_vals = [
        float(full_blk.get("degree_job_sec", 0)),
        float(full_blk.get("pagerank_10iter_sec", 0)),
        float(full_blk.get("total_sec", float(full_blk.get("degree_job_sec", 0)) + float(full_blk.get("pagerank_10iter_sec", 0)))),
    ]

    x = np.arange(len(labels))
    width = 0.34
    fig, ax = plt.subplots(figsize=(8.8, 5.2), dpi=300)
    bars_s = ax.bar(x - width / 2, sample_vals, width, label="10K BFS Sample", color="#06b6d4")
    bars_f = ax.bar(x + width / 2, full_vals, width, label="Full web-Google (5.1M edges)", color="#4f46e5")

    for bar in list(bars_s) + list(bars_f):
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h, f"{h:.1f}s", ha="center", va="bottom", fontsize=8.5)

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Execution Time (seconds)")
    ax.set_title("Scale Test: 10K Sample vs Full Dataset Runtime")
    ax.set_ylim(0, max(max(sample_vals), max(full_vals), 1.0) * 1.18)
    ax.legend(frameon=True, facecolor="#f8fafc")
    ax.grid(axis="y", linestyle="--", alpha=0.35)

    if sample_vals[2] > 0:
        ratio = full_vals[2] / sample_vals[2]
        ax.text(
            0.02, 0.92, f"Full / 10K Total Time Ratio: {ratio:.2f}x",
            transform=ax.transAxes, fontsize=9,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#f8fafc", edgecolor="#cbd5e1")
        )

    fig.tight_layout()
    fig.savefig(charts_dir / "04_scale_benchmark.png", dpi=300)
    plt.close(fig)
    print("[viz] Generated 04_scale_benchmark.png")
    return True


def plot_networkx_validation(summary_dir: Path, charts_dir: Path) -> bool:
    val_path = summary_dir / "networkx_validation.json"
    if not val_path.exists():
        print(f"[viz] Skipping 05_networkx_validation.png (missing {val_path})")
        return False

    data = json.loads(val_path.read_text(encoding="utf-8"))
    rho = data.get("spearman_rho")
    pearson = data.get("pearson_r")
    l1_err = data.get("l1_error")
    overlap = data.get("top20_overlap")
    nodes_cmp = data.get("nodes_compared")

    nodes_arr = data.get("nodes")
    top20_arr = data.get("top20_comparison")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.2), dpi=300)

    if isinstance(nodes_arr, list) and len(nodes_arr) > 0:
        nx_scores = np.array([float(r["nx_score"]) for r in nodes_arr])
        mr_scores = np.array([float(r["mr_score"]) for r in nodes_arr])
        scatter_label = f"All {len(nodes_arr):,} Nodes"
    elif isinstance(top20_arr, list) and len(top20_arr) > 0:
        nx_scores = np.array([float(r["nx_score"]) for r in top20_arr])
        mr_scores = np.array([float(r["mr_score"]) for r in top20_arr])
        scatter_label = f"Top-{len(top20_arr)} Rank-Aligned Scores"
    else:
        plt.close(fig)
        print(f"[viz] Skipping 05_networkx_validation.png (no node/top20 arrays in {val_path})")
        return False

    min_v = min(float(nx_scores.min()), float(mr_scores.min()))
    max_v = max(float(nx_scores.max()), float(mr_scores.max()))
    ax1.scatter(nx_scores, mr_scores, s=42, alpha=0.82, color="#0284c7", label=scatter_label)
    ax1.plot([min_v, max_v], [min_v, max_v], linestyle="--", color="#dc2626", linewidth=1.4, label="Ideal (MR = NetworkX)")
    ax1.set_title("10K Validation: MapReduce vs NetworkX Scores")
    ax1.set_xlabel("NetworkX PageRank Score")
    ax1.set_ylabel("Java MapReduce PageRank Score")
    ax1.xaxis.set_major_formatter(ticker.FormatStrFormatter("%.2e"))
    ax1.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2e"))
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.legend(loc="upper left", fontsize=8.5, frameon=True, facecolor="#f8fafc")

    metrics_lines = []
    if nodes_cmp is not None:
        metrics_lines.append(f"Nodes Compared: {int(nodes_cmp):,}")
    if rho is not None:
        metrics_lines.append(f"Spearman rho: {rho:.6f}")
    if pearson is not None:
        metrics_lines.append(f"Pearson r: {pearson:.6f}")
    if l1_err is not None:
        metrics_lines.append(f"L1 Error: {l1_err:.6f}")
    if overlap is not None:
        metrics_lines.append(f"Top-20 Overlap: {overlap}/20")
    if metrics_lines:
        ax1.text(
            0.97, 0.05, "\n".join(metrics_lines),
            transform=ax1.transAxes, ha="right", va="bottom", fontsize=8.5,
            bbox=dict(boxstyle="round,pad=0.45", facecolor="#f8fafc", edgecolor="#cbd5e1")
        )

    if isinstance(top20_arr, list) and len(top20_arr) > 0:
        ranks = [int(r["rank"]) for r in top20_arr]
        nx_top = [float(r["nx_score"]) for r in top20_arr]
        mr_top = [float(r["mr_score"]) for r in top20_arr]
        ax2.plot(ranks, nx_top, marker="o", linewidth=2, color="#0f172a", label="NetworkX (tol=1e-9)")
        ax2.plot(ranks, mr_top, marker="x", linestyle="--", linewidth=2, color="#06b6d4", label="Java MapReduce (10 iter)")
        ax2.set_title("Top-20 Rank Curve: MapReduce vs NetworkX")
        ax2.set_xlabel("Rank Position (1 = Highest)")
        ax2.set_ylabel("PageRank Score")
        ax2.set_xticks(ranks)
        ax2.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2e"))
        ax2.grid(True, linestyle="--", alpha=0.35)
        ax2.legend(loc="upper right", fontsize=8.5, frameon=True, facecolor="#f8fafc")
    else:
        ax2.axis("off")

    fig.tight_layout()
    fig.savefig(charts_dir / "05_networkx_validation.png", dpi=300)
    plt.close(fig)
    print("[viz] Generated 05_networkx_validation.png")
    return True


def main() -> None:
    _configure_style()
    parser = argparse.ArgumentParser(description="Generate BDA P8 publication charts (300 DPI).")
    parser.add_argument("--summary-dir", type=Path, default=Path("output/summary"))
    parser.add_argument("--charts-dir", type=Path, default=Path("viz/charts"))
    args = parser.parse_args()
    args.charts_dir.mkdir(parents=True, exist_ok=True)

    results = {
        "01_degree_distribution_loglog.png": plot_degree_distribution(args.summary_dir, args.charts_dir),
        "02_pagerank_convergence.png": plot_convergence(args.summary_dir, args.charts_dir),
        "03_top20_pagerank.png": plot_top20_comparison(args.summary_dir, args.charts_dir),
        "04_scale_benchmark.png": plot_scale_benchmark(args.summary_dir, args.charts_dir),
        "05_networkx_validation.png": plot_networkx_validation(args.summary_dir, args.charts_dir),
    }
    generated = [k for k, ok in results.items() if ok]
    skipped = [k for k, ok in results.items() if not ok]
    print(f"[viz] Summary: {len(generated)}/5 charts generated in {args.charts_dir}")
    if skipped:
        print(f"[viz] Pending upstream summary inputs for: {', '.join(skipped)}")


if __name__ == "__main__":
    main()
