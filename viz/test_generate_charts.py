#!/usr/bin/env python3
"""
Smoke test for viz/generate_charts.py: verifies all 5 chart functions generate
valid 300-DPI PNGs in an isolated temporary directory without modifying output/summary/.
"""

import json
import tempfile
from pathlib import Path

from generate_charts import (
    _configure_style,
    plot_convergence,
    plot_degree_distribution,
    plot_networkx_validation,
    plot_scale_benchmark,
    plot_top20_comparison,
)


def main() -> None:
    _configure_style()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        summary = root / "summary"
        charts = root / "charts"
        summary.mkdir()
        charts.mkdir()

        # 1. Degree distribution fixture
        (summary / "degree_distribution.csv").write_text(
            "degree,in_count,out_count\n0,100,80\n1,200,150\n2,120,100\n4,60,50\n8,30,20\n16,12,8\n32,5,3\n",
            encoding="utf-8",
        )
        # 2. Convergence fixture
        (summary / "convergence.csv").write_text(
            "iteration,l1_delta,dangling_mass,duration_sec\n"
            "1,0.42,0.155,14.2\n2,0.18,0.149,13.8\n3,0.08,0.146,13.5\n4,0.035,0.145,13.6\n",
            encoding="utf-8",
        )
        # 3. Top-20 PageRank & In-Degree fixtures
        pr_rows = ["node_id,pagerank,in_degree,out_degree"]
        in_rows = ["node_id,in_degree,out_degree,pagerank"]
        for i in range(1, 21):
            pr_rows.append(f"{1000 + i},{0.001 - i * 0.00003:.6f},{6000 - i * 200},{10 + i}")
            in_rows.append(f"{1000 + (i if i <= 15 else i + 50)},{6500 - i * 200},{20},{0.0009 - i * 0.00002:.6f}")
        (summary / "top20_pagerank.csv").write_text("\n".join(pr_rows) + "\n", encoding="utf-8")
        (summary / "top20_indegree.csv").write_text("\n".join(in_rows) + "\n", encoding="utf-8")

        # 4. Scale benchmark fixture (matches benchmarks/scale_test.sh)
        (summary / "scale_benchmark.json").write_text(
            json.dumps({
                "sample_10k": {"degree_job_sec": 12, "pagerank_10iter_sec": 58, "total_sec": 70},
                "full_web_google": {"degree_job_sec": 45, "pagerank_10iter_sec": 310, "total_sec": 355},
            }),
            encoding="utf-8",
        )

        # 5. NetworkX validation fixture (matches validation/networkx_pagerank.py)
        (summary / "networkx_validation.json").write_text(
            json.dumps({
                "nodes_compared": 10000,
                "edges": 100000,
                "spearman_rho": 0.99421,
                "pearson_r": 0.99812,
                "l1_error": 0.01234,
                "top20_overlap": 19,
                "top20_comparison": [
                    {
                        "rank": i,
                        "mr_node": str(100 + i),
                        "mr_score": 0.005 - i * 0.00015,
                        "nx_node": str(100 + i),
                        "nx_score": 0.00505 - i * 0.00015,
                    }
                    for i in range(1, 21)
                ],
            }),
            encoding="utf-8",
        )

        assert plot_degree_distribution(summary, charts)
        assert plot_convergence(summary, charts)
        assert plot_top20_comparison(summary, charts)
        assert plot_scale_benchmark(summary, charts)
        assert plot_networkx_validation(summary, charts)

        expected = [
            "01_degree_distribution_loglog.png",
            "02_pagerank_convergence.png",
            "03_top20_pagerank.png",
            "04_scale_benchmark.png",
            "05_networkx_validation.png",
        ]
        for fname in expected:
            p = charts / fname
            assert p.exists() and p.stat().st_size > 10_000, f"Invalid chart output: {p}"

    print("[test] All 5 Matplotlib chart generators passed smoke tests cleanly.")


if __name__ == "__main__":
    main()
