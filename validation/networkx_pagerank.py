#!/usr/bin/env python3
"""
Validate Java MapReduce PageRank on the 10,000-node sample against Python NetworkX (Q5).
Computes Spearman rank correlation, Pearson correlation, L1 error, and Top-20 overlap.
"""

import argparse
import json
from pathlib import Path

import networkx as nx
from scipy.stats import pearsonr, spearmanr


def load_edges(edge_file: Path) -> nx.DiGraph:
    g = nx.DiGraph()
    with open(edge_file, "r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            u, v = s.split()[:2]
            g.add_edge(u, v)
    return g


def load_mr_pagerank(mr_dir: Path) -> dict[str, float]:
    scores: dict[str, float] = {}
    for part in sorted(mr_dir.glob("part-*")):
        with open(part, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if not s:
                    continue
                node_id, val = s.split("\t")[:2]
                scores[node_id] = float(val)
    return scores


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare MapReduce PageRank vs NetworkX on 10K sample.")
    parser.add_argument("--edges", type=Path, default=Path("data/sample/web-Google-10k.txt"))
    parser.add_argument("--mr-output", type=Path, default=Path("output/raw/pagerank_sample_final"))
    parser.add_argument("--out-json", type=Path, default=Path("output/summary/networkx_validation.json"))
    args = parser.parse_args()

    g = load_edges(args.edges)
    nx_pr = nx.pagerank(g, alpha=0.85, max_iter=100, tol=1e-9)
    mr_pr = load_mr_pagerank(args.mr_output)

    common_nodes = sorted(set(nx_pr.keys()) & set(mr_pr.keys()))
    if not common_nodes:
        raise RuntimeError("No overlapping nodes found between NetworkX and MapReduce output.")

    nx_vals = [nx_pr[n] for n in common_nodes]
    mr_vals = [mr_pr[n] for n in common_nodes]

    rho, _ = spearmanr(nx_vals, mr_vals)
    r, _ = pearsonr(nx_vals, mr_vals)
    l1_error = sum(abs(a - b) for a, b in zip(nx_vals, mr_vals))

    top20_nx = [n for n, _ in sorted(nx_pr.items(), key=lambda x: x[1], reverse=True)[:20]]
    top20_mr = [n for n, _ in sorted(mr_pr.items(), key=lambda x: x[1], reverse=True)[:20]]
    overlap = len(set(top20_nx) & set(top20_mr))

    payload = {
        "nodes_compared": len(common_nodes),
        "edges": g.number_of_edges(),
        "spearman_rho": round(float(rho), 6),
        "pearson_r": round(float(r), 6),
        "l1_error": round(float(l1_error), 6),
        "top20_overlap": overlap,
        "top20_comparison": [
            {
                "rank": idx + 1,
                "mr_node": top20_mr[idx],
                "mr_score": round(mr_pr[top20_mr[idx]], 8),
                "nx_node": top20_nx[idx],
                "nx_score": round(nx_pr[top20_nx[idx]], 8),
            }
            for idx in range(min(20, len(top20_mr), len(top20_nx)))
        ],
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"[validation] Spearman={payload['spearman_rho']}, Pearson={payload['pearson_r']}, "
          f"L1={payload['l1_error']}, Top20 Overlap={overlap}/20 -> {args.out_json}")


if __name__ == "__main__":
    main()
