#!/usr/bin/env python3
"""
Generate a clean, publication-grade labeled System Architecture diagram
(viz/charts/00_system_architecture.png) for the PPT and Speaker Script PDF.
"""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
OUT_PNG = ROOT / "viz" / "charts" / "00_system_architecture.png"


def draw_box(ax, x, y, w, h, title, body, facecolor="#FFFFFF", edgecolor="#0369A1", title_color="#0F172A", lw=1.6):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.012,rounding_size=0.015",
        facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, zorder=2
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 0.032, title, ha="center", va="top",
            fontsize=10.5, fontweight="bold", color=title_color, family="sans-serif", zorder=3)
    ax.text(x + w / 2, y + (h - 0.045) / 2, body, ha="center", va="center",
            fontsize=8.3, color="#334155", family="sans-serif", linespacing=1.35, zorder=3)


def draw_arrow(ax, x1, y1, x2, y2, label="", color="#475569", label_offset=(0, 0.015)):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.55", color=color, lw=1.5),
        zorder=1
    )
    if label:
        mx = (x1 + x2) / 2 + label_offset[0]
        my = (y1 + y2) / 2 + label_offset[1]
        ax.text(mx, my, label, ha="center", va="center", fontsize=7.6,
                color="#0369A1", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.18", facecolor="#F8FAFC", edgecolor="none"), zorder=4)


def main() -> None:
    fig, ax = plt.subplots(figsize=(13.5, 6.2), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#F8FAFC")

    # Background container for Docker Compose Cluster
    cluster = FancyBboxPatch(
        (0.22, 0.05), 0.54, 0.90,
        boxstyle="round,pad=0.012,rounding_size=0.02",
        facecolor="#F1F5F9", edgecolor="#94A3B8", linestyle="--", linewidth=1.3, zorder=0
    )
    ax.add_patch(cluster)
    ax.text(0.49, 0.935, "Docker Compose Cluster (9 Services · Hadoop 3.2.1 + YARN :8088 + HistoryServer :8188)",
            ha="center", va="top", fontsize=9.5, fontweight="bold", color="#0F172A")

    # Left Column: Source & Data Prep
    draw_box(
        ax, 0.02, 0.63, 0.17, 0.23,
        "1. SNAP Dataset",
        "web-Google.txt.gz\n(20.19 MB)\n875,713 Nodes\n5,105,039 Edges",
        facecolor="#FFFFFF", edgecolor="#64748B"
    )
    draw_box(
        ax, 0.02, 0.22, 0.17, 0.27,
        "2. Preprocessing",
        "download_and_prepare.py\nStrip '#' headers\nClean TSV (70.27 MB)\n10K BFS Sample\n(67,666 edges)",
        facecolor="#FFFFFF", edgecolor="#0369A1"
    )
    draw_arrow(ax, 0.105, 0.63, 0.105, 0.49, "Extract & Clean", label_offset=(0.0, 0.0))

    # Center-Top: HDFS Layer
    draw_box(
        ax, 0.245, 0.69, 0.49, 0.20,
        "3. HDFS Distributed Storage (NameNode :9870 + 2 DataNodes)",
        "/bda/p8/raw/full & /sample  (128 MB default · setrep -w 2 · 64 MB block test · fsck HEALTHY)\n"
        "/bda/p8/output/  (MR results)   |   /bda/p8/pig/  (Pig ETL)   |   /bda/p8/hive/  (ORC Warehouse)",
        facecolor="#F0F9FF", edgecolor="#0369A1", lw=1.8
    )
    draw_arrow(ax, 0.19, 0.36, 0.245, 0.78, "hdfs dfs -put", label_offset=(-0.01, 0.03))

    # Center-Bottom: 3 Compute Engines inside Cluster
    draw_box(
        ax, 0.245, 0.10, 0.155, 0.44,
        "4A. Java MapReduce",
        "DegreeCountDriver\n• DegreeCombiner\n  (92.6% shuffle cut)\n• NodeHashPartitioner\n\nPageRankDriver\n• d = 0.85, 10 iter\n• Dangling mass\n  redistribution\n• 10^9 Counters",
        facecolor="#FFFFFF", edgecolor="#0369A1"
    )
    draw_box(
        ax, 0.415, 0.10, 0.15, 0.44,
        "4B. Apache Pig 0.17",
        "degree_analysis.pig\n(-x mapreduce)\n\n• 9 Pig Operators\n  (LOAD .. SPLIT)\n• COUNT & LOG10\n• Top-20 In/Out\n• 706 Degree Bins",
        facecolor="#FFFFFF", edgecolor="#0369A1"
    )
    draw_box(
        ax, 0.58, 0.10, 0.155, 0.44,
        "4C. Apache Hive 2.3",
        "p8_analytics.hql\n(Beeline :10000 +\nPostgreSQL Metastore)\n\n• External & Managed\n• SNAPPY ORC (30 MB,\n  55.3% smaller)\n• Partitioned + JOIN\n• 136,259 Dangling",
        facecolor="#FFFFFF", edgecolor="#0369A1"
    )

    # Bidirectional HDFS <-> Compute arrows
    draw_arrow(ax, 0.32, 0.69, 0.32, 0.54, "Read/Write", label_offset=(0.0, 0.0))
    draw_arrow(ax, 0.49, 0.69, 0.49, 0.54, "Read/Write", label_offset=(0.0, 0.0))
    draw_arrow(ax, 0.655, 0.69, 0.655, 0.54, "External + ORC", label_offset=(0.0, 0.0))

    # Right Column: Validation, Benchmark & Outputs
    draw_box(
        ax, 0.79, 0.62, 0.19, 0.27,
        "5. Validation & Scale",
        "networkx_pagerank.py\nSpearman rho = 0.99989\nTop-20 = 20/20\n\nscale_test.sh\n10K: 290s | Full: 567s",
        facecolor="#FFFFFF", edgecolor="#0F766E"
    )
    draw_box(
        ax, 0.79, 0.14, 0.19, 0.36,
        "6. Deliverables",
        "output/summary/ (8 files)\n\n5 Matplotlib Charts\n(300 DPI PNGs)\n\nSlatePulse Dashboard\n(4-View HTML/JS)\n\nPDF Report & PPTX",
        facecolor="#F0F9FF", edgecolor="#0F172A"
    )

    draw_arrow(ax, 0.735, 0.76, 0.79, 0.76, "Export", label_offset=(0.0, 0.025))
    draw_arrow(ax, 0.735, 0.32, 0.79, 0.32, "CSV/JSON", label_offset=(0.0, 0.025))
    draw_arrow(ax, 0.885, 0.62, 0.885, 0.50, "JSON", label_offset=(0.035, 0.0))

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT_PNG, dpi=300, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"[arch] Saved {OUT_PNG} ({OUT_PNG.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
